<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · extra page Evidence Graph and Control-Flow Regions · fetched 2026-11-16 -->

# Evidence Graph and Control-Flow Regions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [src/shared/analyzer.cpp](src/shared/analyzer.cpp)

</details>



## Purpose and Scope
This section details the implementation of the unified **Evidence Graph** and dominator-based **Control-Flow Regions** within the `decomp_shared` static library [ROADMAP.md:43-87](). The evidence graph unifies disparate analyzer facts (such as instructions, basic blocks, IR values, memory accesses, type hints, and call targets) into a coherent node-and-edge structure with explicit confidence scores and block provenance. Concurrently, dominator-based control-flow region structuring transforms basic block graphs into hierarchical region trees (`FunctionRegion`), enabling robust identification of natural loops, if/else conditionals, and switch dispatchers before LLM prompt generation and verifier cross-checking [ROADMAP.md:52-70]().

Sources: `ROADMAP.md:43-87`

---

## Unified Evidence Graph Architecture
The evidence graph establishes a single source of truth for semantic facts extracted during the analysis pipeline. Rather than treating instructions, basic blocks, IR values, and memory operations as isolated facts, the analyzer binds them into a graph structure where nodes represent semantic entities and edges represent data-flow, control-flow, or provenance relationships.

Each semantic node in the graph carries structural metadata:
- `site`: The instruction address or RVA where the fact originates.
- `block_id`: The basic block identifier containing the evidence.
- `confidence`: A numerical score or tier reflecting the certainty of the extracted fact (e.g., PDB-backed vs. heuristic guess).

```mermaid
graph TD
    subgraph "Code Entity Space"
        AnalysisAnalyzer["decomp::Analyzer"]
        EvidenceGraphStruct["EvidenceGraph"]
        BlockValueStates["block_value_states"]
        IrValues["ir_values"]
    end

    subgraph "Natural Language Space"
        SemanticNode["Semantic Node (Instruction/Memory/Type)"]
        GraphEdge["Graph Edge (Live-In/Live-Out/Def-Use)"]
        ConfidenceScoring["Confidence Scoring & Grounding"]
    end

    AnalysisAnalyzer --> EvidenceGraphStruct
    EvidenceGraphStruct --> SemanticNode
    SemanticNode --> GraphEdge
    GraphEdge --> ConfidenceScoring
    BlockValueStates --> IrValues
```

Sources: `ROADMAP.md:43-65`, `src/shared/analyzer.cpp:1-219`

---

## Dominator-Based Control-Flow Regions
Control-flow analysis moves beyond flat basic-block adjacency by constructing a hierarchical region tree (`FunctionRegion`). Using dominator and post-dominator information calculated over the control-flow graph (CFG), the analyzer identifies structured programming constructs.

The analyzer recognizes and classifies several region types:
- **Natural Loops**: Back-edges identified via dominator trees, exposing loop headers, body blocks, and exit conditions.
- **If/Else Conditionals**: Branch divergence points and their corresponding join nodes.
- **Switch Dispatchers**: Jump tables or compare-trees translated into multi-way branch regions with case and default metadata.
- **Irreducible Regions**: Unstructured control flow preserved as explicit uncertainty nodes rather than forced into invalid pseudo-C structures [ROADMAP.md:67-70]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        CFGBuild["BuildAnalysisFacts"]
        FunctionRegion["FunctionRegion Struct"]
        NaturalLoop["Natural Loop Struct"]
        SwitchMetadata["Switch Target Recovery"]
    end

    subgraph "Control-Flow Region Processing"
        DominatorTree["Dominator Tree Calculation"]
        RegionTree["Hierarchical Region Tree"]
        IrreducibleFallback["Irreducible Region Fallback"]
    end

    CFGBuild --> DominatorTree
    DominatorTree --> FunctionRegion
    FunctionRegion --> NaturalLoop
    FunctionRegion --> SwitchMetadata
    FunctionRegion --> RegionTree
    RegionTree --> IrreducibleFallback
```

Sources: `ROADMAP.md:16-33`, `ROADMAP.md:66-70`

---

## Confidence Scoring and DML Grounding
To bridge raw disassembly and LLM-generated pseudo-C, the evidence graph maintains strict confidence scoring. Facts derived from high-signal sources (such as private PDB symbols, explicit ABI prologues, or explicit stack-slot assignments) receive high confidence weights. Heuristic guesses (such as unverified register aliasing or guessed argument counts) receive lower confidence weights.

The verifier utilizes these graph connections and confidence scores to validate the LLM output:
- Verifies that branch targets point to valid graph nodes.
- Cross-checks call arity against recovered argument edges.
- Penalizes hallucinated variables that lack backing nodes in the evidence graph.

```mermaid
graph TD
    subgraph "Code Entity Space"
        VerifierCheck["decomp::Verifier"]
        EvidenceGraphValidation["Evidence Graph Validation"]
        DmlOutput["DML Grounding Renderer"]
    end

    subgraph "Verification and Grounding Space"
        ConfidencePenalty["Confidence Penalty Calculation"]
        IssueDetection["Verifier Issue Detection"]
        InteractiveDml["Interactive DML Display"]
    end

    VerifierCheck --> EvidenceGraphValidation
    EvidenceGraphValidation --> IssueDetection
    IssueDetection --> ConfidencePenalty
    ConfidencePenalty --> DmlOutput
    DmlOutput --> InteractiveDml
```

Sources: `ROADMAP.md:31-33`, `ROADMAP.md:52-58`

---

## Summary of Data Structures and Flow
The following table summarizes the key components involved in evidence graph generation and control-flow structuring:

| Component / Structure | Role in Analysis Pipeline | Code Reference |
|-----------------------|---------------------------|----------------|
| `EvidenceGraph` | Unifies instructions, blocks, IR values, and memory accesses into common nodes/edges. | `ROADMAP.md:52-57` |
| `FunctionRegion` | Represents hierarchical control-flow blocks (loops, if/else, switch). | `ROADMAP.md:66-70` |
| `block_value_states` | Tracks per-block live-in and live-out reaching definitions. | `ROADMAP.md:59-64` |
| `ir_values` | Captures SSA-like intermediate representation facts and def-use hints. | `ROADMAP.md:21-23` |

Sources: `ROADMAP.md:16-87`, `src/shared/analyzer.cpp:1-20`

---

