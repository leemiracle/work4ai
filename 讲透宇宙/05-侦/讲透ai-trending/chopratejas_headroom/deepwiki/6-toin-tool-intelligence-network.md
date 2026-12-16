<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 6 TOIN: Tool Intelligence Network · fetched 2026-11-19 -->

# TOIN: Tool Intelligence Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/transforms/recommendations.rs](crates/headroom-core/src/transforms/recommendations.rs)
- [crates/headroom-core/tests/recommendations_loader.rs](crates/headroom-core/tests/recommendations_loader.rs)
- [headroom/cli/toin_publish.py](headroom/cli/toin_publish.py)
- [headroom/telemetry/__init__.py](headroom/telemetry/__init__.py)
- [headroom/telemetry/models.py](headroom/telemetry/models.py)
- [headroom/telemetry/toin.py](headroom/telemetry/toin.py)
- [tests/test_adapter_hooks.py](tests/test_adapter_hooks.py)
- [tests/test_cache/test_client_integration.py](tests/test_cache/test_client_integration.py)
- [tests/test_ccr.py](tests/test_ccr.py)
- [tests/test_critical_fixes.py](tests/test_critical_fixes.py)
- [tests/test_critical_gaps.py](tests/test_critical_gaps.py)
- [tests/test_proxy_ccr.py](tests/test_proxy_ccr.py)
- [tests/test_toin.py](tests/test_toin.py)
- [tests/test_toin_feedback.py](tests/test_toin_feedback.py)
- [tests/test_toin_fixes.py](tests/test_toin_fixes.py)
- [tests/test_toin_full_integration.py](tests/test_toin_full_integration.py)
- [tests/test_toin_integration.py](tests/test_toin_integration.py)
- [tests/test_toin_observation_only.py](tests/test_toin_observation_only.py)
- [tests/test_toin_publish.py](tests/test_toin_publish.py)

</details>



**Purpose:** This document describes the Tool Intelligence Network (TOIN), a privacy-preserving learning system that continuously improves compression decisions based on usage patterns. TOIN aggregates anonymized compression and retrieval events to build cross-user intelligence about optimal compression strategies for different tool output types.

**Scope:** This page covers TOIN's architecture, data models, learning algorithms, and integration with other Headroom components. For details on how TOIN integrates with specific compression strategies, see [SmartCrusher: JSON & Tool Output Compression](#3.2.1). For information on the CCR system that provides retrieval feedback to TOIN, see [CCR: Compress-Cache-Retrieve System](#3.3).

## Overview

TOIN operates on a core principle: **compression quality improves through observing retrieval behavior**. Since the "Phase B" realignment, TOIN follows an **observation-only contract**: it records events during the request path but never mutates compression decisions in real-time [headroom/telemetry/toin.py:3-10](). This ensures deterministic outputs and prompt cache stability. Recommendations are instead promoted offline into a `recommendations.toml` file used by the high-performance proxy [headroom/telemetry/toin.py:56-59]().

**Key Properties:**
- **Privacy-first:** All identifiable data (tool names, field names, values) are SHA256-hashed before storage [headroom/telemetry/toin.py:30-34]().
- **Deterministic:** The request path is decoupled from TOIN's mutable state to prevent "flaky" prompt caching [headroom/telemetry/toin.py:12-15]().
- **Continuous learning:** Every compression and retrieval event updates the pattern database [headroom/telemetry/toin.py:19-21]().
- **Federated capability:** Patterns can be exported and merged across instances for network effects [headroom/telemetry/toin.py:40-41]().

