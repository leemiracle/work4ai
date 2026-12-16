<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · extra page ML & Code-Aware Compression · fetched 2026-11-19 -->

# ML & Code-Aware Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/headroom-core/src/transforms/search_compressor.rs](crates/headroom-core/src/transforms/search_compressor.rs)
- [headroom/compression/handlers/code_handler.py](headroom/compression/handlers/code_handler.py)
- [headroom/compression/handlers/json_handler.py](headroom/compression/handlers/json_handler.py)
- [headroom/dashboard/__init__.py](headroom/dashboard/__init__.py)
- [headroom/integrations/langchain/chat_model.py](headroom/integrations/langchain/chat_model.py)
- [headroom/integrations/langchain/memory.py](headroom/integrations/langchain/memory.py)
- [headroom/memory/sync.py](headroom/memory/sync.py)
- [headroom/telemetry/reporter.py](headroom/telemetry/reporter.py)
- [headroom/transforms/code_compressor.py](headroom/transforms/code_compressor.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/kompress_compressor.py](headroom/transforms/kompress_compressor.py)
- [headroom/transforms/log_compressor.py](headroom/transforms/log_compressor.py)
- [headroom/transforms/search_compressor.py](headroom/transforms/search_compressor.py)
- [tests/test_ccr_rust_marker_hash_bridge.py](tests/test_ccr_rust_marker_hash_bridge.py)
- [tests/test_code_aware_regressions.py](tests/test_code_aware_regressions.py)
- [tests/test_compression/test_code_handler.py](tests/test_compression/test_code_handler.py)
- [tests/test_compression/test_json_handler.py](tests/test_compression/test_json_handler.py)
- [tests/test_integrations/langchain/test_chat_model.py](tests/test_integrations/langchain/test_chat_model.py)
- [tests/test_integrations/langchain/test_langchain_live.py](tests/test_integrations/langchain/test_langchain_live.py)
- [tests/test_kompress_must_keep.py](tests/test_kompress_must_keep.py)
- [tests/test_kompress_preload_deferral.py](tests/test_kompress_preload_deferral.py)
- [tests/test_kompress_request_nonblocking.py](tests/test_kompress_request_nonblocking.py)
- [tests/test_memory_sync.py](tests/test_memory_sync.py)
- [tests/test_owned_asset_encoding.py](tests/test_owned_asset_encoding.py)
- [tests/test_transforms/test_code_compressor.py](tests/test_transforms/test_code_compressor.py)
- [tests/test_transforms/test_code_compressor_cjk.py](tests/test_transforms/test_code_compressor_cjk.py)
- [tests/test_transforms/test_kompress_compressor.py](tests/test_transforms/test_kompress_compressor.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_search_compressor.py](tests/test_transforms_search_compressor.py)
- [tests/test_ws_memory_relay.py](tests/test_ws_memory_relay.py)

</details>



This page documents Headroom's specialized compressors for machine learning-based text compression and syntax-preserving code compression. These compressors handle content types that benefit from domain-specific approaches rather than generic statistical compression.

**Scope:** This document covers `KompressCompressor` (ML-based token classification), `CodeAwareCompressor` (AST-preserving code compression), and `ContentRouter` (intelligent strategy selection). For JSON/tool output compression, see [SmartCrusher: JSON & Tool Output Compression](). For search results, logs, and plain text, see [Text Compression Utilities]().

---

## Overview: Specialized Approaches

Headroom provides advanced compression strategies for content that requires more than statistical sampling:

| Compressor | Method | Use Case | Compression Ratio | Overhead |
|------------|--------|----------|-------------------|----------|
| **KompressCompressor** | ModernBERT (token classification + span importance) | Plain text, mixed content, unknown types | 3-5x (up to 20x) | 50-200ms + 600MB RAM |
| **CodeAwareCompressor** | Tree-sitter AST parsing | Source code (8 languages) | 5-8x | 20-50ms + 50MB |
| **ContentRouter** | Intelligent Routing | All content types | Variable | <5ms routing |

Both compressors integrate with the CCR (Compress-Cache-Retrieve) system for reversible compression and are automatically selected by `ContentRouter` based on content type detection.

**Sources:** [headroom/transforms/code_compressor.py:1-41](), [headroom/transforms/kompress_compressor.py:1-13](), [headroom/transforms/content_detector.py:121-181]()

---

## KompressCompressor: ML-Based Compression

`KompressCompressor` uses a specialized ModernBERT model (`chopratejas/kompress-v2-base`) to perform token-level importance classification [headroom/transforms/kompress_compressor.py:39-40](). This model is optimized for structured tool outputs and plain text, requiring the `[ml]` extra.

