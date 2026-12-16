<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 3 Compression Pipeline · fetched 2026-11-19 -->

# Compression Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/cache/base.py](headroom/cache/base.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/config.py](headroom/config.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [headroom/transforms/anchor_selector.py](headroom/transforms/anchor_selector.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_content_router_exclude_tools.py](tests/test_content_router_exclude_tools.py)
- [tests/test_transforms/test_content_router.py](tests/test_transforms/test_content_router.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)
- [tests/test_transforms_package.py](tests/test_transforms_package.py)

</details>



The Headroom Compression Pipeline is a multi-stage transformation engine designed to reduce token consumption while preserving the semantic integrity of LLM conversations. It operates by analyzing message content, detecting its structural type, and routing it to specialized compressors optimized for that specific data format.

The pipeline is primarily orchestrated by the `TransformPipeline` class [headroom/transforms/pipeline.py:105-118](), which sequences transformations such as prefix stabilization, tool interception, and content-aware routing.

## Pipeline Orchestration

The `TransformPipeline` manages the execution flow of multiple `Transform` objects [headroom/transforms/pipeline.py:105-118](). It initializes the default suite of compressors and handles the lifecycle of a compression request via `TransformPipeline.apply()` [headroom/transforms/pipeline.py:105-118]().

### Transformation Sequence
1. **Tool-result Interceptors**: Optional stage running via `ToolResultInterceptorTransform` to shrink content such as `ast-grep` outlines before downstream compressors execute [headroom/transforms/pipeline.py:162-167]().
2. **Cache Aligner**: Stabilizes the "Frozen Prefix" via `CacheAligner` by normalizing dynamic content to maximize provider-side KV cache hit rates [headroom/transforms/pipeline.py:169-171]().
3. **Content Router**: The primary dispatching engine (`ContentRouter`) that analyzes content types and delegates to specialized compressors [headroom/transforms/pipeline.py:105-118]().

### Circuit Breaker
The `TransformPipeline` implements a safety-net circuit breaker pattern [headroom/transforms/pipeline.py:142-151](). After a configurable number of consecutive failures (`HEADROOM_PIPELINE_BREAKER_THRESHOLD`), the pipeline passes messages through untouched for a cooldown period (`HEADROOM_PIPELINE_BREAKER_COOLDOWN_S`) instead of re-running failing transforms on every request [headroom/transforms/pipeline.py:142-151]().