Sources: [headroom/telemetry/toin.py:1-59]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Data Collection Layer (Request Time)"
        SmartCrusher["SmartCrusher<br/>(headroom.transforms.smart_crusher.SmartCrusher)"]
        ContentRouter["ContentRouter<br/>(headroom.transforms.content_router.ContentRouter)"]
        KompressCompressor["KompressCompressor<br/>(headroom.transforms.kompress_compressor.KompressCompressor)"]
        CompStore["CompressionStore<br/>(headroom.cache.compression_store.CompressionStore)"]
    end
    
    subgraph "TOIN Core (Observation & Storage)"
        TOIN_Instance["ToolIntelligenceNetwork<br/>(headroom.telemetry.toin.ToolIntelligenceNetwork)"]
        RecordComp["record_compression()<br/>Track compression events"]
        RecordRetr["record_retrieval()<br/>Track retrieval events"]
        
        PatternDB[("Pattern Database<br/>toin.json")]
    end
    
    subgraph "Offline Aggregation (Publishing)"
        ToinPublish["toin_publish CLI<br/>(headroom.cli.toin_publish)"]
        RecToml["recommendations.toml<br/>(Static Hints)"]
    end
    
    subgraph "Proxy Execution"
        RustProxy["Rust Proxy<br/>(crates/headroom-core/src/transforms/recommendations.rs)"]
    end
    
    SmartCrusher -- "Records JSON compression" --> RecordComp
    ContentRouter -- "Records non-JSON compression" --> RecordComp
    KompressCompressor -- "Records text compression" --> RecordComp
    CompStore -- "Records retrieval events" --> RecordRetr
    
    RecordComp --> TOIN_Instance
    RecordRetr --> TOIN_Instance
    TOIN_Instance --> PatternDB
    
    PatternDB --> ToinPublish
    ToinPublish --> RecToml
    RecToml -->|"Load at Startup"| RustProxy
```

**TOIN Architecture: Data flows from observations to offline aggregation and back to the proxy**

The architecture consists of three main stages:

1.  **Observation Layer:** `SmartCrusher`, `ContentRouter`, `KompressCompressor`, and `CompressionStore` record events without waiting for feedback [headroom/telemetry/toin.py:46-54](). 
2.  **Persistence:** `ToolPattern` data is stored in `toin.json`, keyed by `(auth_mode, model_family, structure_hash)` [headroom/telemetry/toin.py:24-28]().
3.  **Publishing:** The `toin_publish` CLI promotes patterns with sufficient observations (default 50) into production-ready hints [headroom/telemetry/toin.py:93-98]().

Sources: [headroom/telemetry/toin.py:1-108](), [headroom/cli/toin_publish.py:1-40](), [crates/headroom-core/src/transforms/recommendations.rs:1-43]()

## Core Data Models

For a detailed explanation of TOIN's data models, see [TOIN Data Models & Privacy](#6.1).

### ToolSignature: Structure-Based Identification

`ToolSignature` represents the structural fingerprint of a tool's output. Two tools with identical field structures produce the same signature, enabling pattern sharing across semantically similar tools.

**Structure Hash Computation:**
```mermaid
graph LR
    Items["Sample Items<br/>(ToolSignature.from_items)"]
    Extract["Extract field info<br/>(name, type) pairs"]
    Sort["Sort by field name"]
    Hash["SHA256 hash<br/>→ [:24] (96 bits)"]
    
    Items --> Extract
    Extract --> Sort
    Sort --> Hash
    
    Hash --> SigHash["structure_hash<br/>(ToolSignature.structure_hash)"]
    
    Extract --> Patterns["Pattern Detection<br/>has_id_like_field<br/>has_error_like_field"]
