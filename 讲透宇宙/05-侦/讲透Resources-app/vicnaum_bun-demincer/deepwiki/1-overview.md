<!-- source: DeepWiki mcp.deepwiki.com · repo vicnaum/bun-demincer · page 1 Overview · fetched 2026-11-16 -->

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