For details and deep dives into the pipeline, circuit breakers, and compressor registry, see [TransformPipeline and ContentRouter](#3.1).

Sources: [headroom/transforms/pipeline.py:105-171]()

## Content Detection and Routing

The `ContentRouter` is the intelligent routing engine of the pipeline. It uses a multi-stage detection process to classify content using both Rust-based native inspection and Python regex fallbacks [headroom/transforms/content_router.py:77-89]().

### Detection Logic & Content Types
The router classifies content into several categories defined by `ContentType` [headroom/transforms/content_detector.py:27-39]():
* **JSON Arrays**: Routed to `SmartCrusher` [headroom/transforms/content_router.py:9]()
* **Source Code**: Routed to `CodeAwareCompressor` [headroom/transforms/content_router.py:8]()
* **Search Results**: Routed to `SearchCompressor` [headroom/transforms/content_router.py:10]()
* **Build/Test Logs**: Routed to `LogCompressor` [headroom/transforms/content_router.py:11]()
* **Unified Diffs**: Routed to `DiffCompressor` [headroom/transforms/content_detector.py:34]()
* **Plain Text / ML Prose**: Routed to `Kompress` [headroom/transforms/content_router.py:12-13]()

### System Entity Mapping: Detection to Code
The following diagram illustrates how natural language structures map to concrete code entities during content routing.

Title: Content Routing Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Message Content"]
        JSON["JSON Data Structures"]
        Code["Source Code"]
        Logs["Build/Test Logs"]
        Diffs["Unified Diffs"]
        Prose["Plain Text / Prose"]
    end

    subgraph "Code Entity Space"
        CR_compress["ContentRouter.compress()"]
        CD_detect["_detect_content()"]
        SC_crusher["SmartCrusher"]
        CAC_compressor["CodeAwareCompressor"]
        LC_compressor["LogCompressor"]
        DC_compressor["DiffCompressor"]
        KC_compressor["KompressCompressor"]
    end

    Input --> CR_compress
    CR_compress --> CD_detect
    CD_detect -- "ContentType.JSON_ARRAY" --> SC_crusher
    CD_detect -- "ContentType.SOURCE_CODE" --> CAC_compressor
    CD_detect -- "ContentType.BUILD_OUTPUT" --> LC_compressor
    CD_detect -- "ContentType.GIT_DIFF" --> DC_compressor
    CD_detect -- "ContentType.PLAIN_TEXT" --> KC_compressor
```
Sources: [headroom/transforms/content_router.py:7-20](), [headroom/transforms/content_router.py:77-89](), [headroom/transforms/content_detector.py:27-39]()

## SmartCrusher: JSON Array Compression

`SmartCrusher` is a specialized compressor for large JSON arrays commonly found in tool outputs. It balances token reduction with information preservation.

### Core Mechanisms
* **Lossless vs. Lossy Paths**: Converts structured payloads or drops low-relevance array items based on configuration [headroom/config.py:107-148]().
* **Relevance Scoring**: Uses `RelevanceScorerConfig` supporting BM25 or Hybrid embeddings to rank data importance [headroom/config.py:107-148]().
* **Anchor Allocation**: Uses `AnchorConfig` to preserve boundary positions (front, middle, back anchors) based on data patterns [headroom/config.py:150-180]().

For details, see [SmartCrusher: JSON Array Compression](#3.2).

Sources: [headroom/config.py:107-180](), [headroom/transforms/content_router.py:9]()

## Specialized Compressors

Headroom provides a suite of content-type-specific compressors managed via the `CompressorRegistry` [headroom/transforms/content_router.py:75-80]():
* **Kompress**: ML-based prose compression [headroom/transforms/content_router.py:12-13]().
* **CodeCompressor**: AST-aware source code pruner using `tree-sitter` [headroom/transforms/content_router.py:8]().
* **LogCompressor & SearchCompressor**: Extract critical error traces and grep/ripgrep matches [headroom/transforms/content_router.py:10-11]().
* **DiffCompressor, HTML/Tabular Extractors**: Handle structured git diffs, web pages, and tabular dumps [headroom/transforms/content_detector.py:34-36]().

For details, see [Specialized Compressors](#3.3).

Sources: [headroom/transforms/content_router.py:7-13](), [headroom/transforms/content_detector.py:27-39]()

## CacheAligner and Prefix Stability

The `CacheAligner` maximizes provider-side KV cache hit rates by stabilizing the frozen prefix [headroom/config.py:31-60]().

### Key Capabilities
* **Dynamic Content Detection**: Integrates `CacheAlignerConfig` and `DynamicContentDetector` to identify dates, UUIDs, API keys, and timestamps [headroom/config.py:31-60]().
* **Dynamic Tail Separation**: Shifts unstable values past a `dynamic_tail_separator` [headroom/config.py:101-103]().
* **Whitespace Normalization**: Collapses blank lines and normalizes indentation without altering semantic meaning [headroom/config.py:97-99]().

For details, see [CacheAligner and Prefix Stability](#3.4).

Sources: [headroom/config.py:31-103]()

## CCR: Compress-Cache-Retrieve

The Compress-Cache-Retrieve (CCR) architecture enables reversible lossy compression by stashing original payloads and injecting retrieval markers into the prompt [headroom/transforms/content_router.py:129-154]().

### The CCR Lifecycle
1. **Marker Generation**: Compressors output placeholders containing cryptographic hashes of the pruned content (`<<ccr:HASH>>`) [headroom/transforms/content_router.py:129-138]().
2. **Re-compression Guard**: `_is_already_compressed()` verifies text payloads to prevent recursive hashing and data loss [headroom/transforms/content_router.py:141-154]().
3. **Retrieval Store**: Backends store original payloads for dynamic re-fetching via MCP tools or response handlers.

### System Entity Mapping: CCR Flow
The following diagram bridges the conceptual CCR lifecycle with its corresponding codebase symbols and classes.

Title: CCR Architecture Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        Dropped["'Dropped rows' message"]
        ToolCall["'Retrieve more' request"]
    end

    subgraph "Code Entity Space"
        SC_crusher["SmartCrusher.crush()"]
        CS_store["CompressionStore"]
        PM_parser["parse_message_to_blocks()"]
        CRM_regex["CCR_RETRIEVAL_MARKER_RE"]
        CR_router["ContentRouter._is_already_compressed()"]
    end

    SC_crusher -- "Injects Marker" --> Dropped
    SC_crusher -- "Saves Original" --> CS_store
    Dropped --> PM_parser
    PM_parser -- "Identifies Marker" --> CRM_regex
    CRM_regex -- "Prevents Re-compression" --> CR_router
    ToolCall -- "Queries Hash" --> CS_store
```
Sources: [headroom/transforms/content_router.py:129-154](), [headroom/parser.py:62]()

For details, see [CCR: Compress-Cache-Retrieve](#3.5).

## Python-Rust Bridge (headroom-core and headroom-py)

Heavy compression algorithms, token estimators, and parsers are implemented in Rust within `crates/headroom-core` and exposed to Python via PyO3 bindings in `headroom-py` [headroom/transforms/anchor_selector.py:3-6](). 

For details on GIL release patterns, offloads, and parity tests, see [Python-Rust Bridge (headroom-core and headroom-py)](#3.6).

Sources: [headroom/transforms/anchor_selector.py:3-6]()

---

