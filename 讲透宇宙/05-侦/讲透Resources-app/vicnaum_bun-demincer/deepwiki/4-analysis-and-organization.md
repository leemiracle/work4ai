<!-- source: DeepWiki mcp.deepwiki.com · repo vicnaum/bun-demincer · page 4 Analysis and Organization · fetched 2026-11-16 -->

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

