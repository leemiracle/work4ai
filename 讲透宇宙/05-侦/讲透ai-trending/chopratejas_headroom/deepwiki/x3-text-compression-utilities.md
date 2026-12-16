<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · extra page Text Compression Utilities · fetched 2026-11-19 -->

# Text Compression Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/__init__.py](benchmarks/__init__.py)
- [benchmarks/bench_latency.py](benchmarks/bench_latency.py)
- [benchmarks/scenarios/conversations.py](benchmarks/scenarios/conversations.py)
- [crates/headroom-core/src/transforms/diff_compressor.rs](crates/headroom-core/src/transforms/diff_compressor.rs)
- [crates/headroom-core/src/transforms/pipeline/offloads/diff_offload.rs](crates/headroom-core/src/transforms/pipeline/offloads/diff_offload.rs)
- [crates/headroom-core/src/transforms/search_compressor.rs](crates/headroom-core/src/transforms/search_compressor.rs)
- [crates/headroom-parity/src/lib.rs](crates/headroom-parity/src/lib.rs)
- [docs/content/docs/benchmarks.mdx](docs/content/docs/benchmarks.mdx)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/diff_compressor.py](headroom/transforms/diff_compressor.py)
- [headroom/transforms/error_detection.py](headroom/transforms/error_detection.py)
- [headroom/transforms/log_compressor.py](headroom/transforms/log_compressor.py)
- [headroom/transforms/search_compressor.py](headroom/transforms/search_compressor.py)
- [scripts/build_rust_extension.sh](scripts/build_rust_extension.sh)
- [tests/parity/fixtures/diff_compressor/066bc82007dc2dd4.json](tests/parity/fixtures/diff_compressor/066bc82007dc2dd4.json)
- [tests/parity/fixtures/diff_compressor/5d950a94b8c22480.json](tests/parity/fixtures/diff_compressor/5d950a94b8c22480.json)
- [tests/parity/fixtures/diff_compressor/66c86f64baebfc3f.json](tests/parity/fixtures/diff_compressor/66c86f64baebfc3f.json)
- [tests/parity/recorder.py](tests/parity/recorder.py)
- [tests/test_ccr_rust_marker_hash_bridge.py](tests/test_ccr_rust_marker_hash_bridge.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_rust_core_smoke.py](tests/test_rust_core_smoke.py)
- [tests/test_signals_keyword_parity.py](tests/test_signals_keyword_parity.py)
- [tests/test_text_compressors.py](tests/test_text_compressors.py)
- [tests/test_transforms/test_content_router.py](tests/test_transforms/test_content_router.py)
- [tests/test_transforms/test_diff_compressor.py](tests/test_transforms/test_diff_compressor.py)
- [tests/test_transforms/test_diff_compressor_rust_parity.py](tests/test_transforms/test_diff_compressor_rust_parity.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_search_compressor.py](tests/test_transforms_search_compressor.py)

</details>



## Purpose and Scope

This page documents specialized text compression utilities for handling non-JSON content types: search results (grep/ripgrep output), build/test logs, and generic plain text. These utilities are high-performance, **Rust-backed components** [headroom/transforms/search_compressor.py:1-13]() [headroom/transforms/log_compressor.py:1-13]() that reduce token bloat while preserving critical information like error indicators and stack traces.

While **SmartCrusher** handles structured JSON data, these utilities focus on line-based content common in developer workflows. They utilize the `signals` architecture in the Rust core for unified importance detection [headroom/transforms/error_detection.py:1-17]().

Sources: [headroom/transforms/search_compressor.py:1-42](), [headroom/transforms/log_compressor.py:1-41](), [headroom/transforms/error_detection.py:1-34]()

---

## Content Type Detection System

The system uses `detect_content_type()` [headroom/transforms/content_detector.py:121-138]() to analyze raw strings and return a `DetectionResult` [headroom/transforms/content_detector.py:38-43]() with confidence scores and metadata.

### ContentType Enum

