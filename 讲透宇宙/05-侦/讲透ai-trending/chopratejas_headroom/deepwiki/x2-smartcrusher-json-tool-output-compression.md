<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · extra page SmartCrusher: JSON & Tool Output Compression · fetched 2026-11-19 -->

# SmartCrusher: JSON & Tool Output Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs](crates/headroom-core/src/transforms/smart_crusher/analyzer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/classifier.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/compactor.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/compactor.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/formatter.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/formatter.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/ir.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/ir.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs](crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs)
- [crates/headroom-core/src/transforms/smart_crusher/config.rs](crates/headroom-core/src/transforms/smart_crusher/config.rs)
- [crates/headroom-core/src/transforms/smart_crusher/constraints.rs](crates/headroom-core/src/transforms/smart_crusher/constraints.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crusher.rs](crates/headroom-core/src/transforms/smart_crusher/crusher.rs)
- [crates/headroom-core/src/transforms/smart_crusher/crushers.rs](crates/headroom-core/src/transforms/smart_crusher/crushers.rs)
- [crates/headroom-core/src/transforms/smart_crusher/mod.rs](crates/headroom-core/src/transforms/smart_crusher/mod.rs)
- [crates/headroom-core/src/transforms/smart_crusher/observer.rs](crates/headroom-core/src/transforms/smart_crusher/observer.rs)
- [crates/headroom-core/src/transforms/smart_crusher/orchestration.rs](crates/headroom-core/src/transforms/smart_crusher/orchestration.rs)
- [crates/headroom-core/src/transforms/smart_crusher/planning.rs](crates/headroom-core/src/transforms/smart_crusher/planning.rs)
- [crates/headroom-core/src/transforms/smart_crusher/stats_math.rs](crates/headroom-core/src/transforms/smart_crusher/stats_math.rs)
- [crates/headroom-core/src/transforms/smart_crusher/traits.rs](crates/headroom-core/src/transforms/smart_crusher/traits.rs)
- [crates/headroom-core/tests/ccr_roundtrip.rs](crates/headroom-core/tests/ccr_roundtrip.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/parity/fixtures/smart_crusher/dict_array_100_sequential_b91d1fff5ba3.json](tests/parity/fixtures/smart_crusher/dict_array_100_sequential_b91d1fff5ba3.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_b0ba1d26fd03.json](tests/parity/fixtures/smart_crusher/dict_array_30_b0ba1d26fd03.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_bias_high_dc3b36e60560.json](tests/parity/fixtures/smart_crusher/dict_array_30_bias_high_dc3b36e60560.json)
- [tests/parity/fixtures/smart_crusher/dict_array_30_bias_low_a850512901bd.json](tests/parity/fixtures/smart_crusher/dict_array_30_bias_low_a850512901bd.json)
- [tests/parity/fixtures/smart_crusher/duplicate_dicts_40_40a0670dec17.json](tests/parity/fixtures/smart_crusher/duplicate_dicts_40_40a0670dec17.json)
- [tests/test_compaction_markdown_kv.py](tests/test_compaction_markdown_kv.py)
- [tests/test_smart_crusher_toin_attachment.py](tests/test_smart_crusher_toin_attachment.py)
- [tests/test_transforms/test_smart_crusher_bugs.py](tests/test_transforms/test_smart_crusher_bugs.py)
- [tests/test_transforms/test_smart_crusher_ccr_roundtrip.py](tests/test_transforms/test_smart_crusher_ccr_roundtrip.py)

</details>



## Purpose and Scope

`SmartCrusher` is a high-performance statistical compression engine designed to reduce the token footprint of JSON arrays—common in tool outputs, API responses, and database queries—by 50-90% while preserving semantic integrity. 

The core compression logic is implemented in **Rust** (within `headroom-core`) and is integrated into the Python SDK using **PyO3** for maximum performance and memory safety [crates/headroom-core/src/transforms/smart_crusher/mod.rs:1-11](). The Python implementation delegates all array compression to the `headroom._core.SmartCrusher` extension, ensuring that performance-critical transformations happen in-process without IPC overhead [crates/headroom-py/src/lib.rs:3-15]().

**Key Innovation**: SmartCrusher avoids hardcoded field name patterns. It uses statistical analysis to infer field semantics (identifiers, scores, status codes) and integrates with the **Tool Intelligence Network (TOIN)** to learn which data points are critical based on historical usage patterns [crates/headroom-core/src/transforms/smart_crusher/analyzer.rs:1-18]().

---

## Core Architecture

