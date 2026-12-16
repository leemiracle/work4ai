<!-- source: DeepWiki mcp.deepwiki.com · repo vicnaum/bun-demincer · page 7 Technical Reference · fetched 2026-11-16 -->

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