```mermaid
graph TB
    subgraph "ContentType Enumeration"
        JSON["JSON_ARRAY<br/>(SmartCrusher)"]
        CODE["SOURCE_CODE<br/>(CodeAwareCompressor)"]
        SEARCH["SEARCH_RESULTS<br/>(SearchCompressor)"]
        BUILD["BUILD_OUTPUT<br/>(LogCompressor)"]
        DIFF["GIT_DIFF<br/>(DiffCompressor)"]
        TEXT["PLAIN_TEXT<br/>(TextCompressor)"]
    end
    
    subgraph "Detection Logic"
        Input["Raw Content String"]
        Detector["detect_content_type()"]
        Result["DetectionResult"]
    end
    
    Input --> Detector
    Detector --> Result
    
    Result -.->|content_type| JSON
    Result -.->|content_type| CODE
    Result -.->|content_type| SEARCH
    Result -.->|content_type| BUILD
    Result -.->|content_type| DIFF
    Result -.->|content_type| TEXT
```

### Detection Heuristics

| Content Type | Patterns & Logic | File Reference |
| :--- | :--- | :--- |
| `JSON_ARRAY` | Starts with `[` or is concatenated `{}`. Gated by `_JSON_MIN_BULK_FRACTION`. | [headroom/transforms/content_detector.py:184-191]() |
| `SEARCH_RESULTS` | Detects `file:line:content` format. Uses `_SEARCH_RESULT_PATTERN`. | [headroom/transforms/content_detector.py:47-49]() |
| `BUILD_OUTPUT` | Matches `_LOG_PATTERNS` (ERROR, FAIL, Traceback, stack traces). | [headroom/transforms/content_detector.py:106-118]() |
| `SOURCE_CODE` | Identifies language-specific keywords via `_CODE_PATTERNS`. | [headroom/transforms/content_detector.py:74-103]() |
| `GIT_DIFF` | Matches `_DIFF_HEADER_PATTERN` (including merge-commits). | [headroom/transforms/content_detector.py:60-69]() |

Sources: [headroom/transforms/content_detector.py:24-34](), [headroom/transforms/content_detector.py:47-120](), [tests/test_transforms_content_detection.py:33-185]()

---

## SearchCompressor: grep/ripgrep Results

The `SearchCompressor` [headroom/transforms/search_compressor.py:129-137]() delegates to a Rust implementation [headroom/transforms/search_compressor.py:144-150]() to parse search tool output into structured matches for relevance-based filtering.

### Data Model and Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Query["User Context: 'find auth error'"]
    end

    subgraph "Code Entity Space"
        SC["SearchCompressor"]
        RS["_RustSearchCompressor"]
        SM["SearchMatch Class"]
        FM["FileMatches Class"]
        CS["CompressionStore (Python)"]
    end

    Query -->|context| SC
    SC -->|delegates| RS
    RS -->|Parses| SM
    SM -->|Groups| FM
    RS -->|If ratio < 0.8| CS
```

### Configuration: SearchCompressorConfig
[headroom/transforms/search_compressor.py:83-101]()

*   `max_matches_per_file` (Default: 5): Limits matches per individual file.
*   `max_total_matches` (Default: 30): Global cap on returned matches.
*   `boost_errors` (Default: True): Prioritizes lines matching error indicators.
*   `enable_ccr` (Default: True): Enables reversible compression via retrieval markers.
*   `group_by_file` (Default: False): Emits path once per file to remove repetition [headroom/transforms/search_compressor.py:95-99]().

Sources: [headroom/transforms/search_compressor.py:129-171](), [tests/test_transforms_search_compressor.py:16-40]()

---

## LogCompressor: Build & Test Logs

`LogCompressor` [headroom/transforms/log_compressor.py:150-157]() is optimized for developer logs. It uses a Rust-backed state machine to handle complex multi-line logs and chained exceptions.

### Compression Strategy

1.  **Format Detection**: Identifies `PYTEST`, `NPM`, `CARGO`, `MAKE`, or `JEST` [headroom/transforms/log_compressor.py:53-62]().
2.  **Stack Trace State Machine**: Rust dispatches per language flavor so blank lines stay inside tracebacks, preventing truncation of chained exceptions [headroom/transforms/log_compressor.py:21-25]().
3.  **Conservative Deduplication**: Normalizes trailing variable regions (hex, digits) while keeping distinct message identifiers [headroom/transforms/log_compressor.py:26-29]().

### Configuration: LogCompressorConfig
[headroom/transforms/log_compressor.py:97-112]()

*   `max_errors` (Default: 10): Total number of errors to preserve.
*   `error_context_lines` (Default: 3): Context lines kept around an error.
*   `max_stack_traces` (Default: 3): Limits preserved full traces.
*   `keep_summary_lines` (Default: True): Protects "Test Summary" sections.

Sources: [headroom/transforms/log_compressor.py:1-41](), [headroom/transforms/log_compressor.py:150-190](), [tests/test_text_compressors.py:178-210]()

---

## TextCompressor: Generic Plain Text

The generic text compression pipeline is designed for plain text content that doesn't fit specialized formats. Its primary function is to preserve "anchors" or important lines within the text while compressing less relevant sections.

### Implementation Details

Generic text handling is orchestrated by the `ContentRouter` and leverages the `tag_protector`. When `detect_content_type()` identifies `ContentType.PLAIN_TEXT`, the system uses generic line-scoring logic derived from the Rust `score_line` implementation [headroom/transforms/error_detection.py:52-68]().

### Importance Scoring

The system identifies important lines using a unified registry of keywords (Error, Warning, Importance, Security) [headroom/transforms/error_detection.py:85-108]().

| Context | Priority Patterns |
| :--- | :--- |
| `SEARCH` | Error, Warning, Importance patterns [headroom/transforms/error_detection.py:112-116]() |
| `DIFF` | Error, Importance, Security patterns [headroom/transforms/error_detection.py:118-122]() |
| `TEXT` | Error, Importance, and Markdown structural prefixes (`#`, `##`, etc.) [headroom/transforms/error_detection.py:126-130]() |