```

**ToolSignature Generation: Field types and names determine structural identity**

| Field | Type | Purpose |
|-------|------|---------|
| `structure_hash` | `str` | SHA256[:24] of sorted field names + types [headroom/telemetry/models.py:93-93]() |
| `field_count` | `int` | Total number of fields [headroom/telemetry/models.py:96-96]() |
| `has_nested_objects` | `bool` | Contains nested dict structures [headroom/telemetry/models.py:97-97]() |
| `has_id_like_field` | `bool` | Pattern detection: fields matching id/uuid patterns [headroom/telemetry/models.py:109-109]() |
| `has_error_like_field` | `bool` | Pattern detection: error/exception patterns [headroom/telemetry/models.py:113-113]() |

Sources: [headroom/telemetry/models.py:84-135]()

### ToolPattern: Aggregated Intelligence

`ToolPattern` accumulates learned knowledge about a specific tool structure. It tracks compression statistics, retrieval rates, and strategy success.

| Category | Fields | Purpose |
|----------|--------|---------|
| **Compression Stats** | `total_compressions`, `avg_compression_ratio` | Track overall effectiveness [headroom/telemetry/toin.py:195-199]() |
| **Retrieval Stats** | `total_retrievals`, `retrieval_rate` | Measure compression aggressiveness [headroom/telemetry/toin.py:202-212]() |
| **Strategy Success** | `strategy_success_rates` | Track which strategies work best [headroom/telemetry/toin.py:231-231]() |
| **User Tracking** | `user_count`, `_all_seen_instances` | Assess reliability and prevent double-counting [headroom/telemetry/toin.py:248-251]() |

Sources: [headroom/telemetry/toin.py:181-255]()

## Privacy Architecture

TOIN's privacy design ensures that no actual data values or identifiable information leaves the user's machine. For more details, see [TOIN Data Models & Privacy](#6.1).

**Hashing Scheme:**
-   **Tool structure:** SHA256[:24] (96 bits) for `structure_hash` [headroom/telemetry/models.py:92-93]().
-   **Field names:** SHA256[:8] (32 bits) hashes for `FieldDistribution` [headroom/telemetry/models.py:33-33]().
-   **User IDs:** Instance IDs are hashed and stored in a capped set `_all_seen_instances` (max 10,000) to prevent OOM [tests/test_critical_gaps.py:73-74]().

Sources: [headroom/telemetry/toin.py:30-34](), [headroom/telemetry/models.py:1-40](), [tests/test_critical_gaps.py:55-95]()

## Learning Loop

TOIN continuously learns from compression and retrieval events. For a deep dive into the learning algorithms, see [Learning Loop & Field Inference](#6.2).

### Compression Event Recording

When a compressor optimizes data, it records the outcome via `record_compression` [headroom/telemetry/toin.py:46-54]().

1.  **Pattern Lookup:** Get or create `ToolPattern` by the aggregation key `(auth_mode, model_family, structure_hash)` [headroom/telemetry/toin.py:24-28]().
2.  **Stats Update:** Rolling averages for compression ratio and token reduction are calculated [headroom/telemetry/toin.py:195-200]().
3.  **User Tracking:** Track unique instance hashes to calculate `user_count`, which provides a "network effect" boost to confidence [tests/test_critical_fixes.py:29-59]().

Sources: [headroom/telemetry/toin.py:113-128](), [tests/test_critical_fixes.py:29-59]()

### Retrieval Event Recording

When an LLM retrieves compressed data from `CompressionStore`, TOIN tracks what was needed.

1.  **Retrieval Type:** Track if it was a `full` (failed compression) or `search` (partial retrieval) event [tests/test_toin_feedback.py:196-197]().
2.  **Field Frequency:** Track which fields were queried to infer semantic importance [tests/test_toin_feedback.py:176-208]().
3.  **Offline Penalty:** High retrieval rates for a specific tool pattern result in more conservative recommendations during the next `publish` cycle [headroom/cli/toin_publish.py:37-39]().

Sources: [tests/test_toin_feedback.py:53-83](), [headroom/cli/toin_publish.py:37-39]()

## Federated Learning & Pattern Export

TOIN supports exporting anonymized patterns for cross-instance learning. For more details, see [Federated Learning & Pattern Export](#6.3).

-   **Pattern Export:** Patterns are serialized to JSON for sharing [headroom/telemetry/toin.py:131-133]().
-   **Merging Algorithm:** `import_patterns` merges external patterns using weighted averaging based on sample sizes.
-   **Double-Counting Protection:** Uses `_all_seen_instances` to ensure users aren't counted twice during merging, even if the storage cap for specific IDs is hit [tests/test_critical_gaps.py:137-162]().

Sources: [headroom/telemetry/toin.py:40-41](), [tests/test_critical_gaps.py:125-162]()

## Child Pages
- [TOIN Data Models & Privacy](#6.1) — Explain ToolSignature (structural fingerprinting), FieldSemantics (field-level learning), CompressionHint (recommendations), and the privacy architecture using SHA256 hashing for all identifiable data
- [Learning Loop & Field Inference](#6.2) — Detail how TOIN learns from compression events and retrieval feedback, the field type inference algorithm (identifier, error_indicator, status, score, temporal, content), and how retrieval rates penalize strategies
- [Federated Learning & Pattern Export](#6.3) — Explain the pattern export/import mechanism for cross-instance learning, the merging algorithm with weighted averaging, user counting across instances, and building a central learning service

---

