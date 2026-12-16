<!-- source: DeepWiki mcp.deepwiki.com · repo vicnaum/bun-demincer · page 5 Cross-Version Support · fetched 2026-11-16 -->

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