Sources: [headroom/transforms/error_detection.py:52-130](), [headroom/transforms/content_detector.py:181]()

---

## DiffCompressor: Git Diffs

The `DiffCompressor` [headroom/transforms/diff_compressor.py:70-77]() manages verbose `git diff` output. It is a Rust-backed utility that ensures byte-identical parity with the original Python implementation [crates/headroom-core/src/transforms/diff_compressor.rs:15-18]().

### Configuration: DiffCompressorConfig
[headroom/transforms/diff_compressor.py:31-41]() [crates/headroom-core/src/transforms/diff_compressor.rs:77-112]()

*   `max_context_lines` (Default: 2): Trims context lines around `+`/`-` changes.
*   `max_hunks_per_file` (Default: 10): Keeps first, last, and top-scored middle hunks.
*   `max_files` (Default: 20): Limits total files, sorting by change density.
*   `min_lines_for_ccr` (Default: 50): Threshold for attempting compression [crates/headroom-core/src/transforms/diff_compressor.rs:99-105]().

Sources: [headroom/transforms/diff_compressor.py:1-19](), [crates/headroom-core/src/transforms/diff_compressor.rs:1-36](), [tests/test_transforms/test_diff_compressor.py:51-87]()

---

## CCR Integration (Reversible Compression)

All text utilities integrate with the **CCR (Compress-Cache-Retrieve)** system. When the Rust core emits a `cache_key`, the Python shim persists the original payload to the production `CompressionStore` [headroom/transforms/search_compressor.py:181-188]() [headroom/transforms/log_compressor.py:199-201]().

### CCR Persistence Flow

```mermaid
graph TB
    subgraph "Rust Core"
        RC["_RustCompressor.compress()"]
        RK["cache_key (MD5)"]
    end

    subgraph "Python Shim"
        PS["_persist_to_python_ccr()"]
        ST["get_compression_store()"]
    end

    RC -->|returns| RK
    RK --> PS
    PS --> ST
```

### Retrieval Thresholds

| Utility | Min Content Size | Ratio Threshold |
| :--- | :--- | :--- |
| `SearchCompressor` | 10 matches [headroom/transforms/search_compressor.py:94]() | < 0.8 [headroom/transforms/search_compressor.py:168]() |
| `LogCompressor` | 50 lines [headroom/transforms/log_compressor.py:111]() | < 0.5 [headroom/transforms/log_compressor.py:188]() |
| `DiffCompressor` | 50 lines [crates/headroom-core/src/transforms/diff_compressor.rs:105]() | < 0.8 [crates/headroom-core/src/transforms/diff_compressor.rs:111]() |

Sources: [headroom/transforms/search_compressor.py:35-41](), [headroom/transforms/log_compressor.py:35-40](), [headroom/transforms/diff_compressor.py:105-116](), [crates/headroom-core/src/transforms/diff_compressor.rs:99-111]()

---

