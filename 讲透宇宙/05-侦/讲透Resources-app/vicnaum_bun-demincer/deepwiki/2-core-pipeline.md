<!-- source: DeepWiki mcp.deepwiki.com · repo vicnaum/bun-demincer · page 2 Core Pipeline · fetched 2026-11-16 -->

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