SmartCrusher operates as a specialized transform within the optimization pipeline. It delegates structural analysis and item selection to the Rust-backed core while maintaining orchestration for message walking and CCR (Compress-Cache-Retrieve) marker injection.

### SmartCrusher Class Structure

```mermaid
graph TB
    subgraph "Python SDK Space (headroom/transforms/smart_crusher.py)"
        SC["SmartCrusher (Python Class)"]
        SCConfig["SmartCrusherConfig (Dataclass)"]
        CrushResultPy["CrushResult (Dataclass)"]
        
        SC --- SCConfig
        SC -->|delegates to| RSC_Bind["headroom._core.SmartCrusher (PyO3)"]
        RSC_Bind -- returns --> CrushResultPy
    end
    
    subgraph "Rust Core Entity Space (crates/headroom-core/src/transforms/smart_crusher/)"
        RSC["SmartCrusher (Rust Struct)"]
        RSCConfig["SmartCrusherConfig (Rust Struct)"]
        CrushArrayResultRust["CrushArrayResult (Rust Struct)"]
        
        RSC --- RSCConfig
        RSC -->|analyzes| Analyzer["SmartAnalyzer (analyzer.rs)"]
        RSC -->|plans| Planner["SmartCrusherPlanner (planning.rs)"]
        RSC -->|executes| Crusher["crusher.rs::SmartCrusher::crush_array"]
        
        Analyzer -->|detects| FD["field_detect.rs (ID/Score detection)"]
        Analyzer -->|classifies| Classifier["classifier.rs (ArrayType)"]
        
        Crusher -->|applies| Constraints["traits.rs::Constraint"]
        Crusher -->|compresses| Compaction["compaction/mod.rs::CompactionStage"]
        Crusher -->|observes| Observer["observer.rs::Observer"]
        Crusher -->|scores| Scorer["relevance::RelevanceScorer"]
        
        Constraints --> KE["KeepErrorsConstraint"]
        Constraints --> KSO["KeepStructuralOutliersConstraint"]
        
        Crusher -- returns --> CrushArrayResultRust
    end
```

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/mod.rs:35-54](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:109-138](), [crates/headroom-core/src/transforms/smart_crusher/builder.rs:41-50](), [crates/headroom-py/src/lib.rs:21-27]()

---

### Data Flow & Execution Pipeline

The compression process follows a **Lossless-First** strategy. If the input can be compacted without losing data (e.g., converting a tabular array to a CSV-like string with a schema) and achieves a savings ratio ≥ `lossless_min_savings_ratio` (default 0.15), it short-circuits the lossy path [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:140-153](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:52-59]().

```mermaid
sequenceDiagram
    participant P as TransformPipeline (Python)
    participant SC_Py as SmartCrusher (Python)
    participant SC_Rust as SmartCrusher (Rust Core)
    participant SA as SmartAnalyzer (Rust)
    participant CS as CcrStore (Rust)
    participant CP as CompactionStage (Rust)
    participant SP as SmartCrusherPlanner (Rust)
    
    P->>SC_Py: apply(messages)
    SC_Py->>SC_Rust: crush_array(json_array_content, config, ccr_config, observer)
    
    SC_Rust->>SA: analyze_array(items)
    SA-->>SC_Rust: ArrayAnalysis (Pattern, Strategy, Crushability)
    
    rect gray
    Note over SC_Rust,CP: Stage 1: Lossless Compaction Attempt
    SC_Rust->>CP: run_with_store(items, store)
    CP-->>SC_Rust: (CompactionResult, rendered_string)
    end
    
    alt Compaction successful AND savings >= lossless_min_savings_ratio
        SC_Rust-->>SC_Py: CrushArrayResult (compacted: rendered_string, ccr_hash: None)
    else Fallback to Lossy Path (Row Dropping)
        SC_Rust->>SP: create_plan(analysis, items, config, scorer, constraints)
        SP->>SP: apply_constraints()
        SP-->>SC_Rust: CompressionPlan (keep_indices, dropped_indices)
        
        alt ccr_config.enabled and ccr_config.inject_retrieval_marker
            SC_Rust->>CS: put(ccr_hash, full_original_items)
            SC_Rust->>SC_Rust: generate_ccr_marker(ccr_hash, dropped_count)
        end
        
        SC_Rust-->>SC_Py: CrushArrayResult (items: kept_subset, ccr_hash, dropped_summary)
    end
    SC_Py->>P: TransformResult (compressed_messages, metrics)
```

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:57-103](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:140-154](), [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:127-135](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:52-67]()

---

## Statistical Field Detection