### Architecture and Model

```mermaid
graph TD
    Input["Input Content [str]"]
    
    subgraph "KompressCompressor [headroom/transforms/kompress_compressor.py]"
        Config["KompressConfig<br/>device<br/>backend<br/>enable_ccr"]
        
        subgraph "Execution Backend [_selected_backend]"
            ONNX["ONNX Runtime<br/>(CPU/CoreML)"]
            Torch["PyTorch<br/>(CUDA/MPS/CPU)"]
        end
        
        Model["ModernBERT Model<br/>(chopratejas/kompress-v2-base)"]
        
        Decision["_KOMPRESS_MUST_KEEP_RE<br/>Semantic Preservation"]
    end
    
    Output["TransformResult<br/>compressed<br/>original_tokens<br/>compressed_tokens"]
    
    Input --> Config
    Config --> Decision
    Decision --> ONNX
    Decision --> Torch
    ONNX --> Model
    Torch --> Model
    Model --> Output
```
**Diagram: KompressCompressor Architecture**
Sources: [headroom/transforms/kompress_compressor.py:39-65](), [headroom/transforms/kompress_compressor.py:101-112](), [headroom/transforms/kompress_compressor.py:128-138]()

**Implementation Details:**
- **Backend Selection:** Supports `onnx_cpu`, `onnx_coreml`, `pytorch`, and `pytorch_mps`. Defaults to `auto` which prefers ONNX for performance [headroom/transforms/kompress_compressor.py:101-112]().
- **Semantic Preservation:** Uses `_KOMPRESS_MUST_KEEP_RE` to ensure hex addresses, standalone numbers, ALLCAPS identifiers, and unix paths are never dropped by the model [headroom/transforms/kompress_compressor.py:47-56]().
- **Concurrency Control:** Uses `threading.BoundedSemaphore` to limit concurrent model execution, preventing memory pressure during high-traffic proxy operations [headroom/transforms/kompress_compressor.py:129-138]().
- **Execution Budget:** Implements `_execution_wait_budget_seconds` (default 25ms) to fail-open if a model execution slot cannot be acquired within the timeout [headroom/transforms/kompress_compressor.py:141-162]().

**Sources:** [headroom/transforms/kompress_compressor.py:47-56](), [headroom/transforms/kompress_compressor.py:101-112](), [headroom/transforms/kompress_compressor.py:129-138](), [headroom/transforms/kompress_compressor.py:141-162]()

---

## CodeAwareCompressor: AST-Preserving Compression

`CodeAwareCompressor` uses `tree-sitter` to parse source code into an Abstract Syntax Tree (AST), allowing it to selectively compress function bodies while preserving structural elements like signatures and imports [headroom/transforms/code_compressor.py:21-26]().

### Architecture and Extraction

```mermaid
graph TD
    Input["Source Code"]
    
    subgraph "CodeAwareCompressor [headroom/transforms/code_compressor.py]"
        Lang["CodeLanguage Enum<br/>(PYTHON, JS, TS, GO, etc.)"]
        
        subgraph "CodeStructureHandler [headroom/compression/handlers/code_handler.py]"
            Nodes["_STRUCTURAL_NODE_TYPES<br/>import_statement<br/>function_definition<br/>class_definition"]
            Regex["_SIGNATURE_PATTERNS<br/>Fallback Regex"]
        end
        
        Parser["_get_parser(language)<br/>Thread-Local Storage"]
        
        Logic["AST Traversal<br/>(Signature Preservation)"]
    end
    
    Output["CodeCompressionResult<br/>compressed (syntax valid)<br/>original_tokens<br/>compressed_tokens"]
    
    Input --> Lang
    Lang --> Nodes
    Nodes --> Parser
    Parser --> Logic
    Logic --> Output
```
**Diagram: CodeAwareCompressor Architecture**
Sources: [headroom/transforms/code_compressor.py:105-131](), [headroom/compression/handlers/code_handler.py:48-70](), [headroom/compression/handlers/code_handler.py:128-185]()

**Key Features:**
- **Thread Safety:** Uses `threading.local()` to store `tree_sitter.Parser` instances. This is critical because `tree-sitter` parsers are `unsendable` and would crash if accessed from multiple threads in the Headroom proxy [headroom/transforms/code_compressor.py:105-120]().
- **Structural Masking:** `CodeStructureHandler` identifies structural spans (imports, signatures) to be preserved while marking function bodies as compressible [headroom/compression/handlers/code_handler.py:1-15]().
- **Multi-Language Support:** Tier 1 support for Python, JS, TS; Tier 2 for Go, Rust, Java, C, C++, and Perl [headroom/transforms/code_compressor.py:15-19]().
- **Robust Parsing:** Uses a compatibility shim (`_ts_parse`, `_ts_kind`, etc.) to handle API differences between classic `tree-sitter` and modern Rust-bound versions [headroom/compression/handlers/code_handler.py:81-114]().

