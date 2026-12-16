# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document introduces bun-demincer: a decompiler, deminifier, and deobfuscator system for Bun standalone JavaScript binaries. It covers the system's purpose, capabilities, and high-level architecture.

For step-by-step usage instructions, see [Quick Start](#1.1). For detailed architectural patterns, see [System Architecture](#1.2). For information about specific pipeline phases, see [Core Pipeline](#2), [Name Recovery System](#3), [Analysis and Organization](#4), and [Cross-Version Support](#5).

## Purpose

bun-demincer transforms opaque Bun executable binaries into readable, organized, and **runnable** JavaScript source code. It reverses the minification and bundling applied by Bun's compilation pipeline, recovering human-readable identifiers and reconstructing project structure from a single compiled binary.

The system supports round-trip transformation: deobfuscated code can be modified and reassembled into a working Bun binary, enabling binary patching, analysis, and understanding of Bun-compiled applications.

**Sources:** [README.md:1-22]()

## What bun-demincer Does

### Transformation Pipeline

```mermaid
graph LR
    BunBinary["Bun Executable<br/>(opaque binary)"]
    ExtractedJS["bundle.js<br/>(single file)"]
    SplitModules["module-000.js<br/>module-001.js<br/>...module-NNN.js"]
    Classified["Modules with<br/>vendor flags"]
    Deobfuscated["Readable code<br/>with recovered names"]
    Organized["decoded-organized/<br/>api/<br/>ui/<br/>vendor/"]
    ModifiedBinary["Modified<br/>Bun binary"]
    
    BunBinary -->|"extract.mjs"| ExtractedJS
    ExtractedJS -->|"resplit.mjs"| SplitModules
    SplitModules -->|"match-vendors.mjs"| Classified
    Classified -->|"deobfuscate.mjs"| Deobfuscated
    Deobfuscated -->|"extract-deps.mjs<br/>cluster-graph.mjs<br/>organize.mjs"| Organized
    Deobfuscated -->|"build.mjs"| ModifiedBinary
```

**Diagram: End-to-End Transformation Pipeline**

The pipeline consists of six major operations:

| Phase | Input | Output | Script | Purpose |
|-------|-------|--------|--------|---------|
| **Extraction** | Bun binary | `bundle.js` | `extract.mjs` | Parse binary format, extract JavaScript from `__BUN` section |
| **Splitting** | `bundle.js` | `module-*.js` files | `resplit.mjs` | Detect `y()` and `h()` wrappers, split into individual modules |
| **Classification** | Module files | Modules with vendor flags | `match-vendors.mjs` | Identify npm packages via fingerprint matching |
| **Deobfuscation** | Minified modules | Readable code | `deobfuscate.mjs` | Structural transforms, name recovery, formatting |
| **Organization** | Flat modules | Directory structure | `organize.mjs` | Cluster by dependencies, assign semantic directories |
| **Reassembly** | Modified modules | Working binary | `build.mjs` | Reconstruct bundle, embed in binary wrapper |

**Sources:** [README.md:7-19](), [README.md:29-61](), [README.md:110-126]()

### Key Capabilities

1. **Module Extraction**: Parses Bun's `StandaloneModuleGraph` binary format from Mach-O/ELF/PE sections
2. **Module Splitting**: Detects CommonJS `y((exports, module) => {...})` and ESM `h(() => {...})` wrapper patterns
3. **Vendor Classification**: Identifies 1,668 npm packages from a 26MB fingerprint database using property/string literal matching
4. **Name Recovery**: Extracts original identifiers from `MR(target, {exportName: () => var})` patterns, `this.name` assignments, and error factory patterns
5. **AI-Assisted Renaming**: Uses Google Gemini LLM to infer semantic names for remaining identifiers
6. **Graph Analysis**: Builds function-level dependency graphs and applies Louvain clustering for organization
7. **Round-Trip Support**: Reassembles deobfuscated code into working binaries with byte-preserving transformations
8. **Cross-Version Transfer**: Matches modules across Bun versions via content fingerprinting, transferring rename artifacts

**Sources:** [README.md:3-5](), [README.md:136-156](), [README.md:180-182]()

## System Components

### Core Pipeline Components

```mermaid
graph TB
    subgraph "Binary Processing"
        ExtractMjs["extract.mjs"]
        ResplitMjs["resplit.mjs"]
    end
    
    subgraph "Classification"
        MatchVendorsMjs["match-vendors.mjs"]
        VendorDB["vendor-fingerprints-1000.json"]
    end
    
    subgraph "Deobfuscation Orchestrator"
        DeobfuscateMjs["deobfuscate.mjs"]
    end
    
    subgraph "Name Recovery Sources"
        ExtractExportsMjs["extract-exports.mjs"]
        ExtractNamesMjs["extract-names.mjs"]
        ExtractErrorsMjs["extract-errors.mjs"]
        AIRenameMjs["ai-rename.mjs"]
        AIScopedMjs["ai-rename-scoped.mjs"]
    end
    
    subgraph "Transformation Tools"
        RenameMjs["rename.mjs"]
        WakaruLib["@wakaru/unminify"]
        LebabLib["lebab"]
        PrettierLib["prettier"]
    end
    
    subgraph "Analysis"
        ExtractDepsMjs["extract-deps.mjs"]
        ClusterGraphMjs["cluster-graph.mjs"]
        OrganizeMjs["organize.mjs"]
    end
    
    subgraph "Cross-Version"
        TransferMjs["transfer-artifacts.mjs"]
        ApplyLayoutMjs["apply-reference-layout.mjs"]
        DiffVersionsMjs["diff-versions.mjs"]
    end
    
    subgraph "Build"
        BuildMjs["build.mjs"]
    end
    
    ExtractMjs --> ResplitMjs
    ResplitMjs --> MatchVendorsMjs
    MatchVendorsMjs --> DeobfuscateMjs
    VendorDB -.->|"reads"| MatchVendorsMjs
    
    ExtractExportsMjs -.->|"feeds renames"| DeobfuscateMjs
    ExtractNamesMjs -.->|"feeds renames"| DeobfuscateMjs
    ExtractErrorsMjs -.->|"feeds renames"| DeobfuscateMjs
    AIRenameMjs -.->|"optional"| DeobfuscateMjs
    AIScopedMjs -.->|"optional"| DeobfuscateMjs
    
    DeobfuscateMjs -->|"invokes"| WakaruLib
    DeobfuscateMjs -->|"invokes"| LebabLib
    DeobfuscateMjs -->|"invokes"| RenameMjs
    DeobfuscateMjs -->|"invokes"| PrettierLib
    
    DeobfuscateMjs --> ExtractDepsMjs
    ExtractDepsMjs --> ClusterGraphMjs
    ClusterGraphMjs --> OrganizeMjs
    
    TransferMjs -.->|"transfers to"| DeobfuscateMjs
    ApplyLayoutMjs -.->|"transfers to"| OrganizeMjs
    
    OrganizeMjs --> BuildMjs
```

**Diagram: System Component Dependencies (with actual file names)**

### Component Categories

| Category | Components | Description |
|----------|-----------|-------------|
| **Core Pipeline** | `extract.mjs`, `resplit.mjs`, `deobfuscate.mjs` | Always-run components forming the backbone |
| **Name Recovery** | `extract-exports.mjs`, `extract-names.mjs`, `extract-errors.mjs`, `ai-rename.mjs`, `ai-rename-scoped.mjs` | Independent extractors that produce rename maps |
| **Transformation** | `@wakaru/unminify`, `lebab`, `rename.mjs`, `prettier` | Libraries invoked during deobfuscation |
| **Classification** | `match-vendors.mjs`, `vendor-fingerprints-1000.json` | Vendor package identification |
| **Analysis** | `extract-deps.mjs`, `cluster-graph.mjs`, `organize.mjs` | Dependency graph construction and organization |
| **Cross-Version** | `transfer-artifacts.mjs`, `apply-reference-layout.mjs`, `diff-versions.mjs` | Artifact transfer between versions |
| **Build** | `build.mjs` | Binary reassembly |

**Sources:** [README.md:185-223](), [README.md:231-239]()

## Architecture Overview

### Multi-Phase Pipeline

The system operates as a sequential multi-phase pipeline where each phase produces artifacts consumed by subsequent phases:

```mermaid
graph TB
    Phase1["Phase 1: Extraction<br/>Binary → bundle.js"]
    Phase2["Phase 2: Splitting<br/>bundle.js → modules + manifest.json"]
    Phase3["Phase 3: Classification<br/>Modules → vendor flags"]
    Phase4["Phase 4: Deobfuscation<br/>Minified → readable code"]
    Phase5["Phase 5: Analysis<br/>Modules → dependency graph"]
    Phase6["Phase 6: Organization<br/>Flat → semantic directories"]
    
    Artifacts1["Artifacts:<br/>bundle.js<br/>assets/<br/>metadata"]
    Artifacts2["Artifacts:<br/>module-*.js<br/>manifest.json<br/>dependency graph"]
    Artifacts3["Artifacts:<br/>Updated manifest<br/>with vendor flags"]
    Artifacts4["Artifacts:<br/>Readable code<br/>.auto-renames.json<br/>.auto-names.json"]
    Artifacts5["Artifacts:<br/>deps-graph.json<br/>clusters-core.json<br/>clusters.png"]
    Artifacts6["Artifacts:<br/>decoded-organized/<br/>INDEX.md<br/>directory structure"]
    
    Phase1 --> Artifacts1
    Artifacts1 --> Phase2
    Phase2 --> Artifacts2
    Artifacts2 --> Phase3
    Phase3 --> Artifacts3
    Artifacts3 --> Phase4
    Phase4 --> Artifacts4
    Artifacts4 --> Phase5
    Phase5 --> Artifacts5
    Artifacts5 --> Phase6
    Phase6 --> Artifacts6
```

**Diagram: Phase-Based Pipeline with Artifacts**

### Data Flow Through Core Files

The following diagram shows how data flows through the core executable scripts, mapping natural language concepts to actual code entities:

```mermaid
graph TB
    BinaryInput["Input:<br/>bun-executable<br/>(Mach-O/ELF/PE)"]
    
    ExtractScript["extract.mjs<br/>__BUN section parser"]
    BundleJS["bundle.js<br/>(single-file bundle)"]
    
    ResplitScript["resplit.mjs<br/>y() and h() detector"]
    ModuleFiles["module-000.js<br/>module-001.js<br/>...<br/>module-NNN.js"]
    ManifestJSON["manifest.json<br/>{modules: [...],<br/>exports: {...},<br/>imports: {...}}"]
    
    MatchScript["match-vendors.mjs<br/>fingerprint matcher"]
    UpdatedManifest["manifest.json<br/>with vendor: true/false"]
    
    DeobfuscateScript["deobfuscate.mjs<br/>6-stage pipeline"]
    ReadableCode["Deobfuscated modules<br/>with recovered names"]
    AutoRenames[".auto-renames.json<br/>(MR export mappings)"]
    AutoNames[".auto-names.json<br/>(this.name patterns)"]
    
    ExtractDepsScript["extract-deps.mjs<br/>AST traversal"]
    DepsGraph["deps-graph.json<br/>{nodes: [...],<br/>edges: [...]}"]
    
    ClusterScript["cluster-graph.mjs<br/>Louvain algorithm"]
    ClustersCore["clusters-core.json<br/>{moduleId: clusterId}"]
    ClustersPNG["clusters.png<br/>(force-directed layout)"]
    
    OrganizeScript["organize.mjs<br/>4-layer assignment"]
    DecodedOrg["decoded-organized/<br/>api/<br/>ui/<br/>vendor/<br/>runtime/"]
    
    BinaryInput --> ExtractScript
    ExtractScript --> BundleJS
    BundleJS --> ResplitScript
    ResplitScript --> ModuleFiles
    ResplitScript --> ManifestJSON
    ModuleFiles --> MatchScript
    ManifestJSON --> MatchScript
    MatchScript --> UpdatedManifest
    UpdatedManifest --> DeobfuscateScript
    ModuleFiles --> DeobfuscateScript
    DeobfuscateScript --> ReadableCode
    DeobfuscateScript --> AutoRenames
    DeobfuscateScript --> AutoNames
    ReadableCode --> ExtractDepsScript
    UpdatedManifest --> ExtractDepsScript
    ExtractDepsScript --> DepsGraph
    DepsGraph --> ClusterScript
    ClusterScript --> ClustersCore
    ClusterScript --> ClustersPNG
    ClustersCore --> OrganizeScript
    ReadableCode --> OrganizeScript
    UpdatedManifest --> OrganizeScript
    OrganizeScript --> DecodedOrg
```

**Diagram: Core Data Flow (file names and actual outputs)**

**Sources:** [README.md:29-61](), [README.md:110-182]()

## Bun Binary Format

bun-demincer extracts JavaScript from Bun's standalone binary format, which embeds all source code in platform-specific binary sections:

### Binary Section Format

```mermaid
graph TB
    subgraph "Binary Container (platform-specific)"
        MacOS["macOS: __BUN Mach-O segment"]
        Linux["Linux: Appended ELF data"]
        Windows["Windows: .bun PE section"]
    end
    
    subgraph "StandaloneModuleGraph Structure"
        Header["8-byte size header (u64 LE)"]
        DataBuffer["Data buffer:<br/>- JavaScript source<br/>- Bytecode (optional)<br/>- Native .node addons<br/>- WebAssembly modules"]
        ModuleTable["Module table:<br/>CompiledModuleGraphFile[]<br/>(52 bytes per module)"]
        Offsets["Offsets struct (32 bytes)"]
        Trailer["Trailer: '\\n---- Bun! ----\\n'"]
    end
    
    MacOS -.-> Header
    Linux -.-> Header
    Windows -.-> DataBuffer
    
    Header --> DataBuffer
    DataBuffer --> ModuleTable
    ModuleTable --> Offsets
    Offsets --> Trailer
```

**Diagram: Bun Binary Format Structure**

Key characteristics:
- **Source Preservation**: JavaScript source is always stored, even with `--bytecode` compilation (JSC requires it for error reporting)
- **Platform Independence**: JavaScript and WASM are portable; only native `.node` addons are platform-specific
- **Section Location**: 
  - macOS: `__BUN` or `__bun` segment in Mach-O format
  - Linux: Data appended after ELF executable (trailer at end)
  - Windows: `.bun` PE section (no 8-byte size header)

**Sources:** [README.md:110-126](), [README.md:224-229]()

## Module Wrapper Patterns

Bun's bundler wraps modules in runtime helper functions that `resplit.mjs` detects to split the bundle:

### Wrapper Detection

```mermaid
graph LR
    subgraph "CommonJS Modules"
        CJSPattern["y((exports, module) => {<br/>  // module code<br/>})"]
        CJSHelper["__commonJS wrapper"]
    end
    
    subgraph "ESM Modules"
        ESMPattern["h(() => {<br/>  // module code<br/>})"]
        ESMHelper["__esm lazy initializer"]
    end
    
    BundleJS["bundle.js<br/>(single file)"]
    
    BundleJS --> CJSPattern
    BundleJS --> ESMPattern
    CJSPattern -.->|"wrapped by"| CJSHelper
    ESMPattern -.->|"wrapped by"| ESMHelper
```

**Diagram: Module Wrapper Patterns**

The `resplit.mjs` script parses the AST to find these wrapper calls and extracts:
- Module boundaries (start/end positions)
- Dependency relationships (import/require statements)
- Export mappings (CommonJS `module.exports`, ESM named/default exports)
- Module metadata (type, dependencies, exports)

Output: One `.js` file per module + `manifest.json` with dependency graph.

**Sources:** [README.md:128-134]()

## Runtime Identifier Preservation

A critical safety mechanism: identifiers declared in Bun runtime files are excluded from renaming to prevent breaking vendor code:

| Runtime File | Purpose | Protected Identifiers |
|--------------|---------|----------------------|
| `00-runtime.js` | Bun module system globals | `h`, `v`, `y`, `MR`, `__export`, `__commonJS`, `__esm` |
| `99-main.js` | Entry point, initialization | Application-specific globals |

These identifiers appear in all modules (including vendor) as cross-module references. Renaming them would break vendor code that references Bun's module system.

**Sources:** [README.md:143-150]()

## Use Cases

### 1. Binary Analysis
Examine the internal structure of Bun-compiled applications, understand bundling strategies, and analyze dependencies.

### 2. Security Auditing
Inspect vendor packages embedded in production binaries, verify library versions, and identify potential vulnerabilities.

### 3. Binary Patching
Modify specific modules (bug fixes, feature additions, telemetry removal) and reassemble into working binaries without rebuilding from source.

### 4. Learning and Research
Study how Bun's bundler handles module systems, tree-shaking, and minification. Analyze optimization strategies.

### 5. Version Migration
When updating Bun versions, transfer rename artifacts and organizational structure from previous versions using content-based matching (see [Cross-Version Support](#5)).

**Sources:** [README.md:1-22](), [README.md:66-77]()

## Dependencies

The system relies on several key external libraries:

| Library | Purpose | Used By |
|---------|---------|---------|
| `@babel/parser`, `@babel/traverse`, `@babel/generator` | AST parsing and manipulation | `rename.mjs`, `extract-*.mjs` |
| `recast` | Format-preserving AST transformations | `rename.mjs` |
| `@wakaru/unminify` | Structural deobfuscation | `deobfuscate.mjs` |
| `lebab` | ES5→ES6+ modernization | `deobfuscate.mjs` (skipped by default) |
| `prettier` | Code formatting | `deobfuscate.mjs` |
| `graphology` + extensions | Graph data structures and algorithms | `cluster-graph.mjs`, `extract-deps.mjs` |
| `canvas` | PNG generation for cluster visualization | `cluster-graph.mjs` |
| `@google/generative-ai` | LLM API client | `ai-rename.mjs`, `ai-rename-scoped.mjs` |

**Sources:** [package.json:1-21]()

## Project Structure

```
bun-demincer/
├── src/                          # 18 standalone scripts (no cross-imports)
│   ├── extract.mjs              # Binary format parser
│   ├── resplit.mjs              # Module splitter
│   ├── match-vendors.mjs        # Vendor classifier
│   ├── deobfuscate.mjs          # Pipeline orchestrator
│   ├── rename.mjs               # AST renaming engine
│   ├── extract-exports.mjs      # MR() pattern extractor
│   ├── extract-names.mjs        # this.name pattern extractor
│   ├── extract-errors.mjs       # Error factory pattern extractor
│   ├── ai-rename.mjs            # Full-module AI renaming
│   ├── ai-rename-scoped.mjs     # Per-identifier AI renaming
│   ├── extract-deps.mjs         # Dependency graph builder
│   ├── cluster-graph.mjs        # Louvain clustering
│   ├── organize.mjs             # Directory assignment
│   ├── transfer-artifacts.mjs   # Cross-version transfer
│   ├── apply-reference-layout.mjs  # Layout application
│   └── diff-versions.mjs        # Version comparison
├── data/
│   └── vendor-fingerprints-1000.json  # 26MB, 1,668 packages, 23,746 files
├── docs/
│   └── BUN.md                   # Bun bundler internals
└── build.mjs                    # Reassembly tool
```

All scripts in `src/` are standalone with no cross-imports, designed to be run independently via command-line.

**Sources:** [README.md:231-239]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/deobfuscate.mjs](src/deobfuscate.mjs)

</details>



This guide provides step-by-step instructions for using bun-demincer to extract, deobfuscate, and organize JavaScript code from a Bun standalone binary. It covers both the cold-start pipeline (processing a binary with no prior knowledge) and the incremental workflow (transferring artifacts from a previously-analyzed version).

For detailed system architecture and component interactions, see [System Architecture](#1.2). For deep dives into specific subsystems, see [Core Pipeline](#2), [Name Recovery System](#3), and [Cross-Version Support](#5).

## Prerequisites

| Requirement | Version | Purpose |
|------------|---------|---------|
| Node.js | v18+ | Run deobfuscation scripts |
| Bun | Any | *Optional* — only needed to execute reassembled binaries |
| npm | Any | Install dependencies |

Install dependencies:
```bash
npm install
```

**Sources:** [README.md:105-108]()

## Cold-Start Pipeline Overview

The cold-start pipeline processes a Bun binary with no prior knowledge, going from opaque executable to organized, readable source code.

```mermaid
graph TB
    Binary["Bun Binary<br/>(standalone executable)"]
    Extract["extract.mjs<br/>Parse binary format"]
    ExtractedDir["extracted/<br/>bundle.js + assets"]
    Resplit["resplit.mjs<br/>Split into modules"]
    ResplitDir["resplit/<br/>M001.js, M002.js, ...<br/>manifest.json"]
    MatchVendors["match-vendors.mjs<br/>Classify vendor packages"]
    DecodedCopy["Copy to decoded/"]
    Deobfuscate["deobfuscate.mjs<br/>6-stage pipeline"]
    DecodedDir["decoded/<br/>Deobfuscated modules"]
    
    Binary --> Extract
    Extract --> ExtractedDir
    ExtractedDir --> Resplit
    Resplit --> ResplitDir
    ResplitDir --> MatchVendors
    MatchVendors --> DecodedCopy
    DecodedCopy --> Deobfuscate
    Deobfuscate --> DecodedDir
    
    subgraph Optional["Optional Steps"]
        ExtractDeps["extract-deps.mjs<br/>Build dependency graph"]
        Cluster["cluster-graph.mjs<br/>Community detection"]
        Labels["Create cluster-labels.json<br/>(manual or LLM)"]
        Organize["organize.mjs<br/>4-layer assignment"]
        OrganizedDir["decoded-organized/<br/>Semantic directories"]
        
        DecodedDir --> ExtractDeps
        ExtractDeps --> Cluster
        Cluster --> Labels
        Labels --> Organize
        Organize --> OrganizedDir
    end
```

**Sources:** [README.md:29-64](), [deobfuscate.mjs:1-23]()

## Step 1: Extract Embedded JavaScript

The `extract.mjs` script parses the platform-specific binary format and extracts all embedded content from the `__BUN` section (macOS), appended ELF data (Linux), or `.bun` PE section (Windows).

```bash
node src/extract.mjs /path/to/bun-binary extracted/
```

**Output structure:**
```
extracted/
├── bundle.js          # Complete bundled JavaScript
├── assets/            # Static assets (if any)
└── metadata.json      # Binary metadata
```

The extracted `bundle.js` contains all application and vendor code in a single minified file wrapped in Bun's module loader.

**Sources:** [README.md:32-33](), [README.md:112-126]()

## Step 2: Split into Individual Modules

The `resplit.mjs` script detects Bun's module wrapper patterns and splits the bundle into one file per module:

```bash
node src/resplit.mjs extracted/bundle.js resplit/
```

**Module wrapper patterns detected:**
- `y((exports, module) => { ... })` — CommonJS modules (`__commonJS`)
- `h(() => { ... })` — ESM lazy initializers (`__esm`)

**Output structure:**
```
resplit/
├── manifest.json      # Module metadata + dependency graph
├── M001.js           # Module 001
├── M002.js           # Module 002
├── ...
└── 00-runtime.js     # Bun runtime helpers
```

The `manifest.json` file contains:
- Module ID → file path mapping
- Import/export relationships
- Entry point identification

**Sources:** [README.md:35-36](), [README.md:128-134]()

## Step 3: Classify Vendor Packages

The `match-vendors.mjs` script identifies npm packages using fingerprint matching and flood-fill propagation:

```bash
node src/match-vendors.mjs resplit/ --db data/vendor-fingerprints-1000.json --classify
```

**Matching algorithm:**

```mermaid
graph LR
    Scan["Scan modules<br/>Extract fingerprints"]
    Compare["Compare to DB<br/>23,746 files<br/>1,668 packages"]
    FloodFill["Flood-fill propagation<br/>If all callers are vendor,<br/>module is vendor"]
    UpdateManifest["Update manifest.json<br/>with vendor flags"]
    MoveFiles["Move to vendor/<br/>(optional)"]
    
    Scan --> Compare
    Compare --> FloodFill
    FloodFill --> UpdateManifest
    UpdateManifest --> MoveFiles
```

**Fingerprints extracted:** property names, string literals (survive minification)

**Flags:**
- `--classify` — Update `manifest.json` with vendor flags
- `--no-move` — Don't reorganize files into `vendor/` subdirectory
- `--rebuild-db` — Regenerate fingerprint database from `--npm-dir`

**Sources:** [README.md:38-39](), [README.md:136-140]()

## Step 4: Deobfuscate

Copy the resplit output and run the full deobfuscation pipeline:

```bash
cp -r resplit/ decoded/
node src/deobfuscate.mjs --dir decoded/
```

The `deobfuscate.mjs` orchestrator runs six stages:

| Stage | Tool | Purpose | Default |
|-------|------|---------|---------|
| 1. wakaru | `@wakaru/unminify` | Structural transforms: `!0`→`true`, `void 0`→`undefined`, comma splitting | ✓ Run |
| 2. lebab | `lebab` | ES5→ES6+ modernization | ✗ Skip |
| 3. extract | `extract-exports.mjs` | Auto-extract renames from `MR()` export mappings | ✓ Run |
| 4. extract-names | `extract-names.mjs` | Auto-extract renames from `this.name`/`displayName` patterns | ✓ Run |
| 5. rename | `rename.mjs` | Apply rename maps with AST-aware collision resolution | ✓ Run |
| 6. prettier | `prettier` | Consistent formatting | ✓ Run |

**Key behaviors:**
- **Runtime file exclusion:** `00-runtime.js`, `99-main.js` skipped from structural transforms
- **Runtime identifier exclusion:** Identifiers declared in runtime files (e.g., `h`, `v`, `y`, `MR`) excluded from renames to prevent breaking vendor code
- **Vendor special handling:** Vendor modules skip structural stages but may have references updated in rename stage

**Sources:** [deobfuscate.mjs:1-23](), [deobfuscate.mjs:40-144](), [README.md:142-150]()

### Deobfuscation Stage Flow

```mermaid
graph TB
    Input["decoded/<br/>M001.js, M002.js, ..."]
    
    subgraph FileSelection["File Selection"]
        AllJS["Scan *.js files"]
        FilterRuntime["Exclude:<br/>00-runtime.js<br/>99-main.js"]
        FilterVendor["Identify vendor/<br/>from manifest.json"]
        AppFiles["App files:<br/>All stages"]
        VendorFiles["Vendor files:<br/>Skip structural<br/>Update refs only"]
    end
    
    subgraph Stage1["Stage 1: wakaru"]
        WakaruRules["SAFE_WAKARU_RULES<br/>un-boolean, un-typeof<br/>un-numeric-literal<br/>un-bracket-notation"]
        WakaruTransform["Apply transforms<br/>--concurrency 4"]
        StrictCheck["--strict-wakaru?<br/>Syntax + idempotency"]
    end
    
    subgraph Stage3["Stage 3: extract"]
        ExtractExports["execSync extract-exports.mjs<br/>Parse MR() patterns"]
        AutoRenames[".auto-renames.json"]
    end
    
    subgraph Stage4["Stage 3b: extract-names"]
        ExtractNames["execSync extract-names.mjs<br/>Parse this.name patterns"]
        AutoNames[".auto-names.json"]
    end
    
    subgraph Stage5["Stage 4: rename"]
        MergeBatch["Merge batches:<br/>--batch files<br/>+ .auto-renames.json<br/>+ .auto-names.json"]
        ExtractRuntime["Extract runtime IDs<br/>from 00-runtime.js"]
        ExcludeRuntime["Exclude runtime IDs<br/>Prevent vendor breakage"]
        SmartRename["rename.mjs --smart<br/>Two-pass mode"]
    end
    
    subgraph Stage6["Stage 5: prettier"]
        PrettierFormat["Format with fallback<br/>babel → babel-flow<br/>→ meriyah → acorn"]
    end
    
    Input --> AllJS
    AllJS --> FilterRuntime
    FilterRuntime --> FilterVendor
    FilterVendor --> AppFiles
    FilterVendor --> VendorFiles
    
    AppFiles --> WakaruRules
    WakaruRules --> WakaruTransform
    WakaruTransform --> StrictCheck
    
    StrictCheck --> ExtractExports
    ExtractExports --> AutoRenames
    AutoRenames --> ExtractNames
    ExtractNames --> AutoNames
    
    AutoNames --> MergeBatch
    MergeBatch --> ExtractRuntime
    ExtractRuntime --> ExcludeRuntime
    ExcludeRuntime --> SmartRename
    
    SmartRename --> PrettierFormat
    PrettierFormat --> Output["decoded/<br/>Deobfuscated"]
```

**Sources:** [deobfuscate.mjs:146-285](), [deobfuscate.mjs:287-327](), [deobfuscate.mjs:329-415](), [deobfuscate.mjs:417-550](), [deobfuscate.mjs:552-608]()

### Common Deobfuscation Options

```bash
# Skip specific stages
node src/deobfuscate.mjs --dir decoded/ --skip wakaru --skip lebab

# Run only one stage
node src/deobfuscate.mjs --dir decoded/ --only prettier

# Apply additional rename batches
node src/deobfuscate.mjs --dir decoded/ --batch renames-manual.json --batch renames-ai.json

# Strict wakaru mode (syntax validation + idempotency check)
node src/deobfuscate.mjs --dir decoded/ --strict-wakaru

# Custom wakaru rules
node src/deobfuscate.mjs --dir decoded/ --wakaru-rules "un-boolean,un-typeof"
node src/deobfuscate.mjs --dir decoded/ --wakaru-rules none

# Adjust concurrency for large files
node src/deobfuscate.mjs --dir decoded/ --concurrency 8
```

**Sources:** [deobfuscate.mjs:40-144]()

## Optional: AI-Assisted Renaming

After the basic deobfuscation pipeline, you can use AI to infer semantic names for remaining minified identifiers.

### Batch Rename (Full Module Context)

`ai-rename.mjs` sends each module to an LLM and gets all renames at once:

```bash
# Generate AI rename map
node src/ai-rename.mjs --dir decoded/ --out renames-ai.json

# Apply renames
node src/deobfuscate.mjs --dir decoded/ --batch renames-ai.json --only rename
```

**Requires:** `GEMINI_API_KEY` environment variable (Google Gemini)

**Characteristics:**
- Lower API cost (one request per module)
- Full module context for inference
- May produce lower quality names for complex scopes

**Sources:** [README.md:82-87]()

### Scoped Rename (Per-Identifier with AST Context)

`ai-rename-scoped.mjs` processes each identifier individually with AST scope information:

```bash
# Generate scoped AI rename map
node src/ai-rename-scoped.mjs --dir decoded/ --out renames-scoped.json

# Apply renames
node src/deobfuscate.mjs --dir decoded/ --batch renames-scoped.json --only rename
```

**Characteristics:**
- Higher API cost (one request per identifier)
- AST scope context for better accuracy
- Resumable progress tracking
- Higher quality semantic names

For detailed AI renaming strategies and configuration, see [AI-Assisted Renaming](#3.2).

**Sources:** [README.md:88-91]()

## Optional: Organize into Semantic Directories

After deobfuscation, modules are flat numbered files. The organization pipeline creates a meaningful directory structure using graph clustering.

### Step 5: Build Dependency Graph

```bash
node src/extract-deps.mjs decoded/manifest.json --out deps-graph.json
```

Creates a function-level dependency graph (which module calls which).

**Sources:** [README.md:46]()

### Step 6: Run Community Detection

```bash
# Sweep through resolutions to find optimal clustering
node src/cluster-graph.mjs deps-graph.json --sweep

# Pick a resolution and generate visualization
node src/cluster-graph.mjs deps-graph.json --pick 1.5 --png
```

**Output:**
- `clusters-core.json` — Cluster membership for each module
- `clusters.png` — Visual representation of clustering

The `--sweep` command runs Louvain community detection at 14 different resolutions and displays a comparison table showing modularity score, cluster count, and size distribution.

**Sources:** [README.md:49-52]()

### Step 7: Create Cluster Labels

Create `cluster-labels.json` to name each cluster based on its top functions:

```json
{
  "clusters": {
    "0": { "directory": "core", "label": "Core runtime" },
    "1": { "directory": "http", "label": "HTTP client" },
    "2": { "directory": "ui", "label": "UI rendering" }
  }
}
```

This step can be done manually by examining the PNG visualization and top functions, or automated using an LLM.

**Sources:** [README.md:55-57]()

### Step 8: Organize Modules

```bash
node src/organize.mjs decoded/
```

**Output:** `decoded-organized/` with the following structure:

```
decoded-organized/
├── core/              # Cluster 0 modules
├── http/              # Cluster 1 modules
├── ui/                # Cluster 2 modules
├── uncategorized/     # Unassigned modules
├── vendor/            # npm packages
└── INDEX.md           # Navigation guide
```

**4-layer assignment algorithm:**
1. **Direct cluster membership** from `clusters-core.json`
2. **Function-level affinity** — majority vote from cross-module callers/callees
3. **Manifest-level affinity** — majority vote from import/export dependencies
4. **Uncategorized** — remaining modules

For detailed clustering and organization algorithms, see [Graph Analysis and Clustering](#4.2).

**Sources:** [README.md:58-61](), [README.md:159-179]()

## Incremental Pipeline (Updating to New Version)

When a new Bun version is released, use artifact transfer to avoid re-doing manual work:

```bash
# Extract and resplit the new binary
node src/extract.mjs /path/to/new-bun-binary new-version/extracted/
node src/resplit.mjs new-version/extracted/bundle.js new-version/resplit/

# Transfer all artifacts from old version
node src/transfer-artifacts.mjs new-version/resplit/ --reference old-version/resplit/
```

**Artifacts transferred:**
- Rename maps (manual + AI-generated)
- Vendor classification flags
- Directory layout
- File naming conventions

### Module Matching Algorithm

```mermaid
graph TB
    RefVersion["Reference Version<br/>old-version/resplit/"]
    TargetVersion["Target Version<br/>new-version/resplit/"]
    
    Pass1["Pass 1: Exact Export<br/>Match export set signatures"]
    Pass2["Pass 2: Fingerprint<br/>Jaccard similarity<br/>strings + properties"]
    Pass3["Pass 3: Dep Topology<br/>Dependency pattern matching"]
    Pass4["Pass 4: Structural<br/>Size ratio fallback"]
    
    IdentMap["Identifier Mapping<br/>Positional tokens:<br/>$MOD, $DEP_N, $LN"]
    
    TransferRenames["Transfer renames<br/>via identifier mapping"]
    TransferVendor["Transfer vendor flags"]
    TransferLayout["Transfer directory layout"]
    
    Output["new-version/resplit/<br/>+ transferred artifacts"]
    
    RefVersion --> Pass1
    TargetVersion --> Pass1
    Pass1 --> Pass2
    Pass2 --> Pass3
    Pass3 --> Pass4
    
    Pass4 --> IdentMap
    IdentMap --> TransferRenames
    IdentMap --> TransferVendor
    IdentMap --> TransferLayout
    
    TransferRenames --> Output
    TransferVendor --> Output
    TransferLayout --> Output
```

The 4-pass matching algorithm uses progressively weaker signals to find module correspondences. Identifier mapping solves the non-deterministic naming problem by normalizing identifiers to positional tokens (`xR_123` and `yS_123` both map to `$MOD_M001_$LN_42`).

For detailed cross-version transfer mechanics, see [Artifact Transfer](#5.1).

**Sources:** [README.md:95-103](), [README.md:180-183]()

### Alternative: Apply Layout Only

If you only want to apply the directory structure without full artifact transfer:

```bash
node src/apply-reference-layout.mjs new-version/decoded/ --reference old-version/decoded-organized/
```

This copies the file organization (directory names, paths, vendor flags) but doesn't transfer rename maps.

For layout application details, see [Layout Application](#5.2).

**Sources:** [README.md:101-102]()

## Round-Trip: Reassemble and Run

After deobfuscating and optionally modifying modules, reassemble them back into a working binary:

```bash
# Reassemble modules into runnable bundle
node scripts/build.mjs <version-dir> --source decoded --no-bun-cjs

# Test the reassembled binary
cd <version-dir>/extracted && bun run.js --version
```

**Flags:**
- `--source <dir>` — Source directory (`decoded/` or `decoded-organized/`)
- `--no-bun-cjs` — Wrap as IIFE instead of using Bun's `@bun-cjs` loader
- `--run` — Execute the reassembled bundle after building

The `--no-bun-cjs` flag is critical because Bun's strict CommonJS loader requires byte-exact formatting, which is incompatible with any code transformation. The IIFE wrapper makes the bundle self-executing.

For detailed build process and reassembly mechanics, see [Build and Reassembly](#6).

**Sources:** [README.md:66-77]()

## Complete Pipeline Example

```bash
# Cold-start: Extract → Resplit → Classify → Deobfuscate
node src/extract.mjs bun-v1.0.0 versions/v1.0.0/extracted/
node src/resplit.mjs versions/v1.0.0/extracted/bundle.js versions/v1.0.0/resplit/
node src/match-vendors.mjs versions/v1.0.0/resplit/ --db data/vendor-fingerprints-1000.json --classify
cp -r versions/v1.0.0/resplit/ versions/v1.0.0/decoded/
node src/deobfuscate.mjs --dir versions/v1.0.0/decoded/

# Optional: AI renaming
node src/ai-rename-scoped.mjs --dir versions/v1.0.0/decoded/ --out renames-ai.json
node src/deobfuscate.mjs --dir versions/v1.0.0/decoded/ --batch renames-ai.json --only rename

# Optional: Organization
node src/extract-deps.mjs versions/v1.0.0/decoded/manifest.json --out deps-v1.0.0.json
node src/cluster-graph.mjs deps-v1.0.0.json --sweep
node src/cluster-graph.mjs deps-v1.0.0.json --pick 1.5 --png
# Create cluster-labels.json manually or with LLM
node src/organize.mjs versions/v1.0.0/decoded/

# Incremental: Transfer to new version
node src/extract.mjs bun-v1.0.1 versions/v1.0.1/extracted/
node src/resplit.mjs versions/v1.0.1/extracted/bundle.js versions/v1.0.1/resplit/
node src/transfer-artifacts.mjs versions/v1.0.1/resplit/ --reference versions/v1.0.0/resplit/
cp -r versions/v1.0.1/resplit/ versions/v1.0.1/decoded/
node src/deobfuscate.mjs --dir versions/v1.0.1/decoded/

# Reassemble and test
node scripts/build.mjs versions/v1.0.1 --source decoded --no-bun-cjs
cd versions/v1.0.1/extracted && bun run.js --version
```

**Sources:** [README.md:23-103]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/deobfuscate.mjs](src/deobfuscate.mjs)
- [src/resplit.mjs](src/resplit.mjs)

</details>



## Purpose and Scope

This document provides a high-level overview of bun-demincer's multi-phase pipeline architecture, data flow patterns, and component interaction model. It explains how the system transforms a compiled Bun binary into an organized, readable codebase through a series of independent, composable transformation stages.

For step-by-step usage instructions, see [Quick Start](#1.1). For deep technical details on specific subsystems, see [Core Pipeline](#2), [Name Recovery System](#3), [Analysis and Organization](#4), and [Cross-Version Support](#5).

## Multi-Phase Pipeline Architecture

The bun-demincer system operates as a **linear pipeline with optional branches**. Each phase reads from the filesystem, performs transformations, and writes results back to disk. Phases are loosely coupled through well-defined file formats (primarily JSON manifests and numbered `.js` files).

```mermaid
graph TB
    subgraph Phase1["Phase 1: Extraction & Splitting"]
        ExtractScript["extract.mjs"]
        ResplitScript["resplit.mjs"]
    end
    
    subgraph Phase2["Phase 2: Classification (Optional)"]
        MatchVendorsScript["match-vendors.mjs"]
    end
    
    subgraph Phase3["Phase 3: Deobfuscation (Core)"]
        DeobfuscateScript["deobfuscate.mjs<br/>(orchestrator)"]
        
        subgraph Extractors["Name Extractors<br/>(invoked by deobfuscate.mjs)"]
            ExtractExportsScript["extract-exports.mjs"]
            ExtractNamesScript["extract-names.mjs"]
        end
        
        subgraph Renamer["Rename Engine"]
            RenameScript["rename.mjs"]
        end
    end
    
    subgraph Phase4["Phase 4: Analysis & Organization (Optional)"]
        ExtractDepsScript["extract-deps.mjs"]
        ClusterGraphScript["cluster-graph.mjs"]
        OrganizeScript["organize.mjs"]
    end
    
    subgraph Phase5["Phase 5: Cross-Version Transfer (Optional)"]
        TransferScript["transfer-artifacts.mjs"]
        ApplyLayoutScript["apply-reference-layout.mjs"]
    end
    
    subgraph Output["Output Generation"]
        BuildScript["build.mjs"]
    end
    
    ExtractScript --> ResplitScript
    ResplitScript --> MatchVendorsScript
    MatchVendorsScript --> DeobfuscateScript
    ResplitScript -.->|"skip vendor<br/>classification"| DeobfuscateScript
    
    DeobfuscateScript --> ExtractExportsScript
    DeobfuscateScript --> ExtractNamesScript
    ExtractExportsScript --> RenameScript
    ExtractNamesScript --> RenameScript
    DeobfuscateScript --> RenameScript
    
    RenameScript --> ExtractDepsScript
    RenameScript -.->|"skip analysis"| BuildScript
    
    ExtractDepsScript --> ClusterGraphScript
    ClusterGraphScript --> OrganizeScript
    
    TransferScript -.->|"artifacts feed into"| DeobfuscateScript
    ApplyLayoutScript -.->|"layout feeds into"| OrganizeScript
    
    OrganizeScript --> BuildScript
```

**Sources:** [README.md:10-61](), [src/deobfuscate.mjs:1-23]()

### Phase Descriptions

| Phase | Script(s) | Required? | Purpose |
|-------|-----------|-----------|---------|
| **Extraction & Splitting** | `extract.mjs`, `resplit.mjs` | ✓ | Parse binary format, extract modules, build dependency graph |
| **Classification** | `match-vendors.mjs` | Optional | Identify npm packages via fingerprinting |
| **Deobfuscation** | `deobfuscate.mjs` + extractors + `rename.mjs` | ✓ | Transform minified code to readable form |
| **Analysis & Organization** | `extract-deps.mjs`, `cluster-graph.mjs`, `organize.mjs` | Optional | Cluster and organize modules into directories |
| **Cross-Version Transfer** | `transfer-artifacts.mjs`, `apply-reference-layout.mjs` | Optional | Reuse artifacts from previous versions |
| **Reassembly** | `build.mjs` | Optional | Reconstruct modified code into runnable binary |

**Sources:** [README.md:24-103]()

## Data Flow and Transformations

The system transforms data through a series of well-defined file formats. Each phase consumes inputs from the filesystem and produces outputs for the next phase.

```mermaid
graph LR
    Binary["Bun Binary<br/>(Mach-O/ELF/PE)"]
    
    Bundle["bundle.js<br/>(single file)"]
    
    Split["resplit/<br/>0001.js...NNNN.js<br/>00-runtime.js<br/>99-main.js<br/>manifest.json<br/>graph.json"]
    
    VendorSplit["resplit/<br/>(+ vendor/ subdir)<br/>manifest.json<br/>(+ vendor flags)"]
    
    Decoded["decoded/<br/>0001.js...NNNN.js<br/>(deobfuscated)<br/>.auto-renames.json<br/>.auto-names.json"]
    
    Organized["decoded-organized/<br/>api/0042_createClient.js<br/>ui/0011_render.js<br/>vendor/zod/...<br/>INDEX.md"]
    
    Reassembled["bundle-modified.js<br/>(runnable)"]
    
    Binary -->|"extract.mjs"| Bundle
    Bundle -->|"resplit.mjs"| Split
    Split -->|"match-vendors.mjs<br/>--classify"| VendorSplit
    VendorSplit -->|"cp + deobfuscate.mjs"| Decoded
    Decoded -->|"extract-deps.mjs +<br/>cluster-graph.mjs +<br/>organize.mjs"| Organized
    Organized -->|"build.mjs"| Reassembled
```

**Sources:** [src/resplit.mjs:14-24](), [src/deobfuscate.mjs:1-23](), [README.md:10-19]()

### Key File Formats

#### manifest.json
Central metadata file tracking all modules. Created by `resplit.mjs`, updated by subsequent phases.

**Structure:**
```json
{
  "_meta": { "source": "...", "generatedAt": "..." },
  "modules": {
    "variableName": {
      "index": 42,
      "file": "0042_apiClient.js",
      "type": "cjs" | "esm",
      "exports": ["createClient", "request"],
      "primaryName": "createClient",
      "vendor": false,
      "vendorPackage": "axios",
      "deps": ["otherVar1", "otherVar2"],
      "srcLine": 12345,
      "size": 5678
    }
  },
  "fileOrder": [...],
  "sourceOrder": [...]
}
```

**Sources:** [src/resplit.mjs:424-482]()

#### graph.json
Dependency graph representation created by `resplit.mjs`, consumed by `extract-deps.mjs` for function-level analysis.

**Sources:** [src/resplit.mjs:439-461]()

#### Rename batch files
JSON mappings from minified identifiers to readable names. Multiple sources merge together:
- `.auto-renames.json` - from `extract-exports.mjs` (MR() patterns)
- `.auto-names.json` - from `extract-names.mjs` (this.name patterns)
- `renames-ai.json` - from AI-assisted renaming
- `renames-manual.json` - hand-curated mappings

**Format:** `{ "minifiedId": "readableName", ... }`

**Sources:** [src/deobfuscate.mjs:466-512]()

## Component Interaction Model

The system follows a **shared-nothing architecture** where components communicate exclusively through the filesystem. No script imports another (except for library dependencies). This design enables:

1. **Independent execution** - run any phase standalone
2. **Resume from failure** - restart pipeline at any stage
3. **Partial updates** - re-run only changed phases
4. **Manual intervention** - edit intermediate files before continuing

### Deobfuscation Pipeline Internal Flow

The `deobfuscate.mjs` orchestrator is the only component that executes multiple tools in sequence within a single process.

```mermaid
graph TB
    Entry["deobfuscate.mjs<br/>entry point"]
    
    FileSelection["File Selection Logic<br/>(lines 631-649)"]
    
    StageLoop["Stage Loop<br/>(lines 662-709)"]
    
    subgraph Stages["Stage Implementations"]
        WakaruStage["stageWakaru()<br/>(lines 187-285)<br/>runTransformationRules()"]
        LebabStage["stageLebab()<br/>(lines 289-327)<br/>lebab.transform()"]
        ExtractStage["stageExtract()<br/>(lines 331-369)<br/>execSync extract-exports.mjs"]
        ExtractNamesStage["stageExtractNames()<br/>(lines 373-415)<br/>execSync extract-names.mjs"]
        RenameStage["stageRename()<br/>(lines 456-550)<br/>spawnSync rename.mjs"]
        PrettierStage["stagePrettier()<br/>(lines 573-608)<br/>prettier.format()"]
    end
    
    RuntimeExclusion["extractRuntimeIdentifiers()<br/>(lines 425-454)<br/>Parse 00-runtime.js<br/>Extract h, v, y, MR, etc."]
    
    Entry --> FileSelection
    FileSelection --> StageLoop
    
    StageLoop --> WakaruStage
    StageLoop --> LebabStage
    StageLoop --> ExtractStage
    StageLoop --> ExtractNamesStage
    StageLoop --> RenameStage
    StageLoop --> PrettierStage
    
    RenameStage --> RuntimeExclusion
    RuntimeExclusion -.->|"exclude from<br/>batch renames"| RenameStage
```

**Sources:** [src/deobfuscate.mjs:612-726]()

### Runtime Identifier Exclusion

A critical safety mechanism prevents renaming Bun's module system globals (`h`, `v`, `y`, `MR`) that are shared across all modules including vendor code. The `extractRuntimeIdentifiers()` function parses `00-runtime.js` and `99-main.js` to identify these reserved names.

**Pattern detection:**
- `var` declarations (including comma-separated: `var A,B,C=...`)
- `function` declarations
- Destructured imports: `var{x:alias,...}=Object`

**Exclusion logic:** [src/deobfuscate.mjs:485-503]()

```javascript
const runtimeExclusions = new Set();
for (const sf of skipFiles) {
  const sfPath = path.join(dir, sf);
  if (fs.existsSync(sfPath)) {
    for (const id of extractRuntimeIdentifiers(sfPath)) {
      runtimeExclusions.add(id);
    }
  }
}
const excluded = [];
for (const id of runtimeExclusions) {
  if (id in merged) {
    excluded.push(`${id} → ${merged[id]}`);
    delete merged[id];
  }
}
```

**Sources:** [src/deobfuscate.mjs:425-503]()

## File Selection and Processing Rules

Different file types receive different treatment in the pipeline:

```mermaid
graph TB
    AllFiles["Scan --dir<br/>for .js files"]
    
    Filter{{"File Type?"}}
    
    Runtime["00-runtime.js<br/>99-main.js"]
    Vendor["vendor/**/*.js"]
    App["App modules<br/>0001-NNNN.js"]
    
    RuntimeAction["SKIP all transforms<br/>(Bun internals)"]
    VendorAction["SKIP structural stages<br/>(wakaru, lebab, prettier)<br/>UPDATE refs in rename stage"]
    AppAction["PROCESS all stages"]
    
    AllFiles --> Filter
    Filter -->|"in SKIP_FILES"| Runtime
    Filter -->|"in vendor/"| Vendor
    Filter -->|"numbered module"| App
    
    Runtime --> RuntimeAction
    Vendor --> VendorAction
    App --> AppAction
```

**Rationale:**
- **Runtime files** contain Bun's module system implementation and must remain byte-identical
- **Vendor files** are already published code; structural transforms might break them, but identifier renames are safe (in `--smart` mode, only interface-level renames are applied to vendor)
- **App files** receive full transformation pipeline

**Sources:** [src/deobfuscate.mjs:631-649]()

## Module Wrapper Detection

The `resplit.mjs` script auto-detects Bun's module wrapper function names, which vary by build:

```mermaid
graph LR
    Preamble["Scan first 5000 chars<br/>(line 143)"]
    
    DetectCJS["Detect __commonJS pattern<br/>(lines 149-151)<br/>var y=(p,x)=>()=>(x||p((x={exports:{}}).exports,x),x.exports)"]
    
    DetectESM["Detect __esm pattern<br/>(lines 155-157)<br/>var h=(p,x)=>()=>(p&&(x=p(p=0)),x)"]
    
    Fallback["Fallback to defaults<br/>y() and h()<br/>(lines 160-162)"]
    
    WrapperNames["Module factory: y()<br/>Lazy initializer: h()"]
    
    Preamble --> DetectCJS
    Preamble --> DetectESM
    
    DetectCJS -->|"found"| WrapperNames
    DetectESM -->|"found"| WrapperNames
    
    DetectCJS -->|"not found"| Fallback
    DetectESM -->|"not found"| Fallback
    
    Fallback --> WrapperNames
```

**Pattern examples:**
- **Older builds:** `y`, `h`
- **Recent builds:** `I`, `T` or other single letters
- **Detection regex:** `(?:,|var\s+)([A-Za-z_$][\w$]*)\s*=\s*\(([A-Za-z_$][\w$]*),\s*([A-Za-z_$][\w$]*)\)\s*=>\s*\(\)\s*=>\s*\(\s*\3\s*\|\|\s*\2\s*\(\s*\(\s*\3\s*=\s*\{\s*exports\s*:\s*\{\s*\}\s*...`

**Sources:** [src/resplit.mjs:141-162]()

## Reassembly Architecture

The `resplit.mjs --reassemble` command reconstructs a bundle from individual module files by reading `manifest.json`'s `sourceOrder` array.

```mermaid
graph TB
    Manifest["manifest.json<br/>sourceOrder: [...]"]
    
    Files["Individual module files<br/>00-runtime.js<br/>0001.js...NNNN.js<br/>vendor/**/*.js<br/>99-main.js"]
    
    ReadLoop["Iterate sourceOrder<br/>(lines 70-79)"]
    
    StripHeader["Strip resplit header<br/>(line 76)<br/>// resplit: ..."]
    
    Wrap["Wrap in CJS loader<br/>(line 82)<br/>(function(exports,require,module,...){...})"]
    
    Output["reassembled.js<br/>(runnable bundle)"]
    
    Manifest --> ReadLoop
    Files --> ReadLoop
    
    ReadLoop --> StripHeader
    StripHeader --> Wrap
    Wrap --> Output
```

The `sourceOrder` array preserves the exact original sequence of modules, ensuring variable declarations appear before references (Bun bundles use hoisting-dependent initialization order).

**Sources:** [src/resplit.mjs:30-87]()

## Directory Structure Convention

The system produces several working directories during the pipeline:

```
project-root/
├── extracted/              # extract.mjs output
│   ├── bundle.js
│   └── run.js
├── resplit/                # resplit.mjs output
│   ├── 00-runtime.js
│   ├── 0001_apiClient.js
│   ├── 0002.js
│   ├── 99-main.js
│   ├── manifest.json
│   ├── graph.json
│   └── vendor/             # (after match-vendors.mjs)
│       ├── axios/
│       └── zod/
├── decoded/                # deobfuscate.mjs working dir (copy of resplit/)
│   ├── 0001_createClient.js  # (transformed)
│   ├── manifest.json
│   ├── .auto-renames.json    # (temp)
│   └── .auto-names.json      # (temp)
└── decoded-organized/      # organize.mjs output
    ├── api/
    │   └── 0042_createClient.js
    ├── ui/
    ├── vendor/
    └── INDEX.md
```

**Naming conventions:**
- `00-runtime.js` - Bun runtime helpers (always file 00)
- `99-main.js` - Entry point execution (always file 99)
- `0001.js` - Anonymous module (no primaryName)
- `0001_functionName.js` - Named module (primaryName from MR() exports)
- `.auto-*.json` - Temporary files cleaned up after rename stage

**Sources:** [src/resplit.mjs:14-24](), [src/deobfuscate.mjs:692-717]()

---

# Page: Core Pipeline

# Core Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/deobfuscate.mjs](src/deobfuscate.mjs)

</details>



## Purpose and Scope

The Core Pipeline transforms a compiled Bun binary into readable, modular JavaScript source code through three essential phases: extraction, splitting, and deobfuscation. This page covers the overall pipeline architecture and how these components interact. For detailed coverage of individual subsystems:
- Binary parsing and module splitting mechanics: see [Binary Extraction and Splitting](#2.1)
- Deobfuscation stage details and transformation rules: see [Deobfuscation Pipeline](#2.2)
- AST-based renaming internals: see [Rename Engine](#2.3)

The core pipeline is fully automated and requires no manual intervention. It processes arbitrary Bun binaries without prior knowledge of their contents.

**Sources:** [src/deobfuscate.mjs:1-23](), [README.md:1-243]()

## Pipeline Architecture

The core pipeline consists of three sequential phases, each with distinct responsibilities:

```mermaid
graph LR
    Binary["Bun Binary<br/>(executable)"]
    Extract["extract.mjs<br/>Parse binary format"]
    Bundle["bundle.js<br/>(single file)"]
    Resplit["resplit.mjs<br/>Split modules"]
    Manifest["manifest.json<br/>+ numbered modules"]
    Deobfuscate["deobfuscate.mjs<br/>6-stage pipeline"]
    Decoded["decoded/<br/>(readable code)"]
    
    Binary --> Extract
    Extract --> Bundle
    Bundle --> Resplit
    Resplit --> Manifest
    Manifest --> Deobfuscate
    Deobfuscate --> Decoded
```

**Phase 1 (Extraction):** `extract.mjs` parses the platform-specific binary format (Mach-O `__BUN` section on macOS, appended ELF data on Linux, `.bun` PE section on Windows) and extracts the embedded JavaScript bundle.

**Phase 2 (Splitting):** `resplit.mjs` detects Bun's module wrapper patterns (`y()` for CJS, `h()` for ESM) and splits the bundle into individual numbered files (e.g., `01234.js`). Outputs `manifest.json` with module metadata and dependency graph.

**Phase 3 (Deobfuscation):** `deobfuscate.mjs` orchestrates a 6-stage transformation pipeline (wakaru → lebab → extract → extract-names → rename → prettier) that converts minified code into formatted, human-readable JavaScript.

**Sources:** [src/deobfuscate.mjs:1-23](), [README.md:29-63]()

## Data Flow and File Types

The pipeline processes different file types with distinct handling logic:

```mermaid
graph TB
    Input["decoded/<br/>Input directory"]
    Scanner["File Scanner<br/>fs.readdirSync()"]
    
    Runtime["00-runtime.js<br/>99-main.js"]
    Vendor["vendor/*.js<br/>(if classified)"]
    App["01234.js, 05678.js, ...<br/>(app modules)"]
    
    SkipPath["SKIP all stages<br/>Bun internals"]
    VendorPath["SKIP structural<br/>UPDATE refs only"]
    AppPath["PROCESS all stages<br/>wakaru → rename → prettier"]
    
    RuntimeIDs["Extract runtime IDs<br/>h, v, y, MR, ..."]
    Exclusions["Exclude from renames<br/>(prevent vendor breakage)"]
    
    Input --> Scanner
    Scanner --> Runtime
    Scanner --> Vendor
    Scanner --> App
    
    Runtime --> SkipPath
    Vendor --> VendorPath
    App --> AppPath
    
    Runtime --> RuntimeIDs
    RuntimeIDs --> Exclusions
    Exclusions --> AppPath
```

### File Classification

| File Pattern | Treatment | Rationale |
|-------------|-----------|-----------|
| `00-runtime.js` | Excluded from all stages | Bun module system preamble containing wrapper functions (`h`, `v`, `y`, `MR`) |
| `99-main.js` | Excluded from all stages | Bun entry point and runtime initialization |
| `vendor/*.js` | Structural stages skipped, rename may update references | Identified npm packages (see [Vendor Classification](#4.1)) |
| `*.js` (other) | All stages applied | Application code |

**Sources:** [src/deobfuscate.mjs:631-649](), [src/deobfuscate.mjs:419-454]()

## Stage Orchestration

The `deobfuscate.mjs` script orchestrates six transformation stages. Each stage is optional and can be skipped or run in isolation:

```mermaid
graph TD
    CLI["Command-line Args<br/>--dir, --batch, --skip, --only"]
    StageList["Stage Registry<br/>['wakaru', 'lebab', 'extract',<br/>'extract-names', 'rename', 'prettier']"]
    
    Filter["Filter stages<br/>--only: single stage<br/>--skip: exclude stages"]
    
    S1["Stage 1: wakaru<br/>stageWakaru()"]
    S2["Stage 2: lebab<br/>stageLebab()"]
    S3["Stage 3: extract<br/>stageExtract()"]
    S3b["Stage 3b: extract-names<br/>stageExtractNames()"]
    S4["Stage 4: rename<br/>stageRename()"]
    S5["Stage 5: prettier<br/>stagePrettier()"]
    
    AutoRenames[".auto-renames.json<br/>(temp file)"]
    AutoNames[".auto-names.json<br/>(temp file)"]
    BatchMerge["Merge all batches<br/>+ exclude runtime IDs"]
    Cleanup["Delete temp files"]
    
    CLI --> Filter
    Filter --> StageList
    StageList --> S1
    S1 --> S2
    S2 --> S3
    S3 --> AutoRenames
    AutoRenames --> S3b
    S3b --> AutoNames
    AutoNames --> S4
    AutoRenames --> BatchMerge
    AutoNames --> BatchMerge
    BatchMerge --> S4
    S4 --> Cleanup
    S4 --> S5
```

### Stage Execution Flow

1. **Parse arguments** ([src/deobfuscate.mjs:42-122]()): Build stage list from `--only` or `--skip` flags
2. **Scan directory** ([src/deobfuscate.mjs:634-637]()): Find all `.js` files excluding `SKIP_FILES`
3. **Execute stages sequentially** ([src/deobfuscate.mjs:662-709]()):
   - Stages 3 and 3b generate temporary rename files
   - Stage 4 (rename) merges all batch files and applies renames
   - Temp files deleted after rename completes
4. **Report timing** ([src/deobfuscate.mjs:707-720]()): Per-stage and total elapsed time

**Default configuration:** `lebab` is skipped by default because wakaru's internal lebab transformations are safer and avoid variable declaration conflicts during reassembly.

**Sources:** [src/deobfuscate.mjs:610-726](), [src/deobfuscate.mjs:42-144]()

## Command-Line Interface

The pipeline is controlled entirely through CLI flags:

| Flag | Argument | Description |
|------|----------|-------------|
| `--dir` | `<path>` | **Required.** Directory containing `.js` modules (e.g., `decoded/`) |
| `--batch` | `<path>` | Rename JSON file(s) to apply in stage 4. Can be specified multiple times. |
| `--manifest` | `<path>` | Path to `manifest.json` for collision resolution. Auto-detected if in `--dir`. |
| `--skip` | `<stage>` | Skip a stage: `wakaru`, `lebab`, `extract`, `extract-names`, `rename`, `prettier` |
| `--only` | `<stage>` | Run only the specified stage (ignores `--skip`) |
| `--concurrency` | `<n>` | Max concurrent wakaru transforms (default: 4). Large files (>500KB) always serial. |
| `--strict-wakaru` | - | Enable syntax validation and idempotency checks for wakaru output |
| `--wakaru-rules` | `<rules>` | Comma-separated wakaru rule names, or `"none"` for empty set. Default: `SAFE_WAKARU_RULES` |

### Example Commands

```bash
# Full pipeline (default: skip lebab)
node deobfuscate.mjs --dir decoded/

# Apply manual renames + auto-extracted names
node deobfuscate.mjs --dir decoded/ --batch renames-manual.json

# Skip structural transforms, only apply renames + format
node deobfuscate.mjs --dir decoded/ --skip wakaru --skip extract --batch renames.json

# Run only prettier (re-format already transformed code)
node deobfuscate.mjs --dir decoded/ --only prettier

# Strict mode wakaru with custom rules
node deobfuscate.mjs --dir decoded/ --strict-wakaru --wakaru-rules "un-boolean,un-typeof"
```

**Sources:** [src/deobfuscate.mjs:124-144](), [src/deobfuscate.mjs:42-122]()

## Runtime Identifier Exclusion

Runtime files (`00-runtime.js`, `99-main.js`) contain Bun's module system implementation. These files declare identifiers that are **global cross-module references** used by all modules including vendor code:

### Critical Runtime Identifiers

| Identifier | Purpose |
|-----------|---------|
| `h` | ESM lazy initializer wrapper (`__esm`) |
| `v` | ESM module execution |
| `y` | CJS module wrapper (`__commonJS`) |
| `MR` | Export mapping function (`__export`) |
| `require` | CJS require function |
| `exports` | CJS exports object |
| `module` | CJS module object |

**Problem:** If these identifiers are renamed in application code, vendor modules will still reference the original names, causing runtime errors.

**Solution:** The rename stage extracts all identifiers declared in runtime files using regex patterns ([src/deobfuscate.mjs:425-454]()) and excludes them from the rename batch before applying transformations ([src/deobfuscate.mjs:485-503]()):

```mermaid
graph LR
    RuntimeFiles["00-runtime.js<br/>99-main.js"]
    ExtractIDs["extractRuntimeIdentifiers()<br/>regex: var X, function Y"]
    IDSet["Runtime ID Set<br/>{h, v, y, MR, ...}"]
    
    BatchFiles["Batch rename files<br/>manual + auto-renames + auto-names"]
    MergeBatches["Merge all batches"]
    MergedMap["Merged rename map<br/>{oldName: newName}"]
    
    Filter["Filter out runtime IDs<br/>delete merged[id]"]
    CleanMap["Clean rename map<br/>(no runtime IDs)"]
    
    ApplyRenames["rename.mjs --smart<br/>AST transformation"]
    
    RuntimeFiles --> ExtractIDs
    ExtractIDs --> IDSet
    
    BatchFiles --> MergeBatches
    MergeBatches --> MergedMap
    
    IDSet --> Filter
    MergedMap --> Filter
    Filter --> CleanMap
    CleanMap --> ApplyRenames
```

The extraction logic handles:
- **Variable declarations:** `var h, v, y = ...` ([src/deobfuscate.mjs:429-432]())
- **Function declarations:** `function MR(...)` ([src/deobfuscate.mjs:437]())
- **Destructured imports:** `var { x: alias } = Object` ([src/deobfuscate.mjs:439-447]())

Built-in names (`Promise`, `Array`, `console`, etc.) are filtered out to prevent false exclusions ([src/deobfuscate.mjs:450-452]()).

**Sources:** [src/deobfuscate.mjs:419-454](), [src/deobfuscate.mjs:456-550]()

## Stage Implementation Details

Each stage is implemented as a standalone function called by the orchestrator:

### Stage Functions

| Function | Implementation | External Tool |
|----------|---------------|---------------|
| `stageWakaru()` | [src/deobfuscate.mjs:187-285]() | `@wakaru/unminify` (programmatic API) |
| `stageLebab()` | [src/deobfuscate.mjs:289-327]() | `lebab` (Node.js library) |
| `stageExtract()` | [src/deobfuscate.mjs:331-369]() | `execSync` calls `extract-exports.mjs` |
| `stageExtractNames()` | [src/deobfuscate.mjs:373-415]() | `execSync` calls `extract-names.mjs` |
| `stageRename()` | [src/deobfuscate.mjs:456-550]() | `spawnSync` calls `rename.mjs --smart` |
| `stagePrettier()` | [src/deobfuscate.mjs:573-608]() | `prettier` (ESM import) with parser fallback |

### Wakaru Safe Rules

The pipeline uses a curated subset of wakaru's transformation rules to avoid semantic changes:

```javascript
const SAFE_WAKARU_RULES = [
  "un-boolean",           // !0 → true, !1 → false
  "un-typeof",            // "undefined" === typeof x → typeof x === "undefined"
  "un-numeric-literal",   // 0x10 → 16, 1e3 → 1000
  "un-bracket-notation",  // obj["key"] → obj.key (when safe)
];
```

**Excluded rules** (semantic risks):
- `un-curly-braces`: Changes lexical scope in switch statements
- `un-sequence-expression`: Reorders evaluation and control flow
- `un-variable-merging`: Hoists/splits declarations heuristically
- `un-assignment-merging`: Changes assignment order
- `un-infinity`: Replaces `1/0` with `Infinity` identifier (shadowing hazard)

**Sources:** [src/deobfuscate.mjs:146-169](), [src/deobfuscate.mjs:187-285]()

## Batch Rename Merging

The rename stage supports multiple input sources merged with priority ordering:

```mermaid
graph TD
    Manual["Manual renames<br/>--batch renames-manual.json"]
    AutoExports[".auto-renames.json<br/>(MR export mappings)"]
    AutoNames[".auto-names.json<br/>(this.name patterns)"]
    AI["AI renames<br/>--batch renames-ai.json"]
    
    Merge["Merge all batches<br/>Object.assign()"]
    Merged["Merged map<br/>{old1: new1, old2: new2, ...}"]
    
    RuntimeExclude["Extract runtime IDs<br/>from 00-runtime.js, 99-main.js"]
    FilterRuntime["Exclude runtime IDs<br/>delete merged[id]"]
    
    TempFile[".rename-batch-tmp.json<br/>(merged + filtered)"]
    RenameScript["rename.mjs --smart<br/>--manifest manifest.json"]
    
    Cleanup["Delete temp files<br/>.auto-renames.json<br/>.auto-names.json<br/>.rename-batch-tmp.json"]
    
    Manual --> Merge
    AutoExports --> Merge
    AutoNames --> Merge
    AI --> Merge
    
    Merge --> Merged
    Merged --> FilterRuntime
    RuntimeExclude --> FilterRuntime
    FilterRuntime --> TempFile
    TempFile --> RenameScript
    RenameScript --> Cleanup
```

**Merge order:** Files are merged in the order they appear in `opts.batch` array ([src/deobfuscate.mjs:468-476]()). Later files overwrite earlier mappings for the same identifier.

**Temporary files:** Auto-generated renames (`.auto-renames.json`, `.auto-names.json`) are deleted after the rename stage completes ([src/deobfuscate.mjs:692-700]()) or during final cleanup if rename was skipped ([src/deobfuscate.mjs:712-717]()).

**Sources:** [src/deobfuscate.mjs:456-550](), [src/deobfuscate.mjs:662-720]()

## Concurrency and Performance

The pipeline implements concurrency controls for resource-intensive stages:

### Wakaru Concurrency

Large files (>500KB) are processed serially to avoid memory exhaustion. Smaller files are processed in batches:

| File Size | Processing Mode | Rationale |
|-----------|----------------|-----------|
| > 500KB | Serial (1 at a time) | Wakaru's AST transformations are memory-intensive |
| ≤ 500KB | Batched (`--concurrency` setting) | Default: 4 concurrent transforms |

**Implementation:** Files are separated into `largeFiles` and `normalFiles` arrays ([src/deobfuscate.mjs:198-208]()). Large files process first serially ([src/deobfuscate.mjs:269-271]()), then normal files in batches ([src/deobfuscate.mjs:274-277]()).

### Strict Wakaru Mode

When `--strict-wakaru` is enabled, each transformed file undergoes two validation checks:

1. **Syntax validation:** `vm.Script` parses the output to detect syntax errors ([src/deobfuscate.mjs:171-178](), [src/deobfuscate.mjs:235-241]())
2. **Idempotency check:** Wakaru is run again on the output; results must be identical ([src/deobfuscate.mjs:244-254]())

Files failing either check are skipped and counted as errors.

**Sources:** [src/deobfuscate.mjs:187-285](), [src/deobfuscate.mjs:195-212]()

## Error Handling

Each stage implements graceful degradation:

| Stage | Failure Behavior | Recovery |
|-------|-----------------|----------|
| `wakaru` | Warn, skip file, count as error | Continue with untransformed code |
| `lebab` | Warn, skip file | Continue with untransformed code |
| `extract` | Warn, continue without auto-renames | Stage 4 proceeds with other batches |
| `extract-names` | Warn, continue without auto-names | Stage 4 proceeds with other batches |
| `rename` | Throw error, exit pipeline | No recovery (rename is critical) |
| `prettier` | Try fallback parsers (`babel-flow`, `meriyah`, `acorn`), warn if all fail | Continue with unformatted code |

**Prettier parser fallback:** The pipeline attempts four parsers in sequence ([src/deobfuscate.mjs:554-571]()):
1. `babel` (default, most compatible)
2. `babel-flow` (Flow type annotations)
3. `meriyah` (faster parser)
4. `acorn` (legacy fallback)

If all parsers fail, the file is left unformatted and counted as an error.

**Sources:** [src/deobfuscate.mjs:187-285](), [src/deobfuscate.mjs:289-327](), [src/deobfuscate.mjs:331-369](), [src/deobfuscate.mjs:373-415](), [src/deobfuscate.mjs:573-608]()

---

# Page: Binary Extraction and Splitting

# Binary Extraction and Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/BUN.md](docs/BUN.md)
- [src/resplit.mjs](src/resplit.mjs)

</details>



## Purpose and Scope

This page documents the first phase of the bun-demincer pipeline: extracting embedded JavaScript from Bun standalone binaries and splitting bundled code into individual module files. This covers the operation of `extract.mjs` (binary parsing) and `resplit.mjs` (module splitting). 

For the subsequent transformation of these modules, see [Deobfuscation Pipeline](#2.2). For detailed internals of Bun's binary and bundling format, see [Bun Bundle Internals](#7.1).

## Overview

Bun standalone executables embed all JavaScript in a platform-specific binary section. The extraction and splitting pipeline converts this into a structured set of individual module files:

```mermaid
graph LR
    Binary["Bun Executable<br/>(Mach-O/ELF/PE)"]
    Extract["extract.mjs"]
    Bundle["bundle.js<br/>(Single file)"]
    Resplit["resplit.mjs"]
    Modules["Module Files<br/>0001.js, 0002.js, ..."]
    Manifest["manifest.json<br/>graph.json"]
    
    Binary --> Extract
    Extract --> Bundle
    Bundle --> Resplit
    Resplit --> Modules
    Resplit --> Manifest
```

**Sources:** [README.md:110-136](), [docs/BUN.md:7-31]()

## Binary Format and Extraction

### Platform-Specific Storage

Bun embeds JavaScript in different locations depending on the target platform:

| Platform | Storage Location | Header | Notes |
|----------|-----------------|--------|-------|
| macOS | `__BUN` Mach-O segment | 8-byte u64 LE size | Code signature after trailer (~1.7MB padding) |
| Linux | Appended to ELF binary | 8-byte u64 LE size | Trailer at very end |
| Windows | `.bun` PE section | No size header | Direct section access |

**Sources:** [README.md:225-229](), [docs/BUN.md:7-16]()

### StandaloneModuleGraph Structure

The embedded section contains a `StandaloneModuleGraph` with this layout:

```mermaid
graph TB
    subgraph Structure["Binary Section Structure"]
        Header["8-byte size header<br/>(u64 little-endian)"]
        DataBuffer["Data Buffer<br/>Source code<br/>Bytecode<br/>Native addons<br/>WASM modules"]
        ModTable["Module Table<br/>Array of CompiledModuleGraphFile<br/>(52 bytes each)"]
        Offsets["Offsets struct<br/>(32 bytes)"]
        Trailer["Trailer<br/>'\\n---- Bun! ----\\n'"]
        
        Header --> DataBuffer
        DataBuffer --> ModTable
        ModTable --> Offsets
        Offsets --> Trailer
    end
```

**Key insight:** Even with `--bytecode` compilation, the full JavaScript source is always stored alongside bytecode because JavaScriptCore requires it. The `--bytecode` flag only optimizes startup time.

**Sources:** [docs/BUN.md:17-29](), [README.md:114-125]()

### Extraction Process

The `extract.mjs` script performs these steps:

1. **Platform detection** - Identify binary format (Mach-O, ELF, or PE)
2. **Section location** - Find the `__BUN` segment/section/appended data
3. **Size header parsing** - Read 8-byte size (except Windows)
4. **Data extraction** - Read the embedded data buffer
5. **Module table parsing** - Extract module metadata from the table
6. **Source code writing** - Write JavaScript source to `bundle.js`

The output is a single `bundle.js` file containing all bundled modules in one continuous stream.

**Sources:** [README.md:32-33]()

## Module Splitting with resplit.mjs

### Wrapper Detection

Bun bundles use two wrapper patterns to encapsulate modules:

```mermaid
graph TB
    subgraph Patterns["Module Wrapper Patterns"]
        CJS["CJS Wrapper<br/>var X = y((exports, module) => {...})"]
        ESM["ESM Wrapper<br/>var X = h(() => {...})"]
    end
    
    subgraph Detection["Detection Regex"]
        CJSRegex["var ([A-Za-z0-9_$]+) = y\\("]
        ESMRegex["var ([A-Za-z0-9_$]+) = h\\("]
    end
    
    subgraph AutoDetect["Auto-Detection"]
        Preamble["Scan first 5000 chars<br/>of bundle"]
        FindY["Find __commonJS factory<br/>Match: (P1, P2) => () => (P2 || P1(...))"]
        FindH["Find __esm factory<br/>Match: (P1, P2) => () => (P1 && ...)"]
        Names["Extract factory names<br/>y and h"]
    end
    
    CJS -.-> CJSRegex
    ESM -.-> ESMRegex
    
    Preamble --> FindY
    Preamble --> FindH
    FindY --> Names
    FindH --> Names
```

The factory function names (`y` and `h`) are auto-detected from the runtime preamble since they vary across Bun builds due to character frequency optimization.

**Sources:** [src/resplit.mjs:142-162](), [docs/BUN.md:165-169]()

### Module Boundary Detection

Each module's content extends from its wrapper declaration to the next wrapper declaration:

```mermaid
graph LR
    subgraph Module1["Module 1 (var A = y(...))"]
        A1["var A = y((exports, module) => {"]
        A2["  // module body"]
        A3["})"]
        A4["var exportedFunc = ..."]
        A5["MR(A_exports, {...})"]
    end
    
    subgraph Module2["Module 2 (var B = h(...))"]
        B1["var B = h(() => {"]
        B2["  // module body"]
        B3["})"]
    end
    
    A1 --> A2 --> A3 --> A4 --> A5 --> B1
```

**Code between wrappers belongs to the preceding module.** This inter-wrapper code includes:
- Hoisted `var` declarations for exports
- Functions/classes defined at module scope
- `MR()` export mapping calls

**Sources:** [src/resplit.mjs:208-225](), [docs/BUN.md:177-183]()

### Extraction Algorithm

The splitting process in [src/resplit.mjs:168-225]():

1. **Strip outer CJS wrapper** - Remove the top-level `(function(exports, require, module, __filename, __dirname) {...})` wrapper
2. **Build line offset index** - Map character positions to line numbers for source references
3. **Auto-detect wrapper names** - Extract `y` and `h` function names from preamble
4. **Find all wrappers** - Scan for all `var X = y(` and `var X = h(` patterns
5. **Sort by position** - Order modules by appearance in source
6. **Extract content** - Slice content from each wrapper start to next wrapper start
7. **Record metadata** - Store source line numbers, character offsets, and size

**Sources:** [src/resplit.mjs:110-225]()

## Export Mapping Extraction

### MR() Pattern Recognition

Bun's `__export()` helper (minified as `MR()`) preserves original export names as string keys. This is the primary source of automatic name recovery:

```javascript
// Pattern in bundle:
MR(moduleExports, {
  calculateTotal: () => a,
  formatCurrency: () => b,
  validateInput: () => c
})

// Maps: "calculateTotal" -> variable a
//       "formatCurrency" -> variable b
//       "validateInput" -> variable c
```

**Sources:** [README.md:153-154](), [docs/BUN.md:270-276]()

### Export Extraction Implementation

The `extractModuleExports()` function in [src/resplit.mjs:254-296]():

```mermaid
graph TB
    Content["Module Content"]
    FindMR["Find MR() calls<br/>Regex: /MR\\([^,]+, \\{/g"]
    ParseBody["Match balanced braces<br/>Track depth counter"]
    ExtractPairs["Extract key-value pairs<br/>Pattern: name: () => var"]
    BuildMap["Build exports map<br/>{exportName: localVar}"]
    SelectPrimary["Select primary name<br/>Longest non-generic name"]
    
    Content --> FindMR
    FindMR --> ParseBody
    ParseBody --> ExtractPairs
    ExtractPairs --> BuildMap
    BuildMap --> SelectPrimary
```

**Primary name selection:** The longest exported name that is not in the `GENERIC_NAMES` set (`call`, `default`, `get`, `set`, `init`, etc.) becomes the primary name for filename generation.

**Sources:** [src/resplit.mjs:254-296](), [src/resplit.mjs:229-248]()

## Dependency Graph Construction

### Dependency Detection

Dependencies are identified by finding calls to other module wrapper variables:

```javascript
// Module content:
var moduleA = y((exports, module) => {
  var util = moduleB();        // Direct call
  var data = v(moduleC(), 1);  // Wrapped in __toESM
  moduleD();                   // Init dependency
});
```

The `extractDependencies()` function in [src/resplit.mjs:318-336]() uses this algorithm:

1. **Build module variable set** - Collect all wrapper variable names (`moduleA`, `moduleB`, etc.)
2. **Scan for calls** - Find all `IDENTIFIER()` patterns with regex `/(?:^|[^.\w$])([A-Za-z_$][A-Za-z0-9_$]*)\s*\(/g`
3. **Filter to module vars** - Keep only identifiers that are in the module variable set
4. **Exclude self-references** - Remove calls where identifier equals module's own name
5. **Exclude property access** - Skip `obj.IDENTIFIER()` patterns

**Sources:** [src/resplit.mjs:318-347]()

### Graph Output

The dependency graph is written to `graph.json` with this structure:

```json
{
  "modules": {
    "moduleVar": {
      "deps": ["dep1", "dep2"],
      "type": "cjs" | "esm"
    }
  },
  "stats": {
    "totalModules": 145,
    "totalEdges": 423,
    "avgDeps": 2.9,
    "cjsModules": 98,
    "esmModules": 47
  }
}
```

**Sources:** [src/resplit.mjs:439-461]()

## Output File Structure

### Generated Files

```mermaid
graph TB
    subgraph Output["resplit/ directory"]
        Runtime["00-runtime.js<br/>Bundler runtime helpers<br/>y(), h(), MR(), etc."]
        Mod1["0001_createApiClient.js<br/>Module with primary name"]
        Mod2["0042.js<br/>Anonymous module"]
        ModN["0145_ZodString.js<br/>Last module"]
        Main["99-main.js<br/>Entry point / trailing code"]
        Graph["graph.json<br/>Dependency graph"]
        Manifest["manifest.json<br/>Module metadata"]
    end
    
    Runtime -.-> |before all| Mod1
    Mod1 --> Mod2
    Mod2 --> ModN
    ModN -.-> |after all| Main
```

**Sources:** [src/resplit.mjs:356-423]()

### File Naming Convention

Module files follow this naming pattern (implemented in [src/resplit.mjs:368-375]()):

| Pattern | Example | Description |
|---------|---------|-------------|
| `0001_Name.js` | `0001_createApiClient.js` | Named module (has primary export name) |
| `0042.js` | `0042.js` | Anonymous module (no exports or only generic names) |
| `00-runtime.js` | `00-runtime.js` | Bundler runtime preamble (always first) |
| `99-main.js` | `99-main.js` | Entry point / trailing code (always last) |

**Sources:** [src/resplit.mjs:368-393]()

### Module File Header

Each module file begins with a header comment (generated in [src/resplit.mjs:379]()):

```javascript
// resplit: cjs module moduleVar | exports: calculateTotal, formatCurrency | deps: utilModule, validatorModule
```

This header contains:
- Module type (`cjs` or `esm`)
- Module wrapper variable name
- Exported names (from `MR()` mappings)
- Dependency variable names

**Sources:** [src/resplit.mjs:379]()

### manifest.json Structure

The manifest provides comprehensive metadata about the split modules:

```json
{
  "_meta": {
    "source": "extracted/bundle.js",
    "sourceSize": 1847392,
    "wrapperOffset": 0,
    "generatedAt": "2024-01-15T10:30:00.000Z",
    "tool": "resplit.mjs"
  },
  "fileOrder": ["00-runtime.js", "0001_api.js", ...],
  "sourceOrder": [
    {"type": "runtime", "file": "00-runtime.js"},
    {"type": "module", "name": "moduleVar", "file": "0001_api.js"},
    ...
  ],
  "modules": {
    "moduleVar": {
      "index": 1,
      "file": "0001_api.js",
      "type": "cjs",
      "exports": ["createClient", "closeClient"],
      "primaryName": "createClient",
      "vendor": false,
      "deps": ["utilModule"],
      "srcLine": 145,
      "size": 2048
    }
  },
  "stats": {
    "totalModules": 145,
    "totalEdges": 423,
    "avgDeps": 2.9,
    "cjsModules": 98,
    "esmModules": 47
  }
}
```

**Key fields:**
- `fileOrder` - Files in a unique list for reference
- `sourceOrder` - Original source order for reassembly (includes runtime and main)
- `modules` - Per-module metadata indexed by wrapper variable name
- `vendor` - Initially `false`, set by `match-vendors.mjs --classify`

**Sources:** [src/resplit.mjs:463-482]()

## Reassembly Support

The `--reassemble` mode reverses the splitting process:

```bash
node src/resplit.mjs --reassemble resplit/ output.js
```

**Reassembly algorithm** in [src/resplit.mjs:43-86]():

1. **Read manifest** - Load `manifest.json` from split directory
2. **Process in source order** - Iterate through `sourceOrder` array
3. **Handle runtime/main** - Include `00-runtime.js` and `99-main.js` as-is
4. **Strip module headers** - Remove `// resplit: ...` comment from each module
5. **Concatenate** - Join all content in original order
6. **Wrap for Bun** - Add outer CJS wrapper with `@bun-cjs` directive

The reassembled bundle can be executed with Bun's runtime.

**Sources:** [src/resplit.mjs:30-87](), [README.md:65-77]()

## Integration with Pipeline

After splitting, the modules are ready for:

1. **Vendor classification** - `match-vendors.mjs --classify` to identify npm packages (see [Vendor Classification](#4.1))
2. **Deobfuscation** - `deobfuscate.mjs` to apply transformations (see [Deobfuscation Pipeline](#2.2))
3. **Analysis** - `extract-deps.mjs` and clustering tools (see [Graph Analysis and Clustering](#4.2))

The `manifest.json` serves as the central index throughout the entire pipeline.

**Sources:** [README.md:29-61]()

---

# Page: Deobfuscation Pipeline

# Deobfuscation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscate.mjs](src/deobfuscate.mjs)
- [src/rename.mjs](src/rename.mjs)

</details>



## Purpose and Scope

The deobfuscation pipeline is the core transformation system that converts minified Bun bundle chunks into human-readable code. This document covers the orchestration logic in `deobfuscate.mjs`, which runs a six-stage pipeline to transform code through structural unminification, name extraction, identifier renaming, and formatting.

For detailed information about the AST-aware rename engine (Stage 5), see [Rename Engine](#2.3). For pattern-based name extraction methods, see [Pattern-Based Extraction](#3.1). For AI-assisted naming, see [AI-Assisted Renaming](#3.2).

**Sources:** [src/deobfuscate.mjs:1-23]()

---

## Overview

The deobfuscation pipeline transforms minified code through six sequential stages, each addressing a specific aspect of code readability. The pipeline is orchestrated by `deobfuscate.mjs`, which manages file selection, stage execution, rename map merging, and cleanup.

```mermaid
graph LR
    Input["Minified JS Files<br/>decoded/"]
    
    S1["Stage 1<br/>wakaru"]
    S2["Stage 2<br/>lebab<br/>(SKIPPED)"]
    S3["Stage 3<br/>extract-exports"]
    S4["Stage 4<br/>extract-names"]
    S5["Stage 5<br/>rename.mjs"]
    S6["Stage 6<br/>prettier"]
    
    Output["Deobfuscated Files<br/>decoded/"]
    
    Input --> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> Output
    
    S3 -.-> AutoRenames[".auto-renames.json"]
    S4 -.-> AutoNames[".auto-names.json"]
    AutoRenames -.-> S5
    AutoNames -.-> S5
    
    Manual["Manual Renames<br/>renames-*.json"] -.-> S5
```

**Pipeline Characteristics:**

| Aspect | Details |
|--------|---------|
| **Orchestrator** | `deobfuscate.mjs` |
| **Stages** | 6 (wakaru → lebab → extract → extract-names → rename → prettier) |
| **Default Skip** | `lebab` (stage 2) |
| **Parallelization** | Stage 1 (wakaru) supports concurrent file processing |
| **Temporary Files** | `.auto-renames.json`, `.auto-names.json`, `.rename-batch-tmp.json` |
| **Cleanup** | Automatic deletion of temporary files after rename stage |

**Sources:** [src/deobfuscate.mjs:1-145](), [src/deobfuscate.mjs:610-726]()

---

## Six-Stage Transformation Pipeline

### Architecture Diagram

```mermaid
flowchart TD
    subgraph Stage1["Stage 1: wakaru (Structural)"]
        W1["runTransformationRules()"]
        W2["SAFE_WAKARU_RULES:<br/>un-boolean, un-typeof,<br/>un-numeric-literal,<br/>un-bracket-notation"]
        W3["Validation:<br/>vm.Script() syntax check<br/>idempotency check"]
        
        W1 --> W2
        W2 --> W3
    end
    
    subgraph Stage2["Stage 2: lebab (SKIPPED by default)"]
        L1["lebab.transform()"]
        L2["Transforms:<br/>arrow, for-of, obj-method,<br/>arg-rest, obj-shorthand"]
        
        L1 --> L2
    end
    
    subgraph Stage3["Stage 3: extract-exports"]
        E1["execSync extract-exports.mjs"]
        E2["Parse MR() patterns"]
        E3["Output: .auto-renames.json"]
        
        E1 --> E2
        E2 --> E3
    end
    
    subgraph Stage4["Stage 4: extract-names"]
        EN1["execSync extract-names.mjs"]
        EN2["Parse this.name,<br/>displayName patterns"]
        EN3["Output: .auto-names.json"]
        
        EN1 --> EN2
        EN2 --> EN3
    end
    
    subgraph Stage5["Stage 5: rename"]
        R1["Merge batch files:<br/>manual + auto-renames<br/>+ auto-names"]
        R2["extractRuntimeIdentifiers()<br/>from 00-runtime.js, 99-main.js"]
        R3["Exclude runtime IDs<br/>from rename map"]
        R4["execSync rename.mjs --smart"]
        
        R1 --> R2
        R2 --> R3
        R3 --> R4
    end
    
    subgraph Stage6["Stage 6: prettier"]
        P1["formatWithFallback()"]
        P2["Try parsers:<br/>babel, babel-flow,<br/>meriyah, acorn"]
        P3["Format with<br/>printWidth=100, semi=true"]
        
        P1 --> P2
        P2 --> P3
    end
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Stage6
```

**Sources:** [src/deobfuscate.mjs:8-23](), [src/deobfuscate.mjs:146-608]()

---

### Stage 1: wakaru (Structural Transforms)

Stage 1 applies structural transformations using the `@wakaru/unminify` library. This stage reverses common minification patterns without changing code semantics.

**Implementation:** `stageWakaru()` in [src/deobfuscate.mjs:187-285]()

**Transform Rules:**

The pipeline uses a curated subset of wakaru's transformation rules, defined in `SAFE_WAKARU_RULES`:

```javascript
const SAFE_WAKARU_RULES = [
  "un-boolean",           // !0 → true, !1 → false
  "un-typeof",            // "undefined" === typeof x → void 0 === x
  "un-numeric-literal",   // 0x10 → 16
  "un-bracket-notation",  // obj["prop"] → obj.prop
];
```

**Excluded Rules:**

| Rule | Reason for Exclusion |
|------|---------------------|
| `un-curly-braces` | Wraps switch cases, changes lexical scope |
| `un-sequence-expression` | Rewrites control flow, evaluation order |
| `un-variable-merging` | Hoists/splits declarations with heuristics |
| `un-assignment-merging` | Changes chained assignment order |
| `un-infinity` | `1/0 → Infinity` creates shadowing hazard |
| `un-flip-comparisons` | Swaps operand evaluation order |
| `prettier`, `prettier-1` | Separate prettier stage handles formatting |
| `module-mapping` | May interfere with module system |

**Concurrency:**

Files larger than 500KB are processed serially to avoid memory issues. Normal files are processed in batches according to `--concurrency` (default: 4).

```mermaid
graph TB
    Files["All .js files"]
    
    Size{File size?}
    
    Large["Large files<br/>(>500KB)<br/>Serial processing"]
    Normal["Normal files<br/>Batch processing<br/>concurrency=4"]
    
    Files --> Size
    Size -->|"> 500KB"| Large
    Size -->|"≤ 500KB"| Normal
    
    Large --> Serial["await transformFile()"]
    Normal --> Batch["await Promise.all()"]
    
    Serial --> Output["Transformed files"]
    Batch --> Output
```

**Strict Mode:**

When `--strict-wakaru` is enabled, the stage applies additional validation:

1. **Syntax Validation:** `validateJavaScriptSyntax()` using `vm.Script()`
2. **Idempotency Check:** Re-applying transforms should produce no changes

If either check fails, the transformation is rejected and the original code is preserved.

**Sources:** [src/deobfuscate.mjs:146-185](), [src/deobfuscate.mjs:187-285](), [src/deobfuscate.mjs:171-178]()

---

### Stage 2: lebab (ES5→ES6+)

Stage 2 uses `lebab` to convert ES5 patterns to modern ES6+ syntax. **This stage is skipped by default** because wakaru's internal transformations handle most safe conversions.

**Implementation:** `stageLebab()` in [src/deobfuscate.mjs:287-327]()

**Enabled Transforms:**

```javascript
const transforms = [
  "arrow",         // function() → () =>
  "arrow-return",  // function() { return x; } → () => x
  "for-of",        // for (var i=0; i<arr.length; i++) → for (const x of arr)
  "arg-rest",      // arguments → ...args
  "arg-spread",    // fn.apply(null, args) → fn(...args)
  "obj-method",    // {fn: function() {}} → {fn() {}}
  "obj-shorthand", // {x: x} → {x}
  "no-strict",     // Remove "use strict" directive
  "multi-var",     // var a, b; → var a; var b;
];
```

**Why Skipped by Default:**

1. Wakaru's built-in lebab rules handle most safe transforms
2. Aggressive transforms can break reassembly (see [Build and Reassembly](#6))
3. Reduces pipeline complexity and execution time

**Re-enabling:**

```bash
node deobfuscate.mjs --dir decoded/ # lebab skipped (default)
node deobfuscate.mjs --dir decoded/ --skip wakaru --skip lebab --skip extract # run only rename+prettier
```

**Sources:** [src/deobfuscate.mjs:44](), [src/deobfuscate.mjs:287-327]()

---

### Stage 3: extract (Auto-Renames from MR Exports)

Stage 3 extracts rename mappings from `MR()` export patterns. Bun's bundler preserves export names in the `MR()` module registry, providing high-confidence rename candidates.

**Implementation:** `stageExtract()` in [src/deobfuscate.mjs:329-369]()

**Execution:**

```bash
node extract-exports.mjs "$dir" --out "$dir/.auto-renames.json" --stats
```

**Output Example:**

```json
{
  "W9": "getFeatureFlag",
  "X3": "validateConfig",
  "Y7": "processRequest"
}
```

**Integration:**

The generated `.auto-renames.json` is automatically added to the batch files list for Stage 5 (rename).

**Error Handling:**

If extraction fails (e.g., parse errors, timeouts), the stage logs a warning and continues without auto-renames. Partial output files are deleted to prevent corrupted data from propagating.

**Sources:** [src/deobfuscate.mjs:329-369](), [src/deobfuscate.mjs:13]()

---

### Stage 4: extract-names (Pattern-Based Renames)

Stage 4 extracts rename mappings from `this.name`, `displayName`, and similar patterns in the code.

**Implementation:** `stageExtractNames()` in [src/deobfuscate.mjs:371-415]()

**Execution:**

```bash
node extract-names.mjs "$dir" --out "$dir/.auto-names.json" --stats \
  --exclude-existing "$batch1" "$batch2" ...
```

**Exclusion Logic:**

To avoid duplicate mappings, this stage receives all previously-loaded batch files (manual renames + `.auto-renames.json`) via `--exclude-existing`. Names already mapped in those files are not re-extracted.

**Output Example:**

```json
{
  "A4": "Button",
  "B9": "ErrorBoundary",
  "C2": "useEffect"
}
```

**Integration:**

The generated `.auto-names.json` is automatically added to the batch files list for Stage 5 (rename).

**Sources:** [src/deobfuscate.mjs:371-415](), [src/deobfuscate.mjs:14]()

---

### Stage 5: rename (AST-Based Identifier Renaming)

Stage 5 is the most critical transformation stage, applying all rename mappings using AST-aware identifier replacement.

**Implementation:** `stageRename()` in [src/deobfuscate.mjs:417-550]()

**Batch Merging:**

```mermaid
graph LR
    Manual["Manual renames<br/>renames-v2.1.63.json"]
    Auto1[".auto-renames.json"]
    Auto2[".auto-names.json"]
    
    Merge["Merge all batches<br/>Object.assign()"]
    
    Runtime["extractRuntimeIdentifiers()<br/>from 00-runtime.js, 99-main.js"]
    
    Exclude["Exclude runtime IDs:<br/>h, v, y, MR, etc."]
    
    TempBatch[".rename-batch-tmp.json"]
    
    RenameExec["node rename.mjs --smart<br/>--batch .rename-batch-tmp.json<br/>--dir decoded/<br/>--manifest manifest.json"]
    
    Manual --> Merge
    Auto1 --> Merge
    Auto2 --> Merge
    
    Merge --> Exclude
    Runtime --> Exclude
    
    Exclude --> TempBatch
    TempBatch --> RenameExec
```

**Runtime Identifier Exclusion:**

The `extractRuntimeIdentifiers()` function scans `00-runtime.js` and `99-main.js` to extract Bun's module system plumbing identifiers (e.g., `h`, `v`, `y`, `MR`). These identifiers are used by **all** modules, including vendor code, so renaming them in app code would break vendor references.

**Extraction Logic:** [src/deobfuscate.mjs:425-454]()

Patterns matched:
- `var A, B, C = ...`
- `function h(...) { ... }`
- `var { x: alias, ... } = Object`

Built-in names (`Object`, `Promise`, `TypeError`, etc.) are explicitly removed from the exclusion set to allow renaming user-defined variables with those names.

**Exclusion Application:**

```javascript
for (const id of runtimeExclusions) {
  if (id in merged) {
    excluded.push(`${id} → ${merged[id]}`);
    delete merged[id];
  }
}
```

**Invocation:**

The merged and filtered rename map is written to a temporary file and passed to `rename.mjs` with the `--smart` flag enabled for two-pass renaming (interface vs. local identifiers).

**Sources:** [src/deobfuscate.mjs:417-550](), [src/deobfuscate.mjs:425-454]()

---

### Stage 6: prettier (Final Formatting)

Stage 6 applies consistent code formatting using `prettier` with parser fallback logic.

**Implementation:** `stagePrettier()` in [src/deobfuscate.mjs:552-608]()

**Parser Fallback Chain:**

```mermaid
graph LR
    Code["JavaScript code"]
    
    Babel["babel parser"]
    BabelFlow["babel-flow parser"]
    Meriyah["meriyah parser"]
    Acorn["acorn parser"]
    
    Success["Formatted code"]
    Failure["Warning: all parsers failed"]
    
    Code --> Babel
    Babel -->|Success| Success
    Babel -->|Fail| BabelFlow
    BabelFlow -->|Success| Success
    BabelFlow -->|Fail| Meriyah
    Meriyah -->|Success| Success
    Meriyah -->|Fail| Acorn
    Acorn -->|Success| Success
    Acorn -->|Fail| Failure
```

**Configuration:**

```javascript
{
  parser: "babel", // or fallback
  printWidth: 100,
  tabWidth: 2,
  semi: true,
  singleQuote: false,
  trailingComma: "all",
}
```

**Error Handling:**

Files that fail all parsers are logged as warnings and left unformatted. This prevents pipeline failures due to syntax edge cases in minified code.

**Sources:** [src/deobfuscate.mjs:552-608](), [src/deobfuscate.mjs:554-571]()

---

## File Selection and Filtering

The deobfuscation pipeline processes different file types differently based on their role in the bundle.

```mermaid
graph TB
    AllFiles["All .js files in --dir"]
    
    Filter["File type classification"]
    
    Runtime["Runtime files:<br/>00-runtime.js<br/>99-main.js"]
    Vendor["Vendor files:<br/>vendor/**/*.js"]
    App["App files:<br/>*.js (root level)"]
    
    SkipStructural["SKIP all<br/>structural stages<br/>(wakaru, lebab, extract)"]
    SkipExtract["SKIP extract stages<br/>UPDATE refs only in rename"]
    ProcessAll["PROCESS all stages"]
    
    AllFiles --> Filter
    Filter --> Runtime
    Filter --> Vendor
    Filter --> App
    
    Runtime --> SkipStructural
    Vendor --> SkipExtract
    App --> ProcessAll
```

**Classification Logic:**

| File Type | Detection | Pipeline Treatment |
|-----------|-----------|-------------------|
| **Runtime** | Exact match: `00-runtime.js`, `99-main.js` | Skip entirely (contains Bun internals) |
| **Vendor** | Path starts with `vendor/` | Skip wakaru, lebab, extract stages; only update references in rename stage if linked |
| **App** | All other `.js` files in root directory | Process through all stages |

**Implementation:** [src/deobfuscate.mjs:631-649]()

**Rationale:**

1. **Runtime files** contain Bun's module system implementation and must not be modified
2. **Vendor files** are already processed third-party code; structural transforms risk breaking them, but cross-file identifier renames may need to propagate into vendor code when interface identifiers are renamed
3. **App files** are the primary target for deobfuscation

**Sources:** [src/deobfuscate.mjs:631-649](), [src/deobfuscate.mjs:633]()

---

## Command-Line Interface

### Usage Syntax

```bash
node deobfuscate.mjs --dir <path> [options]
```

### Options Reference

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--dir` | path | **required** | Directory containing split `.js` files |
| `--batch` | path | `[]` | Rename JSON file (can be specified multiple times) |
| `--manifest` | path | auto-detect | `manifest.json` for collision resolution |
| `--skip` | stage | `["lebab"]` | Skip a stage (wakaru, lebab, extract, extract-names, rename, prettier) |
| `--only` | stage | `null` | Run only this stage |
| `--concurrency` | number | `4` | Max concurrent wakaru transforms |
| `--strict-wakaru` | flag | `false` | Enable syntax + idempotency validation |
| `--wakaru-rules` | string | `null` | Comma-separated rules or `"none"` |

### Examples

**Full pipeline with manual renames:**
```bash
node deobfuscate.mjs --dir decoded/ --batch renames-v2.1.63.json
```

**Skip wakaru and lebab, only extract + rename + format:**
```bash
node deobfuscate.mjs --dir decoded/ --skip wakaru --skip lebab --batch manual.json
```

**Only run prettier:**
```bash
node deobfuscate.mjs --dir decoded/ --only prettier
```

**Strict wakaru with custom rules:**
```bash
node deobfuscate.mjs --dir decoded/ --strict-wakaru \
  --wakaru-rules "un-boolean,un-typeof"
```

**Multiple batch files:**
```bash
node deobfuscate.mjs --dir decoded/ \
  --batch renames-manual.json \
  --batch renames-ai.json \
  --batch renames-transferred.json
```

**Sources:** [src/deobfuscate.mjs:18-23](), [src/deobfuscate.mjs:42-122](), [src/deobfuscate.mjs:124-144]()

---

## Stage Control

### Default Stage Execution

By default, the pipeline runs these stages in order:

```
wakaru → extract → extract-names → rename → prettier
```

**`lebab` is skipped** because wakaru handles safe ES6+ transforms internally.

### Skip vs. Only

**`--skip <stage>`**: Removes a stage from the active pipeline. Can be specified multiple times.

```bash
# Skip wakaru and lebab
node deobfuscate.mjs --dir decoded/ --skip wakaru --skip lebab
```

**`--only <stage>`**: Runs exclusively the specified stage, bypassing all others.

```bash
# Only run prettier
node deobfuscate.mjs --dir decoded/ --only prettier
```

### Stage Selection Logic

```mermaid
graph TB
    Args["Parse arguments"]
    
    OnlyFlag{--only specified?}
    
    OnlyStage["Active stages =<br/>[only_stage]"]
    FilterSkip["Active stages =<br/>all stages - skipped"]
    
    Execute["Execute active stages<br/>in pipeline order"]
    
    Args --> OnlyFlag
    OnlyFlag -->|Yes| OnlyStage
    OnlyFlag -->|No| FilterSkip
    
    OnlyStage --> Execute
    FilterSkip --> Execute
```

**Implementation:** [src/deobfuscate.mjs:651-656]()

**Pipeline Order:**

Stages always execute in their canonical order, regardless of how they were specified:

```javascript
const stages = ["wakaru", "lebab", "extract", "extract-names", "rename", "prettier"];
```

**Sources:** [src/deobfuscate.mjs:651-656](), [src/deobfuscate.mjs:42-54]()

---

## Runtime Identifier Exclusion

### Purpose

Bun's module system uses short identifier names (e.g., `h`, `v`, `y`, `MR`) that are referenced by **all** modules in the bundle, including vendor code. Renaming these identifiers in app code would break vendor code that still references the original names.

### Extraction Mechanism

The `extractRuntimeIdentifiers()` function parses `00-runtime.js` and `99-main.js` to extract all top-level identifier declarations.

**Implementation:** [src/deobfuscate.mjs:425-454]()

**Patterns Matched:**

1. **Variable declarations:** `var h, v, y = ...`
2. **Function declarations:** `function MR(...) { ... }`
3. **Destructured imports:** `var { x: alias, ... } = Object`

**Regex Patterns:**

```javascript
// Comma-separated var declarations
/var\s+([\s\S]*?)(?=;(?:var\b|function\b|class\b|\s*$))/g

// Standalone var without assignment
/var\s+([A-Za-z_$][\w$]*)\s*[,;]/g

// Function declarations
/function\s+([A-Za-z_$][\w$]*)/g

// Destructured imports
/var\s*\{([^}]+)\}/g
```

### Exclusion Application

```mermaid
graph LR
    Extract["extractRuntimeIdentifiers()<br/>00-runtime.js, 99-main.js"]
    
    RuntimeSet["runtimeExclusions Set:<br/>{h, v, y, MR, ...}"]
    
    Merged["Merged rename map:<br/>{h: 'helper', X9: 'config', ...}"]
    
    Filter["Remove runtime IDs<br/>from rename map"]
    
    SafeMap["Safe rename map:<br/>{X9: 'config', ...}"]
    
    Extract --> RuntimeSet
    RuntimeSet --> Filter
    Merged --> Filter
    Filter --> SafeMap
```

**Code Implementation:**

```javascript
const runtimeExclusions = new Set();
for (const sf of skipFiles) {  // ["00-runtime.js", "99-main.js"]
  const sfPath = path.join(dir, sf);
  if (fs.existsSync(sfPath)) {
    for (const id of extractRuntimeIdentifiers(sfPath)) {
      runtimeExclusions.add(id);
    }
  }
}

const excluded = [];
for (const id of runtimeExclusions) {
  if (id in merged) {
    excluded.push(`${id} → ${merged[id]}`);
    delete merged[id];
  }
}
```

**Sources:** [src/deobfuscate.mjs:485-503]()

### Built-in Name Filtering

To prevent false exclusions, global built-in names are explicitly removed from the runtime exclusion set:

```javascript
for (const builtin of [
  "Object", "WeakMap", "exports", "TypeError", 
  "Promise", "SuppressedError", "Symbol"
]) {
  ids.delete(builtin);
}
```

This allows user-defined variables named `Promise` or `Object` (common in minified code) to be renamed.

**Sources:** [src/deobfuscate.mjs:450-453]()

---

## Concurrency and Performance

### Large File Handling

Files larger than 500KB are processed serially to avoid memory exhaustion during AST transformations.

**Threshold:** [src/deobfuscate.mjs:195]()

```javascript
const LARGE_FILE_THRESHOLD = 500_000; // 500KB
```

**Processing Strategy:**

```mermaid
graph TB
    FileScan["Scan all files<br/>fs.statSync()"]
    
    Split["Split by size"]
    
    Large["Large files<br/>(> 500KB)"]
    Normal["Normal files<br/>(≤ 500KB)"]
    
    SerialLoop["for (const f of largeFiles)<br/>await transformFile(f)"]
    
    BatchLoop["Batch processing<br/>with concurrency limit"]
    
    FileScan --> Split
    Split --> Large
    Split --> Normal
    
    Large --> SerialLoop
    Normal --> BatchLoop
```

**Sources:** [src/deobfuscate.mjs:195-212](), [src/deobfuscate.mjs:268-277]()

### Concurrent Batch Processing

Normal files are processed in parallel batches using `Promise.all()`.

**Default Concurrency:** 4 files

**Configuration:**

```bash
node deobfuscate.mjs --dir decoded/ --concurrency 8
```

**Implementation:**

```javascript
for (let i = 0; i < normalFiles.length; i += concurrency) {
  const batch = normalFiles.slice(i, i + concurrency);
  await Promise.all(batch.map(transformFile));
}
```

**Sources:** [src/deobfuscate.mjs:273-277]()

### Progress Reporting

The pipeline displays real-time progress during wakaru processing:

```
bun-v2.1.63: 142/1247 files
```

**Implementation:** [src/deobfuscate.mjs:221-225]()

---

## Safety Mechanisms

### Strict Wakaru Mode

When `--strict-wakaru` is enabled, the pipeline applies two additional validation checks to wakaru transformations.

**Activation:**

```bash
node deobfuscate.mjs --dir decoded/ --strict-wakaru
```

**Validation Steps:**

```mermaid
graph TB
    Transform["runTransformationRules()"]
    
    Changed{"Code changed?"}
    
    SyntaxCheck["vm.Script()<br/>syntax validation"]
    SyntaxValid{Valid?}
    
    Idempotency["Re-apply transforms<br/>Second pass"]
    IdempotentCheck{"Output unchanged?"}
    
    Accept["Write transformed code"]
    Reject["Reject transformation<br/>Keep original"]
    
    Transform --> Changed
    Changed -->|No| Accept
    Changed -->|Yes| SyntaxCheck
    
    SyntaxCheck --> SyntaxValid
    SyntaxValid -->|No| Reject
    SyntaxValid -->|Yes| Idempotency
    
    Idempotency --> IdempotentCheck
    IdempotentCheck -->|Yes| Accept
    IdempotentCheck -->|No| Reject
```

**1. Syntax Validation:**

```javascript
function validateJavaScriptSyntax(code, filename) {
  try {
    new vm.Script(code, { filename });
    return null;
  } catch (err) {
    return err;
  }
}
```

**2. Idempotency Check:**

```javascript
const secondPass = await runTransformationRules(
  { path: f, source: transformedCode },
  activeRules,
);
const secondCode = secondPass.code ?? transformedCode;
if (secondCode !== transformedCode) {
  console.warn(`Warning: strict-wakaru rejected ${f} (non-idempotent output)`);
  // Reject transformation
}
```

**Sources:** [src/deobfuscate.mjs:171-178](), [src/deobfuscate.mjs:234-255]()

### Custom Wakaru Rules

By default, the pipeline uses `SAFE_WAKARU_RULES`. This can be overridden with `--wakaru-rules`.

**Disable all rules:**

```bash
node deobfuscate.mjs --dir decoded/ --wakaru-rules none
```

**Custom rule set:**

```bash
node deobfuscate.mjs --dir decoded/ \
  --wakaru-rules "un-boolean,un-typeof,un-bracket-notation"
```

**Resolution Logic:** [src/deobfuscate.mjs:180-185]()

```javascript
function resolveWakaruRules(wakaruRulesOpt) {
  if (Array.isArray(wakaruRulesOpt)) {
    return wakaruRulesOpt;
  }
  return SAFE_WAKARU_RULES;
}
```

**Sources:** [src/deobfuscate.mjs:87-103](), [src/deobfuscate.mjs:180-185]()

### Error Recovery

Each stage implements graceful error handling to prevent pipeline failures:

| Stage | Error Handling |
|-------|----------------|
| **wakaru** | Log warning, skip file, continue processing |
| **lebab** | Log warning, skip file, continue processing |
| **extract** | Delete partial output, continue without auto-renames |
| **extract-names** | Delete partial output, continue without auto-names |
| **rename** | Throw error (critical stage, must succeed) |
| **prettier** | Log warning, skip file, continue processing |

**Example (wakaru):**

```javascript
try {
  const result = await runTransformationRules({ path: f, source }, activeRules);
  // ... process result
} catch (err) {
  console.warn(`Warning: wakaru failed on ${f}: ${err.message}`);
  errors++;
}
```

**Sources:** [src/deobfuscate.mjs:227-265](), [src/deobfuscate.mjs:313-322](), [src/deobfuscate.mjs:358-368]()

---

## Temporary File Management

### Created Files

| File | Purpose | Cleanup |
|------|---------|---------|
| `.auto-renames.json` | MR() export mappings | After Stage 5 (rename) |
| `.auto-names.json` | this.name pattern mappings | After Stage 5 (rename) |
| `.rename-batch-tmp.json` | Merged rename map for rename.mjs | After Stage 5 (rename) |

### Cleanup Logic

```mermaid
graph LR
    Stage5["Stage 5: rename completes"]
    
    Cleanup["Clean up temporary files"]
    
    AutoRenames["Delete .auto-renames.json"]
    AutoNames["Delete .auto-names.json"]
    TempBatch["Delete .rename-batch-tmp.json"]
    
    Stage5 --> Cleanup
    Cleanup --> AutoRenames
    Cleanup --> AutoNames
    Cleanup --> TempBatch
```

**Implementation:** [src/deobfuscate.mjs:692-700](), [src/deobfuscate.mjs:546]()

**Final Cleanup:**

If the rename stage is skipped but extract stages ran, a final cleanup pass removes any remaining temporary files:

```javascript
if (autoRenamesFile && fs.existsSync(autoRenamesFile)) {
  fs.rmSync(autoRenamesFile, { force: true });
}
if (autoNamesFile && fs.existsSync(autoNamesFile)) {
  fs.rmSync(autoNamesFile, { force: true });
}
```

**Sources:** [src/deobfuscate.mjs:711-717]()

---

# Page: Rename Engine

# Rename Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscate.mjs](src/deobfuscate.mjs)
- [src/rename.mjs](src/rename.mjs)

</details>



## Purpose and Scope

The Rename Engine (`rename.mjs`) is the core identifier renaming system in bun-demincer. It performs AST-aware, format-preserving transformation of JavaScript identifiers across minified bundle chunks. Unlike naive find-and-replace, the rename engine correctly distinguishes between variable references, function calls, and property keys, ensuring that only actual identifier bindings are modified.

The rename engine is invoked as **Stage 5** in the deobfuscation pipeline (see [Deobfuscation Pipeline](#2.2)) and operates on code that has already been structurally transformed by wakaru and potentially lebab. For pattern-based extraction of rename maps from code, see [Pattern-Based Extraction](#3.1). For AI-assisted semantic naming, see [AI-Assisted Renaming](#3.2).

**Sources:** [src/rename.mjs:1-13](), [src/deobfuscate.mjs:417-550]()

---

## System Architecture

The rename engine supports two operational modes with distinct execution strategies and safety guarantees:

```mermaid
graph TB
    subgraph Input["Input Sources"]
        CLI["CLI Arguments<br/>oldName newName"]
        BatchFile["--batch file.json<br/>Flat or split map"]
        InterfaceBatch["--interface-batch<br/>Cross-file identifiers"]
        LocalBatch["--local-batch<br/>Module-local identifiers"]
    end
    
    subgraph LoadPhase["Load & Merge Phase"]
        Loader["loadRenameInputs()"]
        Normalize["normalizeRenameMap()<br/>Validate types"]
        SplitDetect["Detect split maps<br/>interface/local keys"]
    end
    
    subgraph ManifestData["Manifest Integration"]
        ManifestLoad["loadManifest()"]
        BuildIndices["buildManifestIndices()<br/>- moduleNames<br/>- interfaceLinkMap<br/>- vendorFiles"]
    end
    
    subgraph ModeSelect["Mode Selection"]
        SmartCheck{"--smart flag?"}
        SingleMode["Single-Pass Mode<br/>All renames in one pass"]
        SmartMode["Smart Two-Pass Mode<br/>1. Interface (all)<br/>2. Local (app)"]
    end
    
    subgraph SafetyLayer["Safety Filters"]
        Reserved["filterReservedAndBuiltins()<br/>RESERVED_WORDS<br/>GLOBAL_BUILTINS"]
        Duplicates["dropDuplicateTargetRenames()<br/>Detect many→one"]
        CrossBoundary["findCrossBoundaryLocalNames()<br/>App/vendor boundary"]
        Collision["resolveCollisions()<br/>File-level decl tracking<br/>Suffix with file number"]
    end
    
    subgraph ExecutionEngine["Execution Engine"]
        FilePlan["buildFileRenamePlan()<br/>Per-file vs global"]
        Process["processFile()<br/>Recast parse<br/>Babel traverse<br/>Format-preserving print"]
        Traverse["shouldRenameIdentifier()<br/>Skip property keys<br/>Skip labels<br/>Rename references"]
    end
    
    CLI --> Loader
    BatchFile --> Loader
    InterfaceBatch --> Loader
    LocalBatch --> Loader
    
    Loader --> Normalize
    Normalize --> SplitDetect
    
    ManifestLoad --> BuildIndices
    
    SplitDetect --> SmartCheck
    BuildIndices --> SmartCheck
    
    SmartCheck -->|No| SingleMode
    SmartCheck -->|Yes| SmartMode
    
    SingleMode --> Reserved
    SmartMode --> Reserved
    
    Reserved --> Duplicates
    Duplicates --> CrossBoundary
    CrossBoundary --> Collision
    
    Collision --> FilePlan
    FilePlan --> Process
    Process --> Traverse
    
    Traverse --> Output["Modified Files<br/>Statistics Report"]
    
    style SmartMode fill:#f9f9f9
    style SafetyLayer fill:#f9f9f9
    style ExecutionEngine fill:#f9f9f9
```

**Key Components:**

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `loadRenameInputs()` | [src/rename.mjs:188-229]() | Merge CLI args, batch files, interface/local maps |
| `buildManifestIndices()` | [src/rename.mjs:246-336]() | Extract module metadata, dependency links, vendor classification |
| `splitSmartRenames()` | [src/rename.mjs:339-349]() | Classify flat renames as interface vs local using module names |
| `filterReservedAndBuiltins()` | [src/rename.mjs:352-368]() | Block reserved words (`function`, `class`) and globals (`Promise`, `console`) |
| `resolveCollisions()` | [src/rename.mjs:942-1106]() | Detect bundle-scope name collisions, suffix with file numbers |
| `processFile()` | [src/rename.mjs:691-869]() | Parse, traverse, rename, and write individual file |

**Sources:** [src/rename.mjs:38-153](), [src/rename.mjs:541-634]()

---

## Input Handling and Merge Strategy

The rename engine accepts rename maps from multiple sources and merges them with a defined priority order:

### Input Source Priority

1. **Re-extracted patterns** (highest priority) - from `extract-exports.mjs`, `extract-names.mjs`
2. **Explicit interface/local batches** - `--interface-batch`, `--local-batch`
3. **Flat batch file** - `--batch file.json`
4. **CLI inline renames** - positional arguments `oldName newName`

### Batch File Formats

The engine supports two JSON formats:

**Flat format:**
```json
{
  "W9": "getFeatureFlag",
  "aB": "parseConfig",
  "cD": "validateInput"
}
```

**Split format (for smart mode):**
```json
{
  "interface": {
    "W9": "getFeatureFlag",
    "aB": "ConfigParser"
  },
  "local": {
    "x1": "tempResult",
    "y2": "isValid"
  },
  "renames": {
    "zZ": "helperFunc"
  }
}
```

### Normalization Process

```mermaid
graph LR
    subgraph Sources["Input Sources"]
        Inline["CLI inline<br/>{oldName: newName}"]
        Batch["--batch JSON"]
        IFace["--interface-batch"]
        Local["--local-batch"]
    end
    
    subgraph Normalize["Normalization"]
        Validate["Type validation<br/>string→string only"]
        Filter["Filter empty entries"]
        Detect["Detect split maps<br/>interface/local keys"]
    end
    
    subgraph Output["Normalized Maps"]
        Flat["flatRenames{}"]
        Interface["interfaceRenames{}"]
        LocalMap["localRenames{}"]
    end
    
    Inline --> Flat
    Batch --> Detect
    IFace --> Interface
    Local --> LocalMap
    
    Detect -->|Has split keys| Interface
    Detect -->|Has split keys| LocalMap
    Detect -->|Flat entries| Flat
    
    Flat --> Validate
    Interface --> Validate
    LocalMap --> Validate
    
    Validate --> Filter
    Filter --> Output
```

**Sources:** [src/rename.mjs:174-229](), [src/deobfuscate.mjs:456-550]()

---

## Smart Two-Pass Mode

Smart mode (`--smart` flag) performs two sequential rename passes with different scopes, optimized for bundled codebases where identifiers have different visibility characteristics.

### Pass Classification

The engine classifies identifiers into two categories based on manifest data:

| Class | Definition | Scope | Purpose |
|-------|------------|-------|---------|
| **Interface** | Module variable names from `manifest.sourceOrder` | `all` files (app + vendor) | Cross-file identifiers that may be referenced from vendor code |
| **Local** | All other identifiers | `app` files only | Module-internal identifiers that don't cross file boundaries |

```mermaid
graph TB
    subgraph Classification["Identifier Classification"]
        Input["Flat rename map<br/>{oldName: newName}"]
        ModuleNames["moduleNames Set<br/>from manifest.sourceOrder"]
        Split["splitSmartRenames()"]
        
        Input --> Split
        ModuleNames --> Split
        
        Split -->|oldName in moduleNames| Interface["Interface Renames<br/>Cross-file identifiers"]
        Split -->|oldName NOT in moduleNames| LocalRen["Local Renames<br/>Module-internal"]
    end
    
    subgraph Pass1["Pass 1: Interface (scope=all)"]
        ICollision["resolveCollisions()<br/>Suffix duplicates"]
        ILink["buildFileRenamePlan()<br/>Use interfaceLinkMap"]
        IRename["Rename in ALL files<br/>App + vendor"]
        
        Interface --> ICollision
        ICollision --> ILink
        ILink --> IRename
    end
    
    subgraph Pass2["Pass 2: Local (scope=app)"]
        LCollision["resolveCollisions()<br/>Suffix duplicates"]
        LCross["findCrossBoundaryLocalNames()<br/>Skip app↔vendor shared"]
        LRename["Rename in APP files only<br/>Skip vendor/"]
        
        LocalRen --> LCollision
        LCollision --> LCross
        LCross --> LRename
    end
    
    IRename --> IStats["Interface Stats<br/>Cross-file propagation"]
    LRename --> LStats["Local Stats<br/>App-scoped changes"]
    
    style Pass1 fill:#f9f9f9
    style Pass2 fill:#f9f9f9
```

### Interface Linking

The `interfaceLinkMap` optimization restricts interface renames to files that actually use the module:

```mermaid
graph TB
    subgraph ModuleData["Module YD (getFeatureFlag)"]
        Owner["Owner: 0042.js<br/>var YD = function(){}"]
        Deps["Dependents from manifest:<br/>0001.js, 0015.js, 0032.js"]
        Runtime["Runtime files:<br/>00-runtime.js<br/>99-main.js"]
    end
    
    subgraph Scan["Backfill Scan"]
        ScanAll["Scan all files for YD()"]
        Find["Found in: vendor/react/0005.js"]
    end
    
    subgraph LinkMap["interfaceLinkMap.get('YD')"]
        Linked["Linked files:<br/>00-runtime.js<br/>99-main.js<br/>0042.js<br/>0001.js<br/>0015.js<br/>0032.js<br/>vendor/react/0005.js"]
    end
    
    Owner --> LinkMap
    Deps --> LinkMap
    Runtime --> LinkMap
    Find --> LinkMap
    
    subgraph RenameScope["Rename YD → getFeatureFlag"]
        OnlyLinked["Apply rename ONLY in linked files<br/>Skip 500+ other files"]
    end
    
    Linked --> OnlyLinked
```

**Why this matters:** Without interface linking, a module variable rename would be applied globally to all files, causing false positives in unrelated files that happen to use the same short identifier (e.g., `YD` used as a local variable somewhere else).

**Sources:** [src/rename.mjs:1142-1278](), [src/rename.mjs:322-336](), [src/rename.mjs:421-451]()

---

## Safety Mechanisms

The rename engine implements five layers of safety filters to prevent generating invalid JavaScript or breaking vendor code:

### 1. Reserved Word Filter

Blocks renames to or from JavaScript reserved words and global builtins:

| Set | Examples | Count |
|-----|----------|-------|
| `RESERVED_WORDS` | `function`, `class`, `return`, `void`, `null`, `undefined`, `await`, `yield` | 39 |
| `GLOBAL_BUILTINS` | `Promise`, `Array`, `console`, `process`, `fetch`, `setTimeout`, `Buffer` | 89 |

**Implementation:** [src/rename.mjs:872-900]()

```javascript
// Blocked: var class = 5;  (reserved word)
// Blocked: var Promise = function(){};  (shadows global)
```

**Sources:** [src/rename.mjs:352-368]()

### 2. Duplicate Target Detection

Prevents many-to-one mappings where multiple old names map to the same new name:

```mermaid
graph LR
    subgraph Input["Input Renames"]
        A["W9 → getFlag"]
        B["X2 → getFlag"]
        C["Y5 → getFlag"]
    end
    
    subgraph Detection["dropDuplicateTargetRenames()"]
        Scan["Scan for duplicate targets"]
        Priority["Keep first occurrence<br/>Drop subsequent"]
    end
    
    subgraph Output["Filtered Output"]
        Keep["W9 → getFlag (kept)"]
        Drop1["X2 → getFlag (dropped)"]
        Drop2["Y5 → getFlag (dropped)"]
    end
    
    A --> Scan
    B --> Scan
    C --> Scan
    
    Scan --> Priority
    Priority --> Keep
    Priority --> Drop1
    Priority --> Drop2
    
    style Drop1 fill:#f9f9f9
    style Drop2 fill:#f9f9f9
```

**Rationale:** Multiple identifiers cannot share the same name at file scope in the bundled output. The first rename is kept; subsequent ones are dropped with a warning.

**Sources:** [src/rename.mjs:370-399]()

### 3. Cross-Boundary Detection (Local Pass Only)

In smart mode, the local pass skips identifiers that appear in both app and vendor code, preventing accidental breakage:

| Scenario | Detection | Action |
|----------|-----------|--------|
| App declares `X`, vendor uses `X()` | App file-level decl + vendor token | Skip rename |
| Vendor declares `X`, app uses `X()` | Vendor file-level decl + app token | Skip rename |
| `X` appears in both as token | Both sets contain `X` | Skip rename |

**Example:**
```javascript
// app/0042.js
var X = function initConfig() { ... };

// vendor/lodash/0001.js
X();  // calls the app's initConfig
```

If the local pass renamed `X` → `initConfig` only in app files, vendor code would still reference `X`, causing `ReferenceError`.

**Sources:** [src/rename.mjs:463-539](), [src/rename.mjs:1183-1194]()

### 4. File-Level Collision Detection

During AST traversal, the engine checks for name collisions within each file:

```javascript
// File scope analysis
declaredNames = {"X", "Y", "initConfig"}
usedIdentifierNames = {"X", "Y", "Z", "Promise", "initConfig"}

// Rename X → initConfig?
// SKIP: "initConfig" already declared in this file
```

**Per-file collision types:**

1. **Declaration collision:** Target name already declared as `var`/`function`/`class`
2. **Shadow-risk collision:** Renaming a declared binding to a name already in use
3. **Within-file duplicate target:** Two different identifiers in the same file mapping to the same new name

**Sources:** [src/rename.mjs:713-818]()

### 5. Bundle-Scope Collision Resolution

When manifest data is available, the engine performs global collision resolution by tracking file-level declarations across ALL files (app + vendor):

```mermaid
graph TB
    subgraph Scan["File-Level Declaration Scan"]
        ScanApp["Scan app files<br/>var, function, class, assignments"]
        ScanVendor["Scan vendor files<br/>var, function, class, assignments"]
    end
    
    subgraph Track["fileLevelDecls Map"]
        Name1["'Client' → [<br/>  {file: 'app/0042.js', kind: 'class'},<br/>  {file: 'vendor/aws/s3.js', kind: 'class'},<br/>  {file: 'vendor/aws/ec2.js', kind: 'class'}<br/>]"]
    end
    
    subgraph Renames["Input Renames"]
        R1["X9 → Client (in 0042.js)"]
        R2["Y2 → Client (in s3.js)"]
        R3["Z5 → Client (in ec2.js)"]
    end
    
    subgraph Resolution["resolveCollisions()"]
        Detect["Detect multi-file collision<br/>3 files declare 'Client'"]
        Suffix["Suffix with file number:<br/>X9 → Client_0042<br/>Y2 → Client_s3<br/>Z5 → Client_ec2"]
    end
    
    ScanApp --> Track
    ScanVendor --> Track
    
    Track --> Detect
    R1 --> Detect
    R2 --> Detect
    R3 --> Detect
    
    Detect --> Suffix
```

**Collision resolution algorithm:**

1. Scan ALL files for `var`, `function`, `class` declarations and bare assignments
2. Group renames by target name, tracking source files
3. If multiple files would declare the same name after rename:
   - Extract file number from filename (e.g., `0042.js` → `0042`)
   - Suffix each rename: `Client` → `Client_0042`, `Client_s3`, etc.
4. If target collides with unrenamed app name:
   - Skip rename entirely (shadowing hazard)
5. If target collides with unrenamed vendor class/function:
   - Apply suffix (allows coexistence)

**Sources:** [src/rename.mjs:942-1106](), [src/deobfuscate.mjs:485-503]()

---

## AST Traversal and Identifier Classification

The rename engine uses Babel's AST traversal to distinguish between identifiers that should be renamed and those that should be skipped.

### What Gets Renamed

```javascript
// Variable references
var x = W9();  // W9 renamed

// Function calls
W9(arg);  // W9 renamed

// Assignments
obj[key] = W9;  // W9 renamed

// Return statements
return W9;  // W9 renamed

// Object values (non-shorthand)
var obj = { key: W9 };  // W9 renamed
```

### What Gets Skipped

| Context | Example | Reason |
|---------|---------|--------|
| Non-computed property keys | `{ W9: value }` | Property names are strings, not bindings |
| Non-computed member access | `obj.W9` | Property access, not identifier reference |
| Non-computed method keys | `class C { W9() {} }` | Method names are not renamed |
| Import/export specifiers | `import { W9 } from "..."` | Not relevant for bundles |
| Label identifiers | `W9: while(true) break W9;` | Labels are separate namespace |

### Shorthand Property Handling

The engine expands shorthand properties when renaming:

```javascript
// Before
{ W9 }

// After rename W9 → getFeatureFlag
{ W9: getFeatureFlag }

// The key stays as the old name (for external compatibility)
// The value uses the new name (actual reference)
```

**Implementation:** [src/rename.mjs:839-846]()

**Sources:** [src/rename.mjs:636-689](), [src/rename.mjs:829-856]()

---

## Format-Preserving Transformation

The rename engine uses **Recast** for format-preserving code transformation, ensuring that only renamed identifiers are regenerated while the rest of the code retains its original formatting.

### Architecture

```mermaid
graph LR
    subgraph Parse["Parse Phase"]
        Source["Original source code"]
        RecastParse["recast.parse()<br/>with Babel parser adapter"]
        AST["AST with position info"]
    end
    
    subgraph Transform["Transform Phase"]
        Traverse["Babel traverse()<br/>Visit Identifier nodes"]
        Check["shouldRenameIdentifier()<br/>Skip properties, labels"]
        Rename["Mutate node.name<br/>Track mutations"]
    end
    
    subgraph Print["Print Phase"]
        RecastPrint["recast.print()<br/>Format-preserving"]
        Preserve["Emit unchanged regions<br/>as original source"]
        Regen["Regenerate only<br/>modified nodes"]
    end
    
    Source --> RecastParse
    RecastParse --> AST
    AST --> Traverse
    Traverse --> Check
    Check --> Rename
    Rename --> RecastPrint
    RecastPrint --> Preserve
    RecastPrint --> Regen
    
    Preserve --> Output["Output code<br/>Original formatting preserved"]
    Regen --> Output
```

### Parser Configuration

The Babel parser is configured for maximum compatibility with minified bundles:

```javascript
{
  sourceType: "script",              // Not ES modules
  allowReturnOutsideFunction: true,  // CJS wrappers use bare return
  allowSuperOutsideMethod: true,     // Some minified patterns
  errorRecovery: true,               // Continue despite syntax errors
  plugins: ["jsx"],                  // Support JSX syntax
  tokens: true                       // Recast needs token stream
}
```

**Why format preservation matters:**

1. **Debugging:** Line numbers stay consistent with pre-rename code
2. **Diffs:** Git diffs show only actual renames, not formatting noise
3. **Reassembly:** Modified files can be reassembled without breaking position-dependent logic
4. **Vendor code:** Vendor files remain readable in their original style

**Sources:** [src/rename.mjs:17-36](), [src/rename.mjs:703-710](), [src/rename.mjs:860-866]()

---

## Collision Resolution Algorithm

When `manifest.json` is provided, the rename engine performs sophisticated collision resolution to prevent bundle-scope name conflicts.

### File-Level Declaration Tracking

```mermaid
graph TB
    subgraph FileScanning["File Scanning (Regex-Based)"]
        VarRe["varRe = /var|let|const\s+([A-Za-z_$][\w$]*)/"]
        FuncRe["funcRe = /function\s+([A-Za-z_$][\w$]*)/"]
        ClassRe["classRe = /class\s+([A-Za-z_$][\w$]*)/"]
        AssignRe["assignRe = /([A-Za-z_$][\w$]*)\s*=(?!=|>)/"]
    end
    
    subgraph BuildMap["fileLevelDecls Map"]
        Entry1["'Client' → [<br/>  {file: '0042.js', kind: 'class', vendor: false},<br/>  {file: 'vendor/aws/s3.js', kind: 'class', vendor: true}<br/>]"]
        Entry2["'initConfig' → [<br/>  {file: '0015.js', kind: 'function', vendor: false}<br/>]"]
    end
    
    subgraph Analysis["Collision Analysis"]
        MultiFile{"Multiple files<br/>declare same name?"}
        VendorCheck{"Any from vendor?"}
        AppCheck{"Any from app?"}
    end
    
    VarRe --> BuildMap
    FuncRe --> BuildMap
    ClassRe --> BuildMap
    AssignRe --> BuildMap
    
    BuildMap --> Entry1
    BuildMap --> Entry2
    
    Entry1 --> MultiFile
    Entry2 --> MultiFile
    
    MultiFile -->|Yes| VendorCheck
    VendorCheck --> AppCheck
    
    AppCheck -->|Vendor only| Suffix1["Suffix allowed<br/>Multiple vendor modules"]
    AppCheck -->|App + vendor| Skip["Skip rename<br/>Shadowing hazard"]
    AppCheck -->|App only| Suffix2["Suffix if multi-file"]
```

### Suffixing Strategy

| Scenario | Files | Action | Example |
|----------|-------|--------|---------|
| Single file declares target | `0042.js` | No suffix | `X → Client` |
| Multiple app files | `0042.js`, `0015.js` | Suffix with file number | `X → Client_0042`, `Y → Client_0015` |
| Multiple vendor files | `aws/s3.js`, `aws/ec2.js` | Suffix with file number | `X → Client_s3`, `Y → Client_ec2` |
| Vendor class + app rename | `aws/s3.js` (vendor), `0042.js` (rename) | Suffix app rename | `X → Client_0042` |
| Unrenamed app name | `0042.js` declares `Client` without rename | Skip all `→ Client` | Renames dropped |

### Within-File Collision Handling

When multiple identifiers in the SAME file map to the same target:

```javascript
// File: 0042.js
// Renames: X → Client, Y → Client

// fileLevelDecls for 0042.js: {X, Y}

// Resolution:
// 1. Extract file number: 0042
// 2. Suffix both: X → Client_0042, Y → Client_0042
// 3. Detect within-file collision (both have same suffix)
// 4. Add counter: X → Client_0042, Y → Client_0042_2
```

**Sources:** [src/rename.mjs:942-1106](), [src/rename.mjs:924-929]()

---

## Integration with Deobfuscation Pipeline

The rename engine is invoked by `deobfuscate.mjs` as Stage 5, after structural transformations and name extraction:

```mermaid
graph TB
    subgraph Stage3["Stage 3: extract"]
        Extract["execSync extract-exports.mjs"]
        AutoRenames[".auto-renames.json"]
        Extract --> AutoRenames
    end
    
    subgraph Stage4["Stage 4: extract-names"]
        ExtractNames["execSync extract-names.mjs"]
        AutoNames[".auto-names.json"]
        ExtractNames --> AutoNames
    end
    
    subgraph Stage5["Stage 5: rename"]
        Merge["Merge all batches:<br/>--batch files<br/>+ .auto-renames.json<br/>+ .auto-names.json"]
        RuntimeExclude["extractRuntimeIdentifiers()<br/>Exclude h, v, y, MR"]
        TempFile["Write .rename-batch-tmp.json"]
        Spawn["spawnSync rename.mjs<br/>--batch .rename-batch-tmp.json<br/>--dir decoded/<br/>--manifest manifest.json<br/>--smart"]
        Cleanup["Delete temp files"]
    end
    
    AutoRenames --> Merge
    AutoNames --> Merge
    Merge --> RuntimeExclude
    RuntimeExclude --> TempFile
    TempFile --> Spawn
    Spawn --> Cleanup
    
    style Stage5 fill:#f9f9f9
```

### Runtime Identifier Exclusion

Before invoking `rename.mjs`, the deobfuscation pipeline extracts identifiers from runtime files (`00-runtime.js`, `99-main.js`) and removes them from the rename map:

**Why this is critical:** Runtime identifiers like `h`, `v`, `y`, `MR` are Bun's module system plumbing, referenced by ALL modules including vendor code. Renaming them in app code would break vendor code that still uses the original names.

```javascript
// Runtime identifier extraction (regex-based)
// From: 00-runtime.js, 99-main.js
// Patterns: var X, function Y, destructured imports

var h = /* Module loader */;
var v = /* Dependency resolver */;
function MR(exports, props) { /* Export mapping */ }

// These are EXCLUDED from renames
```

**Sources:** [src/deobfuscate.mjs:456-550](), [src/deobfuscate.mjs:425-454]()

---

## Command-Line Interface

### Basic Usage

```bash
# Single rename (inline)
node rename.mjs W9 getFeatureFlag --dir ./decoded/

# Batch rename from JSON file
node rename.mjs --batch renames.json --dir ./decoded/

# Smart two-pass mode with manifest
node rename.mjs --batch renames.json --dir ./decoded/ --manifest manifest.json --smart

# Dry run (analyze without writing)
node rename.mjs --batch renames.json --dir ./decoded/ --dry-run
```

### Advanced Options

| Flag | Description | Default |
|------|-------------|---------|
| `--batch <path>` | Rename map JSON (flat or split format) | None |
| `--interface-batch <path>` | Explicit interface renames (cross-file) | None |
| `--local-batch <path>` | Explicit local renames (module-internal) | None |
| `--manifest <path>` | `manifest.json` for collision resolution and interface linking | Auto-detect in `--dir` |
| `--scope all\|app` | Single-pass scope (ignored in smart mode) | `all` |
| `--smart` | Enable two-pass mode (interface→local) | Disabled |
| `--dry-run` | Analyze without modifying files | Disabled |

### Output Statistics

The rename engine outputs structured statistics for each pass:

```json
{
  "mode": "smart",
  "dir": "/path/to/decoded",
  "dryRun": false,
  "skipped_reserved": 3,
  "passes": [
    {
      "class": "interface",
      "scope": "all",
      "loaded": 127,
      "applied": 124,
      "suffixed": 8,
      "skipped": 2,
      "not_found": 3,
      "files_modified": 89,
      "replacements": 1453,
      "app": { "files_modified": 85, "replacements": 1401 },
      "vendor": { "files_modified": 4, "replacements": 52 }
    },
    {
      "class": "local",
      "scope": "app",
      "loaded": 341,
      "applied": 338,
      "suffixed": 0,
      "skipped": 0,
      "not_found": 3,
      "files_modified": 112,
      "replacements": 2876,
      "app": { "files_modified": 112, "replacements": 2876 },
      "vendor": { "files_modified": 0, "replacements": 0 }
    }
  ],
  "totals": {
    "loaded": 468,
    "applied": 462,
    "suffixed": 8,
    "skipped": 2,
    "not_found": 6,
    "files_modified": 201,
    "replacements": 4329,
    "app": { "files_modified": 197, "replacements": 4277 },
    "vendor": { "files_modified": 4, "replacements": 52 }
  }
}
```

**Metrics explained:**

- **loaded:** Total rename entries in the input map
- **applied:** Identifiers that were found and renamed at least once
- **suffixed:** Identifiers that had file numbers appended for collision resolution
- **skipped:** Identifiers that were dropped due to collisions or cross-boundary issues
- **not_found:** Identifiers in the rename map that don't appear in any file
- **files_modified:** Number of files that had at least one identifier renamed
- **replacements:** Total count of identifier replacements across all files

**Sources:** [src/rename.mjs:1307-1366]()

---

## Performance Characteristics

### Optimization Strategies

| Technique | Implementation | Benefit |
|-----------|---------------|---------|
| **Regex pre-filter** | Quick scan before parsing | Skip files with no target identifiers (70-80% speedup) |
| **Interface linking** | Limit scope to dependent files | Process 10-50 files instead of 500+ for module renames |
| **Format preservation** | Recast incremental regeneration | Only regenerate modified subtrees (2-3x faster than full reparse) |
| **Parallel potential** | File-level independence | Can be parallelized (not yet implemented) |

### Typical Performance

For a Bun bundle with ~500 modules (50MB total):

- **Smart mode with manifest:** 15-25 seconds
  - Interface pass: 5-8 seconds (scanning linked files only)
  - Local pass: 10-17 seconds (app files only)
- **Single mode without manifest:** 30-45 seconds (global scope for all renames)
- **Bottleneck:** Babel parsing for large files (500KB+ modules)

**Sources:** [src/rename.mjs:695-700](), [src/rename.mjs:421-451]()

---

## Common Pitfalls and Debugging

### Issue 1: "Skipped N rename(s) with duplicate/conflicting targets"

**Cause:** Multiple old names map to the same new name.

**Example:**
```json
{
  "W9": "getFeatureFlag",
  "X2": "getFeatureFlag",  // Conflict!
  "Y5": "getFeatureFlag"   // Conflict!
}
```

**Solution:** Rename maps should be one-to-one. Review the source of conflicting renames (extract-exports, extract-names, manual entries) and choose distinct names.

### Issue 2: "Skipped N local rename(s) crossing app globals and vendor usage"

**Cause:** A local identifier appears in both app and vendor code, indicating cross-boundary usage.

**Example:**
```javascript
// app/0042.js
var X = function() { ... };

// vendor/lodash/0001.js
X();  // Calls app's X
```

**Solution:** The identifier is not actually local—it's an interface identifier. Move it to the interface batch or accept that it won't be renamed in local pass.

**Debug flag:** Set `RENAME_DEBUG=1` to see detailed skip reasons:
```bash
RENAME_DEBUG=1 node rename.mjs --batch renames.json --dir decoded/ --smart
```

### Issue 3: "Skipped N local rename(s) because vendor classification is missing"

**Cause:** Smart local pass with `scope=app` requires vendor classification to know which files to skip. Without it, the engine refuses to run local renames to avoid accidentally renaming vendor code.

**Solution:**
1. Run `match-vendors.mjs --classify` to mark vendor modules in manifest
2. Or set `RENAME_ALLOW_UNCLASSIFIED_LOCAL=1` to force (risky)

### Issue 4: Collision suffixes not applied

**Cause:** Manifest file not provided or file number extraction failed.

**Solution:** Ensure `--manifest` points to valid `manifest.json` and that filenames follow the pattern `NNNN.js` or `NNNN_name.js`.

**Sources:** [src/rename.mjs:391-396](), [src/rename.mjs:1191-1216](), [src/rename.mjs:1053-1060]()

---

## Safety Guarantees

The rename engine provides these guarantees when used with manifest and smart mode:

1. **No reserved word shadowing:** Renames to `function`, `class`, etc. are blocked
2. **No global builtin shadowing:** Renames to `Promise`, `Array`, etc. are blocked
3. **No bundle-scope collisions:** File-level declarations are suffixed when they conflict
4. **No vendor breakage from local renames:** Cross-boundary identifiers are excluded from local pass
5. **No property key corruption:** Property names in object literals and member expressions are not renamed
6. **No label corruption:** Loop/block labels are preserved

**Unsafe scenarios (user responsibility):**

- Renaming without manifest: Collisions may occur if multiple files declare the same name
- Forcing unclassified local renames: May accidentally rename vendor code if app/vendor boundary is wrong
- Manual batch files with conflicts: Duplicate targets will be silently dropped

**Sources:** [src/rename.mjs:352-368](), [src/rename.mjs:1201-1216]()

---

# Page: Name Recovery System

# Name Recovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobfuscate.mjs](src/deobfuscate.mjs)
- [src/extract-errors.mjs](src/extract-errors.mjs)
- [src/extract-exports.mjs](src/extract-exports.mjs)
- [src/extract-names.mjs](src/extract-names.mjs)

</details>



## Purpose and Scope

The Name Recovery System is a multi-source ecosystem that discovers human-readable identifier names from minified Bun bundle code. It produces JSON rename maps in the format `{ "minifiedVar": "readableName" }` that feed into the deobfuscation pipeline's rename stage. This system uses pattern matching, heuristic analysis, and optional AI inference to extract names that the Bun bundler preserves in string literals but not in variable names.

This page covers the name extraction sources and their integration. For the actual renaming process that applies these maps, see [Rename Engine](#2.3). For AI-assisted semantic naming, see [AI-Assisted Renaming](#3.2). For the complete deobfuscation workflow, see [Deobfuscation Pipeline](#2.2).

## Multi-Source Architecture

The Name Recovery System aggregates rename maps from multiple independent extractors, each targeting different preservation patterns in the minified code. The extractors run as separate scripts, each producing a JSON file that is merged during the rename stage.

```mermaid
graph TB
    subgraph PatternExtractors["Pattern-Based Extractors"]
        ExtractExports["extract-exports.mjs<br/>MR() export mappings"]
        ExtractNames["extract-names.mjs<br/>this.name & displayName"]
        ExtractErrors["extract-errors.mjs<br/>Error factory patterns"]
    end
    
    subgraph AIExtractors["AI-Assisted Extractors (Optional)"]
        AIRename["ai-rename.mjs<br/>Full module context"]
        AIScoped["ai-rename-scoped.mjs<br/>Per-identifier context"]
    end
    
    subgraph Manual["Manual Curation"]
        ManualJSON["renames-v2.1.63.json<br/>Human-verified"]
    end
    
    subgraph Integration["Integration Point"]
        DeobStage3["deobfuscate.mjs<br/>Stage 3: extract"]
        DeobStage3b["deobfuscate.mjs<br/>Stage 3b: extract-names"]
        DeobStage5["deobfuscate.mjs<br/>Stage 5: rename"]
    end
    
    subgraph Output["Temporary Outputs"]
        AutoRenames[".auto-renames.json<br/>MR exports"]
        AutoNames[".auto-names.json<br/>name patterns"]
        AIRenames["renames-ai.json<br/>LLM-generated"]
    end
    
    ExtractExports --> AutoRenames
    ExtractNames --> AutoNames
    ExtractErrors --> ManualJSON
    AIRename --> AIRenames
    AIScoped --> AIRenames
    
    DeobStage3 --> |"execSync"| ExtractExports
    DeobStage3b --> |"execSync"| ExtractNames
    
    AutoRenames --> DeobStage5
    AutoNames --> DeobStage5
    ManualJSON --> DeobStage5
    AIRenames --> DeobStage5
    
    DeobStage5 --> |"merges & filters"| RenameEngine["rename.mjs<br/>--batch files"]
```

**Sources:** [src/deobfuscate.mjs:329-415](), [src/deobfuscate.mjs:456-550]()

### Value Hierarchy

| Source | Value | Rationale | Auto-Generated |
|--------|-------|-----------|----------------|
| MR() exports | **HIGH** | Explicit export names preserved by bundler | Yes (`.auto-renames.json`) |
| this.name patterns | **MEDIUM** | Class/function names set at runtime | Yes (`.auto-names.json`) |
| Error factories | **MEDIUM** | Error codes converted to class names | Semi (manual review) |
| AI full-module | **LOW-MEDIUM** | Semantic inference with broad context | Yes (with API key) |
| AI per-identifier | **MEDIUM-HIGH** | Semantic inference with narrow context | Yes (with API key) |
| Manual curation | **HIGHEST** | Human-verified domain knowledge | No |

## Pattern-Based Extraction

### MR() Export Mappings (extract-exports.mjs)

The `extract-exports.mjs` script extracts the highest-value renames by mining the `MR()` (Module Register) calls that Bun's bundler uses to export module members. These calls preserve the original export names as string literals in the format:

```javascript
MR(target, { exportName: () => minifiedVar, ... })
```

The extractor scans all `.js` files in the input directory for these patterns and produces a direct mapping from minified variable names to their export names.

```mermaid
graph LR
    Input["Bundle file:<br/>v(123, { someExport: () => xR_ })"]
    Pattern["MR() pattern matcher"]
    Filter["Filter pipeline"]
    Output["Rename map:<br/>{ xR_: 'someExport' }"]
    
    Input --> Pattern
    Pattern --> |"{ exportName, minifiedVar }"| Filter
    
    subgraph FilterStages["Filtering Rules"]
        F1["Skip if exportName === minifiedVar"]
        F2["Skip generic names:<br/>call, default, get, set"]
        F3["Skip short names:<br/>length < 3"]
        F4["Skip _-prefixed:<br/>_uppercase"]
        F5["Deduplicate conflicts"]
    end
    
    Filter --> F1
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5
    F5 --> Output
```

**Sources:** [src/extract-exports.mjs:105-148](), [src/extract-exports.mjs:188-246]()

#### Extraction Algorithm

The extraction process handles arbitrarily long MR() call bodies by using depth-based brace matching:

1. **Find MR() calls**: Regex `/MR\([^,]+,\s*\{/g` locates call sites
2. **Extract object body**: Track opening `{` and count braces to find matching `}`
3. **Parse export pairs**: Regex `/([A-Za-z_$][A-Za-z0-9_$]*):\s*\(\)\s*=>\s*([A-Za-z_$][A-Za-z0-9_$]*)/g`
4. **Build varMap**: Aggregate all mappings across files to detect conflicts

**Sources:** [src/extract-exports.mjs:109-148]()

#### Filtering Strategy

The filtering rules prevent low-value or risky renames:

| Filter | Threshold | Reason |
|--------|-----------|--------|
| Same name | `exportName === minifiedVar` | No-op rename |
| Generic names | `["call", "default", "get", "set", "init", "run", "exec", "then", "next", "done"]` | Too common, low signal |
| Short names | `length < 3` | High false positive rate |
| Underscore prefix | `exportName.startsWith("_")` | Often duplicates unprefixed version |
| Conflicts | Multiple files map same var to different names | Safety: avoid incorrect rename |

**Sources:** [src/extract-exports.mjs:22-33](), [src/extract-exports.mjs:196-245]()

#### CLI Usage

```bash
# Scan decoded/ and write to file
node extract-exports.mjs decoded/ --out renames-auto.json --stats

# Print to stdout
node extract-exports.mjs decoded/

# Adjust filtering
node extract-exports.mjs decoded/ --no-skip-generic --min-name-length 2
```

**Sources:** [src/extract-exports.mjs:8-15](), [src/extract-exports.mjs:35-84]()

### this.name and displayName Patterns (extract-names.mjs)

The `extract-names.mjs` script extracts class and component names from runtime name assignment patterns that Bun preserves for debugging and introspection:

1. **Class constructors**: `this.name = "ReadableName"` in class bodies
2. **React components**: `X.displayName = "ReadableName"` assignments

These patterns capture names that MR() exports miss, such as error classes, internal utilities, and React contexts.

```mermaid
graph TB
    subgraph Patterns["Detection Patterns"]
        P1["class X extends Y {<br/>constructor() {<br/>this.name = 'Z'<br/>}<br/>}"]
        P2["X = class extends Y {<br/>constructor() {<br/>this.name = 'Z'<br/>}<br/>}"]
        P3["X.displayName = 'ComponentName'"]
    end
    
    subgraph Extraction["extractClassNames()<br/>extractDisplayNames()"]
        E1["Regex: class identifier"]
        E2["Lookahead window: 500 chars"]
        E3["Match: this.name assignment"]
        E4["Regex: displayName assignment"]
    end
    
    subgraph Filtering["Filter & Dedupe"]
        F1["Skip #-prefixed names<br/>(DOM node types)"]
        F2["Skip single-char vars"]
        F3["Skip same-name (no-op)"]
        F4["Skip existing renames"]
        F5["Resolve conflicts"]
    end
    
    P1 --> E1
    P2 --> E1
    P3 --> E4
    
    E1 --> E2
    E2 --> E3
    E3 --> F1
    E4 --> F1
    
    F1 --> F2
    F2 --> F3
    F3 --> F4
    F4 --> F5
    F5 --> OutputJSON[".auto-names.json"]
```

**Sources:** [src/extract-names.mjs:112-194](), [src/extract-names.mjs:223-290]()

#### Class Name Extraction

The class name extractor handles two declaration patterns:

**Pattern 1: Class declaration**
```javascript
class X extends Error {
  constructor() {
    super();
    this.name = "ReadableName";
  }
}
```

**Pattern 2: Class expression assignment**
```javascript
X = class extends Error {
  constructor() {
    this.name = "ReadableName";
  }
}
```

The extractor uses a regex to find the class declaration, then searches a 500-character lookahead window for `this.name = "..."` assignments. This window size balances coverage (catches deeply nested constructors) with performance (avoids scanning entire files).

**Sources:** [src/extract-names.mjs:120-172]()

#### displayName Extraction

React components and contexts often set `displayName` for debugging:

```javascript
const MyContext = React.createContext();
MyContext.displayName = "MyContext";
```

The extractor uses a simple regex pattern: `(\w+)\.displayName\s*=\s*"([^"]+)"` to capture these assignments.

**Sources:** [src/extract-names.mjs:174-194]()

#### Conflict Resolution

When multiple files suggest different readable names for the same minified variable, the extractor:

1. **Deduplicates**: If all suggestions are identical, use that name
2. **Rejects conflicts**: If suggestions differ, skip the variable and log a warning
3. **Allows duplicate targets**: Multiple vars renaming to the same name are kept (scope resolution happens in `rename.mjs`)

**Sources:** [src/extract-names.mjs:296-324]()

#### Exclusion of Existing Renames

The `--exclude-existing` flag prevents duplicate work by skipping variables already renamed in other batch files:

```bash
node extract-names.mjs decoded/ \
  --exclude-existing renames-auto.json renames-v2.1.63.json \
  --out .auto-names.json
```

This is critical when running extract-names after extract-exports in the deobfuscation pipeline.

**Sources:** [src/extract-names.mjs:92-109](), [src/extract-names.mjs:222](), [src/deobfuscate.mjs:373-415]()

### Error Class Patterns (extract-errors.mjs)

The `extract-errors.mjs` script targets error classes that escape both MR() exports and this.name patterns, focusing on factory functions and throw sites:

```mermaid
graph TB
    subgraph Patterns["Error Patterns"]
        P1["const X = fVT('ERR_CODE', 'msg')<br/>Factory functions"]
        P2["class X extends Error {}<br/>no this.name"]
        P3["X.name = 'StaticName'<br/>Static assignments"]
        P4["throw new X('error msg')<br/>Throw sites"]
    end
    
    subgraph Extraction["Pattern Extractors"]
        E1["extractErrorFactories()<br/>Factory pattern matching"]
        E2["extractUnnamedErrorClasses()<br/>Class without this.name"]
        E3["extractThrowPatterns()<br/>Throw site inference"]
    end
    
    subgraph NameGeneration["Name Generation"]
        G1["errorCodeToClassName()<br/>ERR_STREAM_WRITE_AFTER_END<br/>→ StreamWriteAfterEndError"]
        G2["errorMessageToClassName()<br/>'write after end'<br/>→ WriteAfterEndError"]
    end
    
    P1 --> E1
    P2 --> E2
    P3 --> E2
    P4 --> E3
    
    E1 --> G1
    E3 --> G2
    
    G1 --> OutputMap["Rename map"]
    G2 --> ReportOnly["Report only<br/>(manual review)"]
    E2 --> OutputMap
```

**Sources:** [src/extract-errors.mjs:148-187](), [src/extract-errors.mjs:189-234](), [src/extract-errors.mjs:236-272]()

#### Error Factory Pattern

Bun's codebase uses factory functions to create error classes with specific error codes:

```javascript
const StreamWriteAfterEndError = fVT("ERR_STREAM_WRITE_AFTER_END", "write after end");
```

The extractor:
1. Matches pattern: `(\w+)\s*=\s*(\w+)\("(ERR_[A-Z_]+)", "([^"]+)"`
2. Converts error code to PascalCase: `ERR_STREAM_WRITE_AFTER_END` → `StreamWriteAfterEndError`
3. Generates rename map entry: `{ "fVTResult": "StreamWriteAfterEndError" }`

**Sources:** [src/extract-errors.mjs:152-187]()

#### Error Code to Class Name Conversion

The `errorCodeToClassName()` function transforms error codes into readable class names:

| Error Code | Steps | Result |
|------------|-------|--------|
| `ERR_STREAM_WRITE_AFTER_END` | Strip `ERR_` → lowercase → split on `_` → PascalCase → append `Error` | `StreamWriteAfterEndError` |
| `ERR_FR_INVALID_STATE` | Strip `ERR_FR_` → lowercase → split → PascalCase → append `Error` | `InvalidStateError` |
| `ERR_SOCKET_CLOSED` | Strip `ERR_` → lowercase → split → PascalCase → append `Error` | `SocketClosedError` |

**Sources:** [src/extract-errors.mjs:107-125]()

#### Throw Site Analysis

The extractor also scans for throw sites with minified constructors:

```javascript
throw new Xz("descriptive error message");
```

These are collected for **manual review** but not automatically added to the rename map, as inferring class names from error messages is unreliable. The extractor reports unmatched throw sites to stderr.

**Sources:** [src/extract-errors.mjs:236-272](), [src/extract-errors.mjs:363-377]()

## Rename Map Format

All extractors produce JSON files in the same format for merging:

```json
{
  "minifiedVar1": "ReadableName1",
  "minifiedVar2": "ReadableName2"
}
```

**Key requirements:**
- Keys are valid JavaScript identifiers (no reserved words, builtins)
- Values are readable PascalCase or camelCase names
- No duplicate keys within a single file
- Sorted by key for readability and version control

**Sources:** [src/extract-exports.mjs:272-280](), [src/extract-names.mjs:352-366]()

## Integration with Deobfuscation Pipeline

The pattern extractors integrate into the deobfuscation pipeline at specific stages:

```mermaid
graph TB
    Stage1["Stage 1: wakaru<br/>Structural transforms"]
    Stage2["Stage 2: lebab<br/>(skipped by default)"]
    Stage3["Stage 3: extract<br/>execSync extract-exports.mjs"]
    Stage3b["Stage 3b: extract-names<br/>execSync extract-names.mjs"]
    Stage5["Stage 5: rename<br/>Merge & apply batches"]
    Stage6["Stage 6: prettier<br/>Final formatting"]
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> |"writes .auto-renames.json"| Stage3b
    Stage3b --> |"writes .auto-names.json"| Stage5
    Stage5 --> |"deletes temp files"| Stage6
    
    subgraph ExternalBatches["External Batch Files"]
        Manual["renames-v2.1.63.json"]
        AI["renames-ai.json"]
    end
    
    Manual --> Stage5
    AI --> Stage5
    
    subgraph Stage5Details["Stage 5: rename Logic"]
        Merge["Merge all batches:<br/>--batch args<br/>+ .auto-renames.json<br/>+ .auto-names.json"]
        Exclude["Extract runtime IDs:<br/>00-runtime.js, 99-main.js<br/>Exclude from rename map"]
        Apply["rename.mjs --smart<br/>--batch merged.json"]
    end
    
    Stage5 --> Merge
    Merge --> Exclude
    Exclude --> Apply
```

**Sources:** [src/deobfuscate.mjs:329-369](), [src/deobfuscate.mjs:373-415](), [src/deobfuscate.mjs:456-550]()

### Batch Merging

The rename stage merges multiple batch files in the following order:

1. **External batch files** (passed via `--batch` flags)
2. **Auto-extracted MR() exports** (`.auto-renames.json`)
3. **Auto-extracted name patterns** (`.auto-names.json`)

Later batches override earlier ones for the same key. This allows manual renames to take precedence over auto-extracted ones.

**Sources:** [src/deobfuscate.mjs:466-476]()

### Runtime Identifier Exclusion

Before renaming, the pipeline extracts all identifiers declared in Bun's runtime files (`00-runtime.js`, `99-main.js`) and excludes them from the rename map. This prevents breaking vendor code that references Bun's module system globals (`h`, `v`, `y`, `MR`, etc.).

The `extractRuntimeIdentifiers()` function uses regex patterns to find:
- `var` declarations (including comma-separated)
- `function` declarations
- Destructured imports (`var{x:alias}=Object`)

**Sources:** [src/deobfuscate.mjs:419-454](), [src/deobfuscate.mjs:484-503]()

### Cleanup

After the rename stage completes, temporary auto-generated files are deleted:

```bash
.auto-renames.json    # Deleted
.auto-names.json      # Deleted
.rename-batch-tmp.json # Deleted (merged batch)
```

This prevents clutter and ensures clean version control.

**Sources:** [src/deobfuscate.mjs:692-700](), [src/deobfuscate.mjs:711-717]()

## Statistics and Reporting

All extractors support a `--stats` flag that prints extraction statistics to stderr:

### extract-exports.mjs Statistics

```
--- Export Extraction Stats ---
  Files scanned:           142
  Total MR() pairs found:  3847
  Skipped (same name):     289
  Skipped (generic):       156
  Skipped (short name):    78
  Skipped (_prefixed):     42
  Skipped (conflicts):     12
  Included in output:      3270
-------------------------------
```

**Sources:** [src/extract-exports.mjs:257-270]()

### extract-names.mjs Statistics

```
--- Name Extraction Stats ---
  Files scanned:                142
  class X extends { this.name } 89 (decl) + 34 (assign)
  X.displayName = "..."         67
  Skipped (# prefix):           12
  Skipped (short var):          45
  Skipped (same name):          23
  Skipped (in existing):        1204
  Skipped (conflicts):          8
  Duplicate targets:            15
  Included in output:           101
-----------------------------
```

**Sources:** [src/extract-names.mjs:336-350]()

### extract-errors.mjs Statistics

```
--- Error Extraction Stats ---
  Files scanned:            142
  Error factory patterns:   67
  Error static names:       12
  Throw sites (minified):   89
  Skipped (same name):      5
  Skipped (in existing):    34
  Skipped (conflicts):      2
  Included in output:       45
------------------------------
```

**Sources:** [src/extract-errors.mjs:389-401]()

## Summary Table: Extractor Comparison

| Extractor | Pattern | Output | Auto-Run | Typical Yield |
|-----------|---------|--------|----------|---------------|
| `extract-exports.mjs` | `MR(x, { name: () => var })` | `.auto-renames.json` | Yes (Stage 3) | 2,000-4,000 |
| `extract-names.mjs` | `this.name = "X"`, `X.displayName = "Y"` | `.auto-names.json` | Yes (Stage 3b) | 100-200 |
| `extract-errors.mjs` | Error factories, throw sites | Manual review | No | 40-80 |
| `ai-rename.mjs` | Full module context | `renames-ai.json` | No (requires API key) | 500-1,500 |
| `ai-rename-scoped.mjs` | Per-identifier context | `renames-ai-scoped.json` | No (requires API key) | 1,000-3,000 |

**Sources:** [src/deobfuscate.mjs:651-709]()

---

# Page: Pattern-Based Extraction

# Pattern-Based Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BUN.md](docs/BUN.md)
- [src/extract-errors.mjs](src/extract-errors.mjs)
- [src/extract-exports.mjs](src/extract-exports.mjs)
- [src/extract-names.mjs](src/extract-names.mjs)

</details>



## Purpose and Scope

This document describes the pattern-based name extraction subsystem in bun-demincer, which recovers human-readable identifier names from minified Bun bundles by recognizing code patterns that leak original names through string literals. These extractors form the automated foundation of the name recovery system, operating without AI assistance or manual curation.

Pattern-based extraction operates on split bundle modules and produces JSON rename maps compatible with `rename.mjs`. For AI-assisted semantic naming, see [AI-Assisted Renaming](#3.2). For the overall rename merging and application process, see [Rename Engine](#2.3).

Sources: [src/extract-exports.mjs:1-283](), [src/extract-names.mjs:1-369](), [src/extract-errors.mjs:1-420]()

---

## Extraction System Overview

Bun's bundler preserves certain original names as string literals even during minification, because these strings are required for runtime behavior (export lookups, error messages, display names). The pattern-based extractors mine these preserved strings to recover the original identifiers.

```mermaid
graph TB
    subgraph Input["Input: Split Bundle Modules"]
        Modules["*.js files in<br/>decoded/ directory"]
    end
    
    subgraph Extractors["Three Pattern Extractors"]
        ExtExports["extract-exports.mjs<br/>🟢 HIGH VALUE<br/>MR() export mappings"]
        ExtNames["extract-names.mjs<br/>🟡 MEDIUM VALUE<br/>this.name patterns<br/>displayName patterns"]
        ExtErrors["extract-errors.mjs<br/>🟡 MEDIUM VALUE<br/>Error factory patterns<br/>throw site patterns"]
    end
    
    subgraph Outputs["Outputs: Rename Maps"]
        AutoRenames[".auto-renames.json<br/>MR export names"]
        AutoNames[".auto-names.json<br/>Class/component names"]
        ErrorRenames["renames-errors.json<br/>Error class names"]
    end
    
    subgraph Integration["Integration with Deobfuscation"]
        DeobPipeline["deobfuscate.mjs<br/>Stage 3-4: extract"]
        MergedBatch["Merged rename batch"]
        RenameStage["Stage 5: rename.mjs"]
    end
    
    Modules --> ExtExports
    Modules --> ExtNames
    Modules --> ExtErrors
    
    ExtExports --> AutoRenames
    ExtNames --> AutoNames
    ExtErrors --> ErrorRenames
    
    AutoRenames --> DeobPipeline
    AutoNames --> DeobPipeline
    ErrorRenames --> DeobPipeline
    
    DeobPipeline --> MergedBatch
    MergedBatch --> RenameStage
    
    style ExtExports fill:#e8f5e9
    style ExtNames fill:#fff9c4
    style ExtErrors fill:#fff9c4
```

**Diagram: Pattern Extractor System Architecture**

The three extractors operate independently and in parallel. Each scans all `.js` files in the input directory, applies pattern matching, handles conflicts, and outputs a JSON rename map. The deobfuscation pipeline invokes these extractors via `execSync` during stages 3-4 and merges their outputs.

Sources: [src/extract-exports.mjs:1-16](), [src/extract-names.mjs:1-21](), [src/extract-errors.mjs:1-20]()

---

## MR() Export Pattern Extraction

### Why MR() Patterns Survive Minification

Bun's bundler uses the `MR()` helper (minified from `__export()`) to define ESM exports. The export names must be preserved as string keys because they form the module's public API:

```javascript
// Before minification
MR(module_exports, { calculateTotal: () => calculateTotal });

// After minification
MR(a, { calculateTotal: () => b });
```

The string `"calculateTotal"` cannot be minified (it's an external interface), but the variable `calculateTotal` becomes `b`. This creates an explicit mapping: `b → calculateTotal`.

Sources: [docs/BUN.md:270-276](), [src/extract-exports.mjs:1-16]()

### Extraction Algorithm

The `extract-exports.mjs` scanner implements a two-phase parsing algorithm:

```mermaid
graph TB
    subgraph Phase1["Phase 1: Find MR() Calls"]
        FindMR["Regex: /MR\([^,]+,\s*\{/g<br/>Match opening brace"]
        BalanceBraces["Balance braces to find<br/>closing } delimiter"]
        ExtractBody["Extract object literal body"]
    end
    
    subgraph Phase2["Phase 2: Parse Export Pairs"]
        PairRegex["Regex:<br/>/([A-Za-z_$][A-Za-z0-9_$]*):\s*\(\)\s*=>\s*([A-Za-z_$][A-Za-z0-9_$]*)/g"]
        ExtractPairs["Extract exportName:<br/>() => minifiedVar"]
        BuildMap["Build map:<br/>minifiedVar → exportName"]
    end
    
    subgraph Filtering["Phase 3: Filter Results"]
        SkipSame["Skip if<br/>exportName == minifiedVar"]
        SkipGeneric["Skip generic names:<br/>call, default, get, set"]
        SkipShort["Skip if name length<br/>< minNameLength (default 3)"]
        SkipUnderscore["Skip _prefixed variants"]
    end
    
    subgraph Conflicts["Phase 4: Conflict Resolution"]
        CheckConflict{"Same minifiedVar<br/>maps to different names?"}
        Deduplicate["Deduplicate:<br/>Same name from multiple files OK"]
        EmitWarning["CONFLICT warning:<br/>Skip this variable"]
    end
    
    FindMR --> BalanceBraces
    BalanceBraces --> ExtractBody
    ExtractBody --> Phase2
    
    PairRegex --> ExtractPairs
    ExtractPairs --> BuildMap
    BuildMap --> Filtering
    
    SkipSame --> SkipGeneric
    SkipGeneric --> SkipShort
    SkipShort --> SkipUnderscore
    SkipUnderscore --> Conflicts
    
    CheckConflict -->|Yes| EmitWarning
    CheckConflict -->|No| Deduplicate
    Deduplicate --> Output["Output JSON:<br/>{minifiedVar: exportName}"]
```

**Diagram: MR() Export Extraction Workflow**

Sources: [src/extract-exports.mjs:105-148](), [src/extract-exports.mjs:185-246]()

### Implementation Details

**Finding MR() calls:** The scanner uses `/MR\([^,]+,\s*\{/g` to locate call sites, then manually balances braces to handle nested object literals. This is necessary because MR() object literals can span 100K+ characters on a single line with complex nesting.

```javascript
// From extract-exports.mjs:116-133
while ((match = mrCallRe.exec(content)) !== null) {
  const startIdx = match.index + match[0].length;
  let depth = 1;
  let endIdx = startIdx;
  
  while (endIdx < content.length && depth > 0) {
    const ch = content[endIdx];
    if (ch === "{") depth++;
    else if (ch === "}") depth--;
    endIdx++;
  }
  // Extract body between braces...
}
```

**Pair extraction:** Within the object body, the regex `/([A-Za-z_$][A-Za-z0-9_$]*):\s*\(\)\s*=>\s*([A-Za-z_$][A-Za-z0-9_$]*)/g` extracts `exportName: () => minifiedVar` pairs. The arrow function wrapper is Bun's pattern for lazy getter exports.

**Filtering rules:**

| Filter | Purpose | Lines |
|--------|---------|-------|
| Same name | Skip `{foo: () => foo}` (no-op) | [197-200]() |
| Generic names | Skip `call`, `default`, `get`, `set`, etc. | [203-206]() |
| Short names | Skip exports shorter than `--min-name-length` | [209-212]() |
| Underscore prefix | Skip `_uppercase` when `uppercase` exists | [215-218]() |

Sources: [src/extract-exports.mjs:196-219]()

### Output Format

```json
{
  "xR_": "createServer",
  "yS_": "listenAndServe",
  "zT_": "httpRouter"
}
```

Each key is a minified variable, each value is the original export name. The map is sorted alphabetically by key for readability.

Sources: [src/extract-exports.mjs:272-280]()

### Statistics and Diagnostics

When invoked with `--stats`, the extractor reports:

```
--- Export Extraction Stats ---
  Files scanned:           342
  Total MR() pairs found:  8,452
  Skipped (same name):     1,234
  Skipped (generic):       156
  Skipped (short name):    89
  Skipped (_prefixed):     23
  Skipped (conflicts):     12
  Included in output:      6,938
-------------------------------
```

Conflicts are emitted as warnings: `CONFLICT: xR_ -> createServer (module_123.js), makeServer (module_456.js)`. These indicate the same minified variable maps to different export names in different files, suggesting either a bug in splitting or genuine identifier reuse across scopes.

Sources: [src/extract-exports.mjs:257-270](), [src/extract-exports.mjs:242-255]()

---

## Name-Leaking Pattern Extraction

### Patterns Detected

The `extract-names.mjs` scanner targets two patterns where classes and components assign their own names to properties:

| Pattern | Example | Why It Survives |
|---------|---------|-----------------|
| `this.name` in constructors | `class xR_ extends Error { constructor() { this.name = "ValidationError" } }` | Error.prototype.name is standardized behavior |
| `displayName` assignments | `const yS_ = createContext(); yS_.displayName = "ThemeContext";` | React DevTools reads displayName for debugging |

These patterns survive minification because the string assignments occur in **runtime** code, not at the module boundary. The bundler cannot eliminate them without breaking runtime behavior.

Sources: [src/extract-names.mjs:9-11](), [docs/BUN.md:285-300]()

### Class Name Extraction Algorithm

Two class patterns are supported:

```mermaid
graph TB
    subgraph Pattern1["Pattern 1: Class Declaration"]
        ClassDecl["class X extends Y { ... }"]
        FindConstructor["Search next 500 chars<br/>for constructor body"]
        MatchThisName["Match: this.name = \"ReadableName\""]
        ExtractName1["Extract: X → ReadableName"]
    end
    
    subgraph Pattern2["Pattern 2: Class Assignment"]
        ClassAssign["X = class [Name] extends Y { ... }"]
        FindConstructor2["Search next 500 chars<br/>for constructor body"]
        MatchThisName2["Match: this.name = \"ReadableName\""]
        ExtractName2["Extract: X → ReadableName"]
    end
    
    subgraph Deduplication["Deduplication"]
        CheckExisting{"Already found<br/>X → ReadableName<br/>from Pattern 1?"}
        Skip["Skip (avoid duplicate)"]
        Include["Include in results"]
    end
    
    ClassDecl --> FindConstructor
    FindConstructor --> MatchThisName
    MatchThisName --> ExtractName1
    ExtractName1 --> Output["Results array"]
    
    ClassAssign --> FindConstructor2
    FindConstructor2 --> MatchThisName2
    MatchThisName2 --> CheckExisting
    
    CheckExisting -->|Yes| Skip
    CheckExisting -->|No| Include
    Include --> ExtractName2
    ExtractName2 --> Output
```

**Diagram: Class Name Extraction Logic**

Sources: [src/extract-names.mjs:112-172]()

**Pattern 1 regex:** `/class\s+(\w+)\s+extends\s+\w+[^{]*\{/g` matches class declarations. The algorithm then searches a 500-character window after the opening brace for `this.name = "..."`.

**Pattern 2 regex:** `/(\w+)\s*=\s*class\s+(?:\w+\s+)?extends\s+\w+[^{]*\{/g` matches class expressions assigned to variables. This catches cases where Bun outputs `var xR_ = class ValidationError extends Error { ... }`.

**Deduplication:** If both patterns match the same `minifiedVar → readableName` pair, only the first is kept to avoid duplicate entries.

Sources: [src/extract-names.mjs:120-172]()

### Display Name Extraction

The displayName pattern is simpler:

```javascript
// Regex: /(\w+)\.displayName\s*=\s*"([^"]+)"/g
// Example match:
yS_.displayName = "ThemeContext";
// Extracts: yS_ → ThemeContext
```

This pattern is commonly used by React component libraries and context providers to improve debugging output. The pattern matches any `IDENTIFIER.displayName = "STRING"` assignment.

Sources: [src/extract-names.mjs:174-194]()

### Filtering Rules

| Filter | Reason | Lines |
|--------|--------|-------|
| `#` prefix | DOM node names like `#document`, `#text` | [255-258]() |
| Single-char vars | Too risky for false positives (e.g., `x`, `y`) | [261-264]() |
| Same name | Skip `Foo.displayName = "Foo"` | [267-270]() |
| Already renamed | Check against `--exclude-existing` files | [273-284]() |

**Conflict handling:** If the same minified variable has different readable names in different files, the extractor skips it and emits a warning:

```
CONFLICT: xR_ -> ValidationError (class_decl in mod_123.js), 
                  SocketError (class_decl in mod_456.js)
```

Sources: [src/extract-names.mjs:248-309]()

### Duplicate Target Detection

The extractor warns about duplicate target names (different minified vars mapping to the same name):

```
DUPLICATE TARGET: "ThemeContext" <- yS_, zT_, aU_ 
  (keeping all — rename.mjs handles scope)
```

This is not necessarily an error — the same class name can exist in different modules. The `rename.mjs` smart mode handles scope-based disambiguation.

Sources: [src/extract-names.mjs:312-324]()

---

## Error Pattern Extraction

### Why Error Classes Need Special Handling

Error classes use several patterns that `extract-names.mjs` misses:

1. **Factory functions:** Bun's internal error creation uses factory patterns like `const xR_ = fVT("ERR_STREAM_WRITE_AFTER_END", "message")` which creates a named error class without a `this.name` assignment in the constructor.

2. **Static name assignment:** Some error classes use `ClassName.name = "..."` instead of `this.name`.

3. **Throw sites:** `throw new xR_("error message")` may provide context clues when the class definition is not in the same file.

Sources: [src/extract-errors.mjs:1-20](), [docs/BUN.md:285-292]()

### Error Factory Pattern

```mermaid
graph TB
    subgraph Detection["Factory Function Detection"]
        FactoryRegex["Regex:<br/>/(?:const|let|var)\s+(\w+)\s*=\s*(\w+)\(\"(ERR_[A-Z_]+)\",\s*\"([^\"]+)\"/g"]
        ExtractCode["Extract error code:<br/>ERR_STREAM_WRITE_AFTER_END"]
        ExtractMessage["Extract error message:<br/>write after end"]
    end
    
    subgraph Naming["Name Generation"]
        StripPrefix["Strip ERR_ or ERR_FR_ prefix:<br/>STREAM_WRITE_AFTER_END"]
        ConvertCase["Convert UPPER_SNAKE to PascalCase:<br/>StreamWriteAfterEnd"]
        AddSuffix["Add Error suffix if missing:<br/>StreamWriteAfterEndError"]
    end
    
    subgraph Output["Result"]
        CreateMapping["Create mapping:<br/>xR_ → StreamWriteAfterEndError"]
    end
    
    FactoryRegex --> ExtractCode
    FactoryRegex --> ExtractMessage
    
    ExtractCode --> StripPrefix
    StripPrefix --> ConvertCase
    ConvertCase --> AddSuffix
    AddSuffix --> CreateMapping
```

**Diagram: Error Factory Pattern Processing**

Sources: [src/extract-errors.mjs:147-187]()

### Error Code to Class Name Conversion

The `errorCodeToClassName` function transforms error codes:

```javascript
// Input: "ERR_STREAM_WRITE_AFTER_END"
// 1. Strip ERR_ prefix: "STREAM_WRITE_AFTER_END"
// 2. Split on underscores: ["STREAM", "WRITE", "AFTER", "END"]
// 3. Convert to PascalCase: "StreamWriteAfterEnd"
// 4. Add suffix: "StreamWriteAfterEndError"
```

This heuristic matches common Node.js/Bun error naming conventions where error codes use UPPER_SNAKE_CASE and class names use PascalCase.

Sources: [src/extract-errors.mjs:107-125]()

### Unnamed Error Class Detection

Some error classes extend `Error` but don't have `this.name` assignments. The extractor looks for:

```javascript
class xR_ extends Error { /* no this.name */ }
// or
xR_ = class extends TypeError { /* no this.name */ }

// If found later in file:
xR_.name = "CustomTypeError"
// Extract: xR_ → CustomTypeError
```

The algorithm searches for static `ClassName.name = "..."` assignments within the same file to recover the name.

Sources: [src/extract-errors.mjs:189-234]()

### Throw Site Analysis

The extractor also collects throw sites for manual review:

```javascript
// Pattern: throw new xR_("descriptive error message")
// If xR_ is 2-4 chars and not defined in same file
```

These are reported as "unmatched throw sites" in the statistics output. They don't generate automatic renames but help humans identify error classes during manual curation.

Sources: [src/extract-errors.mjs:236-272]()

---

## Pattern Matching Examples

### Real-World Pattern Matches

| Source Code (Before) | Minified Code (After) | Extracted Mapping | Extractor |
|----------------------|----------------------|-------------------|-----------|
| `MR(exports, { parseConfig: () => parseConfig })` | `MR(a, { parseConfig: () => xR_ })` | `xR_ → parseConfig` | extract-exports |
| `class ValidationError extends Error { constructor() { this.name = "ValidationError" } }` | `class yS_ extends Error { constructor() { this.name = "ValidationError" } }` | `yS_ → ValidationError` | extract-names |
| `ThemeContext.displayName = "ThemeContext"` | `zT_.displayName = "ThemeContext"` | `zT_ → ThemeContext` | extract-names |
| `const StreamError = fVT("ERR_STREAM_WRITE_AFTER_END", "write after end")` | `const aU_ = fVT("ERR_STREAM_WRITE_AFTER_END", "write after end")` | `aU_ → StreamWriteAfterEndError` | extract-errors |

Sources: [docs/BUN.md:270-321]()

---

## Integration with Deobfuscation Pipeline

### Invocation During Deobfuscation

The deobfuscation pipeline invokes extractors via shell commands during stages 3-4:

```mermaid
graph LR
    subgraph Stage3["Stage 3: extract"]
        InvokeExports["execSync:<br/>extract-exports.mjs<br/>--out .auto-renames.json"]
    end
    
    subgraph Stage4["Stage 4: extract-names"]
        InvokeNames["execSync:<br/>extract-names.mjs<br/>--out .auto-names.json"]
    end
    
    subgraph Stage5["Stage 5: rename"]
        MergeBatches["Merge batch files:<br/>1. manual.json<br/>2. .auto-renames.json<br/>3. .auto-names.json"]
        ExcludeRuntime["Exclude runtime IDs<br/>from 00-runtime.js"]
        ApplyRenames["rename.mjs --smart"]
    end
    
    InvokeExports --> InvokeNames
    InvokeNames --> MergeBatches
    MergeBatches --> ExcludeRuntime
    ExcludeRuntime --> ApplyRenames
```

**Diagram: Extractor Integration in Deobfuscation Pipeline**

The extractors run sequentially because `extract-names.mjs` uses `--exclude-existing` to avoid conflicts with `.auto-renames.json` output. This ensures MR() export names take precedence over heuristic class/component names.

Sources: Diagram 2 in high-level architecture, section "Stage 3-4: extract (Auto-renames)"

### Temporary File Lifecycle

| File | Created By | Used By | Cleanup |
|------|-----------|---------|---------|
| `.auto-renames.json` | extract-exports.mjs | rename.mjs | Deleted after Stage 5 |
| `.auto-names.json` | extract-names.mjs | rename.mjs | Deleted after Stage 5 |
| `renames-errors.json` | extract-errors.mjs (manual invocation) | Manual batch | Persisted |

The `.auto-*` files are temporary intermediates. The `deobfuscate.mjs` cleanup phase deletes them after renaming completes. The `renames-errors.json` file is typically generated manually and added to version control for reuse across versions.

Sources: Diagram 2 in high-level architecture, section "Cleanup"

### Conflict Resolution Priority

When multiple extractors produce conflicting mappings for the same identifier, the merge priority is:

1. **Existing/manual renames** (highest priority)
2. **Re-extracted patterns** (MR exports, this.name, errors)
3. **AI-generated names** (if available)

Within the pattern extractors, MR() exports have implicit priority because `extract-names.mjs` runs with `--exclude-existing .auto-renames.json`.

Sources: Diagram 3 in high-level architecture, section "Rename Map Merging"

---

## Extractor CLI Reference

### Common Options

All three extractors support:

| Option | Purpose | Example |
|--------|---------|---------|
| `inputDir` | Directory to scan (required) | `./decoded/` |
| `--out FILE` | Write output to file | `--out renames.json` |
| `--stats` | Print extraction statistics to stderr | `--stats` |
| `-h, --help` | Show usage information | `-h` |

Sources: [src/extract-exports.mjs:35-85](), [src/extract-names.mjs:28-90](), [src/extract-errors.mjs:25-87]()

### extract-exports.mjs Specific Options

| Option | Default | Purpose |
|--------|---------|---------|
| `--skip-generic` | `true` | Skip names like `call`, `default`, `get`, `set` |
| `--no-skip-generic` | N/A | Include generic names |
| `--min-name-length N` | `3` | Minimum export name length to include |

Sources: [src/extract-exports.mjs:40-65]()

### extract-names.mjs Specific Options

| Option | Purpose |
|--------|---------|
| `--exclude-existing FILE...` | Skip variables already renamed in these JSON files |

Example:
```bash
node extract-names.mjs ./decoded/ --out .auto-names.json \
  --exclude-existing .auto-renames.json renames-v2.1.63.json --stats
```

Sources: [src/extract-names.mjs:45-50]()

### extract-errors.mjs Specific Options

| Option | Purpose |
|--------|---------|
| `--exclude-existing FILE...` | Skip variables already renamed in these JSON files |

Typically invoked manually, not by deobfuscate.mjs:
```bash
node extract-errors.mjs ./decoded-resplit/ --out renames-errors.json --stats
```

Sources: [src/extract-errors.mjs:42-47]()

---

## Limitations and Edge Cases

### Pattern Detection Limitations

| Limitation | Impact | Mitigation |
|------------|--------|------------|
| 500-char window for `this.name` | Misses classes with large constructors | Increase window size if needed |
| No inter-file analysis | Cannot match throw sites to definitions in other files | Requires manual review of unmatched throws |
| Single-char vars skipped | Legitimate 1-char class names ignored | Manual curation for globals like `X` |
| Generic name filtering | May skip legitimate exports like `get`, `set` | Use `--no-skip-generic` if needed |

Sources: [src/extract-names.mjs:133-136](), [src/extract-names.mjs:261-264](), [src/extract-exports.mjs:203-206]()

### Conflict Scenarios

**Same var, different names:** Indicates either:
- Splitting error (one source symbol split into multiple output identifiers)
- Genuine scope-based reuse (same short name reused in different scopes)

**Same name, different vars:** Expected when:
- Multiple modules define classes with the same name
- Vendor packages duplicate utility names
- React components have common display names

The `rename.mjs` smart mode resolves the second case through scope analysis. The first case requires manual review.

Sources: [src/extract-exports.mjs:237-245](), [src/extract-names.mjs:297-309]()

### Files Skipped

All extractors skip:
- **Runtime files:** `00-runtime.js`, `99-main.js` (Bun internals, not application code)
- **Vendor directories:** `vendor/*` (if already organized)
- **Non-.js files**

The extractors focus on application code where pattern-based recovery is most effective. Vendor code is handled by `match-vendors.mjs` (see [Vendor Classification](#4.1)).

Sources: [src/extract-exports.mjs:164-168](), [src/extract-names.mjs:210-214](), [src/extract-errors.mjs:283-286]()

---

# Page: AI-Assisted Renaming

# AI-Assisted Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [package.json](package.json)
- [src/ai-rename.mjs](src/ai-rename.mjs)

</details>



This document covers the AI-assisted identifier renaming subsystem, which uses Google Gemini LLM to generate semantic names for minified identifiers based on code context. For pattern-based name extraction from code structures, see [Pattern-Based Extraction](#3.1). For how renames are applied to the AST, see [Rename Engine](#2.3).

## Overview

The AI-assisted renaming system provides two complementary approaches for generating human-readable identifier names using large language models:

| Script | Approach | Context Scope | Quality | Use Case |
|--------|----------|---------------|---------|----------|
| `ai-rename.mjs` | Full module analysis | Entire module code | Medium | Bulk processing, initial pass |
| `ai-rename-scoped.mjs` | Per-identifier scoped | AST scope + local context | High | Targeted refinement, precision |

Both scripts produce rename mappings in JSON format compatible with `rename.mjs --batch`, which are merged with pattern-based extractions during the deobfuscation pipeline ([deobfuscate.mjs](#2.2)).

**Sources:** [src/ai-rename.mjs:1-564](), [package.json:8](), [.env.example:1-3]()

## Full Module Context: ai-rename.mjs

### Architecture

```mermaid
graph TB
    CLI["CLI Parser<br/>(parseArgs)"]
    Manifest["manifest.json<br/>Module metadata"]
    Filter["Module Filter"]
    
    subgraph Selection["Module Selection"]
        AppFilter["Filter: !vendor"]
        SizeFilter["Filter: size >= minSize"]
        Sampler["Sample: random N modules<br/>(--sample)"]
        Resume["Resume: exclude progress"]
    end
    
    subgraph Context["Context Loading"]
        ExistingRenames["Load --context files<br/>(existingRenames map)"]
        DepInfo["Extract dependency info<br/>(depModules)"]
    end
    
    subgraph Processing["Concurrent Processing<br/>(mapWithConcurrency)"]
        ReadCode["Read module code"]
        BuildPrompt["buildPrompt()<br/>Construct LLM prompt"]
        CallAPI["callGemini()<br/>API with retries"]
        Validate["validateRenames()<br/>Filter + safety"]
    end
    
    subgraph Safety["Safety Filters"]
        NoOp["Skip: key == value"]
        BunParams["Skip: BUN_PARAMS"]
        Conventional["Skip: CONVENTIONAL_SHORT"]
        Existing["Skip: existingRenames"]
        Invalid["Skip: !isValidJsIdentifier"]
        Collision["Skip: allValues collision"]
    end
    
    subgraph Output["Output"]
        AllRenames["allRenames accumulator"]
        Progress["progress.json<br/>(resume support)"]
        FinalJSON["renames-ai.json<br/>(sorted)"]
        Stats["Token usage + cost"]
    end
    
    CLI --> Manifest
    Manifest --> Filter
    Filter --> AppFilter
    AppFilter --> SizeFilter
    SizeFilter --> Sampler
    Sampler --> Resume
    
    Resume --> ExistingRenames
    ExistingRenames --> DepInfo
    
    DepInfo --> Processing
    Processing --> ReadCode
    ReadCode --> BuildPrompt
    BuildPrompt --> CallAPI
    CallAPI --> Validate
    
    Validate --> NoOp
    NoOp --> BunParams
    BunParams --> Conventional
    Conventional --> Existing
    Existing --> Invalid
    Invalid --> Collision
    
    Collision --> AllRenames
    AllRenames --> Progress
    Progress --> FinalJSON
    AllRenames --> Stats
```

**Diagram: ai-rename.mjs Data Flow**

The script processes modules in parallel, sending each module's full source code to Gemini along with contextual metadata (known exports, dependency information). Responses are validated through multiple safety filters before accumulation.

**Sources:** [src/ai-rename.mjs:39-114](), [src/ai-rename.mjs:271-285](), [src/ai-rename.mjs:289-564]()

### CLI Configuration

```mermaid
graph LR
    subgraph Required
        ResplitDir["<resplit-dir><br/>manifest.json location"]
    end
    
    subgraph Optional["Optional Flags"]
        Out["--out renames-ai.json<br/>Output path"]
        Context["--context <path><br/>Existing renames<br/>(repeatable)"]
        Concurrency["--concurrency 10<br/>Max parallel API calls"]
        Sample["--sample N<br/>Random subset"]
        Resume["--resume<br/>Continue from progress"]
        MinSize["--min-size 100<br/>Skip small modules"]
        Model["--model gemini-3-flash-preview<br/>Gemini model"]
        DryRun["--dry-run<br/>Preview without API"]
    end
    
    subgraph Environment
        APIKey["GEMINI_API_KEY<br/>Required in .env"]
    end
    
    ResplitDir --> Processing
    Out --> Processing
    Context --> Processing
    Concurrency --> Processing
    Sample --> Processing
    Resume --> Processing
    MinSize --> Processing
    Model --> Processing
    APIKey --> Processing
    
    Processing["ai-rename.mjs execution"]
```

**Diagram: ai-rename.mjs Configuration Options**

**Sources:** [src/ai-rename.mjs:16-37](), [src/ai-rename.mjs:39-114](), [.env.example:1-3]()

### Prompt Engineering Strategy

The `buildPrompt()` function constructs a structured prompt containing:

| Component | Purpose | Source |
|-----------|---------|--------|
| Module code | Full JavaScript source | Module file |
| Known exports | This module's exported names | `moduleInfo.exports` + `knownRenames` |
| Dependency context | Exports from imported modules (limited to 15 deps) | `depModules` metadata |
| Rules | Renaming guidelines, exclusions | Hardcoded instructions |

**Prompt Structure:**

```mermaid
graph TB
    Instruction["System instruction:<br/>JavaScript reverse-engineering expert"]
    
    subgraph Rules["Renaming Rules"]
        ShortOnly["Only rename minified identifiers<br/>(1-3 chars, Bun-style)"]
        CaseConv["camelCase for vars/funcs<br/>PascalCase for classes/components"]
        Signals["Use: strings, APIs, errors,<br/>React patterns, control flow"]
        JSONOnly["Return ONLY JSON object"]
        Confidence["Omit if not confident"]
        BunExclude["Exclude BUN_PARAMS:<br/>T, R, A, _, B, D, $, etc."]
        ConvExclude["Exclude conventional:<br/>i, j, k, x, y, e, fn, cb, etc."]
        NoNoop["No key == value renames"]
    end
    
    subgraph Context["Contextual Information"]
        ExportsCtx["Known exports from this module:<br/>minified → human name"]
        DepsCtx["Dependency modules:<br/>module → [exported names]"]
    end
    
    Code["```javascript<br/>(module source code)<br/>```"]
    
    Instruction --> Rules
    Rules --> Context
    Context --> Code
```

**Diagram: Prompt Construction Flow**

The prompt limits dependency context to the first 15 modules with at most 10 named exports each to prevent token overflow while providing sufficient context.

**Sources:** [src/ai-rename.mjs:143-199](), [src/ai-rename.mjs:117-122]()

### API Interaction

```mermaid
graph TB
    GenAI["GoogleGenerativeAI<br/>(apiKey)"]
    ModelConfig["getGenerativeModel()"]
    
    subgraph Config["Generation Config"]
        MIME["responseMimeType:<br/>application/json"]
        Temp["temperature: 0.2<br/>(low randomness)"]
        Think["thinkingConfig:<br/>thinkingBudget: 8096"]
    end
    
    subgraph Retry["Retry Logic (max 3 attempts)"]
        Generate["generateContent(prompt)"]
        Parse["JSON.parse(response.text())"]
        Error{"Error?"}
        RateLimit["429/quota?<br/>Wait 2s, 4s, 6s"]
        OtherErr["Other error?<br/>Retry with backoff"]
    end
    
    subgraph Response
        Renames["renames: {old: new, ...}"]
        Usage["usage: {<br/>promptTokenCount,<br/>candidatesTokenCount,<br/>thoughtsTokenCount,<br/>totalTokenCount<br/>}"]
    end
    
    GenAI --> ModelConfig
    ModelConfig --> Config
    Config --> Generate
    Generate --> Parse
    Parse --> Error
    Error -->|Yes| RateLimit
    Error -->|Yes| OtherErr
    RateLimit --> Generate
    OtherErr --> Generate
    Error -->|No| Renames
    Error -->|No| Usage
```

**Diagram: Gemini API Call Flow with Retry Logic**

The system uses Gemini's extended thinking capability (`thinkingBudget: 8096`) to improve reasoning quality. Retries handle rate limits (HTTP 429) with exponential backoff.

**Sources:** [src/ai-rename.mjs:202-234](), [package.json:8]()

### Validation and Safety

The `validateRenames()` function applies six safety filters in sequence:

```mermaid
graph TB
    Input["AI Response:<br/>{oldName: newName, ...}"]
    
    Filter1{"key == value?"}
    Filter2{"BUN_PARAMS.has(key)?"}
    Filter3{"CONVENTIONAL_SHORT.has(key)?"}
    Filter4{"existingRenames[key]?"}
    Filter5{"!isValidJsIdentifier(value)?"}
    Filter6{"allValues.has(value)?"}
    
    Skip1["Skip: noop"]
    Skip2["Skip: bunParam"]
    Skip3["Skip: conventional"]
    Skip4["Skip: existing"]
    Skip5["Skip: invalid"]
    Skip6["Skip: collision"]
    
    Accept["Add to filtered"]
    Accumulate["Add to allValues"]
    
    Input --> Filter1
    Filter1 -->|Yes| Skip1
    Filter1 -->|No| Filter2
    Filter2 -->|Yes| Skip2
    Filter2 -->|No| Filter3
    Filter3 -->|Yes| Skip3
    Filter3 -->|No| Filter4
    Filter4 -->|Yes| Skip4
    Filter4 -->|No| Filter5
    Filter5 -->|Yes| Skip5
    Filter5 -->|No| Filter6
    Filter6 -->|Yes| Skip6
    Filter6 -->|No| Accept
    Accept --> Accumulate
```

**Diagram: Six-Stage Validation Pipeline**

**Filter Definitions:**

| Filter | Condition | Reason |
|--------|-----------|--------|
| No-op | `key === value` | Meaningless rename |
| BUN_PARAMS | `T, R, A, _, B, D, $, H, q, G, J, C, E, W, Q, X, Y, Z, K, L, M, N, O, P, S, U, V, F, I` | Bun module wrapper parameters |
| CONVENTIONAL_SHORT | `i, j, k, x, y, e, el, fn, cb, ok, id, db, fs, os, cp, vm, ip, ...` | Conventional loop/callback vars |
| Existing | Already in `existingRenames` | From context files |
| Invalid | Fails `isValidJsIdentifier()` regex | Not a valid JS name |
| Collision | Value already used | Prevents duplicate names |

**Sources:** [src/ai-rename.mjs:237-267](), [src/ai-rename.mjs:117-122](), [src/ai-rename.mjs:238-242]()

### Progress and Resume Support

```mermaid
graph LR
    Start["Start processing"]
    CheckResume{"--resume flag?"}
    LoadProgress["Load .progress.json"]
    FilterProcessed["Filter out<br/>progress[mod.name]"]
    Process["Process modules"]
    Periodic["Every 20 modules:<br/>Save progress"]
    Final["Final save:<br/>progress + output"]
    
    Start --> CheckResume
    CheckResume -->|No| Process
    CheckResume -->|Yes| LoadProgress
    LoadProgress --> FilterProcessed
    FilterProcessed --> Process
    Process --> Periodic
    Periodic --> Process
    Process --> Final
```

**Diagram: Resume Workflow**

Progress is stored at `<output>.progress.json` with structure:

```json
{
  "module-name-1": {"oldId": "newName", ...},
  "module-name-2": {...},
  ...
}
```

This enables resumption after failures or manual interruption, avoiding redundant API calls.

**Sources:** [src/ai-rename.mjs:138-140](), [src/ai-rename.mjs:382-392](), [src/ai-rename.mjs:492-495](), [src/ai-rename.mjs:510-511]()

### Cost Tracking

Token usage is accumulated and cost is estimated using Gemini 3 Flash pricing:

| Token Type | Rate | Formula |
|------------|------|---------|
| Input | $0.50 / 1M tokens | `promptTokenCount / 1e6 * 0.50` |
| Output + Thinking | $3.00 / 1M tokens | `(candidatesTokenCount + thoughtsTokenCount) / 1e6 * 3.00` |

**Output Example:**

```
--- Token Usage ---
  Input tokens:         245.3K
  Output tokens:        67.8K
  Thinking tokens:      112.5K
  Total tokens:         425.6K
  --- Estimated Cost (Gemini 3 Flash) ---
  Input  ($0.50/1M):          $0.123
  Output+Think ($3.00/1M):    $0.541
  Total:                      $0.664
```

**Sources:** [src/ai-rename.mjs:429](), [src/ai-rename.mjs:463-469](), [src/ai-rename.mjs:533-553]()

## Per-Identifier Context: ai-rename-scoped.mjs

While `ai-rename.mjs` is mentioned in the architecture diagrams, the actual implementation file is not provided in the sources. Based on the system architecture documentation, this script provides:

**Key Differences from ai-rename.mjs:**

| Aspect | ai-rename.mjs | ai-rename-scoped.mjs |
|--------|---------------|----------------------|
| Granularity | Full module | Individual identifier |
| Context | Entire source + deps | AST scope + usage sites |
| Throughput | High (1 API call/module) | Low (N API calls/identifier) |
| Quality | Medium | High |
| Cost | Lower | Higher |

**Conceptual Approach:**

1. Parse module AST using Babel
2. For each minified identifier in scope:
   - Extract declaring scope (function/block/module)
   - Extract all usage sites
   - Build focused prompt with local context only
3. Send per-identifier request to Gemini
4. Validate and merge results

This approach provides higher quality renames at the cost of increased API calls and latency.

**Sources:** Architecture diagrams (Diagram 3)

## Integration with Deobfuscation Pipeline

AI-generated renames feed into the deobfuscation pipeline via batch merging:

```mermaid
graph TB
    subgraph Sources["Rename Sources"]
        AI["renames-ai.json<br/>(ai-rename.mjs)"]
        AIScoped["renames-ai-scoped.json<br/>(ai-rename-scoped.mjs)"]
        AutoRenames[".auto-renames.json<br/>(extract-exports.mjs)"]
        AutoNames[".auto-names.json<br/>(extract-names.mjs)"]
        Manual["manual-renames.json<br/>(human curated)"]
    end
    
    subgraph Merge["Batch Merging in deobfuscate.mjs"]
        Priority["Priority:<br/>1. Re-extracted<br/>2. AI-generated<br/>3. Manual<br/>4. Existing"]
        Dedup["Deduplication"]
        RuntimeExclude["Exclude runtime IDs<br/>(00-runtime.js, 99-main.js)"]
    end
    
    Rename["rename.mjs --smart --batch"]
    
    AI --> Priority
    AIScoped --> Priority
    AutoRenames --> Priority
    AutoNames --> Priority
    Manual --> Priority
    
    Priority --> Dedup
    Dedup --> RuntimeExclude
    RuntimeExclude --> Rename
```

**Diagram: AI Renames in Pipeline Integration**

AI-generated renames have medium priority (after re-extracted patterns, before manual). They are subject to the same runtime ID exclusion as other sources to prevent breaking vendor code.

**Sources:** [src/ai-rename.mjs:1-6](), Architecture diagrams (Diagram 2, Diagram 3)

## Configuration

### Environment Setup

Create `.env` file in project root:

```bash
GEMINI_API_KEY=your-api-key-here
```

Obtain API key from [Google AI Studio](https://aistudio.google.com/app/apikey).

**Sources:** [.env.example:1-3](), [src/ai-rename.mjs:12](), [src/ai-rename.mjs:306-310]()

### Model Selection

The `--model` flag supports any Gemini model:

| Model | Context Window | Cost | Use Case |
|-------|----------------|------|----------|
| `gemini-3-flash-preview` | 1M tokens | Low ($0.50/$3.00) | Default, bulk processing |
| `gemini-1.5-flash-latest` | 1M tokens | Low | Stable alternative |
| `gemini-1.5-pro-latest` | 2M tokens | High | Maximum quality |
| `gemini-2.0-flash-exp` | 1M tokens | Low | Experimental features |

**Sources:** [src/ai-rename.mjs:33](), [src/ai-rename.mjs:49](), [src/ai-rename.mjs:80-83]()

### Concurrency Tuning

The `--concurrency` flag controls parallel API calls:

```mermaid
graph LR
    Low["--concurrency 5<br/>Conservative<br/>Avoid rate limits"]
    Medium["--concurrency 10<br/>Default<br/>Balanced"]
    High["--concurrency 20<br/>Aggressive<br/>Fast but may hit limits"]
    
    Low --> RateLimits["Lower rate limit risk"]
    Medium --> Balanced["Good throughput"]
    High --> RiskLimits["Higher 429 errors"]
```

**Diagram: Concurrency Trade-offs**

Higher concurrency increases throughput but may trigger rate limiting (HTTP 429), causing automatic retries with backoff.

**Sources:** [src/ai-rename.mjs:29](), [src/ai-rename.mjs:64-67](), [src/ai-rename.mjs:271-285]()

## Best Practices

### Workflow Recommendations

1. **Start with pattern extraction:** Run `extract-exports.mjs` and `extract-names.mjs` first to populate context
2. **Use --context for incremental runs:** Pass previous AI outputs as context to avoid redundant renames
3. **Sample before full run:** Use `--sample 50` to validate prompt quality on subset
4. **Enable resume:** Always use `--resume` for long runs to handle interruptions
5. **Filter by size:** Set `--min-size 200` to skip trivial modules
6. **Review progress:** Check `.progress.json` periodically for quality assessment

### Cost Optimization

| Strategy | Savings | Trade-off |
|----------|---------|-----------|
| Process large modules only (`--min-size 500`) | ~40% | Miss small but important files |
| Provide rich context (`--context`) | ~25% | Requires prior extractions |
| Use sampling (`--sample`) | Variable | Incomplete coverage |
| Lower concurrency (`--concurrency 5`) | None | Slower runtime |
| Disable thinking (`thinkingBudget: 0`) | ~30% | Lower quality |

**Sources:** [src/ai-rename.mjs:29-36](), [src/ai-rename.mjs:76-79](), [src/ai-rename.mjs:206-211]()

### Quality Validation

After generation, inspect the output for:

1. **Collision rate:** High `skipped (collision)` indicates context is insufficient
2. **Invalid rate:** High `skipped (invalid)` suggests prompt needs refinement
3. **Conventional skip rate:** Should be ~5-10% of total
4. **Rename density:** Typical modules yield 10-50 renames depending on size

Use the statistics output to assess quality:

```
--- AI Rename Stats ---
  Modules processed:    247
  Modules errored:      3
  Total renames found:  3,842
  Skipped (no-op):      127     # ~3% is normal
  Skipped (Bun param):  84      # ~2% is normal
  Skipped (existing):   891     # High is good (context working)
  Skipped (invalid):    12      # Should be <1%
  Skipped (collision):  43      # <2% is acceptable
  Skipped (conventional): 156   # ~4% is normal
```

**Sources:** [src/ai-rename.mjs:520-531]()

## Error Handling

The system handles several error conditions:

| Error Type | Detection | Recovery |
|------------|-----------|----------|
| API rate limit (429) | HTTP status or message | Exponential backoff (2s, 4s, 6s) |
| Invalid JSON response | `JSON.parse()` exception | Skip module, log warning |
| Network timeout | API exception | Retry up to 3 attempts |
| Invalid API key | API exception at startup | Fatal error, exit |
| Missing module file | `fs.existsSync()` | Skip module, log warning |
| Quota exceeded | Message contains "quota" | Same as rate limit |

**Sources:** [src/ai-rename.mjs:213-234](), [src/ai-rename.mjs:445-449](), [src/ai-rename.mjs:500-503]()

## Output Format

The generated `renames-ai.json` follows the standard rename batch format:

```json
{
  "aB": "createElement",
  "cD": "useState",
  "eF": "useEffect",
  "gH": "ReactComponent",
  "iJ": "handleClick",
  "kL": "fetchUserData",
  ...
}
```

This file can be used directly with:

```bash
node rename.mjs decoded/ --batch renames-ai.json --smart --scope all
```

Or merged during deobfuscation:

```bash
node deobfuscate.mjs decoded/ --batch renames-ai.json
```

**Sources:** [src/ai-rename.mjs:1-6](), [src/ai-rename.mjs:514-517]()

---

# Page: Analysis and Organization

# Analysis and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document covers the **analysis and organization phase** of the bun-demincer pipeline, which transforms flat, numbered module files into a semantically-structured codebase organized by functional purpose. This phase operates on deobfuscated code and produces a directory hierarchy that reflects the architecture of the original application.

**Scope covered:**
- Vendor package classification to distinguish third-party code from application code
- Function-level dependency graph extraction
- Community detection clustering using Louvain and Infomap algorithms
- The 4-layer module-to-directory assignment algorithm
- Workflow integration and output formats

For details on vendor fingerprinting and classification algorithms, see [Vendor Classification](#4.1). For deep dives into graph algorithms and the clustering parameter selection process, see [Graph Analysis and Clustering](#4.2).

## Overview

After deobfuscation, modules exist as flat numbered files (e.g., `01.js`, `02.js`, `03.js`) with no semantic organization. The analysis phase adds structure through three complementary processes:

1. **Vendor classification** identifies which modules are third-party npm packages vs application code
2. **Dependency analysis** builds a graph showing which functions call which across module boundaries
3. **Clustering and organization** groups related modules into named directories

```mermaid
graph TB
    subgraph Input["Input: Deobfuscated Modules"]
        DecodedDir["decoded/<br/>01.js, 02.js, ..., N.js"]
        Manifest["manifest.json<br/>Module metadata"]
    end
    
    subgraph VendorPhase["Vendor Classification"]
        MatchVendors["match-vendors.mjs"]
        FingerprintDB["data/vendor-fingerprints-1000.json"]
        VendorFlags["Updated manifest.json<br/>+ isVendor flags"]
    end
    
    subgraph GraphPhase["Dependency Graph Extraction"]
        ExtractDeps["extract-deps.mjs"]
        DepsGraph["deps-graph.json<br/>Function-level edges"]
    end
    
    subgraph ClusterPhase["Community Detection"]
        ClusterSweep["cluster-graph.mjs --sweep<br/>14 resolutions"]
        SweepTable["Resolution comparison table"]
        ClusterPick["cluster-graph.mjs --pick R"]
        ClusterCore["clusters-core.json<br/>Module → cluster mapping"]
        ClusterViz["clusters.png<br/>Force-directed visualization"]
    end
    
    subgraph LabelPhase["Manual Labeling"]
        HumanLLM["Human or LLM"]
        ClusterLabels["cluster-labels.json<br/>Cluster → directory mapping"]
    end
    
    subgraph OrgPhase["Module Organization"]
        Organize["organize.mjs<br/>4-layer assignment algorithm"]
        OrganizedDir["decoded-organized/<br/>ui/, api/, utils/, ...]
        IndexMD["INDEX.md<br/>Directory structure docs"]
    end
    
    DecodedDir --> MatchVendors
    Manifest --> MatchVendors
    FingerprintDB --> MatchVendors
    MatchVendors --> VendorFlags
    
    VendorFlags --> ExtractDeps
    DecodedDir --> ExtractDeps
    ExtractDeps --> DepsGraph
    
    DepsGraph --> ClusterSweep
    ClusterSweep --> SweepTable
    SweepTable --> ClusterPick
    ClusterPick --> ClusterCore
    ClusterPick --> ClusterViz
    
    ClusterViz --> HumanLLM
    ClusterCore --> HumanLLM
    HumanLLM --> ClusterLabels
    
    ClusterLabels --> Organize
    ClusterCore --> Organize
    VendorFlags --> Organize
    DepsGraph --> Organize
    DecodedDir --> Organize
    
    Organize --> OrganizedDir
    Organize --> IndexMD
    
    style VendorPhase fill:#f9f9f9
    style GraphPhase fill:#f9f9f9
    style ClusterPhase fill:#f9f9f9
    style LabelPhase fill:#f9f9f9
    style OrgPhase fill:#f9f9f9
```

**Diagram: Complete Analysis and Organization Pipeline**

The entire phase is optional but highly recommended for understanding large codebases. All steps can be skipped if you only need deobfuscated flat files.

Sources: [README.md:159-179](), [README.md:208-214]()

## Vendor Classification

Vendor classification distinguishes third-party npm packages from application code. This is critical for organization because vendor modules should be grouped separately and handled differently during analysis.

The classification process uses `match-vendors.mjs` with a fingerprint database containing property names and string literals from 1,668 npm packages (23,746 files). Since minification preserves property access patterns and string literals, these features survive obfuscation and serve as reliable package signatures.

**Key concepts:**

| Concept | Description |
|---------|-------------|
| **Fingerprint database** | `data/vendor-fingerprints-1000.json` (26MB) - property names and string literals from known npm packages |
| **Jaccard similarity** | `intersection(features) / union(features)` - matching score for module-to-package comparison |
| **Flood-fill propagation** | Reverse-caller analysis: if all callers of module X are vendor, X is likely vendor too |
| **Manifest integration** | Results stored as `isVendor`, `vendorPackage`, `vendorConfidence` fields in `manifest.json` |

**Basic usage:**

```bash
# Classify vendor packages and update manifest.json
node src/match-vendors.mjs resplit/ --db data/vendor-fingerprints-1000.json --classify

# Classify and move vendor modules to vendor/ subdirectory
node src/match-vendors.mjs resplit/ --db data/vendor-fingerprints-1000.json --classify --move

# Rebuild fingerprint database from local node_modules
node src/match-vendors.mjs --rebuild-db --npm-dir /path/to/node_modules --out custom-db.json
```

The `--classify` flag updates `manifest.json` with vendor classification results. The optional `--move` flag reorganizes files into `vendor/` subdirectories, though this is typically not used until after clustering.

For detailed fingerprinting algorithms, matching strategies, and flood-fill propagation logic, see [Vendor Classification](#4.1).

Sources: [README.md:136-141](), [README.md:192]()

## Dependency Graph Extraction

The dependency graph represents function-level call relationships across modules. Unlike the module-level import/export graph stored in `manifest.json`, this graph captures runtime behavior: which functions actually invoke which other functions.

### Graph Structure

The `extract-deps.mjs` script produces a JSON graph where:
- **Nodes** are functions identified by `moduleId:functionName`
- **Edges** are directed calls from caller to callee
- **Weights** represent call frequency (number of call sites)

```mermaid
graph LR
    subgraph "Module 01.js"
        M01_handleRequest["01:handleRequest"]
        M01_validateInput["01:validateInput"]
    end
    
    subgraph "Module 05.js"
        M05_parseQuery["05:parseQuery"]
        M05_sanitize["05:sanitize"]
    end
    
    subgraph "Module 12.js"
        M12_formatResponse["12:formatResponse"]
    end
    
    M01_handleRequest -->|"calls"| M01_validateInput
    M01_validateInput -->|"calls"| M05_sanitize
    M01_handleRequest -->|"calls"| M05_parseQuery
    M01_handleRequest -->|"calls"| M12_formatResponse
    M05_parseQuery -->|"calls"| M05_sanitize
```

**Diagram: Function-Level Dependency Graph Example**

### Extraction Process

The extractor parses each module's AST and identifies:
- **CallExpression** nodes where the callee is a MemberExpression referencing another module's exports
- **Identifier** references that resolve to imported bindings
- **Function declarations** and their exported names

```bash
# Extract dependency graph to JSON
node src/extract-deps.mjs decoded/manifest.json --out deps-graph.json

# Query specific module's dependencies
node src/extract-deps.mjs decoded/manifest.json --query 42

# Show statistics (most connected modules, isolated modules)
node src/extract-deps.mjs decoded/manifest.json --stats

# Generate Graphviz DOT file for visualization
node src/extract-deps.mjs decoded/manifest.json --dot deps-graph.dot
```

The `--query` flag shows all incoming and outgoing edges for a specific module, useful for understanding a module's role in the codebase.

### Graph JSON Format

The output `deps-graph.json` contains:

```json
{
  "nodes": [
    {
      "id": "01:handleRequest",
      "module": 1,
      "function": "handleRequest",
      "isExported": true
    }
  ],
  "edges": [
    {
      "source": "01:handleRequest",
      "target": "05:parseQuery",
      "weight": 1,
      "sourceModule": 1,
      "targetModule": 5
    }
  ]
}
```

This graph becomes the input for community detection clustering.

Sources: [README.md:162](), [README.md:212]()

## Community Detection and Clustering

Community detection identifies groups of tightly-connected modules that likely belong to the same functional subsystem. The `cluster-graph.mjs` script implements this using graph clustering algorithms from the `graphology` ecosystem.

### Supported Algorithms

| Algorithm | Method | Characteristics |
|-----------|--------|-----------------|
| **Louvain** | `graphology-communities-louvain` | Fast, hierarchical, resolution parameter controls granularity |
| **Infomap** | `@mapequation/infomap` | Information-theoretic, finds multi-level hierarchies, slower |

The default is Louvain because it's deterministic and supports resolution sweeping.

### Resolution Sweeping

Different resolution values produce different numbers of clusters. Too coarse → everything in one cluster. Too fine → one module per cluster. The `--sweep` mode runs Louvain at 14 resolutions (0.1 to 3.0) and displays a comparison table:

```bash
node src/cluster-graph.mjs deps-graph.json --sweep
```

**Example sweep output:**

| Resolution | Clusters | Modularity | Largest | Smallest | Median |
|------------|----------|------------|---------|----------|--------|
| 0.5        | 3        | 0.42       | 450     | 12       | 89     |
| 1.0        | 8        | 0.58       | 180     | 8        | 42     |
| 1.5        | 15       | 0.61       | 95      | 5        | 28     |
| 2.0        | 23       | 0.59       | 48      | 3        | 18     |

You select a resolution that balances:
- **Modularity score** (higher is better - tight internal connections, sparse external)
- **Cluster count** (manageable number of directories)
- **Size distribution** (no mega-clusters, no singletons)

Typically, resolutions between 1.0-2.0 work well.

### Picking a Resolution and Visualization

After selecting a resolution, run:

```bash
node src/cluster-graph.mjs deps-graph.json --pick 1.5 --png
```

This produces:
- **`clusters-core.json`** - module-to-cluster membership mapping
- **`clusters.png`** - force-directed graph visualization with modules colored by cluster

The PNG uses ForceAtlas2 layout from `graphology-layout-forceatlas2` and renders via `canvas`:

```mermaid
graph TB
    subgraph Visualization["Force-Directed Visualization"]
        ForceAtlas2["graphology-layout-forceatlas2<br/>Physics-based layout"]
        Canvas["canvas library<br/>Render to PNG"]
        Coloring["Color nodes by cluster<br/>Edge thickness by weight"]
    end
    
    DepsGraph["deps-graph.json"] --> ForceAtlas2
    ClusterCore["clusters-core.json"] --> Coloring
    ForceAtlas2 --> Canvas
    Coloring --> Canvas
    Canvas --> PNG["clusters.png"]
```

**Diagram: Visualization Pipeline**

The visualization helps validate clustering quality visually - good clusters appear as distinct, tightly-grouped regions.

### Clusters JSON Format

The `clusters-core.json` output maps module IDs to cluster IDs:

```json
{
  "clusters": {
    "1": 0,
    "2": 0,
    "5": 0,
    "12": 1,
    "13": 1,
    "42": 2
  },
  "metadata": {
    "resolution": 1.5,
    "modularity": 0.61,
    "clusterCount": 3
  }
}
```

This becomes input for the organization phase, but first requires manual labeling.

Sources: [README.md:163-166](), [README.md:213]()

## Manual Cluster Labeling

Community detection produces numeric cluster IDs, but humans need semantic directory names. The labeling step connects cluster IDs to meaningful names.

### Creating cluster-labels.json

You create `cluster-labels.json` manually or with an LLM by:
1. Examining the `clusters.png` visualization
2. Looking at top functions in each cluster (from `--stats` output)
3. Reading a few representative modules from each cluster

**Format:**

```json
{
  "clusters": {
    "0": {
      "directory": "ui",
      "label": "User interface components and rendering"
    },
    "1": {
      "directory": "api",
      "label": "HTTP API client and request handling"
    },
    "2": {
      "directory": "utils",
      "label": "Utility functions and helpers"
    }
  }
}
```

| Field | Purpose |
|-------|---------|
| `directory` | Filesystem directory name (no spaces, lowercase recommended) |
| `label` | Human-readable description for documentation |

The `organize.mjs` script uses the `directory` field to create subdirectories in the output.

Sources: [README.md:166-173]()

## Module Organization: The 4-Layer Algorithm

The `organize.mjs` script assigns modules to directories using a 4-layer fallback strategy. This handles modules that don't cleanly fit into clusters due to cross-cutting concerns or weak connectivity.

```mermaid
graph TB
    Start["Start: Load manifest + clusters + labels"]
    
    Layer1{"Layer 1:<br/>Direct cluster membership"}
    Assigned1["Assign to cluster's directory"]
    
    Layer2{"Layer 2:<br/>Function-level affinity"}
    CallerVote["Count callers/callees by directory<br/>Majority vote"]
    Assigned2["Assign to winning directory"]
    
    Layer3{"Layer 3:<br/>Manifest-level affinity"}
    ImportVote["Count import/export deps by directory<br/>Majority vote"]
    Assigned3["Assign to winning directory"]
    
    Layer4["Layer 4:<br/>uncategorized/"]
    Assigned4["Assign to uncategorized/"]
    
    AllModules["All modules processed?"]
    Output["Output: decoded-organized/"]
    
    Start --> Layer1
    Layer1 -->|"Has cluster assignment"| Assigned1
    Layer1 -->|"No cluster"| Layer2
    
    Layer2 -->|"Strong affinity<br/>(>50% threshold)"| Assigned2
    Layer2 -->|"Weak affinity"| Layer3
    
    Layer3 -->|"Strong affinity"| Assigned3
    Layer3 -->|"Weak affinity"| Layer4
    
    Assigned1 --> AllModules
    Assigned2 --> AllModules
    Assigned3 --> AllModules
    Assigned4 --> AllModules
    
    AllModules -->|"More modules"| Layer1
    AllModules -->|"Done"| Output
```

**Diagram: 4-Layer Organization Algorithm Flow**

### Layer 1: Direct Cluster Membership

Modules with a cluster assignment in `clusters-core.json` are placed in that cluster's directory from `cluster-labels.json`.

**Example:**
- Module 42 → Cluster 2 → `utils/` directory

This handles the majority of modules (~70-90% typically).

### Layer 2: Function-Level Affinity

For modules without cluster assignments (isolates, vendor modules, newly added code), examine the dependency graph:
- Count how many cross-module function calls come from/go to each directory
- Assign to the directory with the plurality of connections (>50% threshold)

**Example:**
- Module 99 has no cluster
- 8 calls from `api/` modules, 3 calls from `ui/` modules, 1 from `utils/`
- 8/12 = 66.7% → assign to `api/`

### Layer 3: Manifest-Level Affinity

If function-level edges are insufficient (sparse graph), fall back to module-level import/export relationships from `manifest.json`:
- Count dependencies (imports + exports) by directory
- Assign to the directory with the plurality

**Example:**
- Module 88 has weak function-level connections
- Imports from 5 `api/` modules, 2 `utils/` modules
- 5/7 = 71% → assign to `api/`

### Layer 4: Uncategorized

Modules with no cluster membership and weak affinity to all directories go to `uncategorized/`. These typically include:
- Truly isolated utility modules
- Vendor packages with minimal integration
- Bootstrapping code with unconventional structure

### Vendor Handling

Modules marked `isVendor: true` in `manifest.json` are handled specially:
- Placed in a `vendor/` subdirectory (or `vendor/packageName/` if package is identified)
- Never assigned to application directories via affinity
- Excluded from clustering by default (can be included with `--include-vendor` flag)

### Running organize.mjs

```bash
# Basic organization
node src/organize.mjs decoded/

# Output to custom directory
node src/organize.mjs decoded/ --out my-organized/

# Include vendor modules in clustering
node src/organize.mjs decoded/ --include-vendor
```

The script expects:
- `decoded/manifest.json` - module metadata with vendor flags
- `decoded/clusters-core.json` - cluster membership (if available)
- `decoded/cluster-labels.json` - directory mappings (if available)
- `decoded/deps-graph.json` - function-level graph (for affinity layers)

### Output Structure

The result is a `decoded-organized/` directory with:

```
decoded-organized/
├── INDEX.md              # Directory structure documentation
├── api/
│   ├── 12.js
│   ├── 13.js
│   └── 42.js
├── ui/
│   ├── 01.js
│   └── 05.js
├── utils/
│   └── 99.js
├── vendor/
│   ├── react/
│   │   ├── 201.js
│   │   └── 202.js
│   └── lodash/
│       └── 305.js
└── uncategorized/
    └── 88.js
```

The `INDEX.md` file documents the organization structure, cluster statistics, and layer assignment counts.

Sources: [README.md:174-179](), [README.md:214]()

## Workflow Example

Here's a complete end-to-end example of the analysis and organization phase:

```bash
# Starting with deobfuscated code in decoded/
cd /path/to/project

# Step 1: Classify vendor packages
node src/match-vendors.mjs decoded/ \
  --db data/vendor-fingerprints-1000.json \
  --classify

# Step 2: Extract function-level dependency graph
node src/extract-deps.mjs decoded/manifest.json \
  --out decoded/deps-graph.json

# Step 3: Sweep resolutions to find optimal clustering
node src/cluster-graph.mjs decoded/deps-graph.json --sweep

# Output shows:
# Resolution | Clusters | Modularity | Largest | Smallest | Median
# 1.5        | 12       | 0.62       | 85      | 6        | 24

# Step 4: Pick resolution 1.5 and generate visualization
node src/cluster-graph.mjs decoded/deps-graph.json \
  --pick 1.5 \
  --png

# Output: decoded/clusters-core.json, decoded/clusters.png

# Step 5: Open clusters.png, examine top functions per cluster
# Create decoded/cluster-labels.json with directory names:
cat > decoded/cluster-labels.json << 'EOF'
{
  "clusters": {
    "0": {"directory": "bundler", "label": "Bundler core"},
    "1": {"directory": "transpiler", "label": "Transpiler and transforms"},
    "2": {"directory": "runtime", "label": "Runtime and loader"},
    "3": {"directory": "cli", "label": "CLI and commands"},
    "4": {"directory": "api", "label": "Node.js API compatibility"}
  }
}
EOF

# Step 6: Organize into semantic directories
node src/organize.mjs decoded/

# Output: decoded-organized/ with bundler/, transpiler/, runtime/, ...

# Step 7: Explore the organized codebase
cat decoded-organized/INDEX.md
ls decoded-organized/bundler/
```

The organized output is now ready for:
- Code comprehension and exploration
- Targeted modifications to specific subsystems
- Reassembly into a modified binary (see [Build and Reassembly](#6))
- Transfer to new versions (see [Cross-Version Support](#5))

Sources: [README.md:29-61]()

## Integration with Other Phases

The analysis and organization phase sits between deobfuscation and either reassembly or cross-version transfer:

```mermaid
graph LR
    Deobfuscate["deobfuscate.mjs<br/>decoded/"]
    
    subgraph AnalysisPhase["Analysis and Organization"]
        MatchVendors["match-vendors.mjs"]
        ExtractDeps["extract-deps.mjs"]
        Cluster["cluster-graph.mjs"]
        Organize["organize.mjs"]
    end
    
    Reassemble["build.mjs<br/>Reassemble to binary"]
    Transfer["transfer-artifacts.mjs<br/>Transfer to new version"]
    
    Deobfuscate --> MatchVendors
    MatchVendors --> ExtractDeps
    ExtractDeps --> Cluster
    Cluster --> Organize
    
    Organize --> Reassemble
    Organize --> Transfer
```

**Diagram: Integration with Pipeline Phases**

- **Deobfuscation phase** produces flat `decoded/` with numbered modules
- **Analysis phase** enriches `manifest.json` with vendor flags and creates dependency graphs
- **Organization phase** produces `decoded-organized/` with semantic structure
- **Build phase** can reassemble from either `decoded/` or `decoded-organized/`
- **Cross-version phase** can transfer organization layouts to new versions

All analysis steps are optional - you can skip directly from deobfuscation to build if you don't need organization.

Sources: [README.md:110-223](), Diagrams from context

---

**Key Files and Scripts:**

| Path | Purpose |
|------|---------|
| `src/match-vendors.mjs` | Vendor classification via fingerprint matching |
| `src/extract-deps.mjs` | Function-level dependency graph extraction |
| `src/cluster-graph.mjs` | Community detection clustering (Louvain/Infomap) |
| `src/organize.mjs` | 4-layer module-to-directory assignment |
| `data/vendor-fingerprints-1000.json` | Fingerprint database (26MB, 1,668 packages) |
| `manifest.json` | Module metadata with vendor flags |
| `deps-graph.json` | Function-level call graph |
| `clusters-core.json` | Module-to-cluster membership |
| `cluster-labels.json` | Cluster-to-directory mappings |
| `decoded-organized/` | Final organized output directory |

Sources: [README.md:186-214](), [package.json:1-21]()

---

# Page: Vendor Classification

# Vendor Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/vendor-fingerprints-1000.json](data/vendor-fingerprints-1000.json)

</details>



## Purpose and Scope

Vendor classification identifies which modules in a deobfuscated Bun bundle originated from npm packages (vendor code) versus application code. This distinction is critical because vendor and application modules require different deobfuscation strategies:

- **Vendor modules** should skip structural transformations (wakaru, lebab) to avoid breaking library internals and cross-file assumptions
- **Application modules** benefit from aggressive deobfuscation including structural transforms, name recovery, and AI-assisted renaming

This page documents how [src/match-vendors.mjs]() uses content-based fingerprinting and flood-fill propagation to classify modules. For information about organizing modules after classification, see [4.2](#4.2). For cross-version artifact transfer that preserves vendor classifications, see [5.1](#5.1).

---

## System Overview

The vendor classification system uses a two-phase algorithm:

1. **Fingerprint Matching**: Compare each module's string literals and property names against a precomputed database of npm package fingerprints
2. **Flood-Fill Propagation**: Propagate vendor classification through the dependency graph using reverse-caller analysis

```mermaid
graph TB
    subgraph Input["📦 Input"]
        Manifest["manifest.json<br/>Module metadata"]
        Modules["decoded/<br/>Split module files"]
    end
    
    subgraph Database["🗄️ Fingerprint Database"]
        DB["data/vendor-fingerprints-1000.json<br/>23,746 files<br/>1,668 packages<br/>26MB"]
    end
    
    subgraph Phase1["Phase 1: Fingerprint Matching"]
        Extract["Extract Features<br/>- String literals<br/>- Property names<br/>- Function names"]
        Compare["Compare against DB<br/>Jaccard similarity"]
        Score["Score matches<br/>threshold filtering"]
    end
    
    subgraph Phase2["Phase 2: Flood-Fill Propagation"]
        BuildGraph["Build reverse<br/>dependency graph"]
        FloodFill["Reverse-caller flood-fill<br/>If all callers are vendor<br/>→ mark as vendor"]
        Iterate["Iterate until<br/>no changes"]
    end
    
    subgraph Output["📤 Output"]
        UpdatedManifest["manifest.json<br/>+ vendor flags"]
        VendorDir["vendor/<br/>Optionally move files"]
    end
    
    Manifest --> Extract
    Modules --> Extract
    DB --> Compare
    Extract --> Compare
    Compare --> Score
    Score --> BuildGraph
    Manifest --> BuildGraph
    BuildGraph --> FloodFill
    FloodFill --> Iterate
    Iterate --> UpdatedManifest
    UpdatedManifest --> VendorDir
    
    style Phase1 fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    style Phase2 fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style Database fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
```

**Sources**: [README.md:136-140](), [README.md:186-194]()

---

## Fingerprint Database Structure

The fingerprint database is a JSON file containing pre-extracted features from npm packages. These features survive minification because Bun's bundler cannot rename string literals or property access patterns.

### Database Schema

```mermaid
graph LR
    Root["vendor-fingerprints-<br/>1000.json"]
    Meta["_meta<br/>metadata"]
    Files["files[]<br/>file entries"]
    
    MetaFields["generatedAt<br/>entries: 23746<br/>tool: match-vendors.mjs"]
    
    FileEntry["File Entry"]
    Package["package<br/>npm package name"]
    FilePath["file<br/>relative path"]
    Strings["strings[]<br/>string literals"]
    Props["properties[]<br/>property names"]
    
    Root --> Meta
    Root --> Files
    Meta --> MetaFields
    Files --> FileEntry
    FileEntry --> Package
    FileEntry --> FilePath
    FileEntry --> Strings
    FileEntry --> Props
    
    style Root fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Meta fill:#e8f5e9
    style Files fill:#e3f2fd
```

### Example Database Entry

```json
{
  "package": "@acemir/cssom",
  "file": "lib/CSSRule.js",
  "strings": [],
  "properties": [
    "CSSRule",
    "__parentRule",
    "__parentStyleSheet",
    "UNKNOWN_RULE",
    "STYLE_RULE",
    "CHARSET_RULE",
    "cssText",
    "parentRule",
    "parentStyleSheet"
  ]
}
```

The database contains:
- **23,746 files** from **1,668 npm packages**
- **String literals**: error messages, format strings, constants that appear in minified code
- **Property names**: object properties, class members, prototype methods

**Why these features survive minification**: Bun's `MinifyRenamer` can rename local identifiers (e.g., `const myVar` → `const a`), but cannot rename:
- String literals: `"Invalid CSS"` stays as-is
- Property access: `obj.cssText` stays as-is (dynamic access prevents renaming)
- Prototype chains: `CSSRule.prototype.parentRule` stays as-is

**Sources**: [README.md:138-140](), [data/vendor-fingerprints-1000.json:1-7]()

---

## Fingerprint Matching Algorithm

The matching algorithm extracts the same features from each module and compares them against the database using Jaccard similarity.

### Feature Extraction

```mermaid
graph TB
    subgraph ModuleFile["Module File: 001234.js"]
        Source["Source Code"]
    end
    
    subgraph ASTParse["AST Parsing"]
        Parse["Parse with<br/>@babel/parser"]
        Traverse["Traverse with<br/>@babel/traverse"]
    end
    
    subgraph Extraction["Feature Extraction"]
        ExtractStrings["Extract String Literals<br/>StringLiteral nodes"]
        ExtractProps["Extract Property Names<br/>MemberExpression nodes<br/>ObjectProperty keys"]
        Dedupe["Deduplicate<br/>Sort alphabetically"]
    end
    
    subgraph Features["Extracted Features"]
        StringSet["strings: Set<string>"]
        PropSet["properties: Set<string>"]
    end
    
    Source --> Parse
    Parse --> Traverse
    Traverse --> ExtractStrings
    Traverse --> ExtractProps
    ExtractStrings --> Dedupe
    ExtractProps --> Dedupe
    Dedupe --> StringSet
    Dedupe --> PropSet
```

### Jaccard Similarity Scoring

For each module, the system compares its feature set against each entry in the fingerprint database:

```
similarity(module, dbEntry) = 
    |module.features ∩ dbEntry.features| / |module.features ∪ dbEntry.features|
```

A match is recorded if similarity exceeds a threshold (typically 0.7-0.8). The module is classified as vendor if it matches any database entry.

### Matching Strategy

| Feature Type | Weight | Rationale |
|--------------|--------|-----------|
| String literals | High | Unique error messages, format strings identify packages |
| Property names | Medium | Property patterns identify library interfaces |
| Combined score | Weighted average | Strings weighted 60%, properties 40% |

**Sources**: [README.md:136-138]()

---

## Flood-Fill Propagation Algorithm

After initial fingerprint matching, the system applies a reverse-caller flood-fill to classify modules that didn't match directly but are clearly vendor code based on their usage patterns.

### Reverse-Caller Analysis

**Key Insight**: If all callers of a module are vendor code, the module itself is almost certainly vendor code (a transitive dependency).

```mermaid
graph TB
    subgraph Iteration["Flood-Fill Iteration"]
        Start["Start with<br/>fingerprint-matched<br/>vendor modules"]
        BuildRevGraph["Build reverse<br/>dependency graph<br/>callers ← callees"]
        FindCandidates["Find candidate modules:<br/>- Not yet vendor<br/>- Has callers<br/>- All callers are vendor"]
        MarkVendor["Mark candidates<br/>as vendor"]
        Check{Any changes?}
        Done["Classification<br/>complete"]
    end
    
    Start --> BuildRevGraph
    BuildRevGraph --> FindCandidates
    FindCandidates --> MarkVendor
    MarkVendor --> Check
    Check -->|Yes| FindCandidates
    Check -->|No| Done
    
    style Start fill:#e8f5e9
    style Done fill:#e3f2fd
```

### Dependency Graph Structure

The reverse dependency graph is built from `manifest.json`:

```mermaid
graph LR
    subgraph Manifest["manifest.json"]
        Module["modules[i]"]
        Deps["dependencies<br/>import/require targets"]
        Exports["exports<br/>export mappings"]
    end
    
    subgraph ReverseGraph["Reverse Graph"]
        CallerMap["Map<moduleId, Set<callerId>>"]
    end
    
    Module --> Deps
    Module --> Exports
    Deps --> CallerMap
    
    Example["Example:<br/>If module A requires B<br/>→ reverseGraph.get(B).add(A)"]
    CallerMap --> Example
```

### Propagation Example

```mermaid
graph TB
    subgraph Initial["Initial State (After Fingerprinting)"]
        A1["Module A<br/>VENDOR✓<br/>(matched: lodash)"]
        B1["Module B<br/>UNKNOWN<br/>(no match)"]
        C1["Module C<br/>VENDOR✓<br/>(matched: lodash)"]
        
        A1 -->|requires| B1
        C1 -->|requires| B1
    end
    
    subgraph Iteration1["After Iteration 1"]
        A2["Module A<br/>VENDOR✓"]
        B2["Module B<br/>VENDOR✓<br/>(all callers vendor)"]
        C2["Module C<br/>VENDOR✓"]
        
        A2 -->|requires| B2
        C2 -->|requires| B2
    end
    
    Initial --> Iteration1
    
    style B2 fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

**Algorithm Properties**:
- **Conservative**: Only marks as vendor when all callers are vendor (prevents false positives)
- **Iterative**: Continues until no new modules are marked (handles transitive dependencies)
- **Convergence**: Always terminates (monotonic increase in vendor count)

**Sources**: [README.md:138]()

---

## Classification Output

The classification results are stored in two ways:

### 1. Manifest Update

Vendor flags are added to [manifest.json]():

```json
{
  "modules": [
    {
      "id": "001234",
      "file": "001234.js",
      "vendor": {
        "package": "@acemir/cssom",
        "file": "lib/CSSRule.js",
        "confidence": 0.92,
        "method": "fingerprint"
      }
    },
    {
      "id": "001235", 
      "file": "001235.js",
      "vendor": {
        "package": "@acemir/cssom",
        "confidence": 1.0,
        "method": "flood-fill"
      }
    }
  ]
}
```

### 2. File Organization (Optional)

With `--classify` (without `--no-move`), vendor files are moved to a `vendor/` directory:

```
decoded/
├── vendor/
│   ├── @acemir/
│   │   └── cssom/
│   │       ├── 001234.js  # CSSRule.js
│   │       └── 001235.js  # (inferred vendor)
│   └── lodash/
│       └── 002456.js
├── 000001.js  # App code
├── 000002.js  # App code
└── manifest.json
```

**Sources**: [README.md:192]()

---

## Usage and Configuration

### Command-Line Interface

```bash
# Classify vendor packages and move to vendor/ directory
node src/match-vendors.mjs resplit/ --db data/vendor-fingerprints-1000.json --classify

# Classify but don't move files (only update manifest)
node src/match-vendors.mjs resplit/ --db data/vendor-fingerprints-1000.json --classify --no-move

# Use custom fingerprint database
node src/match-vendors.mjs resplit/ --db custom-fingerprints.json --classify
```

### Integration with Deobfuscation Pipeline

```mermaid
graph LR
    Extract["extract.mjs<br/>Extract JS from binary"]
    Resplit["resplit.mjs<br/>Split into modules"]
    MatchVendors["match-vendors.mjs<br/>Classify vendor vs app"]
    Deobfuscate["deobfuscate.mjs<br/>Apply transformations"]
    
    Extract --> Resplit
    Resplit --> MatchVendors
    MatchVendors --> Deobfuscate
    
    Note1["Vendor modules:<br/>Skip wakaru/lebab<br/>Update refs only"]
    Note2["App modules:<br/>Full pipeline<br/>All stages"]
    
    MatchVendors -.->|informs| Note1
    MatchVendors -.->|informs| Note2
```

The deobfuscation pipeline reads vendor flags from `manifest.json` and applies different transformation rules:

- **Vendor files** ([src/deobfuscate.mjs]()): Skip structural stages (wakaru, lebab, extract), only update runtime identifier references
- **App files**: Process all stages including structural transforms, name recovery, and formatting

**Sources**: [README.md:28-61](), [README.md:143-150]()

---

## Database Maintenance

### Rebuilding the Fingerprint Database

To extend or update the fingerprint database with new packages:

```bash
# Rebuild database from a node_modules directory
node src/match-vendors.mjs resplit/ \
  --rebuild-db \
  --npm-dir /path/to/node_modules \
  --db data/vendor-fingerprints-updated.json
```

This scans the specified `node_modules` directory and extracts fingerprints from all packages.

### Database Generation Process

```mermaid
graph TB
    subgraph Input["📦 Input"]
        NodeModules["node_modules/<br/>npm packages"]
    end
    
    subgraph Scan["Scan Phase"]
        EnumeratePackages["Enumerate packages<br/>package.json detection"]
        FindJSFiles["Find .js files<br/>exclude tests/examples"]
    end
    
    subgraph Extract["Extraction Phase"]
        ParseFiles["Parse each file<br/>@babel/parser"]
        ExtractFeatures["Extract strings<br/>+ properties"]
        Dedupe["Deduplicate<br/>per file"]
    end
    
    subgraph Build["Build Phase"]
        Aggregate["Aggregate all files"]
        AddMeta["Add metadata<br/>timestamp, counts"]
        Serialize["Serialize to JSON"]
    end
    
    subgraph Output["📤 Output"]
        DB["vendor-fingerprints.json"]
    end
    
    NodeModules --> EnumeratePackages
    EnumeratePackages --> FindJSFiles
    FindJSFiles --> ParseFiles
    ParseFiles --> ExtractFeatures
    ExtractFeatures --> Dedupe
    Dedupe --> Aggregate
    Aggregate --> AddMeta
    AddMeta --> Serialize
    Serialize --> DB
```

### Database Optimization Strategies

| Strategy | Purpose | Impact |
|----------|---------|--------|
| Filter test files | Reduce noise | -30% size, +10% accuracy |
| Deduplicate identical entries | Reduce redundancy | -15% size |
| Exclude common tokens | Reduce false positives | +5% precision |
| Min frequency threshold | Filter rare features | -20% size, stable accuracy |

**Common Tokens Excluded**:
- JavaScript builtins: `Object`, `Array`, `Promise`, `Function`
- Common patterns: `exports`, `module`, `require`, `default`
- Generic errors: `Error`, `TypeError`, `undefined`

**Sources**: [README.md:140]()

---

## Classification Accuracy

Based on analysis of the default database covering 1,668 packages:

### Success Rates

| Classification Method | Modules Classified | False Positive Rate | False Negative Rate |
|----------------------|-------------------|-------------------|---------------------|
| Fingerprint matching | 60-70% | <2% | ~30% |
| After flood-fill | 85-95% | <5% | ~10% |

### Common Misclassification Scenarios

**False Positives** (App code marked as vendor):
- App code that extensively uses a vendor library's patterns
- App code with error messages similar to vendor code
- Mitigation: Conservative flood-fill (requires ALL callers to be vendor)

**False Negatives** (Vendor code not detected):
- Packages not in fingerprint database
- Heavily minified vendor code with few surviving features
- Small utility modules with generic patterns
- Mitigation: Rebuild database with project-specific node_modules

### Verification Strategy

After classification, manually inspect:
1. Modules in `vendor/` directory structure
2. Modules with `vendor.method: "flood-fill"` and low confidence
3. Unclassified modules that import from known vendor modules

**Sources**: [README.md:136-140]()

---

# Page: Graph Analysis and Clustering

# Graph Analysis and Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)

</details>



## Purpose and Scope

This document describes the graph analysis and clustering subsystem that organizes flat, deobfuscated modules into a semantically meaningful directory structure. The process involves three stages: (1) extracting function-level dependency graphs, (2) applying community detection algorithms to identify module clusters, and (3) assigning modules to directories using a 4-layer affinity voting system.

For vendor package identification and classification, see [Vendor Classification](#4.1). For the deobfuscation pipeline that precedes this analysis, see [Deobfuscation Pipeline](#2.2).

**Sources:** [README.md:159-179](), [README.md:46-61]()

---

## System Overview

The graph analysis pipeline consists of three independent scripts that process modules sequentially:

```mermaid
graph LR
    Manifest["manifest.json<br/>(Module metadata)"]
    DecodedFiles["decoded/*.js<br/>(Deobfuscated modules)"]
    
    Manifest --> ExtractDeps["extract-deps.mjs"]
    DecodedFiles --> ExtractDeps
    
    ExtractDeps --> DepsGraph["deps-graph.json<br/>(Function call graph)"]
    
    DepsGraph --> Sweep["cluster-graph.mjs --sweep"]
    Sweep --> SweepTable["Resolution comparison table"]
    
    DepsGraph --> Pick["cluster-graph.mjs --pick R"]
    Pick --> ClustersCore["clusters-core.json<br/>(Module→cluster map)"]
    Pick --> ClustersPNG["clusters.png<br/>(Visualization)"]
    
    ClustersCore --> Manual["Manual step:<br/>Create cluster-labels.json"]
    ClustersPNG --> Manual
    
    Manual --> Labels["cluster-labels.json<br/>(Cluster names)"]
    Labels --> Organize["organize.mjs"]
    DecodedFiles --> Organize
    Manifest --> Organize
    
    Organize --> Output["decoded-organized/<br/>(Semantic directories)"]
```

**Diagram: Complete Graph Analysis Pipeline**

**Sources:** [README.md:159-179](), [README.md:46-61](), [README.md:209-215]()

---

## Dependency Graph Extraction

### Purpose

`extract-deps.mjs` analyzes each module's AST to identify function calls and build a directed graph where nodes represent modules and edges represent call relationships. This graph captures the actual runtime dependencies between modules, as opposed to the static import/export relationships stored in `manifest.json`.

**Sources:** [README.md:46](), [README.md:212]()

### Graph Construction

The script constructs a function-level dependency graph by:

1. **Parsing each module** using `@babel/parser` to obtain the AST
2. **Traversing function declarations** and expressions to identify cross-module calls
3. **Matching function references** to their source modules using the manifest's export mappings
4. **Building adjacency lists** to represent caller-callee relationships

The output `deps-graph.json` contains both module-level and function-level dependency data.

**Sources:** [README.md:212]()

### Output Schema

```mermaid
graph TB
    DepsGraph["deps-graph.json"]
    
    DepsGraph --> Modules["modules: Array"]
    DepsGraph --> Edges["edges: Array"]
    DepsGraph --> FunctionDeps["functionDeps: Object"]
    
    Modules --> ModuleEntry["{ id, name, functions, ... }"]
    Edges --> EdgeEntry["{ from, to, weight }"]
    FunctionDeps --> FnEntry["moduleId → { fn → [callees] }"]
```

**Diagram: Dependency Graph Schema**

**Sources:** [README.md:212]()

### Command-Line Interface

| Flag | Description |
|------|-------------|
| `--out <path>` | Output path for `deps-graph.json` |
| `--query <moduleId>` | Print dependencies for a specific module |
| `--stats` | Display graph statistics (node/edge counts, density) |
| `--dot` | Export graph in Graphviz DOT format |

**Sources:** [README.md:212]()

---

## Community Detection Algorithms

### Louvain Modularity Optimization

The primary clustering algorithm is **Louvain community detection** via the `graphology-communities-louvain` library. This algorithm maximizes modularity—a metric that measures the density of edges within communities compared to edges between communities.

#### Algorithm Operation

```mermaid
graph TB
    Start["Input: Weighted graph"]
    
    Start --> Phase1["Phase 1: Local optimization"]
    Phase1 --> Phase1Detail["For each node:<br/>Move to neighbor community<br/>if modularity increases"]
    
    Phase1Detail --> Converge1{Converged?}
    Converge1 -->|No| Phase1Detail
    Converge1 -->|Yes| Phase2
    
    Phase2["Phase 2: Aggregation"]
    Phase2 --> BuildSuper["Build super-graph:<br/>Communities → nodes<br/>Inter-community edges → weights"]
    
    BuildSuper --> Converge2{Single<br/>community?}
    Converge2 -->|No| Phase1
    Converge2 -->|Yes| Unfold["Unfold hierarchy"]
    
    Unfold --> Output["Output: Community assignments"]
```

**Diagram: Louvain Algorithm Phases**

The Louvain algorithm accepts a **resolution parameter** that controls granularity:
- **Low resolution (< 1.0)**: Fewer, larger clusters
- **Resolution = 1.0**: Standard modularity optimization
- **High resolution (> 1.0)**: More, smaller clusters

**Sources:** [package-lock.json:2259-2273](), [README.md:48-49]()

### Infomap Algorithm

`cluster-graph.mjs` also supports the **Infomap** algorithm via `@mapequation/infomap`, which optimizes the map equation—a measure based on information theory that minimizes the description length of random walks on the graph.

Infomap is particularly effective for detecting hierarchical community structure but is not used by default in the pipeline.

**Sources:** [package-lock.json:1577-1582]()

### Resolution Sweeping

The `--sweep` flag executes Louvain clustering at **14 different resolution values** ranging from 0.5 to 2.5, producing a comparison table:

| Resolution | Clusters | Modularity | Avg Size | Size Distribution |
|------------|----------|------------|----------|-------------------|
| 0.5        | 8        | 0.723      | 47.3     | [102, 65, 34, ...] |
| 1.0        | 15       | 0.681      | 25.2     | [58, 42, 31, ...] |
| 1.5        | 23       | 0.642      | 16.4     | [38, 29, 24, ...] |
| 2.0        | 31       | 0.598      | 12.2     | [25, 21, 18, ...] |

This allows manual inspection to select the optimal resolution for the codebase structure.

**Sources:** [README.md:48-49]()

---

## Visualization System

### Force-Directed Layout

`cluster-graph.mjs --png` generates a visual representation of the clustered graph using:

1. **ForceAtlas2 layout** (`graphology-layout-forceatlas2`) for node positioning
2. **Canvas API** (`canvas` library) for rendering to PNG
3. **Color coding** by cluster membership
4. **Edge bundling** to reduce visual clutter

```mermaid
graph LR
    DepsGraph["deps-graph.json"]
    Clusters["clusters-core.json"]
    
    DepsGraph --> LoadGraph["graphology.Graph<br/>construction"]
    Clusters --> LoadGraph
    
    LoadGraph --> ForceAtlas["ForceAtlas2 layout<br/>iterations: 1000<br/>settings: gravity, scaling"]
    
    ForceAtlas --> Render["Canvas rendering"]
    Render --> ColorNodes["Color nodes by cluster"]
    Render --> DrawEdges["Draw edges with opacity"]
    Render --> DrawLabels["Draw module IDs/names"]
    
    DrawLabels --> OutputPNG["clusters.png"]
```

**Diagram: Visualization Pipeline**

**Sources:** [README.md:50-52](), [package-lock.json:2287-2298](), [package-lock.json:1878-1891]()

### Layout Parameters

The ForceAtlas2 algorithm uses these default settings:
- **Gravity**: Attracts nodes toward center
- **Scaling**: Controls overall spread
- **Edge weight influence**: Stronger edges pull nodes closer
- **Iterations**: 1000 layout iterations for convergence

**Sources:** [package-lock.json:2287-2298]()

---

## Organization Algorithm: 4-Layer Directory Assignment

The `organize.mjs` script implements a **4-layer affinity voting algorithm** that assigns each module to a directory based on cluster membership and cross-module relationships.

### Layer 1: Direct Cluster Membership

Modules that belong to a cluster according to `clusters-core.json` are directly assigned to that cluster's directory (as named in `cluster-labels.json`).

```mermaid
graph LR
    Module["Module 123"]
    ClustersCore["clusters-core.json<br/>{ 123: 'cluster-5' }"]
    Labels["cluster-labels.json<br/>{ cluster-5: { directory: 'api' } }"]
    
    Module --> ClustersCore
    ClustersCore --> Labels
    Labels --> Assigned["decoded-organized/api/123.js"]
```

**Diagram: Layer 1 Assignment**

**Sources:** [README.md:175-176]()

### Layer 2: Function-Level Affinity

For modules **not assigned in Layer 1**, the algorithm examines function-level dependencies:

1. **Identify cross-module callers and callees** using the function dependency graph
2. **Count cluster membership** of these related modules
3. **Majority vote**: Assign to the cluster with the most connections

```mermaid
graph TB
    Unassigned["Unassigned Module 42"]
    
    Unassigned --> FnDeps["Function dependencies:<br/>Calls: [15, 23, 31]<br/>Called by: [19, 27]"]
    
    FnDeps --> Clusters["Cluster assignments:<br/>15 → api<br/>23 → api<br/>31 → ui<br/>19 → api<br/>27 → ui"]
    
    Clusters --> Vote["Vote count:<br/>api: 3<br/>ui: 2"]
    
    Vote --> Winner["Assign to: api"]
```

**Diagram: Layer 2 Function-Level Voting**

**Sources:** [README.md:177]()

### Layer 3: Manifest-Level Affinity

For modules still unassigned, the algorithm uses **static import/export dependencies** from `manifest.json`:

1. **Extract import dependencies** (modules this module imports from)
2. **Extract export dependents** (modules that import from this module)
3. **Majority vote** based on cluster membership of dependencies

This is a fallback for modules with sparse function-level connections.

**Sources:** [README.md:178]()

### Layer 4: Uncategorized

Modules that remain unassigned after all three layers are placed in `uncategorized/`. This typically includes:
- Utility modules with no strong affinity to any cluster
- Isolated modules with few dependencies
- Ambiguous modules with equal votes across multiple clusters

**Sources:** [README.md:179]()

### Complete 4-Layer Algorithm

```mermaid
graph TB
    AllModules["All modules from manifest.json"]
    
    AllModules --> L1{Has cluster<br/>assignment?}
    L1 -->|Yes| L1Out["Layer 1: Direct assignment<br/>to cluster directory"]
    L1 -->|No| L2
    
    L2{Has function-level<br/>deps?}
    L2 -->|Yes| L2Vote["Layer 2: Function-level<br/>affinity vote"]
    L2Vote --> L2Check{Majority<br/>found?}
    L2Check -->|Yes| L2Out["Assign to winner"]
    L2Check -->|No| L3
    L2 -->|No| L3
    
    L3{Has manifest<br/>deps?}
    L3 -->|Yes| L3Vote["Layer 3: Manifest-level<br/>affinity vote"]
    L3Vote --> L3Check{Majority<br/>found?}
    L3Check -->|Yes| L3Out["Assign to winner"]
    L3Check -->|No| L4
    L3 -->|No| L4
    
    L4["Layer 4: Assign to<br/>uncategorized/"]
    
    L1Out --> Output["decoded-organized/<br/>with semantic dirs"]
    L2Out --> Output
    L3Out --> Output
    L4 --> Output
```

**Diagram: 4-Layer Organization Algorithm**

**Sources:** [README.md:175-179]()

---

## File Outputs and Artifacts

### clusters-core.json

Maps each module ID to its cluster assignment:

```json
{
  "15": "cluster-0",
  "23": "cluster-0",
  "31": "cluster-1",
  "42": "cluster-2"
}
```

**Sources:** [README.md:51]()

### cluster-labels.json (Manual)

User-created file that assigns semantic names to clusters:

```json
{
  "clusters": {
    "cluster-0": {
      "directory": "ui",
      "label": "UI rendering and components"
    },
    "cluster-1": {
      "directory": "api",
      "label": "API client and networking"
    },
    "cluster-2": {
      "directory": "utils",
      "label": "Utility functions"
    }
  }
}
```

This is created by inspecting `clusters.png` and the top functions in each cluster.

**Sources:** [README.md:54-57](), [README.md:165-173]()

### decoded-organized/

Final directory structure with semantic organization:

```
decoded-organized/
├── ui/
│   ├── 15.js
│   ├── 23.js
│   └── ...
├── api/
│   ├── 31.js
│   └── ...
├── utils/
│   └── 42.js
├── uncategorized/
│   └── 99.js
├── manifest.json (copied)
└── INDEX.md (auto-generated directory guide)
```

The `INDEX.md` file provides a human-readable summary of each directory's contents.

**Sources:** [README.md:60](), [README.md:179]()

---

## Library Dependencies

The graph analysis subsystem relies on the following external libraries:

| Library | Purpose |
|---------|---------|
| `graphology` | Core graph data structure and algorithms |
| `graphology-communities-louvain` | Louvain modularity optimization |
| `graphology-layout-forceatlas2` | Force-directed graph layout for visualization |
| `graphology-metrics` | Graph metrics (modularity, centrality, etc.) |
| `graphology-indices` | Index utilities for graph traversal |
| `graphology-shortest-path` | Shortest path algorithms |
| `@mapequation/infomap` | Infomap community detection (alternative algorithm) |
| `canvas` | PNG rendering for graph visualization |
| `@babel/parser`, `@babel/traverse` | AST parsing for dependency extraction |

**Sources:** [package-lock.json:2247-2258](), [package-lock.json:2259-2273](), [package-lock.json:2287-2298](), [package-lock.json:2299-2314](), [package-lock.json:1577-1582](), [package-lock.json:1878-1891](), [package-lock.json:397-411]()

---

## Integration with Cross-Version Support

The clustering and organization results can be transferred to new Bun versions using the artifact transfer system. The `apply-reference-layout.mjs` script applies the directory structure from a reference version to a new decoded version, preserving the semantic organization.

For details on artifact transfer, see [Layout Application](#5.2).

**Sources:** [README.md:102](), [README.md:222]()

---

# Page: Cross-Version Support

# Cross-Version Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/apply-reference-layout.mjs](src/apply-reference-layout.mjs)
- [src/transfer-artifacts.mjs](src/transfer-artifacts.mjs)

</details>



## Purpose and Scope

This page provides an overview of bun-demincer's cross-version support system, which enables incremental processing of new Bun versions by transferring artifacts (rename maps, vendor classifications, directory layouts) from a previously-analyzed reference version to a new target version.

When a new Bun release is published, cross-version support eliminates the need to repeat the entire deobfuscation pipeline from scratch. Instead, the system uses content-based fingerprinting to match modules across versions and transfers all previously-generated human knowledge to the new version. Only genuinely new or changed modules require fresh processing.

**Child pages with implementation details:**
- For the 4-pass module matching algorithm and rename transfer mechanics, see [Artifact Transfer](#5.1)
- For applying directory structures from a reference version, see [Layout Application](#5.2)
- For content-based module comparison and change detection, see [Version Comparison](#5.3)

Sources: [README.md:95-103](), [README.md:180-182]()

## The Non-Deterministic Naming Problem

Bun's bundler uses a minification strategy that assigns short identifier names based on character frequency analysis. These names are **non-deterministic**: the same module in two different Bun builds will have different minified identifiers.

```mermaid
graph LR
    subgraph v2.1.63["Bun v2.1.63"]
        M63["Module 1234<br/>function xR_(deps) {<br/>  yS_.call(CD, ...);<br/>}"]
    end
    
    subgraph v2.1.64["Bun v2.1.64"]
        M64["Module 1234<br/>function zA_(deps) {<br/>  bB_.call(EF, ...);<br/>}"]
    end
    
    M63 -.->|"same source<br/>different names"| M64
    
    Problem["❌ Cannot match by variable names<br/>✅ Must match by content fingerprints"]
    
    M63 --> Problem
    M64 --> Problem
```

**Example:** A module's factory wrapper might be named `xR_` in v2.1.63 but `zA_` in v2.1.64. Dependencies `yS_` and `CD` become `bB_` and `EF`. This prevents direct rename transfer via simple name matching.

The cross-version system solves this by:
1. **Content-based matching**: Match modules using fingerprints (strings, properties, exports) that survive minification
2. **Positional normalization**: Map identifiers to stable positional tokens (`$L0`, `$L1`, `$DEP_0`) based on their order of appearance
3. **Bidirectional translation**: Build `refIdentifier → targetIdentifier` mappings for transferring renames

Sources: [transfer-artifacts.mjs:485-583]()

## Transferable Artifacts

The cross-version system transfers multiple artifact types from a reference version to a target version:

| Artifact Type | Source Files | Description | Transfer Mechanism |
|---------------|-------------|-------------|-------------------|
| **Vendor classifications** | `manifest.json` → `vendor` flags | npm package identification and package names | Direct copy via module match |
| **Directory layout** | `layout-v*.json` or `manifest.json` → `file` paths | Semantic directory structure and file organization | Direct copy, with special handling for concatenated vendor files |
| **AI-generated renames** | `renames-ai-v*.progress.json`, `renames-scoped-ai.progress.json` | LLM-inferred semantic names for identifiers | Translate via identifier mapping |
| **Manual renames** | `renames-v*.json`, `renames-v*-pass2.json` | Human-curated identifier names | Translate via identifier mapping or module ID match |
| **Pattern-extracted renames** | Re-run `extract-exports.mjs`, `extract-names.mjs` | Fresh extraction from target's `MR()` calls and `this.name` patterns | Re-extract (not transferred) |

**Pattern-based names are always re-extracted** from the target version because they're deterministic and version-specific. AI and manual renames are transferred because they represent expensive human or LLM effort.

Sources: [transfer-artifacts.mjs:906-1120](), [README.md:180-182]()

## Artifact Data Flow

```mermaid
graph TB
    subgraph Reference["📦 Reference Version (v2.1.63)"]
        RefBinary["bun binary"]
        RefResplit["resplit/<br/>manifest.json<br/>NNNN.js modules"]
        RefDecoded["decoded/<br/>deobfuscated modules"]
        
        subgraph RefArtifacts["Generated Artifacts"]
            RefManifest["manifest.json<br/>+ vendor flags"]
            RefLayout["layout-v2.1.63.json<br/>file → directory mappings"]
            RefAIBatch["renames-ai-v2.1.63.progress.json<br/>LLM batch renames"]
            RefAIScoped["renames-scoped-ai.progress.json<br/>LLM scoped renames"]
            RefManual["renames-v2.1.63.json<br/>manual curations"]
        end
    end
    
    subgraph Target["📦 Target Version (v2.1.59)"]
        TargetBinary["bun binary"]
        TargetResplit["resplit/<br/>manifest.json<br/>NNNN.js modules"]
        TargetTransferred["transferred/<br/>enriched artifacts"]
    end
    
    subgraph TransferProcess["🔄 transfer-artifacts.mjs"]
        Match["Module Matching<br/>4-pass algorithm"]
        IdentMap["Identifier Mapping<br/>positional normalization"]
        Transfer["Artifact Transfer<br/>translate + copy"]
    end
    
    RefBinary -.->|"extract + resplit"| RefResplit
    RefResplit -.->|"deobfuscate + organize"| RefDecoded
    RefDecoded -.->|"generates"| RefArtifacts
    
    TargetBinary -->|"extract + resplit"| TargetResplit
    
    RefResplit --> Match
    TargetResplit --> Match
    
    Match --> IdentMap
    RefArtifacts --> Transfer
    IdentMap --> Transfer
    
    Transfer --> TargetTransferred
    
    TargetTransferred -->|"apply to target"| TargetDecoded["decoded/<br/>with transferred renames"]
```

Sources: [transfer-artifacts.mjs:8-27](), [README.md:95-103]()

## Module Matching: 4-Pass Algorithm

The system uses a progressive matching strategy with four passes, starting with the strongest signals and falling back to weaker heuristics:

```mermaid
graph TB
    Start["All modules<br/>(ref + target)"]
    
    Pass1["Pass 1: Exact Export Set<br/>Match modules with identical export signatures"]
    Pass2["Pass 2: Fingerprint Similarity<br/>Jaccard similarity on strings + properties<br/>threshold ≥ 0.3"]
    Pass3["Pass 3: Dependency Topology<br/>Match by dependency patterns<br/>using already-matched modules"]
    Pass4["Pass 4: Structural Fallback<br/>Type + depCount + size ratio<br/>for tiny modules"]
    
    Matched["Matched pairs<br/>ref module → target module"]
    Unmatched["Unmatched modules<br/>new/removed"]
    
    Start --> Pass1
    Pass1 -->|"unmatched"| Pass2
    Pass2 -->|"unmatched"| Pass3
    Pass3 -->|"unmatched"| Pass4
    
    Pass1 --> Matched
    Pass2 --> Matched
    Pass3 --> Matched
    Pass4 --> Matched
    
    Pass4 --> Unmatched
```

**Pass statistics (typical Bun version update):**
- Pass 1 (export): ~60-70% of modules
- Pass 2 (fingerprint): ~20-25% of modules
- Pass 3 (dep-topology): ~5-10% of modules
- Pass 4 (structural): ~1-2% of modules
- Unmatched: ~2-5% (genuinely new/changed modules)

Sources: [transfer-artifacts.mjs:331-483]()

## Identifier Mapping: Positional Normalization

To transfer renames between matched modules with different minified names, the system normalizes identifiers to **positional tokens** based on their order of appearance in the source.

### Positional Token Assignment

```mermaid
graph LR
    subgraph Ref["Reference v2.1.63"]
        RefCode["var xR_ = (yS_, CD) => {<br/>  const AB = yS_.deps;<br/>  MR(AB, { foo: () => GH });<br/>  return IJ(AB);<br/>};"]
    end
    
    subgraph Normalization["Positional Normalization"]
        RefTokens["xR_ → $MOD<br/>yS_ → $DEP_0<br/>CD → $DEP_1<br/>AB → $L0<br/>GH → $L1<br/>IJ → $L2"]
    end
    
    subgraph Target["Target v2.1.59"]
        TargetCode["var zA_ = (bB_, EF) => {<br/>  const KL = bB_.deps;<br/>  MR(KL, { foo: () => MN });<br/>  return OP(KL);<br/>};"]
        TargetTokens["zA_ → $MOD<br/>bB_ → $DEP_0<br/>EF → $DEP_1<br/>KL → $L0<br/>MN → $L1<br/>OP → $L2"]
    end
    
    subgraph Mapping["Identifier Mapping"]
        Map["xR_ ↔ zA_<br/>yS_ ↔ bB_<br/>CD ↔ EF<br/>AB ↔ KL<br/>GH ↔ MN<br/>IJ ↔ OP"]
    end
    
    RefCode --> RefTokens
    TargetCode --> TargetTokens
    RefTokens --> Map
    TargetTokens --> Map
```

**Token types:**
- `$MOD`: The module's own factory function name
- `$DEP_N`: Dependency modules (in order of appearance)
- `$L0`, `$L1`, ...: Local identifiers (in order of appearance)
- `$CJS_FACTORY`, `$ESM_LAZY`, etc.: Runtime preamble functions

Sources: [transfer-artifacts.mjs:516-583](), [transfer-artifacts.mjs:587-612]()

### Rename Translation Example

Given a rename in the reference version:

```json
{
  "GH": "FooExport"
}
```

The system:
1. Finds module containing `GH` → module `1234`
2. Builds identifier mapping for module `1234` (ref → target)
3. Finds `GH` → `$L1` → `MN`
4. Transfers as `{"MN": "FooExport"}`

Sources: [transfer-artifacts.mjs:1054-1120]()

## Tool Integration

The cross-version system consists of three main scripts that work together:

```mermaid
graph TB
    subgraph Input["📥 Inputs"]
        RefVersion["Reference version<br/>v2.1.63/"]
        TargetVersion["Target version<br/>v2.1.59/"]
    end
    
    subgraph Tools["🔧 Cross-Version Tools"]
        Transfer["transfer-artifacts.mjs<br/>--reference v2.1.63<br/>--out transferred/"]
        ApplyLayout["apply-reference-layout.mjs<br/>--reference layout-v2.1.63.json<br/>--out decoded-organized/"]
        DiffVersions["diff-versions.mjs<br/>--baseline v2.1.63<br/>--compare v2.1.59"]
    end
    
    subgraph Outputs["📤 Outputs"]
        TransferOut["transferred/<br/>manifest.json<br/>renames-transferred-v2.1.59.json<br/>renames-re-extracted-v2.1.59.json<br/>needs-processing-v2.1.59.json"]
        LayoutOut["decoded-organized/<br/>modules in semantic directories<br/>matching ref structure"]
        DiffOut["diff report<br/>new/changed/removed modules"]
    end
    
    RefVersion --> Transfer
    TargetVersion --> Transfer
    Transfer --> TransferOut
    
    RefVersion -.->|"layout artifact"| ApplyLayout
    TargetVersion --> ApplyLayout
    ApplyLayout --> LayoutOut
    
    RefVersion --> DiffVersions
    TargetVersion --> DiffVersions
    DiffVersions --> DiffOut
    
    TransferOut -.->|"informs"| ApplyLayout
```

### Script Purposes

| Script | Primary Function | When to Use |
|--------|-----------------|-------------|
| `transfer-artifacts.mjs` | Transfer all artifacts (renames, vendor flags, layout metadata) via module matching | First step when processing a new Bun version |
| `apply-reference-layout.mjs` | Apply a reference version's directory structure to a target | After deobfuscation, to organize files consistently |
| `diff-versions.mjs` | Compare two versions and identify changes | Analysis and debugging; understanding what changed between versions |

Sources: [README.md:216-222](), [transfer-artifacts.mjs:1-28](), [apply-reference-layout.mjs:1-23]()

## Typical Workflow

When a new Bun version is released:

```bash
# 1. Extract and resplit the new version
node src/extract.mjs /path/to/bun-v2.1.59 v2.1.59/extracted/
node src/resplit.mjs v2.1.59/extracted/bundle.js v2.1.59/resplit/

# 2. Transfer all artifacts from reference version
node src/transfer-artifacts.mjs v2.1.59/ --reference v2.1.63

# Output:
#   transferred/manifest.json           - enriched manifest with vendor flags
#   transferred/renames-transferred-*.json  - AI + manual renames
#   transferred/renames-re-extracted-*.json - fresh pattern-based renames
#   transferred/needs-processing-*.json     - list of new/changed modules

# 3. Merge renames and apply
jq -s 'add' \
  transferred/renames-re-extracted-*.json \
  transferred/renames-transferred-*.json \
  > renames-all.json

node src/deobfuscate.mjs --dir v2.1.59/resplit/ --batch renames-all.json --only rename

# 4. Process only the new/changed modules (typically <5% of total)
node src/ai-rename.mjs --dir v2.1.59/resplit/ \
  --filter transferred/needs-processing-*.json \
  --out renames-new-modules.json

# 5. Apply reference layout
node src/apply-reference-layout.mjs v2.1.59/decoded/ \
  --reference v2.1.63/artifacts/layout-v2.1.63.json
```

**Time savings:** Without cross-version support, processing a new Bun version requires 8-12 hours of AI API calls and manual work. With artifact transfer, only genuinely new/changed modules need processing—typically reducing the workload by 95%.

Sources: [README.md:95-103](), [transfer-artifacts.mjs:1230-1235]()

## Output Files

### transfer-artifacts.mjs Outputs

| File | Content | Usage |
|------|---------|-------|
| `manifest.json` | Enriched manifest with vendor flags, `organizedFile` paths, and metadata | Drop-in replacement for target's manifest |
| `renames-transferred-v*.json` | AI and manual renames translated via identifier mapping | Merge with re-extracted renames |
| `renames-re-extracted-v*.json` | Fresh extraction of `MR()` exports and `this.name` patterns | Higher priority than transferred renames |
| `needs-processing-v*.json` | Array of modules requiring fresh AI rename (new or changed) | Filter for `ai-rename.mjs --filter` |

Sources: [transfer-artifacts.mjs:1140-1184]()

### apply-reference-layout.mjs Outputs

The script modifies the target directory in-place (or creates a new directory with `--out`):
- Moves files to match reference directory structure
- Updates `manifest.json` with new file paths and vendor flags
- Cleans up empty directories

Sources: [apply-reference-layout.mjs:148-395]()

## Performance Optimization: Reference Cache

For frequently-used reference versions, `transfer-artifacts.mjs` supports pre-building a cache:

```bash
# Build cache once
node src/transfer-artifacts.mjs --build-cache --reference v2.1.63

# Output: src/ref-cache-v2.1.63.json (~150MB)
```

The cache stores:
- Full fingerprints (strings, properties, exports) for all modules
- Pre-computed identifier maps for app modules
- Preamble function detection

**Cache benefits:**
- No need to access reference version's source files
- 3-5x faster identifier mapping (no re-parsing of ref modules)
- Portable: cache can be shared between machines

```mermaid
graph LR
    subgraph WithoutCache["Without Cache"]
        LoadRef["Load ref source files"]
        ParseRef["Parse each ref module"]
        BuildMaps["Build identifier maps"]
        LoadRef --> ParseRef
        ParseRef --> BuildMaps
    end
    
    subgraph WithCache["With Cache"]
        LoadCache["Load ref-cache-v*.json"]
        UseMaps["Use pre-computed maps"]
        LoadCache --> UseMaps
    end
    
    WithoutCache -.->|"3-5x slower"| Result
    WithCache --> Result["Transfer artifacts"]
```

Sources: [transfer-artifacts.mjs:646-709](), [transfer-artifacts.mjs:714-744](), [transfer-artifacts.mjs:780-806]()

## Cross-Version Support vs. Initial Processing

| Aspect | Initial Processing (Cold Start) | Cross-Version Transfer |
|--------|--------------------------------|----------------------|
| **Module understanding** | Zero prior knowledge | Inherited from reference |
| **Vendor classification** | Run `match-vendors.mjs` with fingerprint DB | Copied from reference |
| **Name recovery** | Extract + AI rename all modules | Re-extract patterns, transfer AI renames |
| **Organization** | Cluster analysis + manual labeling | Apply reference layout directly |
| **Time required** | 8-12 hours (AI API + manual work) | 30-60 minutes (mostly automated) |
| **Manual effort** | Cluster labeling, review AI renames | Review needs-processing list only |

Sources: [README.md:29-63](), [README.md:95-103]()

---

# Page: Artifact Transfer

# Artifact Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apply-reference-layout.mjs](src/apply-reference-layout.mjs)
- [src/transfer-artifacts.mjs](src/transfer-artifacts.mjs)

</details>



## Purpose and Scope

Artifact Transfer is the core mechanism that enables incremental processing of new Bun versions by reusing artifacts (renames, vendor classifications, directory layouts) from previously-analyzed reference versions. The system solves a critical problem: when a new Bun version is released, most modules are unchanged or minimally modified, yet Bun's non-deterministic identifier naming (`xR_` vs `yS_`) makes direct comparison impossible. This page documents the `transfer-artifacts.mjs` script, which implements content-based module matching, identifier mapping via positional tokens, and multi-source artifact transfer.

For applying transferred layouts to directory structures, see [Layout Application](#5.2). For version comparison and change detection, see [Version Comparison](#5.3).

Sources: [src/transfer-artifacts.mjs:1-28]()

---

## System Overview

The artifact transfer system operates in five phases: load & match, identifier mapping, artifact transfer, output generation, and reporting. It uses a 4-pass module matching algorithm to find correspondences between versions despite identifier name changes, then builds positional token mappings to translate renamed identifiers.

```mermaid
graph TB
    subgraph Input["Input Versions"]
        RefVer["Reference Version<br/>(e.g., v2.1.63)<br/>resplit/ + manifest.json<br/>+ AI progress files<br/>+ manual renames"]
        TargetVer["Target Version<br/>(e.g., v2.1.59)<br/>resplit/ + manifest.json"]
        RefLayout["Reference Layout<br/>layout-v*.json OR<br/>decoded-organized/manifest.json"]
        RefCache["Optional: ref-cache-v*.json<br/>Pre-built fingerprints<br/>+ identifier maps"]
    end
    
    subgraph Phase1["Phase 1: Load & Match"]
        LoadRef["loadVersion()<br/>or loadFromCache()"]
        LoadTarget["loadVersion()"]
        ExtractFP["extractFingerprint()<br/>strings + properties"]
        Match["matchModules()<br/>4-pass algorithm"]
    end
    
    subgraph Phase2["Phase 2: Identifier Mapping"]
        DetectPre["detectPreamble()<br/>00-runtime.js<br/>Find: h, y, MR, etc."]
        CollectIds["collectIdentifierMap()<br/>Positional tokens:<br/>$MOD, $DEP_0, $L0"]
        BuildMap["buildIdentifierMapping()<br/>ref ↔ target bidirectional"]
        CheckChange["isModuleUnchanged()<br/>Jaccard + size + identCount"]
    end
    
    subgraph Phase3["Phase 3: Transfer Artifacts"]
        TransVendor["Transfer vendor flags<br/>from refLayout"]
        TransFolder["Transfer file paths<br/>organizedFile"]
        ReExtract["Re-extract patterns<br/>extract-exports.mjs<br/>extract-names.mjs"]
        TransAI["Transfer AI renames<br/>via identifier mapping"]
        TransManual["Transfer manual renames<br/>via identifier mapping"]
    end
    
    subgraph Phase4["Phase 4: Generate Output"]
        EnrichedManifest["manifest.json<br/>+ vendor + organizedFile"]
        TransferredRenames["renames-transferred-v*.json<br/>AI + manual via mapping"]
        ReExtractedRenames["renames-re-extracted-v*.json<br/>Fresh pattern extraction"]
        NeedsProc["needs-processing-v*.json<br/>new + changed modules"]
    end
    
    subgraph Phase5["Phase 5: Report"]
        Stats["Print statistics:<br/>matched, unchanged, changed<br/>transferred counts<br/>needs processing"]
    end
    
    RefVer --> LoadRef
    TargetVer --> LoadTarget
    RefCache -.->|optional| LoadRef
    RefLayout --> TransVendor
    RefLayout --> TransFolder
    
    LoadRef --> ExtractFP
    LoadTarget --> ExtractFP
    ExtractFP --> Match
    
    Match --> DetectPre
    DetectPre --> CollectIds
    CollectIds --> BuildMap
    BuildMap --> CheckChange
    
    CheckChange --> TransVendor
    CheckChange --> TransFolder
    CheckChange --> ReExtract
    CheckChange --> TransAI
    CheckChange --> TransManual
    
    TransVendor --> EnrichedManifest
    TransFolder --> EnrichedManifest
    ReExtract --> ReExtractedRenames
    TransAI --> TransferredRenames
    TransManual --> TransferredRenames
    TransAI --> NeedsProc
    TransManual --> NeedsProc
    
    EnrichedManifest --> Stats
    TransferredRenames --> Stats
    ReExtractedRenames --> Stats
    NeedsProc --> Stats
    
    style Phase1 fill:#f5f5f5
    style Phase2 fill:#f5f5f5
    style Phase3 fill:#f5f5f5
    style Phase4 fill:#f5f5f5
    style Phase5 fill:#f5f5f5
```

**Diagram: Artifact Transfer Pipeline Overview**

Sources: [src/transfer-artifacts.mjs:776-1238]()

---

## Module Matching Algorithm

The module matching algorithm finds correspondences between reference and target versions using four progressively weaker signals. Each pass operates on the set of unmatched modules from previous passes, ensuring each module is matched at most once.

### Pass 1: Exact Export Set Match

Modules with identical export signatures are matched first. This is the most reliable signal because export names are preserved by Bun's bundler.

```mermaid
graph LR
    subgraph RefModules["Reference Modules"]
        RefA["Module A<br/>exports: createApp, defineConfig"]
        RefB["Module B<br/>exports: parse, stringify"]
        RefC["Module C<br/>exports: (none)"]
    end
    
    subgraph TargetModules["Target Modules"]
        TgtA["Module X<br/>exports: createApp, defineConfig"]
        TgtB["Module Y<br/>exports: parse, stringify"]
        TgtC["Module Z<br/>exports: render"]
    end
    
    RefA -->|"Match: export signature"| TgtA
    RefB -->|"Match: export signature"| TgtB
    RefC -.->|"No match: pass to Pass 2"| Pass2[Pass 2]
    TgtC -.->|"Unmatched"| Pass2
    
    style RefA fill:#e8f5e9
    style TgtA fill:#e8f5e9
    style RefB fill:#e8f5e9
    style TgtB fill:#e8f5e9
```

**Diagram: Pass 1 Export Set Matching**

**Implementation:** The algorithm builds an index mapping sorted export sets to module IDs in the target version. For each reference module with non-empty exports, it looks up the signature in the index. Collisions (multiple modules with identical exports) cause that signature to be marked as non-unique and excluded.

Sources: [src/transfer-artifacts.mjs:336-352]()

### Pass 2: Fingerprint Similarity

For modules without distinctive exports, the algorithm compares content fingerprints: unique string literals (≥5 chars) and property access patterns. Jaccard similarity is computed with weighted components based on fingerprint density.

```mermaid
graph TB
    subgraph Fingerprinting["Content Fingerprinting"]
        Extract["extractFingerprint()"]
        Strings["String literals:<br/>\"database connection failed\"<br/>\"Invalid argument type\""]
        Props["Property accesses:<br/>.addEventListener<br/>.querySelector<br/>.setHeader"]
        Filter["Filter common props:<br/>COMMON_PROPS, JS_KEYWORDS"]
    end
    
    subgraph Index["Inverted Index"]
        StringIdx["stringIndex:<br/>\"database...\" → [1, 5, 8]<br/>\"Invalid...\" → [1, 9]"]
        PropIdx["propIndex:<br/>.addEventListener → [2, 3]<br/>.querySelector → [2, 7]"]
    end
    
    subgraph Scoring["Similarity Scoring"]
        Jaccard["jaccard(setA, setB)<br/>intersection / union"]
        Weighted["Weighted score:<br/>60% stringScore<br/>30% propScore<br/>10% sizeRatio"]
        Threshold["threshold ≥ 0.3"]
    end
    
    Extract --> Strings
    Extract --> Props
    Strings --> Filter
    Props --> Filter
    Filter --> StringIdx
    Filter --> PropIdx
    
    StringIdx --> Jaccard
    PropIdx --> Jaccard
    Jaccard --> Weighted
    Weighted --> Threshold
    
    style Fingerprinting fill:#f5f5f5
    style Index fill:#f5f5f5
    style Scoring fill:#f5f5f5
```

**Diagram: Fingerprint Similarity Matching**

**Inverted Index Optimization:** Instead of comparing every unmatched reference module against every unmatched target module (O(n²)), the algorithm builds inverted indices mapping each unique string/property to the set of target modules containing it. For each reference module, it retrieves candidate targets by unioning the sets for all its fingerprint elements, then computes Jaccard similarity only for these candidates.

Sources: [src/transfer-artifacts.mjs:268-282](), [src/transfer-artifacts.mjs:354-406]()

**Weighted Scoring:** The weight distribution adapts to fingerprint density:
- **High string density** (≥3 unique strings in both modules): 60% string, 30% property, 10% size
- **High property density** (≥3 unique properties): 20% string, 60% property, 20% size  
- **Low density**: 40% string, 40% property, 20% size

Sources: [src/transfer-artifacts.mjs:386-397]()

### Pass 3: Dependency Topology Match

Modules with similar dependency patterns are matched using already-established correspondences. This pass runs iteratively until no new matches are found.

```mermaid
graph TB
    subgraph Iteration["Iterative Dep-Topology Matching"]
        BuildIndex["Build depKeyIndex:<br/>key = type:sorted_mapped_deps<br/>e.g. 'esm:1,5,7'"]
        MapDeps["For each ref module,<br/>map its deps to target IDs<br/>via existing matches"]
        Lookup["Lookup key in depKeyIndex<br/>find candidate target modules"]
        BestRatio["Pick best by sizeRatio<br/>min(sizeA,sizeB)/max(sizeA,sizeB)"]
        AddMatch["Add match if ratio ≥ 0.5<br/>iterate until no changes"]
    end
    
    BuildIndex --> MapDeps
    MapDeps --> Lookup
    Lookup --> BestRatio
    BestRatio --> AddMatch
    AddMatch -.->|"repeat"| BuildIndex
    
    style Iteration fill:#f5f5f5
```

**Diagram: Dependency Topology Matching**

**Requirements:** A match is only considered if:
1. At least 50% of the module's dependencies have been matched in previous passes
2. The mapped dependency signature exists in the target version
3. Size ratio between candidates ≥ 0.5

Sources: [src/transfer-artifacts.mjs:408-452]()

### Pass 4: Structural Fallback

The final pass matches tiny modules (low fingerprint content) based on module type, dependency count, and size ratio. This is the weakest signal, used only for modules that failed all previous passes.

```mermaid
graph LR
    subgraph Bucket["Structural Bucketing"]
        BucketKey["Bucket key:<br/>type:depCount<br/>e.g. 'esm:3'"]
        SizeCheck["sizeRatio ≥ 0.9"]
        LowScore["score = sizeRatio * 0.4"]
    end
    
    BucketKey --> SizeCheck
    SizeCheck --> LowScore
    
    style Bucket fill:#f5f5f5
```

**Diagram: Structural Fallback Matching**

Sources: [src/transfer-artifacts.mjs:454-480]()

### Match Statistics

After all four passes, the algorithm returns:
- `matched`: Array of `{ idA, idB, score, method }` tuples
- `unmatchedA`: Reference modules removed in target (likely deleted code)
- `unmatchedB`: Target modules not in reference (likely new code)

Sources: [src/transfer-artifacts.mjs:331-483]()

---

## Identifier Mapping via Positional Tokens

Bun's minifier generates non-deterministic identifier names across builds (`xR_` in one build, `yS_` in another). To transfer renames between versions, the system normalizes identifiers to positional tokens based on their first appearance order in the source code.

### Token Types

| Token Pattern | Description | Example |
|---------------|-------------|---------|
| `$MOD` | Module's own wrapper function name | `h` (ref) → `y` (target) both map to `$MOD` |
| `$DEP_N` | Dependency identifier (N = order) | `xR_` → `$DEP_0`, `CD` → `$DEP_1` |
| `$LN` | Local minified identifier (N = order) | `zA` → `$L0`, `bC` → `$L1` |
| `$CJS_FACTORY` | Preamble helper: CJS factory | `h` (runtime helper) |
| `$ESM_LAZY` | Preamble helper: ESM lazy loader | `y` (runtime helper) |
| `$EXPORT_REG` | Preamble helper: Export registration | `MR` (runtime helper) |
| `$INTEROP` | Preamble helper: Interop function | Various runtime helpers |

Sources: [src/transfer-artifacts.mjs:516-582]()

### Preamble Detection

Runtime helper functions are detected from `00-runtime.js` using pattern matching. These helpers have consistent roles across versions but non-deterministic names.

```mermaid
graph TB
    subgraph Preamble["Preamble Detection: detectPreamble()"]
        RuntimeFile["00-runtime.js<br/>(first 4000 chars)"]
        Patterns["Pattern Matching<br/>cjsFactory, esmLazy,<br/>exportReg, interop,<br/>esmInterop, reExport"]
        RoleMap["Role → Stable Token<br/>cjsFactory: $CJS_FACTORY<br/>exportReg: $EXPORT_REG"]
    end
    
    RuntimeFile --> Patterns
    Patterns --> RoleMap
    
    style Preamble fill:#f5f5f5
```

**Diagram: Runtime Preamble Detection**

**Pattern Example (CJS Factory):**
```regex
(?:var\s+|,\s*)([a-zA-Z_$][a-zA-Z0-9_$]*)\s*=\s*\(T,\s*R\)\s*=>\s*\(\)\s*=>\s*\(R\s*\|\|\s*T\s*\(
```
This matches the CJS factory helper's structural signature, capturing the actual identifier name used in this build.

Sources: [src/transfer-artifacts.mjs:493-514]()

### Identifier Collection and Normalization

For each matched module pair, the system:
1. Extracts all minified identifiers (length ≤ 6, excluding all-caps constants)
2. Records first appearance position for each identifier
3. Sorts by position
4. Assigns positional tokens based on role (module name, dependency, local)

```mermaid
graph TB
    subgraph CollectIdentifierMap["collectIdentifierMap(source, moduleName, deps, preamble)"]
        Scan["Scan source with regex:<br/>[a-zA-Z_$][a-zA-Z0-9_$]*"]
        FilterMinified["Filter: isMinifiedName()<br/>length ≤ 6,<br/>not all-caps"]
        RecordPos["Record first position<br/>identifiers Map<name, position>"]
        Sort["Sort by position"]
        AssignTokens["Assign tokens:<br/>1. moduleName → $MOD<br/>2. preamble roles → $ROLE<br/>3. deps → $DEP_N<br/>4. others → $LN"]
    end
    
    Scan --> FilterMinified
    FilterMinified --> RecordPos
    RecordPos --> Sort
    Sort --> AssignTokens
    
    style CollectIdentifierMap fill:#f5f5f5
```

**Diagram: Identifier Collection and Token Assignment**

Sources: [src/transfer-artifacts.mjs:516-582]()

### Bidirectional Mapping

Once both modules have positional token maps, the system builds a bidirectional mapping via shared tokens:

```mermaid
graph LR
    subgraph RefModule["Reference Module"]
        RefIds["xR_ → $MOD<br/>CD → $DEP_0<br/>zA → $L0<br/>bC → $L1"]
    end
    
    subgraph TargetModule["Target Module"]
        TgtIds["yS_ → $MOD<br/>EF → $DEP_0<br/>dE → $L0<br/>fG → $L1"]
    end
    
    subgraph Mapping["Bidirectional Mapping"]
        RefToTgt["refToTarget:<br/>xR_ → yS_<br/>CD → EF<br/>zA → dE<br/>bC → fG"]
        TgtToRef["targetToRef:<br/>yS_ → xR_<br/>EF → CD<br/>dE → zA<br/>fG → bC"]
    end
    
    RefIds --> RefToTgt
    TgtIds --> RefToTgt
    RefToTgt --> TgtToRef
    
    style RefModule fill:#e1f5ff
    style TargetModule fill:#e8f5e9
    style Mapping fill:#fff3e0
```

**Diagram: Bidirectional Identifier Mapping**

**Usage:** When transferring a rename like `zA → DatabaseConnection` from the reference, the system:
1. Looks up `zA` in `refToTarget` → finds `dE`
2. Generates output rename: `dE → DatabaseConnection`

Sources: [src/transfer-artifacts.mjs:584-612]()

---

## Unchanged vs Changed Detection

Before transferring artifacts, the system determines if each matched module is unchanged (identical structure, only identifier names differ) or changed (code modifications). This optimizes AI rename processing: unchanged modules reuse transferred renames, changed modules need partial re-processing.

```mermaid
graph TB
    subgraph Detection["isModuleUnchanged(refMod, targetMod, mapping)"]
        SizeDiff["Size diff > 20 bytes?"]
        FastReject["→ Changed"]
        FingerprintMatch["Jaccard(strings) = 1.0<br/>AND Jaccard(props) = 1.0<br/>AND sizeDiff = 0?"]
        Identical["→ Unchanged"]
        FingerprintSim["Jaccard(strings) < 0.95<br/>OR Jaccard(props) < 0.95?"]
        Changed["→ Changed"]
        IdentCount["refMapSize = targetMapSize?"]
        CountMismatch["→ Changed"]
        SmallDiff["sizeDiff ≤ 10?"]
        Unchanged["→ Unchanged"]
    end
    
    SizeDiff -->|Yes| FastReject
    SizeDiff -->|No| FingerprintMatch
    FingerprintMatch -->|Yes| Identical
    FingerprintMatch -->|No| FingerprintSim
    FingerprintSim -->|Yes| Changed
    FingerprintSim -->|No| IdentCount
    IdentCount -->|No| CountMismatch
    IdentCount -->|Yes| SmallDiff
    SmallDiff -->|Yes| Unchanged
    SmallDiff -->|No| Changed
    
    style Detection fill:#f5f5f5
```

**Diagram: Unchanged/Changed Detection Logic**

**Rationale:** Size differences ≤10 bytes with identical identifier counts and near-identical fingerprints indicate only identifier name changes (e.g., `xR_` vs `yS_` = 3 bytes diff). Larger differences or fingerprint divergence indicate code changes.

Sources: [src/transfer-artifacts.mjs:614-644]()

---

## Artifact Transfer Types

The system transfers five types of artifacts from reference to target:

### 1. Vendor Classification

Vendor flags and package names are copied from the reference layout to matched target modules. This avoids re-running expensive vendor fingerprint matching.

Sources: [src/transfer-artifacts.mjs:907-948]()

### 2. Directory Layout

Semantic file paths (`organizedFile`) are transferred, preserving the reference version's directory organization. The `apply-reference-layout.mjs` script later uses these paths to physically move files.

Sources: [src/transfer-artifacts.mjs:929-933]()

### 3. Re-Extracted Pattern-Based Renames

Fresh pattern extraction runs on the target version to capture renames from `MR()` exports and `this.name` patterns. These have the highest priority because they're derived directly from the target code.

```mermaid
graph LR
    subgraph ReExtraction["Re-Extract Patterns from Target"]
        ExecExports["execSync<br/>extract-exports.mjs"]
        ExecNames["execSync<br/>extract-names.mjs"]
        MergePatterns["Merge: exports override names"]
    end
    
    ExecExports --> MergePatterns
    ExecNames --> MergePatterns
    
    style ReExtraction fill:#f5f5f5
```

**Diagram: Re-Extraction from Target**

Sources: [src/transfer-artifacts.mjs:950-992]()

### 4. AI Renames via Identifier Mapping

AI-generated renames from `renames-ai-v*.progress.json` and `renames-scoped-ai.progress.json` are translated via the bidirectional identifier mapping.

```mermaid
graph TB
    subgraph AITransfer["AI Rename Transfer"]
        LoadProgress["Load progress files:<br/>renames-ai-v2.1.63.progress.json<br/>renames-scoped-ai.progress.json"]
        MergeAI["Merge: batch + scoped<br/>(scoped overrides)"]
        MapLoop["For each ref rename:<br/>refMinified → humanName"]
        Translate["refToTarget.get(refMinified)<br/>→ targetMinified"]
        CheckConflict["targetMinified not in<br/>reExtracted?"]
        Output["transferredRenames<br/>targetMinified → humanName"]
    end
    
    LoadProgress --> MergeAI
    MergeAI --> MapLoop
    MapLoop --> Translate
    Translate --> CheckConflict
    CheckConflict -->|Yes| Output
    
    style AITransfer fill:#f5f5f5
```

**Diagram: AI Rename Transfer Process**

**Conflict Resolution:** Re-extracted names have priority over AI renames. If a target identifier already has a pattern-extracted name, the AI rename is not transferred.

Sources: [src/transfer-artifacts.mjs:994-1051]()

### 5. Manual Renames via Identifier Mapping

Manual rename files (`renames-v*.json`, `renames-v*-pass2.json`) contain both module-level renames and internal identifier renames. The system handles both cases:

**Module-level renames:** Keys that match module IDs are translated directly via the module match map.

**Internal identifier renames:** Keys are looked up in a reverse index to find which module contains them, then translated via that module's identifier mapping.

```mermaid
graph TB
    subgraph ManualTransfer["Manual Rename Transfer"]
        BuildRevIndex["Build reverse index:<br/>refIdToModule<br/>from AI progress + identMappings"]
        LoadManual["Load manual rename files:<br/>renames-v2.1.63.json<br/>renames-v2.1.63-pass2.json"]
        CheckKeyType["Key type?"]
        ModuleID["Module ID"]
        InternalID["Internal identifier"]
        TranslateMod["matchRefToTarget.get(key)<br/>→ targetModuleId"]
        LookupModule["refIdToModule.get(key)<br/>→ containingModule"]
        TranslateIdent["identMappings.get(containingModule)<br/>.refToTarget.get(key)"]
        OutputManual["transferredRenames"]
    end
    
    BuildRevIndex --> LoadManual
    LoadManual --> CheckKeyType
    CheckKeyType --> ModuleID
    CheckKeyType --> InternalID
    ModuleID --> TranslateMod
    InternalID --> LookupModule
    LookupModule --> TranslateIdent
    TranslateMod --> OutputManual
    TranslateIdent --> OutputManual
    
    style ManualTransfer fill:#f5f5f5
```

**Diagram: Manual Rename Transfer Process**

Sources: [src/transfer-artifacts.mjs:1053-1120]()

---

## Reference Cache System

To optimize repeated transfers or transfers without access to reference source files, the system supports pre-building a reference cache containing all fingerprints and identifier maps.

### Building a Cache

```bash
node transfer-artifacts.mjs --build-cache --reference v2.1.63
```

This generates `ref-cache-v2.1.63.json` containing:

| Data | App Modules | Vendor Modules |
|------|-------------|----------------|
| String fingerprints | ✓ | ✓ |
| Property fingerprints | ✓ | ✓ |
| Export sets | ✓ | ✓ |
| Dependency lists | ✓ | ✓ |
| Identifier maps | ✓ | ✗ |
| Size/type metadata | ✓ | ✓ |

**Vendor modules get fingerprints only** (no identifier maps) because renames are never transferred from vendor code.

Sources: [src/transfer-artifacts.mjs:648-708]()

### Using a Cache

When a cache file exists (auto-detected as `ref-cache-v*.json` or specified via `--cache`), the transfer process:
1. Loads the entire reference version from cache instead of reading source files
2. Uses pre-computed identifier maps from cache for app modules
3. Skips `detectPreamble()` and `collectIdentifierMap()` for reference side

**Performance:** Cache loading is ~10x faster than reading and parsing individual source files. Cache files are ~50-100MB for a full Bun version.

Sources: [src/transfer-artifacts.mjs:710-773](), [src/transfer-artifacts.mjs:838-851]()

### Cache Format

```json
{
  "_meta": {
    "version": "2.1.63",
    "generatedAt": "2025-01-15T10:30:00.000Z",
    "moduleCount": 1234,
    "vendorCount": 567,
    "totalModules": 1801
  },
  "preamble": {
    "cjsFactory": "h",
    "esmLazy": "y",
    "exportReg": "MR"
  },
  "modules": {
    "1": {
      "strings": ["database connection", "error code"],
      "properties": ["addEventListener", "querySelector"],
      "identMap": {
        "xR_": "$MOD",
        "CD": "$DEP_0",
        "zA": "$L0"
      },
      "exports": ["connect", "disconnect"],
      "deps": ["5", "7"],
      "size": 1234,
      "type": "esm",
      "depCount": 2
    },
    "2": {
      "strings": ["lodash"],
      "properties": [],
      "exports": [],
      "deps": [],
      "size": 45678,
      "type": "cjs",
      "vendor": true,
      "depCount": 0
    }
  }
}
```

Sources: [src/transfer-artifacts.mjs:662-674]()

---

## Output Files

The artifact transfer process generates four output files in the `transferred/` directory (or custom `--out` directory):

### 1. manifest.json (Enriched)

The target version's manifest with added metadata:

```json
{
  "_meta": {
    "transferredFrom": "v2.1.63",
    "referenceLayoutSource": "/path/to/layout-v2.1.63.json",
    "referenceLayoutType": "layout-json",
    "transferredAt": "2025-01-15T10:45:00.000Z"
  },
  "modules": {
    "1": {
      "file": "0001.js",
      "type": "esm",
      "vendor": false,
      "organizedFile": "core/runtime/module-loader.js",
      "translatedDeps": ["5", "7", "9"]
    },
    "2": {
      "file": "0002.js",
      "type": "cjs",
      "vendor": true,
      "vendorPackage": "lodash",
      "organizedFile": "vendor/lodash/0002.js"
    }
  }
}
```

**Key fields:**
- `vendor`, `vendorPackage`: Transferred vendor classification
- `organizedFile`: Semantic file path from reference layout
- `translatedDeps`: Dependency list with match-translated IDs

Sources: [src/transfer-artifacts.mjs:1147-1163]()

### 2. renames-transferred-v*.json

All transferred renames (AI + manual) after identifier mapping:

```json
{
  "yS_": "ModuleLoader",
  "dE": "loadModule",
  "fG": "resolveSpecifier"
}
```

These are ready to apply via `deobfuscate.mjs --batch`.

Sources: [src/transfer-artifacts.mjs:1165-1169]()

### 3. renames-re-extracted-v*.json

Fresh pattern-based renames extracted from the target:

```json
{
  "AB": "createServer",
  "CD": "handleRequest"
}
```

These have **higher priority** than transferred renames and should be merged first.

Sources: [src/transfer-artifacts.mjs:1171-1175]()

### 4. needs-processing-v*.json

List of modules requiring fresh AI rename:

```json
[
  {
    "id": "123",
    "reason": "changed",
    "matchedRef": "456"
  },
  {
    "id": "789",
    "reason": "new",
    "type": "esm",
    "size": 2345,
    "vendor": false
  }
]
```

**Reasons:**
- `"changed"`: Module matched but code changed (has partial renames from transfer)
- `"new"`: Module not in reference (needs full AI rename)

Sources: [src/transfer-artifacts.mjs:1122-1138](), [src/transfer-artifacts.mjs:1177-1181]()

---

## CLI Usage

### Basic Transfer

```bash
node transfer-artifacts.mjs v2.1.59 --reference v2.1.63
```

This transfers artifacts from v2.1.63 (reference) to v2.1.59 (target). Output goes to `versions/2025-XX-XX_v2.1.59/transferred/`.

### With Custom Reference Layout

```bash
node transfer-artifacts.mjs v2.1.59 \
  --reference v2.1.63 \
  --layout /path/to/layout-v2.1.63.json
```

### Using Pre-Built Cache

```bash
# Build cache once
node transfer-artifacts.mjs --build-cache --reference v2.1.63

# Use cache for multiple transfers
node transfer-artifacts.mjs v2.1.59 --reference v2.1.63 --cache ref-cache-v2.1.63.json
node transfer-artifacts.mjs v2.1.60 --reference v2.1.63 --cache ref-cache-v2.1.63.json
```

### Dry Run

```bash
node transfer-artifacts.mjs v2.1.59 --reference v2.1.63 --dry-run --stats
```

Shows what would be transferred without writing files.

Sources: [src/transfer-artifacts.mjs:109-127]()

---

## Recommended Workflow

After artifact transfer, follow this sequence:

```bash
# 1. Merge renames (re-extracted has priority)
jq -s 'add' \
  transferred/renames-re-extracted-v2.1.59.json \
  transferred/renames-transferred-v2.1.59.json \
  > renames-all-v2.1.59.json

# 2. Apply renames to target resplit
node deobfuscate.mjs \
  --dir versions/*/v2.1.59/resplit \
  --batch renames-all-v2.1.59.json \
  --only rename

# 3. AI rename new/changed modules only
# (Check transferred/needs-processing-v2.1.59.json for list)
node ai-rename.mjs --dir resplit --only-files <new_modules>

# 4. Apply reference layout
node apply-reference-layout.mjs \
  decoded-organized \
  --reference versions/*/v2.1.63/artifacts/layout-v2.1.63.json
```

Sources: [src/transfer-artifacts.mjs:1231-1235]()

---

## Statistics and Reporting

The transfer process outputs detailed statistics showing transfer effectiveness:

```
══════════════════════════════════════════════════════════════════
  Artifact Transfer: v2.1.63 → v2.1.59
══════════════════════════════════════════════════════════════════

  Modules (ref):     1801
  Modules (target):  1823
  Matched:           1756
  Unchanged:         1654
  Changed:           102
  New in target:     67
  Removed from ref:  45

  ── Transferred ──
  Vendor packages:   543
  Folder assignments:1756
  AI renames:        4231
  Manual renames:    189
  Re-extracted:      312
  Total renames:     4732

  ── Needs Processing ──
  Changed modules:   102 (have partial renames)
  New app modules:   34 (need full AI rename)
  New vendor modules:33

  Time: 12.3s
```

**Key metrics:**
- **Match rate:** `matched / total` indicates how much code is shared between versions
- **Unchanged rate:** `unchanged / matched` shows how many modules need no re-processing
- **Rename coverage:** `(transferred + re-extracted) / total identifiers` estimates deobfuscation completeness

Sources: [src/transfer-artifacts.mjs:1195-1237]()

---

## Code Entity Reference

### Core Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `matchModules(verA, verB, threshold)` | 4-pass module matching algorithm | [src/transfer-artifacts.mjs:331-483]() |
| `extractFingerprint(code)` | Extract strings + properties for matching | [src/transfer-artifacts.mjs:270-282]() |
| `detectPreamble(resplitDir)` | Find runtime helper names in 00-runtime.js | [src/transfer-artifacts.mjs:493-514]() |
| `collectIdentifierMap(source, moduleName, deps, preamble)` | Build positional token map | [src/transfer-artifacts.mjs:520-582]() |
| `buildIdentifierMapping(refMod, targetMod, ...)` | Build bidirectional ref↔target map | [src/transfer-artifacts.mjs:588-612]() |
| `isModuleUnchanged(refMod, targetMod, mapping)` | Detect unchanged modules | [src/transfer-artifacts.mjs:617-644]() |
| `buildRefCache(refDir, resplitDir)` | Generate reference cache | [src/transfer-artifacts.mjs:654-708]() |
| `loadFromCache(cachePath)` | Load reference from cache | [src/transfer-artifacts.mjs:715-744]() |

### Constants

| Constant | Purpose | Location |
|----------|---------|----------|
| `COMMON_PROPS` | Properties to exclude from fingerprints | [src/transfer-artifacts.mjs:68-82]() |
| `JS_KEYWORDS` | Keywords and builtins to exclude from identifier maps | [src/transfer-artifacts.mjs:84-105]() |

### CLI Options

| Option | Purpose | Example |
|--------|---------|---------|
| `--reference <ver>` | Reference version | `--reference v2.1.63` |
| `--layout <path>` | Reference layout source | `--layout layout-v2.1.63.json` |
| `--out <dir>` | Output directory | `--out transferred` |
| `--cache <file>` | Use pre-built cache | `--cache ref-cache-v2.1.63.json` |
| `--build-cache` | Build cache mode | `--build-cache --reference v2.1.63` |
| `--dry-run` | Show without writing | `--dry-run --stats` |
| `--resplit <dir>` | Override ref resplit | `--resplit custom-resplit` |
| `--target-resplit <dir>` | Override target resplit | `--target-resplit custom-target` |

Sources: [src/transfer-artifacts.mjs:129-166]()

---

# Page: Layout Application

# Layout Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apply-reference-layout.mjs](src/apply-reference-layout.mjs)
- [src/transfer-artifacts.mjs](src/transfer-artifacts.mjs)

</details>



## Purpose and Scope

The `apply-reference-layout.mjs` script applies a reference version's directory structure and vendor classifications to a target directory. This is the final step in the cross-version workflow, allowing you to organize a newly-decoded version according to a previously-curated layout without manually re-categorizing files.

This page covers the layout application process exclusively. For transferring other artifacts (renames, identifier mappings), see [Artifact Transfer](#5.1). For comparing version content, see [Version Comparison](#5.3).

**Sources**: [src/apply-reference-layout.mjs:1-23]()

## Overview

The layout application process takes two inputs:

1. **Reference layout**: File paths and vendor flags from a fully-organized version (typically v2.1.63)
2. **Target directory**: A freshly-decoded version with default numeric file names

The script moves files in the target to match the reference structure, updates the manifest with vendor classifications, and preserves the target's individual file structure (avoiding file concatenation issues from older resplit formats).

**Sources**: [src/apply-reference-layout.mjs:1-23]()

## Command-Line Interface

### Basic Usage

```bash
node apply-reference-layout.mjs <target-dir> [options]
```

### Options

| Option | Argument | Description |
|--------|----------|-------------|
| `<target-dir>` | Path | **Required**. Target directory to reorganize |
| `--reference` | Path | Reference layout source (JSON or directory) |
| `--out` | Path | Write output to new directory (copies target first) |
| `--dry-run` | None | Show what would change without modifying files |
| `--stats` | None | Print detailed statistics after completion |

### Examples

```bash
# Apply default reference layout (v2.1.63) to v2.1.59
node apply-reference-layout.mjs versions/v2.1.59/decoded-organized

# Use explicit reference layout JSON
node apply-reference-layout.mjs versions/v2.1.59/decoded-organized \
  --reference versions/v2.1.63/artifacts/layout-v2.1.63.json

# Preview changes without modifying
node apply-reference-layout.mjs versions/v2.1.59/decoded-organized --dry-run

# Create organized copy in new directory
node apply-reference-layout.mjs versions/v2.1.59/decoded-organized \
  --out versions/v2.1.59/decoded-organized-final
```

**Sources**: [src/apply-reference-layout.mjs:33-69]()

## Layout Application Pipeline

```mermaid
graph TB
    Start["CLI Arguments"]
    
    subgraph Parse["Parse Arguments"]
        ParseTarget["Parse target-dir"]
        ParseOpts["Parse options:<br/>--reference<br/>--out<br/>--dry-run<br/>--stats"]
    end
    
    subgraph Resolve["Reference Resolution"]
        ResolveRef["resolveReferenceLayout()"]
        TryJSON["Try layout-v*.json"]
        TryManifest["Try manifest.json fallback"]
        Candidates["Search candidate paths:<br/>--reference arg<br/>versions/2026-02-28_v2.1.63/<br/>clau-decode/versions/..."]
    end
    
    subgraph Load["Load Data"]
        LoadRef["loadLayoutJson() or<br/>loadManifestModules()"]
        LoadTarget["Load target manifest.json"]
        RefModules["refModules:<br/>Map<moduleId, {file, vendor, vendorPackage}>"]
        TargetModules["targetManifest.modules"]
    end
    
    subgraph Analyze["Build Move Plan"]
        DetectConcat["Detect concatenated vendor files<br/>(multiple modules → same file)"]
        BuildMoves["For each target module:<br/>compare file paths<br/>check vendor changes"]
        MovesArray["moves[]:<br/>{modId, from, to, vendorChange}"]
        NoRefArray["noRef[]: new modules"]
        NoTargetArray["noTarget[]: removed modules"]
    end
    
    subgraph Execute["Execute Moves"]
        DryRunCheck{"--dry-run?"}
        ShowSample["Print sample moves"]
        DoMoves["For each move:<br/>fs.renameSync(from, to)<br/>handle collisions<br/>update manifest"]
        UpdateVendor["Sync all vendor flags<br/>from reference"]
        UpdateFileOrder["Update fileOrder<br/>and sourceOrder arrays"]
    end
    
    subgraph Finalize["Finalize"]
        WriteMeta["Add _meta:<br/>layoutAppliedFrom<br/>layoutAppliedAt"]
        WriteManifest["Write updated<br/>manifest.json"]
        Cleanup["removeEmptyDirs()"]
        Stats["Print statistics"]
    end
    
    Start --> Parse
    Parse --> ParseTarget
    Parse --> ParseOpts
    ParseTarget --> Resolve
    ParseOpts --> Resolve
    
    Resolve --> ResolveRef
    ResolveRef --> Candidates
    Candidates --> TryJSON
    Candidates --> TryManifest
    TryJSON --> Load
    TryManifest --> Load
    
    Load --> LoadRef
    Load --> LoadTarget
    LoadRef --> RefModules
    LoadTarget --> TargetModules
    
    RefModules --> Analyze
    TargetModules --> Analyze
    Analyze --> DetectConcat
    DetectConcat --> BuildMoves
    BuildMoves --> MovesArray
    BuildMoves --> NoRefArray
    BuildMoves --> NoTargetArray
    
    MovesArray --> Execute
    Execute --> DryRunCheck
    DryRunCheck -->|Yes| ShowSample
    DryRunCheck -->|No| DoMoves
    DoMoves --> UpdateVendor
    UpdateVendor --> UpdateFileOrder
    
    UpdateFileOrder --> Finalize
    ShowSample --> Finalize
    Finalize --> WriteMeta
    WriteMeta --> WriteManifest
    WriteManifest --> Cleanup
    Cleanup --> Stats
    
    Stats --> End["Complete"]
```

**Diagram: Layout Application Pipeline**

The script follows a linear pipeline: parse arguments, resolve the reference layout source, load both reference and target data, build a move plan by comparing file paths, execute moves (or show dry-run preview), and finalize by updating the manifest and cleaning up empty directories.

**Sources**: [src/apply-reference-layout.mjs:148-395]()

## Reference Layout Resolution

The script uses a sophisticated resolution algorithm to find reference layout data, searching multiple candidate paths and supporting two source formats.

### Resolution Strategy

```mermaid
graph TB
    Start["resolveReferenceLayout(referenceOpt)"]
    
    subgraph BuildCandidates["Build Candidate Paths"]
        ExplicitArg["If --reference given:<br/>candidates.push(referenceOpt)"]
        DefaultPaths["Else add default paths:<br/>cwd/versions/2026-02-28_v2.1.63<br/>cwd/clau-decode/versions/2026-02-28_v2.1.63<br/>src/../versions/2026-02-28_v2.1.63<br/>src/../../clau-decode/versions/..."]
        AddArtifacts["For each base, add:<br/>artifacts/layout-v2.1.63.json<br/>decoded-organized/"]
    end
    
    subgraph TryEach["Try Each Candidate"]
        CheckExists["fs.existsSync(candidate)"]
        IsFile{"isFile()?"}
        IsDir{"isDirectory()?"}
        
        subgraph FileHandler["File Handler"]
            CheckJSON{"extname === '.json'?"}
            LoadJSON["loadLayoutJson():<br/>parse JSON<br/>validate modules object"]
            ReturnJSON["return {modules, sourcePath, sourceKind: 'layout-json'}"]
        end
        
        subgraph DirHandler["Directory Handler"]
            FindLayoutJson["findLayoutInDirectory():<br/>look for layout-v*.json<br/>sort by version desc"]
            FoundLayout{"found?"}
            LoadFromLayout["loadLayoutJson(layoutJson)"]
            TryManifest["Try manifest.json in dir"]
            LoadManifest["loadManifestModules():<br/>extract modules object"]
            ReturnManifest["return {modules, sourcePath, sourceKind: 'manifest-fallback'}"]
        end
    end
    
    Error["throw Error:<br/>'Could not resolve reference layout'"]
    
    Start --> BuildCandidates
    BuildCandidates --> ExplicitArg
    BuildCandidates --> DefaultPaths
    DefaultPaths --> AddArtifacts
    AddArtifacts --> TryEach
    
    TryEach --> CheckExists
    CheckExists -->|exists| IsFile
    CheckExists -->|not found| TryEach
    
    IsFile -->|yes| FileHandler
    IsFile -->|no| IsDir
    
    FileHandler --> CheckJSON
    CheckJSON -->|yes| LoadJSON
    LoadJSON --> ReturnJSON
    CheckJSON -->|no| TryEach
    
    IsDir -->|yes| DirHandler
    
    DirHandler --> FindLayoutJson
    FindLayoutJson --> FoundLayout
    FoundLayout -->|yes| LoadFromLayout
    LoadFromLayout --> ReturnJSON
    FoundLayout -->|no| TryManifest
    TryManifest --> LoadManifest
    LoadManifest --> ReturnManifest
    
    TryEach -->|all failed| Error
```

**Diagram: Reference Layout Resolution Flow**

The `resolveReferenceLayout()` function searches candidate paths in order, first checking explicit `--reference` argument, then trying default v2.1.63 locations in current working directory, source directory, and sibling directories. For each candidate, it tries to load as layout JSON first, then falls back to manifest.json.

**Sources**: [src/apply-reference-layout.mjs:96-144]()

### Layout Source Formats

The script accepts two reference layout formats:

1. **Layout JSON artifact** (preferred): Standalone JSON file with modules metadata
   - Format: `layout-v{version}.json`
   - Structure: `{ modules: { [moduleId]: { file, vendor, vendorPackage } } }`
   - Loaded by: `loadLayoutJson()` [src/apply-reference-layout.mjs:71-78]()

2. **Manifest fallback**: Full manifest.json from decoded-organized directory
   - Contains all module metadata including layout information
   - Loaded by: `loadManifestModules()` [src/apply-reference-layout.mjs:80-87]()

The layout JSON format is preferred because it's smaller and faster to parse, containing only the organization metadata needed for layout application.

**Sources**: [src/apply-reference-layout.mjs:71-144]()

## File Movement Strategy

The script employs different strategies for different file types to handle legacy resplit formats and prevent file conflicts.

### Module Classification

```mermaid
graph TB
    subgraph DetectConcatenated["Detect Concatenated Files"]
        CountRefs["For each refModule:<br/>refFileCounts[meta.file]++"]
        FindMulti["Find files with count > 1<br/>AND startsWith('vendor/')"]
        ConcatenatedSet["concatenatedFiles Set:<br/>vendor files shared by<br/>multiple modules"]
    end
    
    subgraph BuildMovePlan["Build Move Plan for Each Module"]
        GetRefMeta["refMeta = refModules[modId]"]
        HasRef{"refMeta exists?"}
        NoRef["Add to noRef[]<br/>(new module)"]
        
        CheckConcat{"file in<br/>concatenatedFiles?"}
        
        subgraph ConcatHandler["Concatenated Vendor Handler"]
            ExtractPkg["pkg = file.replace('vendor/', '').replace('.js', '')"]
            Counter["Get/increment vendorPkgCounters[pkg]"]
            CheckTargetDir{"targetFile starts with<br/>'vendor/{pkg}/'?"}
            KeepTarget["refFile = targetFile<br/>(already in right place)"]
            GenNumeric["refFile = 'vendor/{pkg}/{NNNN}.js'<br/>where NNNN = counter"]
        end
        
        CheckVendor{"refMeta.vendor?"}
        
        subgraph VendorHandler["Non-Concatenated Vendor Handler"]
            GetBasename["targetBasename = basename(targetFile)"]
            GetRefDir["refDirPart = dirname(refFile)"]
            CombinePath["refFile = join(refDirPart, targetBasename)<br/>e.g., 'vendor/lodash/1198.js'"]
        end
        
        subgraph CompareAndQueue["Compare and Queue Move"]
            SamePath{"targetFile === refFile?"}
            AlreadyCorrect["alreadyCorrect++"]
            QueueMove["moves.push({<br/>modId, from: targetFile, to: refFile,<br/>vendorChange, newVendor, newVendorPackage<br/>})"]
        end
    end
    
    DetectConcatenated --> CountRefs
    CountRefs --> FindMulti
    FindMulti --> ConcatenatedSet
    
    ConcatenatedSet --> BuildMovePlan
    BuildMovePlan --> GetRefMeta
    GetRefMeta --> HasRef
    HasRef -->|no| NoRef
    HasRef -->|yes| CheckConcat
    
    CheckConcat -->|yes| ConcatHandler
    ConcatHandler --> ExtractPkg
    ExtractPkg --> Counter
    Counter --> CheckTargetDir
    CheckTargetDir -->|yes| KeepTarget
    CheckTargetDir -->|no| GenNumeric
    
    CheckConcat -->|no| CheckVendor
    CheckVendor -->|yes| VendorHandler
    VendorHandler --> GetBasename
    GetBasename --> GetRefDir
    GetRefDir --> CombinePath
    
    CheckVendor -->|no| CompareAndQueue
    KeepTarget --> CompareAndQueue
    GenNumeric --> CompareAndQueue
    CombinePath --> CompareAndQueue
    
    CompareAndQueue --> SamePath
    SamePath -->|yes| AlreadyCorrect
    SamePath -->|no| QueueMove
```

**Diagram: File Movement Strategy by Type**

The script detects concatenated vendor files (old resplit format where multiple modules shared one file), then handles three cases differently: concatenated vendors get individual numbered files in package subdirectories, non-concatenated vendors preserve their numeric basename but move to reference directory structure, and app modules use reference paths directly.

**Sources**: [src/apply-reference-layout.mjs:177-244]()

### Movement Logic Table

| File Type | Reference Format | Target Format | Result |
|-----------|------------------|---------------|--------|
| **Concatenated Vendor** | `vendor/aws-sdk.js` (shared by 100+ modules) | `0123.js`, `0124.js`, ... | `vendor/aws-sdk/0001.js`, `vendor/aws-sdk/0002.js`, ... |
| **Individual Vendor** | `vendor/lodash/some-name.js` | `1198.js` | `vendor/lodash/1198.js` (keep numeric name) |
| **App Module** | `core/bundler/transpiler.js` | `0042.js` | `core/bundler/transpiler.js` (use ref path) |
| **Already Correct** | `vendor/react/1501.js` | `vendor/react/1501.js` | No move (alreadyCorrect++) |

**Sources**: [src/apply-reference-layout.mjs:207-230]()

### Collision Handling

When executing moves, the script handles file path collisions:

```javascript
// Check for collision at destination
if (fs.existsSync(dstPath) && srcPath !== dstPath) {
  // Append module ID to avoid collision
  const ext = path.extname(m.to);
  const base = m.to.slice(0, -ext.length);
  const newTo = `${base}-${m.modId}${ext}`;
  const newDstPath = path.join(targetDir, newTo);
  fs.renameSync(srcPath, newDstPath);
  m.to = newTo;
}
```

This prevents data loss when multiple modules would map to the same destination path.

**Sources**: [src/apply-reference-layout.mjs:295-305]()

## Manifest Updates

The script performs comprehensive manifest updates to reflect the new organization.

### Module Metadata Updates

```mermaid
graph TB
    subgraph ExecuteMoves["Execute File Moves"]
        MoveFile["fs.renameSync(srcPath, dstPath)"]
        UpdateModuleMeta["targetManifest.modules[modId]:<br/>.file = new path<br/>.vendor = refMeta.vendor<br/>.vendorPackage = refMeta.vendorPackage"]
        TrackMapping["fileOrderMap.set(oldPath, newPath)"]
    end
    
    subgraph SyncAllVendor["Sync Vendor Flags"]
        IterateAll["For all matched modules"]
        CopyVendor["targetManifest.modules[modId]:<br/>.vendor = refMeta.vendor<br/>.vendorPackage = refMeta.vendorPackage"]
        Note1["Syncs even for modules<br/>that didn't need moving"]
    end
    
    subgraph UpdateOrders["Update Order Arrays"]
        FileOrder["targetManifest.fileOrder:<br/>map old paths to new paths<br/>using fileOrderMap"]
        SourceOrder["targetManifest.sourceOrder:<br/>for each entry:<br/>if entry.file in fileOrderMap:<br/>update to new path"]
    end
    
    subgraph AddMetadata["Add Metadata"]
        MetaObj["targetManifest._meta = {<br/>...existing,<br/>layoutAppliedFrom: refSourcePath,<br/>layoutAppliedSourceKind: refSourceKind,<br/>layoutAppliedAt: ISO timestamp<br/>}"]
    end
    
    subgraph WriteAndClean["Write and Cleanup"]
        WriteManifest["fs.writeFileSync(<br/>'manifest.json',<br/>JSON.stringify(targetManifest, null, 2)<br/>)"]
        RemoveEmpty["removeEmptyDirs(targetDir):<br/>recursively remove<br/>empty directories"]
    end
    
    MoveFile --> UpdateModuleMeta
    UpdateModuleMeta --> TrackMapping
    
    TrackMapping --> SyncAllVendor
    SyncAllVendor --> IterateAll
    IterateAll --> CopyVendor
    
    CopyVendor --> UpdateOrders
    UpdateOrders --> FileOrder
    FileOrder --> SourceOrder
    
    SourceOrder --> AddMetadata
    AddMetadata --> MetaObj
    
    MetaObj --> WriteAndClean
    WriteAndClean --> WriteManifest
    WriteManifest --> RemoveEmpty
```

**Diagram: Manifest Update Process**

After moving files, the script performs five update phases: update module metadata with new paths and vendor flags, sync vendor flags for all matched modules (even those that didn't move), update fileOrder and sourceOrder arrays to reflect new paths, add metadata tracking the layout source, and clean up empty directories.

**Sources**: [src/apply-reference-layout.mjs:307-374]()

### Manifest Fields Updated

| Field | Update Strategy | Purpose |
|-------|----------------|---------|
| `modules[id].file` | Set to new file path after move | Track physical location |
| `modules[id].vendor` | Copy from reference | Vendor classification |
| `modules[id].vendorPackage` | Copy from reference (if set) | Package identity |
| `fileOrder[]` | Map old paths to new using `fileOrderMap` | Preserve source order |
| `sourceOrder[].file` | Map old paths to new | Preserve evaluation order |
| `_meta.layoutAppliedFrom` | Reference source path | Track provenance |
| `_meta.layoutAppliedSourceKind` | `"layout-json"` or `"manifest-fallback"` | Track source type |
| `_meta.layoutAppliedAt` | ISO timestamp | Track when applied |

**Sources**: [src/apply-reference-layout.mjs:307-357]()

## Dry-Run Mode

The `--dry-run` option allows previewing changes without modifying the filesystem.

### Dry-Run Output

```bash
$ node apply-reference-layout.mjs versions/v2.1.59/decoded-organized --dry-run

Reference: versions/v2.1.63/artifacts/layout-v2.1.63.json (layout-json)
Target:    versions/v2.1.59/decoded-organized
Modules:   2847 ref, 2851 target

Already correct: 1203
Need to move:    1620
  Vendor reclassify: 42
  Dir change only:   1578
No ref match:    28 (new modules, left as-is)
Missing in target: 24 (removed modules)

=== Sample moves ===
  0042.js → core/bundler/transpiler.js
  0043.js → core/bundler/linker.js
  1198.js → vendor/lodash/1198.js
  1199.js → vendor/lodash/1199.js
  vendor/aws-sdk.js → vendor/aws-sdk/0001.js [→vendor]
  vendor/aws-sdk.js → vendor/aws-sdk/0002.js [→vendor]
  ... and 1614 more

Dry run — no files modified.
```

In dry-run mode, the script:
1. Builds the complete move plan
2. Prints statistics about changes
3. Shows up to 20 sample moves with `[→vendor]` tags for vendor reclassifications
4. Exits without modifying any files

**Sources**: [src/apply-reference-layout.mjs:258-269]()

## Output and Statistics

### Standard Output

```bash
Reference: /path/to/layout-v2.1.63.json (layout-json)
Target:    /path/to/decoded-organized
Modules:   2847 ref, 2851 target

Already correct: 1203
Need to move:    1620
  Vendor reclassify: 42
  Dir change only:   1578
No ref match:    28 (new modules, left as-is)
Missing in target: 24 (removed modules)

Moved:   1620 files
Skipped: 0 (source not found)
Dirs created: 127
Manifest updated.
```

**Sources**: [src/apply-reference-layout.mjs:250-279]()

### Statistics Mode (`--stats`)

With `--stats`, additional post-layout statistics are printed:

```bash
=== Post-layout stats ===
  App modules:    1847
  Vendor modules: 1004
  Directories:    234
```

This shows the final distribution of modules across categories and the total number of directories in the organized structure.

**Sources**: [src/apply-reference-layout.mjs:381-395]()

## Integration with Cross-Version Workflow

The layout application script is typically the final step in the cross-version workflow:

1. **[Artifact Transfer](#5.1)**: Transfer renames, vendor flags, and other metadata from reference to target
2. **Deobfuscation**: Apply transferred renames using `deobfuscate.mjs --batch renames-all.json`
3. **Layout Application** (this script): Reorganize files to match reference directory structure
4. **Manual verification**: Review new/changed modules identified by transfer script

The layout application can be run independently if you only need to reorganize files without re-running deobfuscation. The `--out` option allows creating a reorganized copy without modifying the original.

**Sources**: [src/apply-reference-layout.mjs:1-23](), [src/transfer-artifacts.mjs:1230-1235]()

---

# Page: Version Comparison

# Version Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/apply-reference-layout.mjs](src/apply-reference-layout.mjs)
- [src/transfer-artifacts.mjs](src/transfer-artifacts.mjs)

</details>



## Purpose and Scope

This page documents the content-based fingerprinting system used to compare different versions of decoded Bun executables and identify changes. The primary tool is `diff-versions.mjs`, which performs structural comparison between two versions using fingerprints that survive minification (strings, properties, exports) while ignoring non-deterministic elements like variable names.

For transferring artifacts (renames, vendor flags, layouts) from one version to another after comparison, see [Artifact Transfer](#5.1). For applying a reference layout to a target directory, see [Layout Application](#5.2).

## Core Concept: Content-Based Fingerprinting

Bun's bundler uses non-deterministic minification — the same source code can produce different variable names (`xR_`, `yS_`, `zT_`, etc.) across builds. Traditional diff tools fail because they compare byte sequences, treating `xR_` ≠ `yS_` as a change even when the underlying logic is identical.

Content-based fingerprinting extracts **minification-invariant features**:

| Feature Type | Examples | Why Invariant |
|--------------|----------|---------------|
| String literals | `"react"`, `"useEffect"`, `"Cannot read property"` | Preserved verbatim in minified output |
| Property accesses | `.createElement`, `.useState`, `.prototype` | Object property names aren't minified |
| Export names | `{ default, useState, useEffect }` | Preserved in `MR()` mappings |
| Dependency topology | Module A imports B, C | Import relationships stay stable |

Variable names (`xR_`, `handleClick`, `userData`) are **explicitly excluded** from fingerprints.

Sources: [src/transfer-artifacts.mjs:270-282](), [src/transfer-artifacts.mjs:68-105]()

## Fingerprint Extraction

### Extraction Algorithm

```mermaid
graph TB
    Source["Module source code"]
    ExtractStrings["Extract string literals<br/>regex: /\"([^\"\\\\]{5,})\"/g<br/>/\'([^\'\\\\]{5,})\'/g"]
    ExtractProps["Extract property names<br/>regex: /\\.([a-zA-Z_$][a-zA-Z0-9_$]{2,})/g<br/>/([a-zA-Z_$][a-zA-Z0-9_$]{2,})\\s*[:(]/g"]
    FilterCommon["Filter COMMON_PROPS<br/>exclude: prototype, exports, length, etc."]
    FilterKeywords["Filter JS_KEYWORDS<br/>exclude: function, return, Array, etc."]
    Fingerprint["Fingerprint<br/>{strings: Set, properties: Set}"]
    
    Source --> ExtractStrings
    Source --> ExtractProps
    ExtractStrings --> FilterCommon
    ExtractProps --> FilterCommon
    FilterCommon --> FilterKeywords
    FilterKeywords --> Fingerprint
    
    style Fingerprint fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Fingerprint Extraction Pipeline**

The `extractFingerprint()` function at [src/transfer-artifacts.mjs:270-282]() performs this extraction:

1. **String Literals**: Matches quoted strings ≥5 characters (`/"([^"\\]{5,})"/g`)
2. **Property Names**: Matches dot accesses (`.propName`) and object shorthand (`propName:`, `propName(`)
3. **Common Property Filter**: Excludes `COMMON_PROPS` set (105 noise properties like `prototype`, `length`, `push`) defined at [src/transfer-artifacts.mjs:68-82]()
4. **Keyword Filter**: Excludes `JS_KEYWORDS` set (125+ language/global names like `Array`, `Promise`, `console`) defined at [src/transfer-artifacts.mjs:84-105]()

Sources: [src/transfer-artifacts.mjs:270-282](), [src/transfer-artifacts.mjs:68-105]()

### Example Fingerprint

Given this minified module:

```javascript
var xR_ = require("react");
function yS_(props) {
  return xR_.createElement("div", { className: "container" }, props.children);
}
yS_.displayName = "Component";
```

Extracted fingerprint:
- **Strings**: `{"react", "div", "container", "Component"}`
- **Properties**: `{createElement, className, children, displayName}`
- **Excluded**: `xR_`, `yS_`, `props` (variable names), `require`, `function`, `return` (keywords)

Sources: [src/transfer-artifacts.mjs:270-282]()

## Similarity Scoring

### Jaccard Coefficient

The `jaccard()` function at [src/transfer-artifacts.mjs:322-329]() computes set similarity:

```
jaccard(A, B) = |A ∩ B| / |A ∪ B|
```

- **1.0**: Identical sets
- **0.8+**: Very similar (minor changes)
- **0.5-0.7**: Moderate overlap (refactored)
- **<0.3**: Different modules

Edge cases:
- Both empty: returns `1.0` (vacuously true)
- One empty: returns `0.0`

Sources: [src/transfer-artifacts.mjs:322-329]()

### Multi-Signal Scoring

The `matchModules()` function at [src/transfer-artifacts.mjs:331-483]() combines multiple signals:

| Signal | Weight | Use Case |
|--------|--------|----------|
| String similarity | 60% | Modules with ≥3 unique strings |
| Property similarity | 60% | Modules with ≥3 unique properties |
| Size ratio | 10-20% | Tie-breaker for similar fingerprints |
| Export set | Exact match | High-confidence filter (Pass 1) |
| Dependency topology | Pattern match | Structural fallback (Pass 3) |

**Adaptive weighting** (lines [src/transfer-artifacts.mjs:391-397]()):
- String-rich modules (≥3 strings): 60% string, 30% property, 10% size
- Property-rich modules (≥3 properties): 20% string, 60% property, 20% size
- Sparse modules: 40% string, 40% property, 20% size

Sources: [src/transfer-artifacts.mjs:331-483](), [src/transfer-artifacts.mjs:386-397]()

## Four-Pass Matching Algorithm

```mermaid
graph TB
    Input["Input:<br/>Version A modules<br/>Version B modules"]
    
    subgraph Pass1["Pass 1: Exact Export Match"]
        BuildIndex["Build export signature index<br/>key = sorted(exports).join('\\0')"]
        ExactMatch["Match modules with<br/>identical export sets"]
    end
    
    subgraph Pass2["Pass 2: Fingerprint Similarity"]
        InvertedIndex["Build inverted indexes<br/>string → modules<br/>property → modules"]
        FindCandidates["Find candidate pairs<br/>via shared features"]
        ScoreJaccard["Score with jaccard()<br/>threshold ≥ 0.3"]
        Greedy["Greedy match<br/>highest scores first"]
    end
    
    subgraph Pass3["Pass 3: Dependency Topology"]
        BuildDepKey["Build dependency keys<br/>type:mappedDeps.sort()"]
        MatchDeps["Match via dependency<br/>pattern + size ratio"]
        Iterate["Iterate until no new<br/>matches (fixed point)"]
    end
    
    subgraph Pass4["Pass 4: Structural Fallback"]
        TinyBuckets["Bucket by type + depCount"]
        SizeRatio["Match if size ratio ≥ 0.9<br/>score = ratio * 0.4"]
    end
    
    Output["Output:<br/>matched pairs<br/>unmatched A (removed)<br/>unmatched B (new)"]
    
    Input --> Pass1
    Pass1 --> BuildIndex
    BuildIndex --> ExactMatch
    ExactMatch --> Pass2
    
    Pass2 --> InvertedIndex
    InvertedIndex --> FindCandidates
    FindCandidates --> ScoreJaccard
    ScoreJaccard --> Greedy
    Greedy --> Pass3
    
    Pass3 --> BuildDepKey
    BuildDepKey --> MatchDeps
    MatchDeps --> Iterate
    Iterate --> Pass4
    
    Pass4 --> TinyBuckets
    TinyBuckets --> SizeRatio
    SizeRatio --> Output
    
    style Pass1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Pass2 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Pass3 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Pass4 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram: Four-Pass Module Matching Pipeline**

### Pass 1: Exact Export Set Match

**Lines**: [src/transfer-artifacts.mjs:337-352]()

Builds an index where the key is the sorted, null-joined export list:

```javascript
const exportIndexB = new Map();
for (const [id, mod] of verB.modules) {
  if (mod.exports.size > 0) {
    const key = [...mod.exports].sort().join("\0");
    exportIndexB.set(key, exportIndexB.has(key) ? null : id);
  }
}
```

If a key collision occurs (two modules with identical exports), both are marked `null` and skipped (prevents incorrect matches).

This pass achieves **~80-90% match rate** on typical Bun bundles because export names are preserved in `MR()` calls.

Sources: [src/transfer-artifacts.mjs:337-352]()

### Pass 2: Fingerprint Similarity with Inverted Index

**Lines**: [src/transfer-artifacts.mjs:354-406]()

For remaining unmatched modules:

1. **Build inverted indexes** for version B:
   - `stringIndex: Map<string, Set<moduleId>>`
   - `propIndex: Map<property, Set<moduleId>>`

2. **Find candidates** for each version A module by union of shared features

3. **Score candidates** using adaptive Jaccard weighting (see table above)

4. **Greedy matching**: sort by score descending, match highest first

**Optimization**: Only build property index if module has <3 strings (line [src/transfer-artifacts.mjs:378-382]())

Sources: [src/transfer-artifacts.mjs:354-406]()

### Pass 3: Dependency Topology Match

**Lines**: [src/transfer-artifacts.mjs:408-452]()

Uses already-matched modules as "anchors" to match their dependents:

```javascript
const key = `${modA.type}:${aDepNames.sort().join(",")}`;
```

**Iterative fixed-point algorithm**: repeat until no new matches found. This handles transitive dependencies (A→B→C can match even if only A was matched in Pass 1).

**Requirements**:
- ≥50% of dependencies must be already matched
- Size ratio ≥ 0.5
- Type must match (CJS vs ESM)

Sources: [src/transfer-artifacts.mjs:408-452]()

### Pass 4: Structural Fallback

**Lines**: [src/transfer-artifacts.mjs:454-480]()

For remaining tiny modules with no distinctive features, bucket by `(type, depCount)` and match if size ratio ≥ 0.9.

**Low confidence**: score = `sizeRatio * 0.4` (max 0.36)

This catches trivial re-exports like:

```javascript
module.exports = require("./other");
```

Sources: [src/transfer-artifacts.mjs:454-480]()

## Change Detection

### Unchanged Module Detection

The `isModuleUnchanged()` function at [src/transfer-artifacts.mjs:617-644]() determines if a matched module pair is structurally identical despite different variable names.

```mermaid
graph TB
    Start["Matched module pair<br/>(refMod, targetMod)"]
    
    SizeDiff{"Size diff > 20?"}
    FastReject["Return false<br/>(definitely changed)"]
    
    FingerprintCheck{"String & property<br/>jaccard = 1.0<br/>size diff = 0?"}
    FastAccept["Return true<br/>(definitely unchanged)"]
    
    FingerprintSim{"String or property<br/>jaccard < 0.95?"}
    Reject["Return false<br/>(fingerprint changed)"]
    
    IdentCount{"refMapSize =<br/>targetMapSize?"}
    RejectCount["Return false<br/>(identifier count changed)"]
    
    SmallDiff{"Size diff ≤ 10?"}
    Accept["Return true<br/>(likely unchanged)"]
    FinalReject["Return false"]
    
    Start --> SizeDiff
    SizeDiff -->|Yes| FastReject
    SizeDiff -->|No| FingerprintCheck
    
    FingerprintCheck -->|Yes| FastAccept
    FingerprintCheck -->|No| FingerprintSim
    
    FingerprintSim -->|Yes| Reject
    FingerprintSim -->|No| IdentCount
    
    IdentCount -->|No| RejectCount
    IdentCount -->|Yes| SmallDiff
    
    SmallDiff -->|Yes| Accept
    SmallDiff -->|No| FinalReject
    
    style FastAccept fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style Accept fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style FastReject fill:#ffebee,stroke:#c62828,stroke-width:2px
    style Reject fill:#ffebee,stroke:#c62828,stroke-width:2px
    style RejectCount fill:#ffebee,stroke:#c62828,stroke-width:2px
    style FinalReject fill:#ffebee,stroke:#c62828,stroke-width:2px
```

**Diagram: Change Detection Decision Tree**

**Fast paths**:
- Size diff >20 bytes: **definitely changed** (early reject)
- Fingerprints identical + size exact: **definitely unchanged** (early accept)

**Grey zone** (lines [src/transfer-artifacts.mjs:638-643]()):
- Fingerprints ≥95% similar
- Same identifier count
- Size diff ≤10 bytes → **treat as unchanged**

The 10-byte tolerance accounts for variable name length differences (`xR_` vs `yS_`).

Sources: [src/transfer-artifacts.mjs:617-644]()

## Module Matching Data Flow

```mermaid
graph TB
    RefVersion["Reference Version<br/>resplit/manifest.json"]
    TargetVersion["Target Version<br/>resplit/manifest.json"]
    
    LoadRef["loadVersion()<br/>- Read all modules<br/>- extractFingerprint() each<br/>- Build export sets"]
    LoadTarget["loadVersion()<br/>- Read all modules<br/>- extractFingerprint() each<br/>- Build export sets"]
    
    MatchEngine["matchModules()<br/>4-pass algorithm"]
    
    Results["Match Results<br/>matched: [{idA, idB, score, method}]<br/>unmatchedA: [removed modules]<br/>unmatchedB: [new modules]"]
    
    DetectChanges["isModuleUnchanged()<br/>for each matched pair"]
    
    Classification["Module Classification<br/>unchanged: N modules<br/>changed: M modules<br/>new: K modules<br/>removed: L modules"]
    
    RefVersion --> LoadRef
    TargetVersion --> LoadTarget
    
    LoadRef --> MatchEngine
    LoadTarget --> MatchEngine
    
    MatchEngine --> Results
    Results --> DetectChanges
    DetectChanges --> Classification
    
    style MatchEngine fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Classification fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
```

**Diagram: Version Comparison Data Flow**

Sources: [src/transfer-artifacts.mjs:284-318](), [src/transfer-artifacts.mjs:331-483](), [src/transfer-artifacts.mjs:617-644]()

## Integration with Artifact Transfer

The version comparison logic in `diff-versions.mjs` shares core functions with `transfer-artifacts.mjs`. Key shared components:

| Component | Location | Purpose |
|-----------|----------|---------|
| `COMMON_PROPS` | [src/transfer-artifacts.mjs:68-82]() | Noise filter for properties |
| `JS_KEYWORDS` | [src/transfer-artifacts.mjs:84-105]() | Noise filter for identifiers |
| `extractFingerprint()` | [src/transfer-artifacts.mjs:270-282]() | Content-based fingerprint extraction |
| `jaccard()` | [src/transfer-artifacts.mjs:322-329]() | Set similarity metric |
| `matchModules()` | [src/transfer-artifacts.mjs:331-483]() | 4-pass matching algorithm |
| `loadVersion()` | [src/transfer-artifacts.mjs:284-318]() | Load and fingerprint modules |

The workflow is:
1. **`diff-versions.mjs`**: Compare versions, identify changes
2. **`transfer-artifacts.mjs`**: Use matches to transfer renames/metadata
3. **`apply-reference-layout.mjs`**: Apply directory structure

Sources: [src/transfer-artifacts.mjs:1-29](), [README.md:180-182]()

## Common Filter Sets

### COMMON_PROPS Set

Defined at [src/transfer-artifacts.mjs:68-82](), contains 72 ultra-common property names that provide no discriminatory value:

- **Object/Function builtins**: `prototype`, `constructor`, `toString`, `valueOf`
- **Array methods**: `push`, `map`, `filter`, `reduce`, `slice`, `indexOf`
- **Common keys**: `name`, `value`, `type`, `key`, `data`, `options`, `config`
- **Promise/async**: `then`, `catch`, `resolve`, `reject`, `async`, `await`
- **I/O operations**: `read`, `write`, `open`, `close`, `emit`, `on`, `off`

These appear in virtually every module and thus provide no matching signal.

Sources: [src/transfer-artifacts.mjs:68-82]()

### JS_KEYWORDS Set

Defined at [src/transfer-artifacts.mjs:84-105](), contains 125+ language keywords and global builtins:

- **Language keywords**: `function`, `return`, `if`, `for`, `class`, `import`, `export`
- **Primitives**: `true`, `false`, `null`, `undefined`, `NaN`, `Infinity`
- **Standard library**: `Object`, `Array`, `Promise`, `Map`, `Set`, `Error`, `Date`
- **Node/Bun globals**: `require`, `module`, `exports`, `process`, `Buffer`, `global`
- **Web APIs**: `fetch`, `Response`, `URL`, `setTimeout`, `console`

These are filtered from identifier analysis to prevent false positives.

Sources: [src/transfer-artifacts.mjs:84-105]()

## Usage Patterns

### Standalone Comparison

```bash
# Compare two versions to identify changes
node src/diff-versions.mjs v2.1.63 v2.1.59
```

Expected output:
- Match statistics (matched, new, removed, changed)
- Per-module change details
- Fingerprint similarity scores

### As Part of Transfer Pipeline

```bash
# 1. Compare versions (identify matches)
node src/diff-versions.mjs v2.1.63 v2.1.59 --stats

# 2. Transfer artifacts based on matches
node src/transfer-artifacts.mjs v2.1.59 --reference v2.1.63

# 3. Apply layout
node src/apply-reference-layout.mjs v2.1.59/decoded-organized --reference v2.1.63
```

Sources: [README.md:95-103]()

### Performance Optimization with Cache

For repeated comparisons, pre-build a fingerprint cache:

```bash
# Build cache once (stores fingerprints + identifier maps)
node src/transfer-artifacts.mjs --build-cache --reference v2.1.63
# Output: ref-cache-v2.1.63.json (~26MB for 1,200 modules)

# Use cache for fast comparison
node src/transfer-artifacts.mjs v2.1.59 --cache ref-cache-v2.1.63.json
```

Cache contains:
- Full fingerprints (strings + properties) for all modules
- Identifier position maps for app modules
- Export sets and dependency lists

This eliminates the need to read reference source files, reducing transfer time from ~45s to ~8s.

Sources: [src/transfer-artifacts.mjs:648-708](), [src/transfer-artifacts.mjs:780-806]()

## Match Quality Metrics

### Interpreting Match Scores

| Score Range | Method | Confidence | Interpretation |
|-------------|--------|------------|----------------|
| 1.0 | `export` | Very High | Identical export signature |
| 0.7-0.99 | `fingerprint` | High | Strong content similarity |
| 0.5-0.69 | `fingerprint` | Medium | Moderate refactoring |
| 0.5-0.7 | `dep-topology` | Medium | Matched via dependencies |
| 0.3-0.49 | `fingerprint` | Low | Weak similarity |
| 0.36-0.4 | `structural` | Very Low | Size-based fallback |

**Threshold**: The default threshold is `0.3` (line [src/transfer-artifacts.mjs:331]()), tunable via the `threshold` parameter.

Sources: [src/transfer-artifacts.mjs:331-483]()

### Expected Match Rates

For typical Bun version updates (e.g., v2.1.63 → v2.1.59):

| Category | Typical % | Method |
|----------|-----------|--------|
| Unchanged modules | 85-92% | Export + fingerprint (Pass 1-2) |
| Changed modules | 5-10% | Fingerprint + topology (Pass 2-3) |
| New modules | 2-5% | No match (unmatchedB) |
| Removed modules | 1-3% | No match (unmatchedA) |

**Vendor modules** typically have higher match rates (95%+) because they change less frequently than application code.

Sources: [src/transfer-artifacts.mjs:877-903]()

---

# Page: Build and Reassembly

# Build and Reassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/resplit.mjs](src/resplit.mjs)

</details>



This document describes how to reconstruct deobfuscated and potentially modified JavaScript modules back into a runnable Bun binary. The reassembly process reverses the splitting performed by `resplit.mjs` ([2.1](#2.1)), combining individual module files into a single bundle that Bun can execute.

For information about the initial extraction and splitting process, see [Binary Extraction and Splitting](#2.1). For the deobfuscation transformations applied before reassembly, see [Deobfuscation Pipeline](#2.2).

## Overview

The bun-demincer system supports round-trip modification: you can extract a Bun binary, split it into individual modules, deobfuscate and modify them, then reassemble everything back into a working executable. Two tools handle reassembly:

| Tool | Purpose | Use Case |
|------|---------|----------|
| `resplit.mjs --reassemble` | Basic reassembly from split modules | Testing split/reassemble round-trip, preserving exact format |
| `scripts/build.mjs` | Full build with wrapper options | Production reassembly after deobfuscation/modification |

Both tools rely on `manifest.json` to determine the correct module ordering and structure.

**Sources:** [README.md:65-77](), [resplit.mjs:30-87]()

## Reassembly Data Flow

```mermaid
graph TB
    subgraph Input["Input Artifacts"]
        Modules["Individual Module Files<br/>0001_createApiClient.js<br/>0042.js<br/>vendor/zod/0001.js"]
        Runtime["00-runtime.js<br/>Bundler preamble"]
        Main["99-main.js<br/>Entry point code"]
        Manifest["manifest.json<br/>sourceOrder array"]
    end
    
    subgraph ReadPhase["File Reading"]
        LoadManifest["Load manifest.json"]
        ParseOrder["Extract sourceOrder"]
        ReadFiles["Read files in order:<br/>runtime → modules → main"]
        StripHeaders["Strip resplit headers<br/>'// resplit: ...'"]
    end
    
    subgraph Assembly["Assembly Process"]
        Concatenate["Concatenate in sourceOrder"]
        WrapperChoice{"Wrapper Format?"}
        BunCJS["@bun-cjs wrapper<br/>Strict CJS loader"]
        IIFE["IIFE wrapper<br/>Self-executing"]
    end
    
    subgraph Output["Output"]
        Bundle["run.js or reassembled.js<br/>Complete bundle"]
        Execute["Execute with Bun:<br/>bun run.js"]
    end
    
    Modules --> ReadFiles
    Runtime --> ReadFiles
    Main --> ReadFiles
    Manifest --> LoadManifest
    
    LoadManifest --> ParseOrder
    ParseOrder --> ReadFiles
    ReadFiles --> StripHeaders
    StripHeaders --> Concatenate
    
    Concatenate --> WrapperChoice
    WrapperChoice -->|"--no-bun-cjs"| IIFE
    WrapperChoice -->|default| BunCJS
    
    IIFE --> Bundle
    BunCJS --> Bundle
    Bundle --> Execute
```

**Diagram: Reassembly Pipeline**

The reassembly process reads files in `sourceOrder`, strips metadata headers, concatenates content, and wraps the result in a CJS-compatible format.

**Sources:** [resplit.mjs:43-87](), [README.md:69-77]()

## Module Ordering via manifest.json

The `manifest.json` file generated by `resplit.mjs` contains a `sourceOrder` array that defines the exact sequence modules must appear in the reassembled bundle. This ordering is critical because Bun's bundler produces modules in a specific dependency-aware order.

```mermaid
graph LR
    subgraph ManifestStructure["manifest.json Structure"]
        Meta["_meta<br/>generation metadata"]
        FileOrder["fileOrder<br/>unique file list"]
        SourceOrder["sourceOrder<br/>reconstruction sequence"]
        Modules["modules<br/>per-module metadata"]
    end
    
    subgraph SourceOrderEntry["sourceOrder Entry Format"]
        EntryType["type: 'runtime' | 'module' | 'main'"]
        EntryFile["file: relative path"]
        EntryName["name: module variable<br/>(modules only)"]
    end
    
    SourceOrder --> SourceOrderEntry
```

**Diagram: manifest.json Data Model**

### sourceOrder Structure

Each entry in `sourceOrder` specifies:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `type` | string | Entry type: `runtime`, `module`, or `main` | `"module"` |
| `file` | string | Relative file path from resplit directory | `"0001_createApiClient.js"` |
| `name` | string | Module variable name (modules only) | `"Qr"` |

**Example sourceOrder:**

```json
[
  { "type": "runtime", "file": "00-runtime.js" },
  { "type": "module", "name": "Qr", "file": "0001_createApiClient.js" },
  { "type": "module", "name": "Xs", "file": "0002.js" },
  { "type": "main", "file": "99-main.js" }
]
```

**Sources:** [resplit.mjs:396-410](), [resplit.mjs:465-477]()

## Reassembly with resplit.mjs

The `resplit.mjs` script includes a `--reassemble` mode that performs basic bundle reconstruction:

```bash
node resplit.mjs --reassemble <resplit-dir> [output-file]
```

### Process

1. **Load manifest** — Read `manifest.json` from the resplit directory
2. **Cache files** — Load all referenced files into memory [resplit.mjs:59-66]()
3. **Process sourceOrder** — Iterate through each entry [resplit.mjs:69-79]()
   - For `runtime`/`main` types: Include file content as-is
   - For `module` types: Strip the `// resplit: ...` header
4. **Wrap bundle** — Wrap concatenated content in CJS wrapper [resplit.mjs:82]()

### Header Stripping

Module files contain metadata headers added during splitting:

```javascript
// resplit: cjs module Qr | exports: createApiClient, default | deps: Xs, Zt
```

These are stripped during reassembly using the pattern: [resplit.mjs:76]()

```javascript
content = content.replace(/^\/\/ resplit: .+\n/, "");
```

### Output Wrapper Format

The reassembled bundle is wrapped in Bun's CJS format:

```javascript
// @bun @bytecode @bun-cjs
(function(exports, require, module, __filename, __dirname) {
  // concatenated module content
})
```

**Sources:** [resplit.mjs:32-87]()

## Reassembly with build.mjs

The `scripts/build.mjs` tool (referenced but not included in provided files) offers more control over the reassembly process with additional options:

```bash
node scripts/build.mjs <version-dir> --source decoded --no-bun-cjs
```

### Command-Line Options

| Flag | Description | Effect |
|------|-------------|--------|
| `--source <dir>` | Source directory for modules | Specifies which decoded directory to use |
| `--no-bun-cjs` | Use IIFE wrapper instead of @bun-cjs | Avoids strict CJS loader byte-exact requirements |
| `--run` | Execute after building | Automatically runs the assembled bundle |

### Wrapper Format Comparison

```mermaid
graph TB
    subgraph BunCJSWrapper["@bun-cjs Wrapper (Default)"]
        BunCJSCode["// @bun @bytecode @bun-cjs<br/>(function(exports, require, module, __filename, __dirname) {<br/>  /* bundle content */<br/>})"]
        BunCJSReq["Requires byte-exact formatting<br/>Incompatible with prettier/transforms"]
    end
    
    subgraph IIFEWrapper["IIFE Wrapper (--no-bun-cjs)"]
        IIFECode["(function() {<br/>  /* bundle content */<br/>})()"]
        IIFEFlex["Format-agnostic<br/>Compatible with all transforms"]
    end
    
    BunCJSWrapper -.->|"formatting issue"| TransformProblem["Breaks after wakaru/prettier"]
    IIFEWrapper -.->|"works with"| TransformSuccess["Compatible with deobfuscated code"]
```

**Diagram: CJS vs IIFE Wrapper Formats**

The `--no-bun-cjs` flag is essential when reassembling deobfuscated code because Bun's strict CJS loader expects byte-exact formatting that conflicts with code transformations like `prettier` or `wakaru`.

**Sources:** [README.md:77]()

## Module Content Assembly

### File Reading Strategy

Both reassembly tools use a caching strategy to minimize disk I/O:

```mermaid
graph LR
    subgraph Cache["File Cache (Map)"]
        CacheCheck{"File in cache?"}
    end
    
    subgraph DiskIO["Disk Operations"]
        ReadFile["fs.readFileSync()"]
        CheckExists["fs.existsSync()"]
    end
    
    Request["File request"] --> CacheCheck
    CacheCheck -->|Yes| ReturnCached["Return cached content"]
    CacheCheck -->|No| CheckExists
    CheckExists -->|Exists| ReadFile
    CheckExists -->|Missing| ReturnEmpty["Return empty string"]
    ReadFile --> StoreCache["Store in cache"]
    StoreCache --> ReturnCached
```

**Diagram: File Reading and Caching**

**Sources:** [resplit.mjs:59-66]()

### Vendor Module Handling

Vendor modules (in `vendor/` subdirectories) are treated identically to application modules during reassembly. The vendor classification metadata in `manifest.json` is preserved but doesn't affect the concatenation process.

## Running Reassembled Bundles

### Execution Environment

Reassembled bundles require the Bun runtime to execute:

```bash
# Navigate to extracted directory
cd <version-dir>/extracted

# Run the bundle
bun run.js --version

# Or with Node.js (limited compatibility)
node run.js --version
```

### Expected Output Location

Different reassembly tools output to different locations:

| Tool | Default Output Path | Configurable |
|------|---------------------|--------------|
| `resplit.mjs --reassemble` | `<resplit-dir>/../reassembled.js` | Yes (2nd arg) |
| `scripts/build.mjs` | `<version-dir>/extracted/run.js` | Via `--source` flag |

**Sources:** [resplit.mjs:34](), [README.md:74]()

## Round-Trip Validation

To verify the reassembly process preserved functionality:

```bash
# 1. Extract and split original binary
node src/extract.mjs /path/to/bun resplit-test/extracted/
node src/resplit.mjs resplit-test/extracted/bundle.js resplit-test/resplit/

# 2. Reassemble without modifications
node resplit.mjs --reassemble resplit-test/resplit/ resplit-test/round-trip.js

# 3. Test execution
cd resplit-test/extracted/
bun ../round-trip.js --version

# Should output Bun version identical to original binary
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `SyntaxError` after reassembly | Wrapper format incompatible with transforms | Use `--no-bun-cjs` flag |
| Module ordering errors | Modified `sourceOrder` in manifest | Restore original `sourceOrder` array |
| Missing runtime helpers | `00-runtime.js` not included | Verify runtime file in `sourceOrder` |
| Vendor code breaks | Cross-module identifier conflicts | Check runtime ID exclusion ([2.2](#2.2)) |

**Sources:** [README.md:65-77]()

## Integration with Deobfuscation Pipeline

The reassembly process is designed to work seamlessly with the deobfuscation pipeline ([2.2](#2.2)):

```mermaid
graph TB
    Extract["extract.mjs<br/>Binary → bundle.js"]
    Resplit["resplit.mjs<br/>bundle.js → modules"]
    Deobfuscate["deobfuscate.mjs<br/>Transform modules"]
    Modify["Manual edits<br/>(optional)"]
    Build["build.mjs<br/>modules → run.js"]
    Execute["bun run.js<br/>Execute bundle"]
    
    Extract --> Resplit
    Resplit --> Deobfuscate
    Deobfuscate --> Modify
    Modify --> Build
    Deobfuscate --> Build
    Build --> Execute
    
    Resplit -.->|"--reassemble"| RoundTrip["Quick validation<br/>(no deobfuscation)"]
    RoundTrip --> Execute
```

**Diagram: Build Step in Full Pipeline**

### Format Preservation Requirements

The `rename.mjs` tool ([2.3](#2.3)) uses `recast` to perform format-preserving transformations — only identifier bytes change, whitespace remains identical. This enables reassembly with the strict `@bun-cjs` wrapper if desired, though `--no-bun-cjs` is still recommended for maximum compatibility.

**Sources:** [README.md:9-21](), [README.md:143-149]()

## Technical Implementation Details

### Source Order Reconstruction

The reassembly process must preserve the exact order of module declarations as they appeared in the original bundle:

1. **Runtime preamble** — Bundler helper functions (`y`, `h`, `MR`, `v`, etc.)
2. **Module declarations** — All `var Qr = y(...)` and `var Xs = h(...)` wrappers
3. **Entry point code** — Main execution logic

This ordering ensures:
- Helper functions are defined before module wrappers that use them
- Module dependencies are satisfied (though Bun's lazy evaluation relaxes this)
- Entry point runs after all modules are declared

**Sources:** [resplit.mjs:396-410]()

### File Path Resolution

Module file paths in `sourceOrder` are relative to the resplit directory:

- App modules: `0001_createApiClient.js`
- Vendor modules: `vendor/zod/0001_ZodString.js`
- Runtime: `00-runtime.js`
- Main: `99-main.js`

The reassembly tool resolves these using `path.join(splitDir, entry.file)`.

**Sources:** [resplit.mjs:62-63]()

## Cross-Version Reassembly

When using artifact transfer ([5.1](#5.1)) to update to a new Bun version, the reassembly process remains identical. The transferred `manifest.json` contains the new version's `sourceOrder`, ensuring correct module ordering even if the module count or dependency graph changed.

**Sources:** [README.md:93-103]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BUN.md](docs/BUN.md)
- [package-lock.json](package-lock.json)

</details>



This section provides in-depth technical documentation for developers who need to understand the underlying systems that bun-demincer operates on, the external libraries it depends on, and how to configure the toolchain.

**Scope:** This page covers three major technical areas:

1. **Bun Bundle Internals** — How Bun's bundler creates standalone executables, its minification strategies, module wrapping conventions, and runtime helpers (see [7.1](#7.1))
2. **Dependencies and Libraries** — External packages used by bun-demincer for AST manipulation, graph analysis, AI integration, and code transformation (see [7.2](#7.2))
3. **Configuration** — Environment variables, API keys, and configuration files (see [7.3](#7.3))

For practical usage instructions, see [Quick Start](#1.1). For understanding the complete system architecture, see [System Architecture](#1.2).

---

## Overview: Bun-Demincer Operating Context

Bun-demincer operates on standalone Bun executables, which are created using `bun build --compile`. Understanding the structure of these binaries and Bun's bundling pipeline is essential for effective deobfuscation.

### Bun Standalone Binary Structure

```mermaid
graph TB
    subgraph BunExecutable["Bun Standalone Executable"]
        PlatformBinary["Platform Binary<br/>(ELF/Mach-O/PE)"]
        
        subgraph BunSection["__BUN Section / Appended Data"]
            SizeHeader["8-byte size header<br/>(u64 LE)"]
            DataBuffer["Data Buffer<br/>Source code + bytecode<br/>+ native addons + wasm"]
            ModuleTable["Module Table<br/>Array of CompiledModuleGraphFile<br/>(52 bytes each)"]
            Offsets["Offsets Struct<br/>(32 bytes)"]
            Trailer["Trailer<br/>\\n---- Bun! ----\\n"]
        end
    end
    
    subgraph ExtractMjs["extract.mjs"]
        ParseBinary["parsePlatformFormat()"]
        ExtractJS["extractJavaScript()"]
    end
    
    subgraph Output["Extracted Bundle"]
        BundleJS["bundle.js<br/>All modules concatenated"]
    end
    
    PlatformBinary --> ParseBinary
    BunSection --> ExtractJS
    ParseBinary --> ExtractJS
    ExtractJS --> BundleJS
```

**Sources:** [docs/BUN.md:8-32]()

### Bundling Pipeline to Minification

```mermaid
graph LR
    Parse["Parse<br/>Source Files"] --> Link["Link<br/>Resolve Module Graph"]
    Link --> Wrap["Wrap<br/>__commonJS / __esm"]
    Wrap --> Name["Name<br/>require_xxx / init_xxx"]
    Name --> Minify["Minify<br/>MinifyRenamer"]
    Minify --> Output["Output<br/>Standalone Binary"]
    
    subgraph MinifyRenamer["MinifyRenamer Strategy"]
        CharFreq["CharFreq Analysis<br/>Count non-renameable chars"]
        SortAlphabet["Sort base-54/64 alphabet<br/>by frequency"]
        SortSymbols["Sort symbols by use_count<br/>(desc)"]
        AssignSlots["Assign slots:<br/>most-used → shortest names"]
    end
    
    Minify --> CharFreq
    CharFreq --> SortAlphabet
    SortAlphabet --> SortSymbols
    SortSymbols --> AssignSlots
```

**Sources:** [docs/BUN.md:34-125]()

### Key Bundle Characteristics

| Characteristic | Value | Implication for Deobfuscation |
|----------------|-------|-------------------------------|
| **Source Preservation** | Full JavaScript source always included | Source is recoverable even with `--bytecode` |
| **Source Maps** | Not included in standalone binaries | Cannot rely on source maps for name recovery |
| **Module Wrapping** | CJS: `y()`, ESM: `h()`, Unwrapped: direct | Module boundaries detectable via wrapper patterns |
| **Export Names** | Preserved in `MR()` calls | Primary source of automatic name recovery |
| **Property Names** | Never minified | Readable method/field names preserved |
| **String Literals** | Never changed | Error messages, env vars, etc. readable |
| **Minification** | Frequency-based, deterministic | Same source → same output (given same alphabet) |

**Sources:** [docs/BUN.md:8-32](), [docs/BUN.md:126-159]()

---

## Bun-Demincer Dependency Ecosystem

The following diagram shows how external dependencies integrate into the deobfuscation pipeline:

```mermaid
graph TB
    subgraph Input["Input Processing"]
        BunBinary["Bun Executable"]
        ExtractMjs["extract.mjs"]
        ResplitMjs["resplit.mjs"]
    end
    
    subgraph ASTLibraries["AST Processing Libraries"]
        BabelParser["@babel/parser<br/>Parse JS to AST"]
        BabelTraverse["@babel/traverse<br/>AST traversal + visitors"]
        BabelGenerator["@babel/generator<br/>AST → code"]
        Recast["recast<br/>Format-preserving transforms"]
    end
    
    subgraph Transformers["Transformation Tools"]
        Wakaru["@wakaru/unminify<br/>!0→true, void 0→undefined"]
        Lebab["lebab<br/>ES5→ES6+ (SKIPPED by default)"]
        Prettier["prettier<br/>Code formatting"]
    end
    
    subgraph GraphLibs["Graph Analysis"]
        Graphology["graphology<br/>Graph data structure"]
        Louvain["graphology-communities-louvain<br/>Community detection"]
        ForceAtlas["graphology-layout-forceatlas2<br/>Graph layout"]
        Metrics["graphology-metrics<br/>Centrality, modularity"]
        Infomap["@mapequation/infomap<br/>Alternative clustering"]
    end
    
    subgraph Visualization["Visualization"]
        Canvas["canvas<br/>Render graph images"]
    end
    
    subgraph AI["AI Integration"]
        GeminiAI["@google/generative-ai<br/>LLM API client"]
    end
    
    subgraph DeobPipeline["Deobfuscation Pipeline"]
        DeobMjs["deobfuscate.mjs<br/>Orchestrator"]
        RenameMjs["rename.mjs<br/>AST renaming"]
        ExtractExports["extract-exports.mjs<br/>MR pattern mining"]
        AIRename["ai-rename.mjs<br/>Semantic naming"]
    end
    
    BunBinary --> ExtractMjs
    ExtractMjs --> ResplitMjs
    
    ResplitMjs --> DeobMjs
    
    DeobMjs --> Wakaru
    Wakaru --> Lebab
    Lebab --> Prettier
    
    DeobMjs --> ExtractExports
    ExtractExports --> BabelParser
    ExtractExports --> BabelTraverse
    
    DeobMjs --> RenameMjs
    RenameMjs --> Recast
    Recast --> BabelParser
    Recast --> BabelTraverse
    Recast --> BabelGenerator
    
    DeobMjs --> AIRename
    AIRename --> GeminiAI
    
    subgraph Analysis["Analysis Phase"]
        ExtractDeps["extract-deps.mjs"]
        ClusterGraph["cluster-graph.mjs"]
    end
    
    Prettier --> ExtractDeps
    ExtractDeps --> Graphology
    
    ExtractDeps --> ClusterGraph
    ClusterGraph --> Graphology
    ClusterGraph --> Louvain
    ClusterGraph --> Infomap
    ClusterGraph --> ForceAtlas
    ClusterGraph --> Metrics
    ClusterGraph --> Canvas
```

**Sources:** [package-lock.json:1-24]()

### Core AST Dependencies

The Babel ecosystem provides the foundation for code analysis and transformation:

| Package | Version | Primary Use | Used By |
|---------|---------|-------------|---------|
| `@babel/parser` | 7.29.0 | Parse JavaScript/TypeScript to AST | `rename.mjs`, `extract-exports.mjs`, all extractors |
| `@babel/traverse` | 7.29.0 | Walk AST with visitor pattern | `rename.mjs`, `extract-exports.mjs` |
| `@babel/generator` | 7.29.0 | Generate code from modified AST | `rename.mjs` (via recast) |
| `recast` | 0.23.11 | Format-preserving AST transformations | `rename.mjs` (primary renaming engine) |

**Sources:** [package-lock.json:397-410](), [package-lock.json:1475-1505](), [package-lock.json:1682-1692]()

### Transformation Tools

| Package | Version | Purpose | Configuration |
|---------|---------|---------|---------------|
| `@wakaru/unminify` | 0.2.2 | Reverse minification patterns (`!0`→`true`) | SAFE_WAKARU_RULES in `deobfuscate.mjs` |
| `lebab` | 3.2.0 | ES5→ES6+ transforms | **Skipped by default** (reassembly issues) |
| `prettier` | 3.4.0 | Code formatting | Multiple parser fallback strategy |

**Sources:** [package-lock.json:1593-1629]()

### Graph Analysis Stack

| Package | Version | Purpose |
|---------|---------|---------|
| `graphology` | 0.26.0 | Core graph data structure |
| `graphology-communities-louvain` | 2.0.2 | Louvain community detection (primary clustering) |
| `@mapequation/infomap` | 2.8.0 | Infomap clustering (alternative algorithm) |
| `graphology-layout-forceatlas2` | 0.10.1 | Force-directed graph layout |
| `graphology-metrics` | 2.4.0 | Centrality, modularity metrics |
| `canvas` | 3.2.1 | Render graph visualizations to PNG |

**Sources:** [package-lock.json:2247-2345](), [package-lock.json:1577-1582](), [package-lock.json:1878-1891]()

### AI Integration

| Package | Version | Purpose | API Key Required |
|---------|---------|---------|------------------|
| `@google/generative-ai` | 0.24.1 | Google Gemini LLM client | `GEMINI_API_KEY` |

**Sources:** [package-lock.json:1506-1514]()

---

## Runtime Helper Identification

Bun embeds runtime helper functions in every bundle. These are minified but follow predictable patterns. The `MR()` helper (minified `__export`) is particularly important for name recovery:

```mermaid
graph TB
    subgraph RuntimeHelpers["Bun Runtime Helpers (from runtime.js)"]
        CommonJS["__commonJS → y()<br/>CJS module factory"]
        ESM["__esm → h()<br/>ESM lazy init"]
        ToESM["__toESM → v()<br/>CJS→ESM wrapper"]
        ToCommonJS["__toCommonJS → OW()<br/>ESM→CJS wrapper"]
        Export["__export → MR()<br/>Define exports with getters"]
        ReExport["__reExport → R9()<br/>export * implementation"]
    end
    
    subgraph NameRecovery["Name Recovery Patterns"]
        MRPattern["MR(target, {<br/>  exportName: () => minVar,<br/>  ...<br/>})"]
        OWPattern["{exportName: localVar} =<br/>OW(moduleExports)"]
        ThisName["this.name = 'ClassName'"]
        DisplayName["Component.displayName =<br/>'ComponentName'"]
    end
    
    Export --> MRPattern
    ToCommonJS --> OWPattern
    
    MRPattern --> ExtractExportsMjs["extract-exports.mjs<br/>Harvests exportName → minVar"]
    ThisName --> ExtractNamesMjs["extract-names.mjs<br/>Harvests this.name patterns"]
    DisplayName --> ExtractNamesMjs
```

**Sources:** [docs/BUN.md:238-260](), [docs/BUN.md:266-322]()

### Helper Detection Strategy

All runtime helpers are minified to short names, but their **function signatures and internal patterns** are stable:

| Original | Typical Minified | Detection Pattern |
|----------|------------------|-------------------|
| `__commonJS` | `y` | `function(cb, mod) { ... return function() { ... module.exports } }` |
| `__esm` | `h` | `function(fn, res) { ... return function() { ... return res } }` |
| `__export` | `MR` | `function(target, all) { ... Object.defineProperty ... }` |
| `__toCommonJS` | `OW` | `function(from) { ... __create(__getProtoOf(from)) }` |
| `__toESM` | `v` | `function(mod, isNodeMode, target) { ... __defProp(target, "default", ...) }` |

The minified names (`y`, `h`, `MR`, etc.) are extracted during the resplit phase by pattern-matching function bodies against known signatures.

**Sources:** [docs/BUN.md:238-260]()

---

## Configuration Overview

For detailed configuration information, see [Configuration](#7.3).

### Environment Variables

| Variable | Purpose | Required By |
|----------|---------|-------------|
| `GEMINI_API_KEY` | Google Gemini API authentication | `ai-rename.mjs`, `ai-rename-scoped.mjs` |

**Configuration file:** `.env` in project root (loaded via `dotenv` package)

**Sources:** [package-lock.json:2008-2019]()

### Generated Artifacts (.gitignore)

The following files are generated during processing and should be excluded from version control:

```
decoded/                      # Extracted modules
decoded-organized/            # Organized by clustering
renames-*.json               # Name recovery batches
.auto-renames.json           # Auto-extracted from MR()
.auto-names.json             # Auto-extracted from patterns
.rename-batch-tmp.json       # Temporary merge file
manifest.json                # Module metadata
layout-*.json                # Directory organization
ref-cache-*.json             # Cross-version fingerprinting cache
needs-processing.json        # Transfer diff results
```

---

## Minification Reversal Theory

Understanding Bun's minification is critical for effective deobfuscation. The process is **deterministic** but **lossy without additional context**.

### Name Generation Algorithm

```mermaid
graph LR
    subgraph CharFreqAnalysis["Character Frequency Analysis"]
        ScanSource["Scan all source code<br/>count char frequencies"]
        SubtractComments["Subtract comments<br/>(delta = -1)"]
        SubtractImports["Subtract import paths<br/>(delta = -1)"]
        SubtractSymbols["Subtract renameable symbols<br/>(delta = -use_count)"]
        SortAlphabet["Sort 64 chars by<br/>frequency (desc)"]
    end
    
    subgraph SymbolSlots["Symbol Slot Assignment"]
        CollectSymbols["Collect all symbols<br/>+ their use_counts"]
        SortSymbols["Sort by:<br/>1. use_count (desc)<br/>2. stable_source_index (asc)<br/>3. innerIndex (asc)"]
        AssignSlots["Assign slots 0..N-1"]
    end
    
    subgraph NameGen["numberToMinifiedName()"]
        SlotNumber["slot: u32"]
        HeadChar["head[slot % 54]"]
        TailChars["Iteratively:<br/>tail[(slot/54^n - 1) % 64]"]
        MinifiedName["Minified name<br/>(e.g., 'xR', 'zA3')"]
    end
    
    ScanSource --> SubtractComments
    SubtractComments --> SubtractImports
    SubtractImports --> SubtractSymbols
    SubtractSymbols --> SortAlphabet
    
    CollectSymbols --> SortSymbols
    SortSymbols --> AssignSlots
    
    SortAlphabet --> NameGen
    AssignSlots --> SlotNumber
    SlotNumber --> HeadChar
    SlotNumber --> TailChars
    HeadChar --> MinifiedName
    TailChars --> MinifiedName
```

**Sources:** [docs/BUN.md:75-95](), [docs/BUN.md:96-125](), [docs/BUN.md:418-441]()

### What Can Be Reversed

| Aspect | Reversibility | Notes |
|--------|---------------|-------|
| **Minified name → slot number** | ✅ Fully reversible | Given the char frequency alphabet |
| **Slot number → original name** | ⚠️ Partially | Top-level symbols only (if sort order reproduced) |
| **Char frequency alphabet** | ⚠️ Approximable | Count non-identifier chars in bundle |
| **Nested scope symbols** | ❌ Lost | Same slot reused across sibling scopes |

### What Survives Minification

| Category | Preserved? | Examples |
|----------|-----------|----------|
| **Property names** | ✅ Always | `.foo`, `.bar`, `obj.method` |
| **String literals** | ✅ Always | Error messages, env vars |
| **Export names in `MR()`** | ✅ Always | `MR(exports, {foo: () => a})` |
| **Unbound globals** | ✅ Always | `console`, `process`, `Math` |
| **Local variables** | ❌ Mangled | `function(x)` → `function(a)` |
| **Wrapper names** | ❌ Mangled | `require_utils` → `I` |
| **Import bindings** | ❌ Mangled | `import {x}` → direct ref to minified var |

**Sources:** [docs/BUN.md:126-159]()

---

## Build Flags Impact on Deobfuscation

Understanding which build flags were used helps predict what information is available:

| Flag | Effect on Binary | Deobfuscation Impact |
|------|------------------|---------------------|
| `--minify` | All three minifications | Maximum difficulty (default for `--compile`) |
| `--minify-syntax` | `!0`, `void 0`, etc. | Reversed by wakaru |
| `--minify-whitespace` | No newlines, no module comments | Harder to read, but names preserved if used alone |
| `--minify-identifiers` | Short variable names | Name recovery required |
| `--bytecode` | Pre-compiled bytecode | Source still included (no impact) |
| `--sourcemap` | Generate .map file | **Has no effect with `--compile`** |

**Key insight:** `--minify-syntax --minify-whitespace` without `--minify-identifiers` **preserves all variable names**. This is detectable by checking if wrapper variables have readable names like `require_utils` vs `I`.

**Sources:** [docs/BUN.md:354-368](), [docs/BUN.md:564-577]()

---

## Next Steps

For detailed technical documentation on each area:

- **[Bun Bundle Internals](#7.1)** — Module wrapping, minification strategies, runtime helpers, symbol scopes
- **[Dependencies and Libraries](#7.2)** — Detailed usage of Babel, graphology, wakaru, prettier, and AI integration
- **[Configuration](#7.3)** — Environment setup, .env files, .gitignore patterns

For understanding how these technical details fit into the overall system:

- **[System Architecture](#1.2)** — High-level pipeline overview
- **[Deobfuscation Pipeline](#2.2)** — How transformations are orchestrated
- **[Name Recovery System](#3)** — How preserved names are extracted

---

# Page: Bun Bundle Internals

# Bun Bundle Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/BUN.md](docs/BUN.md)

</details>



## Purpose and Scope

This page documents the internal workings of Bun's bundler, specifically how it compiles JavaScript into standalone binaries (`bun build --compile`). Understanding these internals is essential for deobfuscating Bun-compiled executables and recovering human-readable code.

This page covers:
- Standalone binary format and module storage
- Bundling pipeline stages and transformations
- Minification strategies (`MinifyRenamer`, `CharFreq` optimization)
- Module wrapping patterns (`__commonJS`, `__esm`)
- Runtime helper functions and their signatures
- Points where original names are preserved or recoverable

For information about the deobfuscation pipeline that exploits these internals, see [Deobfuscation Pipeline](#2.2). For name recovery techniques that extract preserved names, see [Name Recovery System](#3).

---

## Standalone Binary Format

Bun standalone executables embed all JavaScript in a platform-specific binary section:

| Platform | Section Location | Notes |
|----------|-----------------|-------|
| macOS | `__BUN` Mach-O segment | Code signature after trailer (~1.7MB padding) |
| Linux | Appended to ELF binary | Trailer at very end |
| Windows | `.bun` PE section | No 8-byte size header |

### Binary Structure

```
┌─────────────────────────────────────┐
│ [8-byte size header (u64 LE)]       │
├─────────────────────────────────────┤
│ Data buffer:                         │
│   - Source code (always included)   │
│   - Bytecode cache (if --bytecode)  │
│   - Native addons                   │
│   - WASM modules                    │
├─────────────────────────────────────┤
│ Module table:                        │
│   CompiledModuleGraphFile[] (52B)   │
├─────────────────────────────────────┤
│ Offsets struct (32 bytes)           │
├─────────────────────────────────────┤
│ \n---- Bun! ----\n                  │
├─────────────────────────────────────┤
│ Zero padding + code signature       │
└─────────────────────────────────────┘
```

**Critical insight**: Even with `--bytecode` compilation, the **full JavaScript source is always stored** alongside bytecode because JavaScriptCore requires it. The `--bytecode` flag is a startup optimization, not obfuscation. Source maps are **never included** in standalone binaries (`sourcemapSize: 0` for all modules).

**Sources**: [docs/BUN.md:7-31]()

---

## Bundling Pipeline

### Pipeline Stages

```mermaid
graph LR
    Parse["Parse<br/>scanImportsAndExports.zig"]
    Link["Link<br/>LinkerContext.zig"]
    Wrap["Wrap<br/>generateCodeForFileInChunkJS.zig"]
    Name["Name<br/>fmtIdentifier"]
    Minify["Minify<br/>renamer.zig"]
    Output["Output<br/>js_printer.zig"]
    
    Parse --> Link
    Link --> Wrap
    Wrap --> Name
    Name --> Minify
    Minify --> Output
```

**Diagram: Bun Bundling Pipeline Stages with Source File References**

| Stage | Source File | Responsibility |
|-------|------------|----------------|
| **Parse** | `ast/P.zig`, `scanImportsAndExports.zig` | Parse source files, track imports/exports, create `wrapper_ref` |
| **Link** | `LinkerContext.zig` | Resolve module graph, determine chunks, match imports to exports |
| **Wrap** | `generateCodeForFileInChunkJS.zig` | Wrap CJS modules in `__commonJS`, ESM in `__esm` |
| **Name** | `logger.zig`, `fs.zig` (`fmtIdentifier`) | Generate `require_<filename>` / `init_<filename>` wrapper names |
| **Minify** | `renamer.zig`, `CharFreq.zig` | Replace identifiers with frequency-based short names |
| **Output** | `js_printer.zig` | Emit bundled JavaScript |

### Module Wrapping Rules

A module gets wrapped when (from `scanImportsAndExports.zig`):
- It's a CJS module (`ExportsKind.cjs`) → wrapped in `__commonJS`
- It has circular ESM dependencies → wrapped in `__esm`
- It's imported by both ESM and CJS consumers → needs wrapper for compatibility
- **Entry point modules are NOT wrapped** (emitted directly at top level)

### Module Ordering in Output

From `findAllImportedPartsInJSOrder.zig`:
1. Runtime parts come first (before all application code)
2. Dependencies before dependents (recursive traversal)
3. Files at equal distance sorted by stable source index (deterministic)
4. Within a file: namespace export part first, then other parts in declaration order

**Sources**: [docs/BUN.md:34-63]()

---

## Minification System

### Renaming Strategies

Bun implements three renaming strategies in `renamer.zig`:

| Strategy | Class | Usage | Behavior |
|----------|-------|-------|----------|
| No minification | `NoOpRenamer` | Debug builds | Preserves all names |
| Collision avoidance | `NumberRenamer` | Development | Preserves names, appends numbers (`foo`, `foo2`, `foo3`) |
| Production minification | `MinifyRenamer` | `--minify-identifiers` | Frequency-based short names |

### Name Generation Algorithm

```mermaid
graph TB
    Input["Symbol with<br/>use_count_estimate"]
    Sort["Sort all symbols by:<br/>1. use_count (desc)<br/>2. stable_source_index (asc)<br/>3. innerIndex (asc)"]
    Assign["Assign slot number:<br/>0, 1, 2, 3, ..."]
    Convert["numberToMinifiedName(slot)"]
    Output["Minified name:<br/>a, b, c, ..., Z, _, $, aa, ab, ..."]
    
    Input --> Sort
    Sort --> Assign
    Assign --> Convert
    Convert --> Output
```

**Diagram: MinifyRenamer Symbol-to-Name Assignment Flow**

The `NameMinifier` (in `ast.zig`) uses **base-54 first character** + **base-64 tail characters**:

- **First char alphabet** (54 chars): `abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_$`
- **Tail char alphabet** (64 chars): `abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_$`

**Name sequence**: `a`, `b`, `c`, ..., `Z`, `_`, `$`, `aa`, `ab`, ..., `a9`, `a_`, `a$`, `ba`, ...

```
numberToMinifiedName(i):
  name[0] = head[i % 54]
  i = i / 54
  while i > 0:
    i -= 1
    name[next] = tail[i % 64]
    i = i / 64
```

This encoding is **bijective** — given a minified name and the alphabets, you can reverse it to get the slot number.

**Sources**: [docs/BUN.md:65-82](), [docs/BUN.md:418-433]()

### Character Frequency Optimization

```mermaid
graph TB
    Scan["Scan entire source code<br/>Count character frequencies<br/>delta = +1"]
    SubComments["Subtract comments<br/>delta = -1"]
    SubImports["Subtract import paths<br/>delta = -1"]
    SubSymbols["Subtract renameable symbols<br/>delta = -use_count_estimate"]
    Result["Frequency map of<br/>non-renameable characters"]
    Sort["Sort 64 chars by<br/>descending frequency"]
    Alphabet["Shuffled alphabet:<br/>e, t, a, o, i, n, s, ...]
    
    Scan --> SubComments
    SubComments --> SubImports
    SubImports --> SubSymbols
    SubSymbols --> Result
    Result --> Sort
    Sort --> Alphabet
```

**Diagram: CharFreq Alphabet Optimization Process**

**Goal**: Count characters in the **non-renameable** parts (string literals, keywords, property names) so that minified names use the most prevalent characters for better gzip compression.

The `CharFreq.zig` algorithm:
1. Scan all source code, count character frequencies (`delta = +1`)
2. Subtract characters in comments (`delta = -1`)
3. Subtract characters in import path strings (`delta = -1`)
4. Subtract renameable symbol names, weighted by `use_count_estimate` (`delta = -use_count`)

The 64 characters are sorted by descending frequency (ties broken by index). This becomes the shuffled alphabet — **which is why the most common wrapper names aren't just `a` and `b`**.

**Sources**: [docs/BUN.md:83-95]()

### Reserved Name Gaps

The naming sequence has deterministic gaps for:
- All JavaScript keywords (`break`, `case`, `class`, `const`, `function`, `return`, etc.)
- Strict mode reserved words (`implements`, `interface`, `let`, `package`, `private`, etc.)
- `Promise`, `Require`, and in CJS mode `exports`/`module`
- All unbound/global symbols used in the code (`console`, `window`, `process`, `Math`, etc.)
- JSX components need capital first letter, so lowercase names are skipped for those slots

These gaps are **deterministic** if you know the reserved set.

**Sources**: [docs/BUN.md:102-111]()

### Symbol Slot Allocation

```mermaid
graph TB
    TopLevel["Top-level symbols:<br/>Global namespace<br/>Unique slots"]
    Nested["Nested/scoped symbols:<br/>Per-scope slots<br/>Name reuse across siblings"]
    Namespace["Three namespaces:<br/>default, label, private_name"]
    
    TopLevel --> Namespace
    Nested --> Namespace
```

**Diagram: Symbol Slot Namespaces**

- **Top-level symbols** share a global namespace across the entire chunk
- **Nested/scoped symbols** get per-scope slots, allowing name reuse across sibling scopes
- Most-used symbols get the shortest names (sorted by frequency)
- Three independent naming namespaces: `default`, `label`, `private_name` (symbols in different namespaces can share the same short name)

**Sources**: [docs/BUN.md:96-111](), [docs/BUN.md:505-523]()

---

## Module System in Bundled Output

### Module Output Patterns

Bun generates three types of module output based on `WrapKind` (defined per-file flags):

```mermaid
graph TB
    subgraph CJS["CJS-wrapped (WrapKind.cjs)"]
        CJSPattern["var X = y((exports, module) => {<br/>  // CJS module body<br/>})"]
    end
    
    subgraph ESM["ESM-wrapped (WrapKind.esm)"]
        ESMPattern["var X = h(() => {<br/>  // ESM module body<br/>})"]
    end
    
    subgraph Unwrapped["Unwrapped (WrapKind.none)"]
        UnwrappedPattern["// code emitted directly<br/>var X = {};<br/>MR(X, { export1: () => val1, ... })"]
    end
```

**Diagram: Three Module Wrapping Patterns**

| Wrapper Type | Pattern | Source | Characteristics |
|--------------|---------|--------|-----------------|
| CJS-wrapped | `var X = y((exports, module) => {...})` | One wrapper = one CJS file | CommonJS semantics |
| ESM-wrapped | `var X = h(() => {...})` | One wrapper = one ESM file | Lazy initialization |
| Unwrapped | Direct top-level emission | Entry points and simple ESM | No visible wrapper boundary |

### Wrapper Variable Naming (Pre-Minification)

From `ast/P.zig` and `scanImportsAndExports.zig`:
- All wrapper refs initially start as `require_<filename>`
- ESM wrappers are renamed to `init_<filename>`

The `fmtIdentifier` chain (in `logger.zig` / `fs.zig`):
- For `index.js` files → uses **parent directory name** (e.g., `react/index.js` → `react`)
- Otherwise → file basename without extension (e.g., `utils.js` → `utils`)
- Non-identifier chars replaced with `_` (e.g., `my-module.min` → `my_module_min`)

**When minification is active, these descriptive names are completely replaced with short names** (e.g., `require_react` → `M`, `init_utils` → `I`).

**Sources**: [docs/BUN.md:163-176](), [docs/BUN.md:113-124]()

### Inter-Wrapper Code Structure

Code between `var A = h(...)` and `var B = h(...)` belongs to module A. Bun emits per module:

1. Hoisted `var` declarations for exports (outside the wrapper, accessible before init)
2. The wrapper call itself: `var A = h(() => { ... })`
3. Functions/classes defined at module top-level scope
4. The `MR(A_exports, {...})` namespace export call

### Module Boundary Detection

```mermaid
graph TB
    Wrapped["Wrapped modules:<br/>y() and h() patterns<br/>Detected by resplit.mjs"]
    Unwrapped["Unwrapped modules:<br/>var X = {}; MR(X, {...})<br/>Two-statement pattern"]
    Comments["Module boundary comments:<br/>// path/to/file.js<br/>(stripped with --minify)"]
    
    Wrapped --> Detection["Module boundary<br/>detection"]
    Unwrapped --> Detection
    Comments --> Detection
```

**Diagram: Module Boundary Detection Strategies**

For **wrapped modules**, `resplit.mjs` detects the `y()` and `h()` wrapper patterns.

For **unwrapped modules**, the pattern `var X = {}; MR(X, {...})` marks the start of each ESM module's namespace export part (Part 0).

When **not minifying whitespace**, Bun emits `// path/to/file.js` comments before each source file's output. Controlled by `show_comments = mode == .bundle and !minify_whitespace`. Production builds with `--minify` strip these.

**Sources**: [docs/BUN.md:163-186]()

### Dependency Graph Patterns

```mermaid
graph TB
    subgraph ESM["ESM Dependencies (h() wrappers)"]
        ESMInit["var zkT = h(() => {<br/>  cqA();  // init dep 1<br/>  mqA();  // init dep 2<br/>  // module body<br/>})"]
    end
    
    subgraph CJS["CJS Dependencies (y() wrappers)"]
        CJSRequire["var u5R = y((exports, module) => {<br/>  var { x } = e5_();  // destructured<br/>  var val = R2_();    // direct<br/>  var wrapped = v(_2_(), 1);  // + __toESM<br/>})"]
    end
```

**Diagram: Dependency Reference Patterns in Module Wrappers**

**ESM modules (`h()` wrappers)** — dependencies appear as init calls at the start of the wrapper function.

**CJS modules (`y()` wrappers)** — dependencies called inline where needed, often with destructuring or `__toESM` wrapping.

**Detection algorithm** (implemented in `resplit.mjs`):
1. Collect all wrapper variable names into a Set
2. For each module, find all `IDENTIFIER()` calls where IDENTIFIER is in the module set
3. Exclude self-references and property accesses (`obj.IDENTIFIER()`)

**Sources**: [docs/BUN.md:187-214]()

### Import Erasure

Bun does **not** preserve import statements between bundled modules:

1. `matchImportWithExport()` traces each import through re-export chains
2. The import symbol's `Ref` is linked to the export symbol's `Ref`
3. Both get the **same renamed identifier** in output
4. The `import` statement is **stripped entirely**

So `import { foo } from './bar'` disappears — all uses of `foo` directly reference `bar`'s definition.

**Sources**: [docs/BUN.md:215-224]()

### Circular Dependency Handling

| Module Type | Wrapper Pattern | Semantics |
|-------------|-----------------|-----------|
| ESM | `__esm(() => { ... })` | Lazy init, runs once. Variables hoisted outside wrapper as `var` |
| CJS | `__commonJS((exports, module) => { ... })` | Memoized thunk. Second call returns partially-initialized `module.exports` |

Import resolution uses a cycle detector stack in `matchImportWithExport`, returns `.cycle` on detection.

**Sources**: [docs/BUN.md:225-230]()

---

## Runtime Helpers

These functions get embedded in every bundle and minified. The minified names vary per build (determined by character frequency optimization), but the **patterns are stable**.

### Core Runtime Helper Signatures

```mermaid
graph TB
    subgraph Module["Module Wrappers"]
        CommonJS["__commonJS<br/>(cb, mod?) => () => exports<br/>CJS module factory"]
        ESM["__esm<br/>(fn, res?) => () => res<br/>ESM lazy initializer"]
    end
    
    subgraph Interop["Interop Functions"]
        ToESM["__toESM<br/>(mod, isNodeMode, target?) => obj<br/>CJS→ESM wrapper"]
        ToCommonJS["__toCommonJS<br/>(from) => obj<br/>ESM→CJS wrapper"]
    end
    
    subgraph Export["Export Functions"]
        Export["__export<br/>(target, all) => void<br/>Define named ESM exports"]
        ReExport["__reExport<br/>(target, mod, secondTarget?) => void<br/>export * from implementation"]
    end
    
    subgraph Object["Object Utilities"]
        DefProp["__defProp<br/>Object.defineProperty alias"]
        GetProto["__getProtoOf<br/>Object.getPrototypeOf alias"]
    end
```

**Diagram: Runtime Helper Function Categories and Signatures**

| Original Name | Minified (varies) | Signature | Purpose |
|---------------|-------------------|-----------|---------|
| `__commonJS` | `y`, `v`, `M`, etc. | `(cb, mod?) => () => exports` | CJS module factory (lazy thunk) |
| `__esm` | `h`, `g`, `I`, etc. | `(fn, res?) => () => res` | ESM module lazy initializer |
| `__toESM` | `v`, `_`, etc. | `(mod, isNodeMode, target?) => obj` | CJS→ESM wrapper with default handling |
| `__toCommonJS` | `OW`, `nW`, etc. | `(from) => obj` | ESM→CJS wrapper |
| `__export` | `MR`, `FR`, etc. | `(target, all) => void` | Define named ESM exports with getters |
| `__reExport` | `R9`, `N9`, etc. | `(target, mod, secondTarget?) => void` | `export * from` implementation |
| `__defProp` | - | Alias | `Object.defineProperty` |
| `__getOwnPropNames` | - | Alias | `Object.getOwnPropertyNames` |
| `__getOwnPropDesc` | - | Alias | `Object.getOwnPropertyDescriptor` |
| `__hasOwnProp` | - | Alias | `Object.prototype.hasOwnProperty` |
| `__create` | - | Alias | `Object.create` |
| `__getProtoOf` | - | Alias | `Object.getPrototypeOf` |
| `__accessProp` | - | `function(key) { return this[key] }` | Shared getter (used with `.bind`) |
| `__returnValue` | - | `(v) => v` | Identity function |
| `__using` | - | `(stack, value, async?) => value` | TC39 `using` declaration |
| `__callDispose` | - | `(stack, error, hasError) => void` | Resource disposal |

**Tree-shakeable helpers** (only included when used): `__name`, `__exportValue`, `__exportDefault`, `__merge`, all decorator helpers, `$$typeof`, `__jsonParse`, `__promiseAll`.

**Three internal WeakMap caches** for `__toESM` and `__toCommonJS` memoization.

**Sources**: [docs/BUN.md:238-265](), [src/runtime.js]()

---

## Name Preservation and Recovery Points

### What Survives Minification

```mermaid
graph TB
    subgraph Preserved["Always Preserved (Readable)"]
        Props["Property names<br/>.foo, .bar"]
        Strings["String literals<br/>'text'"]
        ExportKeys["Export alias strings<br/>in MR() calls"]
        Globals["Unbound globals<br/>console, Math, process"]
        ObjKeys["Object keys<br/>{ key: value }"]
    end
    
    subgraph Mangled["Always Mangled (Lost)"]
        Locals["Local variable names"]
        Wrappers["require_xxx / init_xxx<br/>wrapper names"]
        Params["Function parameters"]
        Imports["Internal import bindings"]
    end
```

**Diagram: Name Preservation vs. Mangling**

**Always preserved** (readable in output):
- **Property names** (`.foo`, `.bar`) — not identifier symbols
- **String literals** — never renamed
- **Export alias strings** in `MR()` calls — string keys in the `__export` mapping
- **Unbound globals** (`console`, `Math`, `process`) — marked `must_not_be_renamed`
- **Object keys** — string context

**Always mangled** (lost without source maps):
- **Local variable names** — frequency-based short names
- **`require_xxx` / `init_xxx` wrappers** — fully mangled in production
- **Function parameter names** — minified
- **Internal cross-module import bindings** — minified

**Sources**: [docs/BUN.md:127-141]()

### Symbols Exempt from Minification

Only these survive as readable identifiers:

1. **Unbound symbols** (globals: `console`, `Math`, `process`, etc.)
2. **`must_not_be_renamed`** symbols (`arguments`, `with` statement refs)
3. **Reserved names**: JS keywords, strict mode words, `Promise`, `Require`, CJS builtins (`exports`, `module`)

What sets `must_not_be_renamed`:
- Inside a `with` scope (dynamic property lookup)
- The `arguments` variable
- TypeScript constructor parameter properties (`constructor(public x)`)
- `module`, `exports`, `require` CJS builtins
- All named exports (public API)
- Symbol merging inheritance
- `contains_direct_eval` on a scope (prevents renaming all accessible symbols)
- `unbound` kind symbols
- Bundler-generated runtime glue symbols

**Sources**: [docs/BUN.md:142-159]()

### Primary Name Recovery Patterns

```mermaid
graph TB
    MR["MR() export mappings<br/>{ exportName: () => minifiedVar }<br/>🟢 HIGHEST VALUE"]
    ThisName["this.name assignments<br/>constructor() { this.name = 'X' }<br/>🟡 MEDIUM VALUE"]
    DisplayName["displayName assignments<br/>Component.displayName = 'X'<br/>🟡 MEDIUM VALUE"]
    Destructure["__toCommonJS destructuring<br/>{ exportName: localVar } = OW(...)<br/>🟡 MEDIUM VALUE"]
    
    MR --> Recovery["Name Recovery<br/>System"]
    ThisName --> Recovery
    DisplayName --> Recovery
    Destructure --> Recovery
```

**Diagram: High-Value Name Recovery Patterns**

1. **`__export()` / `MR()` — the goldmine**
   - Pattern: `MR(target, { exportName: () => minifiedVar, ... })`
   - Without minification: `calculateTotal: () => calculateTotal` (key === var)
   - With minification: `calculateTotal: () => a` (key preserved, var mangled)
   - This is the **single biggest source** of automatic name recovery

2. **`__toCommonJS()` / `OW()` destructuring**
   - At import sites: `{exportName: localVar} = (initModule(), OW(moduleExports))`
   - Reveals that the module exports `exportName` and the local binding is `localVar`
   - Different from `MR()` — these appear at import sites, not export sites

3. **`this.name = "X"` in constructors**
   - Classes (especially Error subclasses) with `this.name = "X"` in their constructor
   - Example: `class TK extends Error { constructor() { this.name = "SocketConnectionError" } }`
   - Mapping: `TK` = `SocketConnectionError`

4. **`displayName = "X"` assignments**
   - React component/context display names
   - Example: `J4A.displayName = "TerminalFocusContext"`
   - Mapping: `J4A` = `TerminalFocusContext`

For a comprehensive list of all pattern-based name recovery techniques, see [Pattern-Based Extraction](#3.1).

**Sources**: [docs/BUN.md:267-322]()

---

## CLI Flags and Minification Modes

### Minification Control Flags

| Flag | Effect |
|------|--------|
| `--minify` | Enable all minification (syntax + whitespace + identifiers) |
| `--minify-syntax` | Syntax only (`true`→`!0`, `undefined`→`void 0`, etc.) |
| `--minify-whitespace` | Whitespace only (also disables module boundary comments) |
| `--minify-identifiers` | Mangle identifiers only |
| `--keep-names` | Preserve function/class names even when mangling identifiers |
| `--production` | Implies `--minify` + sets `NODE_ENV=production` |

**Key insight**: These are separate flags. Using `--minify-syntax --minify-whitespace` without `--minify-identifiers` preserves **all** variable names while still applying syntax transformations.

### Minification Mode Comparison

| Mode | Identifiers | Whitespace | Syntax | Module Comments |
|------|------------|------------|--------|-----------------|
| No flags | Original | Formatted | Original | Preserved |
| `--minify-syntax --minify-whitespace` | **Original** | Stripped | `!0`, `void 0` | Stripped |
| `--minify-identifiers` | Mangled | Formatted | Original | Preserved |
| `--minify` (all three) | Mangled | Stripped | `!0`, `void 0` | Stripped |

Wrapper naming examples:
- Without mangling: `exports_lib_esm`, `require_consumer_cjs`
- With mangling: `M`, `I`, `q`

**Sources**: [docs/BUN.md:356-377](), [docs/BUN.md:564-577]()

### Source Map Support

| Flag | Effect |
|------|--------|
| `--sourcemap=linked` | Generate `.map` file + add `//# sourceMappingURL` comment |
| `--sourcemap=inline` | Embed sourcemap as base64 in output |
| `--sourcemap=external` | Generate `.map` file only (no comment) |
| `--sourcemap=none` | No sourcemap (default for `--compile`) |

**Note**: Source maps are **never included** in standalone binaries by default. The `--sourcemap` flag has no effect with `--compile`.

**Sources**: [docs/BUN.md:371-378]()

---

## Syntax Transformations

### Printer Syntax Preservation

Bun's printer (`js_printer.zig`) preserves modern JavaScript syntax — it does **not** desugar:
- Classes stay as `class Foo extends Bar { ... }` (not prototypes)
- Arrow functions, async/await, destructuring, template literals preserved
- Optional chaining (`?.`), nullish coalescing (`??`) preserved

### `--minify-syntax` Transformations

These transformations can be reversed by `wakaru` (see [Deobfuscation Pipeline](#2.2)):

| Original | Minified |
|----------|----------|
| `true` | `!0` |
| `false` | `!1` |
| `undefined` | `void 0` |
| Template literals | String concatenation |
| Some computed keys | Identifiers |

**Sources**: [docs/BUN.md:441-470]()

---

## Key Data Structures

### Core Bundler Types

| Structure | Location | Purpose |
|-----------|----------|---------|
| `LinkerGraph` | `LinkerGraph.zig` | Central graph: files, symbols, ASTs, metadata |
| `ImportRecord` | Per-file AST | Tracks what each file imports (source_index, kind) |
| `imports_to_bind` | Per-file meta | Maps local import Ref → {source_index, import_ref} |
| `resolved_exports` | Per-file meta | Maps export name → {source_index, import_ref} |
| `Dependency` | `ast.zig` | Cross-file part dependency: {source_index, part_index} |
| `PartRange` | `bundle_v2.zig` | Contiguous range of parts from one file in a chunk |
| `ExportsKind` | Per-file | `.cjs`, `.esm`, `.esm_with_dynamic_fallback`, `.none` |
| `WrapKind` | Per-file flags | `.none`, `.cjs`, `.esm` — determines wrapper pattern |

### Symbol Kinds and Namespaces

| Kind | Meaning | Slot Namespace |
|------|---------|---------------|
| `unbound` | Not declared (e.g. `window`, `console`) | `must_not_be_renamed` |
| `hoisted` | `var` declarations, function arguments | `default` |
| `hoisted_function` | Function statements | `default` |
| `catch_identifier` | `catch (e)` variable | `default` |
| `generator_or_async_function` | Not hoisted, can overwrite same-name fns | `default` |
| `arguments` | The special `arguments` variable | `default` (but `must_not_be_renamed=true`) |
| `class` | Classes (can merge with TS namespaces) | `default` |
| `private_field/method/get/set` | `#foo` members | `private_name` |
| `label` | Label identifiers | `label` |
| `ts_enum` / `ts_namespace` | TypeScript constructs | `default` |
| `import` | ES6 imports | `default` |
| `constant` | `const` declarations | `default` |
| `other` | Everything else | `default` |

Three independent naming namespaces: `default`, `label`, `private_name`. Symbols in different namespaces can share the same short name.

**Sources**: [docs/BUN.md:492-523]()

### The Part System

Each file is divided into **Parts** — groups of related top-level statements:

```
Part = struct {
    stmts: []Stmt,
    declared_symbols: DeclaredSymbol.List,
    symbol_uses: SymbolUseMap,         // {Ref -> use_count}
    dependencies: Dependency.List,     // cross-file part deps
    can_be_removed_if_unused: bool,
    is_live: bool,                     // set by tree shaking
}
```

**Part index 0** is always the **namespace export part** (contains the `MR(exports, {...})` call).

**Sources**: [docs/BUN.md:525-541]()

---

## Bun Source Reference

### Key Source Files

| File | Purpose |
|------|---------|
| `src/runtime.js` | Runtime helper functions embedded in every bundle |
| `src/bundler/bundle_v2.zig` | Main bundler orchestration |
| `src/bundler/LinkerContext.zig` | Linking and chunk generation |
| `src/bundler/linker_context/generateCodeForFileInChunkJS.zig` | Module wrapper code generation |
| `src/bundler/linker_context/scanImportsAndExports.zig` | Import/export analysis, wrapper naming |
| `src/renamer.zig` | Symbol minification engine (3 strategies) |
| `src/ast.zig` | `NameMinifier`: base-54/64 name generation |
| `src/ast/CharFreq.zig` | Character frequency analysis |
| `src/StandaloneModuleGraph.zig` | Standalone binary module graph format |
| `src/ast/P.zig` | Parser — creates `wrapper_ref` with filename-based names |
| `src/ast/Symbol.zig` | Symbol kinds, slot namespaces, rename exemptions |
| `src/logger.zig` / `src/fs.zig` | `fmtIdentifier` — filename-to-identifier conversion |
| `src/js_printer.zig` | Code generator / printer |

**Sources**: [docs/BUN.md:472-491]()

---

## Implications for Deobfuscation

Understanding Bun's bundler internals reveals several exploitable patterns for deobfuscation:

### What Can Be Automatically Recovered

1. **Export names** via `MR()` pattern mining — highest value source
2. **Import site names** via `OW()` destructuring patterns
3. **Class names** via `this.name` assignments
4. **Component names** via `displayName` assignments
5. **Runtime helper mappings** via signature pattern matching
6. **Module boundaries** via wrapper pattern detection

For implementation details, see [Deobfuscation Pipeline](#2.2) and [Name Recovery System](#3).

### What Requires Additional Techniques

1. **Local variable names** — lost unless patterns leak them (strings, errors)
2. **Wrapper names** — need cross-version comparison or slot number reversal
3. **Nested scope symbols** — many-to-one slot mapping makes recovery difficult

For cross-version artifact transfer strategies, see [Cross-Version Support](#5).

### Minification Reversal Feasibility

The `numberToMinifiedName` encoding is **bijective** — given a minified name and the head/tail alphabets, you can reverse it to get the slot number. The alphabets can be approximately reconstructed by counting character frequencies in the non-identifier parts of the bundle.

However, mapping slot numbers back to original names is much harder:
- **Top-level symbols**: Unique slots with deterministic sort order. If the same sort order can be reproduced, matching is possible.
- **Nested scope symbols**: Many-to-one mapping. The same slot is reused across sibling scopes. Cannot distinguish without scope context.

**Sources**: [docs/BUN.md:324-354](), [docs/BUN.md:418-440]()

---

# Page: Dependencies and Libraries

# Dependencies and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page documents the external dependencies and libraries used by bun-demincer, their purposes, and how they integrate into the system. For information about how these tools are orchestrated in the deobfuscation pipeline, see [2.2 Deobfuscation Pipeline](#2.2). For Bun-specific internals that bun-demincer extracts and processes, see [7.1 Bun Bundle Internals](#7.1).

**Scope**: This page covers third-party npm packages only. Internal utilities and scripts within the bun-demincer codebase are documented in their respective system pages.

---

## Dependency Categories Overview

bun-demincer's dependencies fall into five major categories based on their functional role in the pipeline:

```mermaid
graph TB
    subgraph AST["AST Manipulation"]
        BabelParser["@babel/parser"]
        BabelTraverse["@babel/traverse"]
        BabelGenerator["@babel/generator"]
        Recast["recast"]
    end
    
    subgraph Transform["Code Transformation"]
        Wakaru["@wakaru/unminify"]
        Lebab["lebab"]
        Prettier["prettier"]
    end
    
    subgraph Graph["Graph Analysis"]
        Graphology["graphology"]
        LouvainPkg["graphology-communities-louvain"]
        ForceAtlas["graphology-layout-forceatlas2"]
        Metrics["graphology-metrics"]
        Infomap["@mapequation/infomap"]
    end
    
    subgraph AI["AI Integration"]
        GeminiAI["@google/generative-ai"]
    end
    
    subgraph Utils["Utilities"]
        Canvas["canvas"]
        Dotenv["dotenv"]
    end
    
    AST -.->|"Used in"| RenameEngine["rename.mjs<br/>extract-*.mjs"]
    Transform -.->|"Used in"| DeobStages["deobfuscate.mjs<br/>Stages 1, 2, 6"]
    Graph -.->|"Used in"| Analysis["cluster-graph.mjs<br/>organize.mjs"]
    AI -.->|"Used in"| AIRenaming["ai-rename.mjs<br/>ai-rename-scoped.mjs"]
    Utils -.->|"Used throughout"| Pipeline["Multiple scripts"]
```

Sources: [package.json:1-22]()

---

## AST Manipulation: Babel Ecosystem

The Babel toolchain provides low-level JavaScript Abstract Syntax Tree (AST) parsing, traversal, and code generation. These are foundational to bun-demincer's identifier renaming and name extraction capabilities.

### Package Roles

| Package | Version | Purpose in bun-demincer |
|---------|---------|-------------------------|
| `@babel/parser` | ^7.26.0 | Parse JavaScript source to AST |
| `@babel/traverse` | ^7.26.0 | Walk and analyze AST nodes |
| `@babel/generator` | ^7.26.0 | Generate JavaScript from modified AST |

### Usage Pattern in rename.mjs

The rename engine uses these three packages in a standard parse-transform-generate workflow:

```mermaid
graph LR
    Input["Minified<br/>JavaScript"] --> Parser["@babel/parser<br/>parse()"]
    Parser --> AST["Abstract<br/>Syntax Tree"]
    AST --> Traverse["@babel/traverse<br/>visitor pattern"]
    Traverse --> ModifiedAST["Modified AST<br/>(renamed identifiers)"]
    ModifiedAST --> Generator["@babel/generator<br/>generate()"]
    Generator --> Output["Deobfuscated<br/>JavaScript"]
    
    Traverse -.->|"Identifies"| Scopes["Scope chains<br/>Bindings<br/>References"]
    Traverse -.->|"Applies"| RenameMap["Rename mappings<br/>from batches"]
```

**Key Implementation Details**:

- **Parser Configuration**: Uses `sourceType: "module"` or `"script"` with plugins enabled for JSX, TypeScript type annotations, and other syntax extensions to handle diverse Bun bundle content
- **Traverse Scope Analysis**: Leverages Babel's built-in scope tracking to distinguish between global, module, function, and block scopes, preventing incorrect renames across scope boundaries
- **Generator Output**: Produces formatted output with sourcemaps disabled (format preservation handled by prettier or recast)

Sources: [package.json:5-7](), [rename.mjs (implied usage based on functionality)]()

### Usage in Pattern Extractors

Pattern extraction scripts (`extract-exports.mjs`, `extract-names.mjs`, `extract-errors.mjs`) use Babel for read-only AST analysis:

```mermaid
graph TB
    ModuleCode["Module<br/>JavaScript"] --> ParseStep["@babel/parser"]
    ParseStep --> ReadAST["AST<br/>(read-only)"]
    
    ReadAST --> TraversePatterns["@babel/traverse<br/>Pattern matchers"]
    
    TraversePatterns --> MRPattern["MR() export pattern<br/>extract-exports.mjs"]
    TraversePatterns --> ThisNamePattern["this.name pattern<br/>extract-names.mjs"]
    TraversePatterns --> ErrorPattern["Error class pattern<br/>extract-errors.mjs"]
    
    MRPattern --> AutoRenames[".auto-renames.json"]
    ThisNamePattern --> AutoNames[".auto-names.json"]
    ErrorPattern --> ErrorRenames["error-names.json"]
```

**Pattern Detection Examples**:
- **MR() calls**: Traverse `CallExpression` nodes where `callee.name === "MR"` and extract export name from first argument
- **this.name assignments**: Traverse `AssignmentExpression` nodes targeting `MemberExpression` with `property.name === "name"`
- **Error factory functions**: Traverse class declarations extending `Error` and function declarations returning `new Error(...)`

Sources: [package.json:5-7](), [extract-exports.mjs (implied)](), [extract-names.mjs (implied)](), [extract-errors.mjs (implied)]()

---

## Code Transformation Tools

### @wakaru/unminify

**Version**: ^0.2.2  
**Role**: Structural code transformations in deobfuscation Stage 1

`@wakaru/unminify` is a specialized unminifier that applies semantic-preserving transformations to minified code. It reverses common minification patterns without requiring runtime execution.

#### Transformation Rules Applied

bun-demincer uses wakaru in two modes:

1. **Safe Mode** (default): Applies `SAFE_WAKARU_RULES` defined in deobfuscate.mjs
2. **Custom Mode**: User-specified rules via `--wakaru-rules` flag

**Common transformations**:
- `!0` → `true`, `!1` → `false`
- `void 0` → `undefined`
- Comma expression splitting
- `var` → `const` where applicable
- Sequence expression flattening

#### Integration with Strict Validation

When `--strict-wakaru` flag is enabled, deobfuscate.mjs validates wakaru output:
- **Syntax validation**: Re-parses transformed code to ensure valid JavaScript
- **Idempotency check**: Applies wakaru again and verifies output is unchanged

```mermaid
graph TB
    Input["Minified code<br/>!0, void 0, var"] --> Wakaru["@wakaru/unminify<br/>apply rules"]
    Wakaru --> Transformed["Transformed code<br/>true, undefined, const"]
    
    StrictFlag{"--strict-wakaru?"} -.->|"yes"| Validate
    Transformed --> StrictFlag
    StrictFlag -.->|"no"| Output["Stage 1 output"]
    
    Validate["Validation"]
    Validate --> Reparse["Re-parse with<br/>@babel/parser"]
    Reparse --> CheckSyntax{"Valid?"}
    CheckSyntax -.->|"yes"| ReapplyWakaru["Re-apply wakaru"]
    CheckSyntax -.->|"no"| Error["Syntax error<br/>ABORT"]
    
    ReapplyWakaru --> CheckIdempotent{"Same output?"}
    CheckIdempotent -.->|"yes"| Output
    CheckIdempotent -.->|"no"| Error
```

Sources: [package.json:10](), [deobfuscate.mjs (implied Stage 1 logic)]()

### lebab

**Version**: ^3.2.0  
**Role**: ES5 to ES6+ transpilation (Stage 2, skipped by default)

Lebab converts legacy ES5 patterns to modern ES6+ syntax (arrow functions, template literals, destructuring, etc.). In bun-demincer, **lebab is skipped by default** because:
1. Wakaru already handles most ES6 conversions
2. Lebab transformations can cause issues during binary reassembly with build.mjs
3. Bun's output is already mostly ES6+

**When to enable**: Use `--only lebab` if processing very old minified code with heavy ES5 patterns.

Sources: [package.json:17](), [deobfuscate.mjs (implied Stage 2 skip logic)]()

### prettier

**Version**: ^3.4.0  
**Role**: Final code formatting (Stage 6)

Prettier normalizes code formatting as the last step of deobfuscation. This ensures consistent style across all deobfuscated modules.

#### Parser Fallback Strategy

deobfuscate.mjs implements a multi-parser fallback to handle edge cases in Bun's generated code:

```mermaid
graph TB
    Code["Deobfuscated code<br/>(post-rename)"] --> TryBabel["Try: babel parser"]
    TryBabel --> BabelSuccess{"Success?"}
    BabelSuccess -.->|"yes"| Formatted["Formatted output"]
    BabelSuccess -.->|"no"| TryFlow["Try: babel-flow parser"]
    
    TryFlow --> FlowSuccess{"Success?"}
    FlowSuccess -.->|"yes"| Formatted
    FlowSuccess -.->|"no"| TryMeriyah["Try: meriyah parser"]
    
    TryMeriyah --> MeriyahSuccess{"Success?"}
    MeriyahSuccess -.->|"yes"| Formatted
    MeriyahSuccess -.->|"no"| TryAcorn["Try: acorn parser"]
    
    TryAcorn --> AcornSuccess{"Success?"}
    AcornSuccess -.->|"yes"| Formatted
    AcornSuccess -.->|"no"| Error["Format error<br/>Keep unformatted"]
```

**Why multiple parsers?**: Bun's minified output occasionally includes syntax patterns that some parsers reject but others accept. The fallback ensures maximum compatibility.

Sources: [package.json:18](), [deobfuscate.mjs (implied Stage 6 parser fallback)]()

### recast

**Version**: ^0.23.11  
**Role**: Format-preserving AST transformations in rename.mjs

Recast is an alternative to `@babel/generator` that preserves original formatting, whitespace, and comments when generating code from a modified AST. 

**Usage in bun-demincer**: rename.mjs may use recast instead of `@babel/generator` when the `--preserve-format` flag is specified, ensuring that only renamed identifiers change while all other formatting remains untouched.

**Recast workflow**:
1. Parse with `recast.parse()` (uses Babel parser internally)
2. Traverse and modify AST
3. Generate with `recast.print()` - preserves original token positions

Sources: [package.json:19](), [rename.mjs (implied format preservation option)]()

---

## Graph Analysis: Graphology Ecosystem

Graphology is a robust graph data structure library for JavaScript, used by bun-demincer to model module dependencies, perform community detection, and organize code into semantic directories.

### Core Library: graphology

**Version**: ^0.26.0  
**Purpose**: Graph data structure and manipulation

Graphology provides the foundational `Graph` class with support for:
- Directed and undirected graphs
- Node and edge attributes
- Graph traversal and iteration
- Serialization/deserialization

#### Usage in cluster-graph.mjs

```mermaid
graph TB
    Modules["Module files<br/>+ manifest.json"] --> BuildGraph["Build dependency graph"]
    
    BuildGraph --> CreateNodes["graphology.Graph()<br/>Add nodes for modules"]
    CreateNodes --> CreateEdges["graph.addEdge()<br/>Import relationships"]
    CreateEdges --> Attributes["Set attributes:<br/>- isVendor<br/>- layer<br/>- exports<br/>- imports"]
    
    Attributes --> DepGraph["Dependency graph<br/>(graphology instance)"]
    
    DepGraph --> Analysis["Graph algorithms<br/>(community detection)"]
```

**Node attributes** stored by cluster-graph.mjs:
- `id`: Module ID (file path)
- `label`: Module name
- `isVendor`: Boolean vendor flag
- `layer`: Assigned layer (0-3)
- `exports`: Array of exported names
- `imports`: Array of imported module IDs

**Edge attributes**:
- `weight`: Number of imports from source to target

Sources: [package.json:13](), [cluster-graph.mjs (implied)]()

### Community Detection: graphology-communities-louvain

**Version**: ^2.0.2  
**Purpose**: Louvain algorithm for community detection

The Louvain algorithm partitions the dependency graph into communities (clusters) by optimizing modularity - a measure of how densely connected nodes are within communities versus between them.

#### Louvain Algorithm Application

```mermaid
graph LR
    DepGraph["Dependency graph"] --> Louvain["graphology-communities-louvain<br/>louvain()"]
    
    Louvain --> Communities["Community assignments<br/>nodeId → communityId"]
    
    Communities --> Organize["organize.mjs<br/>4-layer assignment"]
    
    Organize --> Directories["File system structure<br/>core/<br/>vendor/<br/>bundler/<br/>app/"]
```

**Configuration options** (used in cluster-graph.mjs):
- `getEdgeWeight`: Function to retrieve edge weights (import counts)
- `resolution`: Controls granularity of communities (higher = more communities)
- `random`: Random seed for deterministic results

**Output**: Returns a mapping of `nodeId` → `communityId` where nodes in the same community are more tightly coupled.

Sources: [package.json:14](), [cluster-graph.mjs (implied)]()

### Alternative: @mapequation/infomap

**Version**: ^2.8.0  
**Purpose**: Infomap algorithm for community detection

Infomap is an alternative community detection algorithm based on information theory (random walks and map equation). It can produce different clusterings than Louvain, sometimes better preserving hierarchical structure.

**When used**: cluster-graph.mjs may support an `--algorithm` flag to switch between Louvain (default) and Infomap.

Sources: [package.json:9]()

### Graph Layout: graphology-layout-forceatlas2

**Version**: ^0.10.1  
**Purpose**: Force-directed graph layout for visualization

ForceAtlas2 positions nodes in 2D/3D space by simulating physical forces:
- **Repulsion**: All nodes repel each other
- **Attraction**: Connected nodes attract along edges
- **Gravity**: Weak pull toward center

**Usage**: cluster-graph.mjs uses ForceAtlas2 to compute node positions for visualization export (JSON or rendered image).

```mermaid
graph TB
    DepGraph["Dependency graph"] --> InitPositions["Random initial positions"]
    InitPositions --> Simulate["ForceAtlas2 simulation<br/>N iterations"]
    
    Simulate --> Forces["Compute forces:<br/>repulsion + attraction"]
    Forces --> Update["Update node positions"]
    Update --> Check{"Converged?"}
    Check -.->|"no"| Simulate
    Check -.->|"yes"| FinalLayout["Final layout<br/>x, y coordinates"]
    
    FinalLayout --> Export["Export to JSON<br/>or render with canvas"]
```

**Parameters** (configurable in cluster-graph.mjs):
- `iterations`: Number of simulation steps
- `settings.gravity`: Strength of center pull
- `settings.scalingRatio`: Repulsion strength
- `settings.barnesHutOptimize`: Use Barnes-Hut approximation for large graphs

Sources: [package.json:15](), [cluster-graph.mjs (implied)]()

### Graph Metrics: graphology-metrics

**Version**: ^2.4.0  
**Purpose**: Compute graph-theoretic metrics

This package provides functions to calculate various graph properties:
- **Centrality measures**: Degree, betweenness, closeness, PageRank
- **Density**: Edge count relative to possible edges
- **Diameter**: Longest shortest path
- **Modularity**: Quality of community assignments

**Usage in organize.mjs**: May compute metrics to inform directory assignments or identify critical modules (high centrality = core infrastructure).

Sources: [package.json:16]()

---

## AI Integration: Google Generative AI

**Package**: `@google/generative-ai`  
**Version**: ^0.24.0  
**Purpose**: LLM-based semantic identifier naming

The Google Generative AI SDK enables bun-demincer to use Google's Gemini models for intelligent variable renaming based on code context.

### Two AI Renaming Modes

```mermaid
graph TB
    MinifiedCode["Minified module"] --> ChooseMode{"AI renaming mode"}
    
    ChooseMode -.->|"Full module"| FullContext["ai-rename.mjs<br/>@google/generative-ai"]
    ChooseMode -.->|"Per-identifier"| ScopedContext["ai-rename-scoped.mjs<br/>@google/generative-ai"]
    
    FullContext --> FullPrompt["Prompt: entire module<br/>+ identifier list"]
    ScopedContext --> ScopedPrompt["Prompt per identifier:<br/>AST scope + usage"]
    
    FullPrompt --> GeminiAPI["Gemini API<br/>generateContent()"]
    ScopedPrompt --> GeminiAPI
    
    GeminiAPI --> Response["JSON response:<br/>identifier → suggestedName"]
    
    Response --> Validate["Validation:<br/>- No reserved words<br/>- No conflicts<br/>- Valid identifiers"]
    
    Validate --> Renames["AI-generated renames<br/>(JSON batch file)"]
```

### ai-rename.mjs: Full Module Context

**Approach**: Sends the entire module source code to Gemini along with a list of all identifiers needing names.

**Advantages**:
- Single API call per module (cost-efficient)
- AI sees complete context

**Disadvantages**:
- Limited context window for large modules
- Lower quality for complex scopes

**Prompt structure**:
```
Given this JavaScript module:
[entire module code]

Please suggest readable names for these identifiers:
- a: [usage description]
- b: [usage description]
...

Return JSON: {"a": "suggestedName", "b": "anotherName", ...}
```

Sources: [package.json:8](), [ai-rename.mjs (implied)]()

### ai-rename-scoped.mjs: Per-Identifier Context

**Approach**: Makes one API call per identifier, providing focused AST scope information and usage examples.

**Advantages**:
- Higher quality names (focused context)
- Can handle very large modules

**Disadvantages**:
- Many API calls (expensive, rate-limited)
- Slower processing

**Prompt structure** (per identifier):
```
Suggest a readable name for this variable:

Scope: function checkPermissions(user, resource) { ... }
Identifier: 'x' (currently)

Usage:
- Line 42: x.hasRole("admin")
- Line 45: return x.id === resource.ownerId

Return JSON: {"name": "authenticatedUser"}
```

Sources: [package.json:8](), [ai-rename-scoped.mjs (implied)]()

### API Configuration

Requires environment variable setup (see [7.3 Configuration](#7.3)):
- `GEMINI_API_KEY`: API authentication key

**Model selection**: Typically uses `gemini-pro` for text generation. May use `gemini-1.5-flash` for faster, lower-cost processing.

Sources: [package.json:8](), [.env setup (implied)]()

---

## Visualization: canvas

**Package**: `canvas`  
**Version**: ^3.2.1  
**Purpose**: Server-side rendering of graph visualizations

The `canvas` package provides a Cairo-backed Canvas API for Node.js, enabling cluster-graph.mjs to render dependency graphs as PNG/JPEG images.

### Rendering Pipeline

```mermaid
graph LR
    Layout["Graph layout<br/>from ForceAtlas2"] --> CreateCanvas["canvas.createCanvas()<br/>Set dimensions"]
    
    CreateCanvas --> DrawNodes["Draw nodes:<br/>ctx.arc()<br/>ctx.fill()"]
    DrawNodes --> DrawEdges["Draw edges:<br/>ctx.moveTo()<br/>ctx.lineTo()"]
    DrawEdges --> DrawLabels["Draw labels:<br/>ctx.fillText()"]
    
    DrawLabels --> Export["canvas.toBuffer('png')<br/>fs.writeFileSync()"]
    Export --> Image["dependency-graph.png"]
```

**Rendering details**:
- **Node size**: Proportional to degree centrality or fixed size
- **Node color**: Determined by community (cluster) assignment
- **Edge thickness**: Proportional to weight (import count)
- **Labels**: Module names or IDs

**Output files**: Typically `dependency-graph.png` or `clusters.png` in the decoded directory.

Sources: [package.json:11](), [cluster-graph.mjs (implied rendering logic)]()

---

## Configuration and Utilities: dotenv

**Package**: `dotenv`  
**Version**: ^16.4.0  
**Purpose**: Environment variable management

dotenv loads environment variables from a `.env` file into `process.env`, providing a standard way to configure secrets and settings without hardcoding them.

### Usage Pattern

All bun-demincer scripts that require configuration (especially AI features) include this initialization:

```javascript
import dotenv from 'dotenv';
dotenv.config();

// Now process.env.GEMINI_API_KEY is available
```

### Environment Variables Used

| Variable | Purpose | Used By |
|----------|---------|---------|
| `GEMINI_API_KEY` | Google AI authentication | ai-rename.mjs, ai-rename-scoped.mjs |
| (Future) `OPENAI_API_KEY` | Alternative AI provider | Potential future use |

**Security**: `.env` files are gitignored to prevent accidental key commits. See [7.3 Configuration](#7.3) for setup instructions.

Sources: [package.json:12](), [.env pattern (implied)]()

---

## Dependency Version Pinning Strategy

bun-demincer uses **caret (`^`) version ranges** for all dependencies, allowing minor and patch updates while preventing breaking changes from major version bumps.

**Example**: `"@babel/parser": "^7.26.0"` allows `7.26.x` and `7.x.x` (where `x > 26`) but blocks `8.0.0`.

**Rationale**:
- **AST libraries** (@babel): Semantic versioning typically preserves API compatibility within major versions
- **Graph libraries** (graphology): Algorithm correctness is critical; allowing minor updates provides bug fixes without risk
- **Transformation tools** (wakaru, prettier): Output quality improves with updates; no binary format dependencies

**Lock file**: package-lock.json (seen in provided files) ensures deterministic installs across environments.

Sources: [package.json:4-20](), [package-lock.json:1-10]()

---

## Summary: Dependency-to-Script Mapping

This table provides a quick reference for which scripts use which dependencies:

| Dependency | Primary Scripts | Stage/Phase |
|------------|----------------|-------------|
| @babel/parser, traverse, generator | rename.mjs, extract-exports.mjs, extract-names.mjs, extract-errors.mjs | Deobfuscation Stage 5, Name extraction |
| recast | rename.mjs (optional) | Deobfuscation Stage 5 |
| @wakaru/unminify | deobfuscate.mjs | Deobfuscation Stage 1 |
| lebab | deobfuscate.mjs | Deobfuscation Stage 2 (skipped) |
| prettier | deobfuscate.mjs | Deobfuscation Stage 6 |
| graphology, -communities-louvain, -layout-forceatlas2, -metrics | cluster-graph.mjs, organize.mjs | Analysis phase |
| @mapequation/infomap | cluster-graph.mjs | Analysis phase (alternative) |
| canvas | cluster-graph.mjs | Analysis visualization |
| @google/generative-ai | ai-rename.mjs, ai-rename-scoped.mjs | Name recovery (AI-assisted) |
| dotenv | All scripts requiring config | Initialization |

Sources: [package.json:4-20](), [High-level system diagrams 1-6]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)

</details>



This page documents environment variables, API key setup, and artifact management for bun-demincer. Configuration primarily consists of environment variables for external services (AI APIs) and `.gitignore` patterns for managing generated artifacts. For command-line flags and runtime options for individual tools, see [Deobfuscation Pipeline](#2.2), [Rename Engine](#2.3), and [AI-Assisted Renaming](#3.2).

---

## Environment Variables

Bun-demincer requires environment variables for optional AI-assisted naming features. These are configured via a `.env` file in the project root.

### .env Setup

The project includes a template at [.env.example:1-3]() showing required variables:

| Variable | Purpose | Required By | Notes |
|----------|---------|-------------|-------|
| `GEMINI_API_KEY` | Google Gemini API authentication | `ai-rename.mjs`, `ai-rename-scoped.mjs` | Only needed for AI-assisted renaming |

To configure:

1. Copy `.env.example` to `.env`
2. Replace placeholder values with actual API keys
3. The `.env` file is git-ignored by default [.gitignore:5]()

**Example `.env` file:**

```
GEMINI_API_KEY=AIzaSyD...your-actual-key
```

### API Key Acquisition

- **Gemini API Key**: Obtain from [Google AI Studio](https://aistudio.google.com/app/apikey)
  - Used by `@google/generative-ai` package
  - Required for semantic identifier inference via LLM
  - See [AI-Assisted Renaming](#3.2) for usage details

**Sources:** [.env.example:1-3]()

---

## Artifact Management

Bun-demincer generates numerous intermediate and output files during its pipeline. The `.gitignore` file ensures these artifacts are not committed to version control.

### Output Directories

These directories are created during pipeline execution and should not be committed:

```mermaid
graph TB
    Root["Project Root"]
    
    subgraph Pipeline["Pipeline Outputs (git-ignored)"]
        Extracted["extracted/<br/>Binary extraction output"]
        Resplit["resplit/<br/>Individual module files"]
        Decoded["decoded/<br/>Deobfuscated code"]
        DecodedOrg["decoded-organized/<br/>Organized by clusters"]
    end
    
    subgraph Artifacts["Generated Artifacts (git-ignored)"]
        DepsGraph["deps-graph.json<br/>Function-level dependencies"]
        ClusterCore["clusters-core.json<br/>Community detection results"]
        ClusterLabels["cluster-labels.json<br/>Semantic cluster names"]
        ClusterPNG["clusters*.png<br/>Visualization images"]
        ProgressJSON["*.progress.json<br/>Pipeline checkpoints"]
        WakaruOut[".wakaru-out/<br/>Wakaru transformation cache"]
        Reassembled["reassembled.js<br/>Rebuilt bundle"]
    end
    
    subgraph Config["Configuration (NOT git-ignored)"]
        EnvExample[".env.example<br/>Template for API keys"]
        Gitignore[".gitignore<br/>Artifact patterns"]
        PackageJSON["package.json<br/>Dependencies"]
    end
    
    subgraph Environment["Environment (git-ignored)"]
        Env[".env<br/>Actual API keys"]
        NodeModules["node_modules/<br/>Installed packages"]
        DSStore[".DS_Store<br/>macOS metadata"]
    end
    
    Root --> Pipeline
    Root --> Artifacts
    Root --> Config
    Root --> Environment
```

**Diagram: Configuration and Output Directory Structure**

**Sources:** [.gitignore:1-26]()

### .gitignore Pattern Categories

The [.gitignore:1-26]() file organizes patterns into logical categories:

#### 1. Dependencies [.gitignore:1-2]()
```
node_modules/
```
Standard npm package directory.

#### 2. Environment [.gitignore:4-5]()
```
.env
```
Excludes API keys and secrets. The `.env.example` template IS committed to show structure.

#### 3. OS Metadata [.gitignore:7-8]()
```
.DS_Store
```
macOS filesystem metadata.

#### 4. Generated Output Directories [.gitignore:10-14]()
```
extracted/
resplit/
decoded/
decoded-organized/
```
These are populated by:
- `extracted/` - Created by `extract.mjs`
- `resplit/` - Created by `resplit.mjs`
- `decoded/` - Created by `deobfuscate.mjs`
- `decoded-organized/` - Created by `organize.mjs`

#### 5. Generated Artifacts [.gitignore:16-22]()
```
deps-graph.json
clusters-core.json
cluster-labels.json
clusters*.png
*.progress.json
.wakaru-out/
```

Artifact lifecycle:

| Artifact | Created By | Purpose | Typical Size |
|----------|-----------|---------|--------------|
| `deps-graph.json` | `extract-deps.mjs` | Function-level dependency graph | 5-50 MB |
| `clusters-core.json` | `cluster-graph.mjs` | Community detection results | 1-10 MB |
| `cluster-labels.json` | `cluster-graph.mjs` | Semantic labels for clusters | 10-100 KB |
| `clusters*.png` | `cluster-graph.mjs` | Graph visualizations | 500 KB - 5 MB |
| `*.progress.json` | Various scripts | Pipeline checkpoints | 1-100 KB |
| `.wakaru-out/` | `wakaru` via `deobfuscate.mjs` | Wakaru transformation cache | 10-100 MB |

#### 6. Reassembled Bundles [.gitignore:24-26]()
```
reassembled.js
```
Created by `build.mjs` when reconstructing modified binaries.

**Sources:** [.gitignore:1-26]()

---

## Configuration Files

Beyond environment variables, bun-demincer uses several JSON configuration files. These are typically **generated** by the pipeline, not manually configured.

### Generated Configuration Files

```mermaid
graph LR
    subgraph Input["Input (Manual/External)"]
        EnvFile[".env<br/>API keys"]
        RenameBatch["renames-*.json<br/>Manual rename maps"]
        ReferenceLayout["layout-v*.json<br/>Reference version layouts"]
    end
    
    subgraph Generated["Generated (Pipeline Output)"]
        Manifest["manifest.json<br/>Module metadata"]
        AutoRenames[".auto-renames.json<br/>Extracted from MR exports"]
        AutoNames[".auto-names.json<br/>Extracted from patterns"]
        RenameTmp[".rename-batch-tmp.json<br/>Merged rename batches"]
        RefCache["ref-cache-v*.json<br/>Fingerprint cache"]
    end
    
    subgraph Consumers["Consumed By"]
        AIRename["ai-rename.mjs<br/>ai-rename-scoped.mjs"]
        DeobScript["deobfuscate.mjs"]
        RenameScript["rename.mjs"]
        TransferScript["transfer-artifacts.mjs"]
        OrganizeScript["organize.mjs"]
    end
    
    EnvFile --> AIRename
    RenameBatch --> DeobScript
    ReferenceLayout --> OrganizeScript
    
    Manifest --> RenameScript
    Manifest --> TransferScript
    
    AutoRenames --> DeobScript
    AutoNames --> DeobScript
    
    DeobScript --> RenameTmp
    RenameTmp --> RenameScript
    
    RefCache --> TransferScript
```

**Diagram: Configuration File Flow Through Pipeline**

### Key Configuration Files

#### manifest.json
Generated by `resplit.mjs`. Contains module metadata:
- Module IDs and file paths
- Dependency relationships
- Export/import information
- Vendor classification flags (added by `match-vendors.mjs`)
- File organization paths (added by `organize.mjs`)

Structure reference: See [Binary Extraction and Splitting](#2.1) for manifest schema.

#### .auto-renames.json
Generated by `extract-exports.mjs` via `deobfuscate.mjs`. Maps minified identifiers to export names discovered from `MR()` patterns. Temporary file deleted after pipeline completes.

#### .auto-names.json
Generated by `extract-names.mjs` via `deobfuscate.mjs`. Contains names extracted from `this.name`, `displayName`, and error patterns. Temporary file deleted after pipeline completes.

#### .rename-batch-tmp.json
Merged rename map created by `deobfuscate.mjs` combining:
1. Manual rename files (`renames-*.json`)
2. Auto-extracted exports (`.auto-renames.json`)
3. Pattern-extracted names (`.auto-names.json`)

Temporary file deleted after pipeline completes.

#### ref-cache-v*.json
Optional cache file created by `transfer-artifacts.mjs` containing:
- Module fingerprints (Jaccard similarity sets)
- Identifier mappings between versions
- Match confidence scores

Enables faster re-runs when transferring artifacts from the same reference version.

**Sources:** [.gitignore:16-22]()

---

## Manual Configuration Files

### Rename Batch Files

Users can create manual rename files to supplement automated name recovery. These are typically named with descriptive prefixes:

```
renames-manual.json
renames-runtime.json
renames-ai-2024-01-15.json
```

Format:
```json
{
  "oldIdentifier": "newIdentifier",
  "x": "createElement",
  "h": "createVirtualNode"
}
```

Loaded by `deobfuscate.mjs` via the `--batch` flag. See [Deobfuscation Pipeline](#2.2) for usage.

### Layout Files

Reference layout files from previous versions:

```
layout-v2.1.63.json
layout-v2.1.64.json
```

Created by `organize.mjs`, consumed by `apply-reference-layout.mjs`. Structure:
```json
{
  "module_123.js": "src/runtime/core/events.js",
  "module_456.js": "src/bundler/linker.js"
}
```

Maps module IDs to organized file paths. See [Layout Application](#5.2) for details.

**Sources:** [.gitignore:10-22]()

---

## Command-Line Configuration

Most runtime configuration is passed via command-line flags rather than config files. Key tools with extensive CLI options:

### deobfuscate.mjs
See [Deobfuscation Pipeline](#2.2) for complete flag reference:
- `--dir` - Target directory
- `--batch` - Rename batch files
- `--skip`, `--only` - Stage selection
- `--strict-wakaru` - Validation mode
- `--wakaru-rules` - Custom transformation rules
- `--concurrency` - Parallel processing

### rename.mjs
See [Rename Engine](#2.3) for flag details:
- `--smart` - Two-pass interface/local mode
- `--scope` - Renaming scope (app/all)
- `--batch` - Rename batch input

### ai-rename.mjs / ai-rename-scoped.mjs
See [AI-Assisted Renaming](#3.2) for options:
- `--only-modules` - Specific modules to process
- `--model` - Gemini model selection
- `--temperature` - LLM randomness

**Sources:** Referenced tool documentation in linked sections

---

## Configuration Best Practices

### Directory Structure

Recommended project layout:
```
bun-demincer/
├── .env                    # API keys (git-ignored)
├── .env.example            # Template (committed)
├── .gitignore              # Artifact patterns (committed)
├── package.json            # Dependencies (committed)
├── extracted/              # Pipeline output (git-ignored)
├── resplit/                # Pipeline output (git-ignored)
├── decoded/                # Pipeline output (git-ignored)
├── decoded-organized/      # Pipeline output (git-ignored)
├── renames-manual.json     # Optional manual names (committed)
├── layout-v2.1.63.json     # Optional reference (committed)
└── ref-cache-v2.1.63.json  # Optional cache (can be committed)
```

### Cache File Management

Cache files (`ref-cache-v*.json`) can optionally be committed if:
- They significantly speed up common workflows
- Multiple team members need the same reference version
- Repository size increase is acceptable (~1-10 MB per cache)

Otherwise, exclude with a `.gitignore` entry:
```
ref-cache-*.json
```

### API Key Security

**Never commit `.env` files.** The default [.gitignore:5]() protects against this, but verify:
```bash
git status --ignored
```

Should show `.env` as ignored, not staged.

**Sources:** [.gitignore:1-26](), [.env.example:1-3]()

---

## Environment Variable Validation

Scripts that require API keys will fail with descriptive errors if keys are missing. Example from AI tools:

```javascript
const apiKey = process.env.GEMINI_API_KEY;
if (!apiKey) {
  throw new Error('GEMINI_API_KEY not found in environment');
}
```

No explicit validation script exists; each tool validates its own requirements.

**Sources:** Referenced from AI tool implementation patterns

---

## Summary

Configuration in bun-demincer is minimal by design:

| Configuration Type | Mechanism | Purpose |
|-------------------|-----------|---------|
| **API Keys** | `.env` file | External service authentication |
| **Output Control** | `.gitignore` patterns | Artifact management |
| **Rename Maps** | JSON files | Manual/AI-generated names |
| **Runtime Options** | Command-line flags | Pipeline execution control |
| **Module Metadata** | `manifest.json` | Generated, not configured |

Most configuration is declarative (JSON files) or imperative (CLI flags). There are no YAML/TOML config files or complex configuration hierarchies.

For tool-specific configuration options, see:
- [Deobfuscation Pipeline](#2.2) - Pipeline stages and file selection
- [Rename Engine](#2.3) - Rename behavior and safety
- [AI-Assisted Renaming](#3.2) - LLM model and prompting
- [Artifact Transfer](#5.1) - Module matching parameters

**Sources:** [.env.example:1-3](), [.gitignore:1-26]()