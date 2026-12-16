<!-- source: DeepWiki mcp.deepwiki.com · repo vicnaum/bun-demincer · page 3 Name Recovery System · fetched 2026-11-16 -->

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