**Sources:** [headroom/transforms/code_compressor.py:105-120](), [headroom/compression/handlers/code_handler.py:81-114](), [headroom/compression/handlers/code_handler.py:128-185]()

---

## Content Detection & Routing

The `ContentRouter` uses `detect_content_type` to analyze content and select the best compressor. It handles structured data, code, and logs by routing them to specialized implementations [headroom/transforms/content_detector.py:1-14]().

### Detection Logic

The detection engine follows a priority-based sequence [headroom/transforms/content_detector.py:121-181]:
1. **JSON Array:** Detected via `_try_detect_json`, requiring a minimum bulk fraction of 0.6 to avoid claiming prose containing small JSON fragments [headroom/transforms/content_detector.py:143-145](), [headroom/transforms/content_detector.py:191]().
2. **Git Diff:** Recognizes unified and combined diff formats via `_DIFF_HEADER_PATTERN` [headroom/transforms/content_detector.py:60-69]().
3. **Search Results:** Detects `file:line:content` patterns (grep/ripgrep) with a confidence threshold of 0.6 [headroom/transforms/content_detector.py:158-160]().
4. **Build Output:** Identifies compiler/test logs using patterns for `ERROR`, `FAIL`, and stack traces [headroom/transforms/content_detector.py:106-118]().
5. **Source Code:** Uses language-specific regex patterns (e.g., `def` for Python, `func` for Go) to detect programming languages [headroom/transforms/content_detector.py:74-103]().

### Content-to-Compressor Mapping

```mermaid
graph TD
    InputContent["Input Content"]
    
    subgraph "ContentDetector [headroom/transforms/content_detector.py]"
        JSONDetect["_try_detect_json()"]
        DiffDetect["_try_detect_diff()"]
        CodeDetect["_try_detect_code()"]
        LogDetect["_try_detect_log()"]
    end
    
    subgraph "Compressors"
        SmartCrusher["SmartCrusher<br/>(JSON_ARRAY)"]
        CodeAwareCompressor["CodeAwareCompressor<br/>(SOURCE_CODE)"]
        LogCompressor["LogCompressor<br/>(BUILD_OUTPUT)"]
        SearchCompressor["SearchCompressor<br/>(SEARCH_RESULTS)"]
        KompressCompressor["KompressCompressor<br/>(PLAIN_TEXT/ML)"]
    end
    
    InputContent --> JSONDetect
    InputContent --> DiffDetect
    InputContent --> CodeDetect
    InputContent --> LogDetect
    
    JSONDetect -- "ContentType.JSON_ARRAY" --> SmartCrusher
    CodeDetect -- "ContentType.SOURCE_CODE" --> CodeAwareCompressor
    LogDetect -- "ContentType.BUILD_OUTPUT" --> LogCompressor
    InputContent -- "SEARCH_RESULTS" --> SearchCompressor
    InputContent -- "Fallback" --> KompressCompressor
```
**Diagram: Content Detection Decision Flow**
Sources: [headroom/transforms/content_detector.py:24-34](), [headroom/transforms/content_detector.py:121-181](), [headroom/transforms/search_compressor.py:129-137]()

**Sources:** [headroom/transforms/content_detector.py:24-34](), [headroom/transforms/content_detector.py:60-69](), [headroom/transforms/content_detector.py:121-181](), [headroom/transforms/search_compressor.py:129-137]()

---

## Rust-Backed Performance

For high-volume content like search results and logs, Headroom delegates to high-performance Rust implementations via `headroom-core`:

- **SearchCompressor:** A thin Python shim that routes `compress()` calls to the Rust `_RustSearchCompressor`, providing significant speedups for large ripgrep outputs [headroom/transforms/search_compressor.py:1-13](), [headroom/transforms/search_compressor.py:129-171]().
- **LogCompressor:** Routes to `_RustLogCompressor`, which includes a specialized stack-trace state machine that handles chained-exception traces more accurately than regex-based approaches [headroom/transforms/log_compressor.py:20-25](), [headroom/transforms/log_compressor.py:150-190]().

**Sources:** [headroom/transforms/search_compressor.py:1-13](), [headroom/transforms/log_compressor.py:20-25](), [headroom/transforms/log_compressor.py:150-190]()

---