SmartCrusher detects field roles by analyzing the distribution and format of values rather than relying on key names. This is handled by the `SmartAnalyzer` and specialized detection modules.

### Detection Mechanisms

| Feature | Detection Method | Code Entity |
| :--- | :--- | :--- |
| **Identifiers** | High uniqueness (>0.9), UUID patterns, or sequential numeric increments. | `detect_id_field_statistically` [crates/headroom-core/src/transforms/smart_crusher/field_detect.rs:67-67]() |
| **Scores** | Bounded numeric range (e.g., 0-1 or 0-100), non-sequential, often sorted. | `detect_score_field_statistically` [crates/headroom-core/src/transforms/smart_crusher/field_detect.rs:67-67]() |
| **Errors** | Keyword matching against `ERROR_KEYWORDS` (e.g., "failed", "exception"). | `ERROR_KEYWORDS` [crates/headroom-core/src/transforms/smart_crusher/error_keywords.rs:66-66]() |
| **Anomalies** | Values >2σ from the mean or rare categorical status values. | `detect_structural_outliers` [crates/headroom-core/src/transforms/smart_crusher/outliers.rs:72-72]() |
| **UUIDs** | Regex-free format validation for UUID/GUID structures. | `is_uuid_format` [crates/headroom-core/src/transforms/smart_crusher/statistics.rs:75-75]() |

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/mod.rs:66-76](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:15-26](), [crates/headroom-core/src/transforms/smart_crusher/statistics.rs:75-76]()

---

## Compression Strategies

The system selects a strategy based on the `ArrayType` and `detected_pattern` determined during analysis [crates/headroom-core/src/transforms/smart_crusher/mod.rs:59-59]().

### Strategy Selection

| Strategy | Pattern/Condition | Behavior |
| :--- | :--- | :--- |
| **TopN** | Score field detected | Keeps items with the highest statistical "importance" or relevance scores [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:81-85](). |
| **TimeSeries** | Temporal field detected | Preserves change points (mean shifts) and boundary items [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:81-85](). |
| **ClusterSample** | High redundancy | Groups items by content similarity and keeps representatives [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:81-85](). |
| **SmartSample** | Generic/Fallback | Uses `compute_k_split` for start/end items + all critical outliers [crates/headroom-core/src/transforms/smart_crusher/crushers.rs:65-65](). |
| **Lossless** | Uniform structure | Compresses the entire array into dense formats like `csv-schema` or `markdown-kv` [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:18-22](). |

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/types.rs:78-81](), [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:57-103](), [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:34-35]()

---

## Preservation & Safety

SmartCrusher follows a "Safety First" principle to ensure that critical information is never lost during compression.

1.  **Error Guarantee**: Any item containing keywords from `ERROR_KEYWORDS` is automatically added to the "keep" set via `KeepErrorsConstraint` [crates/headroom-core/src/transforms/smart_crusher/constraints.rs:61-63]().
2.  **Structural Integrity**: Items that deviate from the common schema (structural outliers) are preserved via `KeepStructuralOutliersConstraint` [crates/headroom-core/src/transforms/smart_crusher/constraints.rs:61-63]().
3.  **Boundary Preservation**: `compute_k_split` ensures `first_fraction` and `last_fraction` items are retained to provide context for sequences [crates/headroom-core/src/transforms/smart_crusher/config.rs:44-47]().
4.  **CCR Fallback**: For lossy sampling, the full original content is stored in the `CcrStore`. A 12-character SHA-256 hash (the `ccr_hash`) is injected into the prompt as a marker (e.g., `<<ccr:abc123def456 42_rows_offloaded>>`), allowing the LLM to retrieve the full data [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:86-95]().
5.  **Recursive Walker**: The `DocumentCompactor` can find compactable spots deeply nested within JSON objects and strings, replacing bulky leaves with CCR markers or sub-tables while preserving the overall document shape [crates/headroom-core/src/transforms/smart_crusher/compaction/walker.rs:36-38]().
6.  **TOIN Learning Loop**: `SmartCrusher` records compression events into TOIN (filtered on non-passthrough strategies) to fuel the learning loop for field semantics and confidence thresholds [tests/test_smart_crusher_toin_attachment.py:1-24]().

**Sources**: [crates/headroom-core/src/transforms/smart_crusher/crusher.rs:75-103](), [crates/headroom-core/src/transforms/smart_crusher/config.rs:44-47](), [crates/headroom-core/src/transforms/smart_crusher/compaction/mod.rs:127-135](), [tests/test_smart_crusher_toin_attachment.py:71-81]()

---

