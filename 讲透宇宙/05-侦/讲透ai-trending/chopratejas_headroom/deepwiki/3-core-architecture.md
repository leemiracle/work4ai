<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/agent-orchestration.mdx](docs/content/docs/agent-orchestration.mdx)
- [docs/content/docs/architecture.mdx](docs/content/docs/architecture.mdx)
- [docs/content/docs/cache-optimization.mdx](docs/content/docs/cache-optimization.mdx)
- [docs/content/docs/how-compression-works.mdx](docs/content/docs/how-compression-works.mdx)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [docs/content/docs/pipeline-extensions.mdx](docs/content/docs/pipeline-extensions.mdx)
- [docs/content/docs/savings.mdx](docs/content/docs/savings.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/cli/savings.py](headroom/cli/savings.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/config.py](headroom/config.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/savings_ledger.py](headroom/savings_ledger.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [headroom/transforms/read_lifecycle.py](headroom/transforms/read_lifecycle.py)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [pyproject.toml](pyproject.toml)
- [sql/create_proxy_telemetry_v2.sql](sql/create_proxy_telemetry_v2.sql)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [tests/test_proxy/test_header_safe_transforms.py](tests/test_proxy/test_header_safe_transforms.py)
- [tests/test_savings_ledger.py](tests/test_savings_ledger.py)
- [tests/test_streaming_usage_parser.py](tests/test_streaming_usage_parser.py)
- [tests/test_transforms/test_pipeline_waste_signal_limit.py](tests/test_transforms/test_pipeline_waste_signal_limit.py)
- [tests/test_transforms/test_read_lifecycle.py](tests/test_transforms/test_read_lifecycle.py)
- [tests/test_transforms/test_smart_crusher_attribution.py](tests/test_transforms/test_smart_crusher_attribution.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)
- [uv.lock](uv.lock)

</details>



This document provides a technical deep dive into Headroom's internal architecture, explaining how the transform pipeline, compression strategies, and supporting systems work together to achieve 50-90% token reduction. This covers the core optimization engine that processes LLM requests.

**Scope:** This page covers the architectural design, data flow, and component interactions. For detailed implementation of specific components, see:
- Transform pipeline mechanics: [Transform Pipeline](#3.1)
- Individual compression strategies: [Compression Strategies](#3.2)
- CCR reversible compression: [CCR: Compress-Cache-Retrieve System](#3.3)
- Context management algorithms: [Intelligent Context Management](#3.4)

For integration patterns and usage, see [Getting Started](#2) and [Integration Modes](#2.2).

---

## System Overview

Headroom's architecture is built around a **transform pipeline** that applies a sequence of optimization transforms to LLM messages. The core principle is **safe, reversible, content-aware compression** that preserves semantic meaning while dramatically reducing token count.

### Architecture Diagram: Core Components

```mermaid
graph TB
    subgraph "Entry Layer"
        HeadroomClient["HeadroomClient<br/>(headroom/client.py)"]
        CompressAPI["compress()<br/>(headroom/compress.py)"]
        ProxyServer["Proxy Server<br/>(headroom/proxy/server.py)"]
    end
    
    subgraph "Core Transform Pipeline"
        Pipeline["TransformPipeline<br/>(headroom/transforms/pipeline.py)"]
        
        subgraph "Stage 1: Prefix Stability"
            CacheAligner["CacheAligner<br/>(headroom/transforms/cache_aligner.py)"]
        end

        subgraph "Stage 2: Content-Aware Compression"
            Router["ContentRouter<br/>(headroom/transforms/content_router.py)"]
            
            SmartCrusher["SmartCrusher<br/>(headroom/transforms/smart_crusher.py)"]
            CodeCompressor["CodeAwareCompressor<br/>(headroom/transforms/code_compressor.py)"]
            SearchComp["SearchCompressor<br/>(headroom/transforms/search_compressor.py)"]
            LogComp["LogCompressor<br/>(headroom/transforms/log_compressor.py)"]
        end
    end
    
    subgraph "Supporting Systems"
        CCRStore["CompressionCache<br/>(headroom/cache/compression_cache.py)"]
        TOIN["ToolIntelligenceNetwork<br/>(headroom/telemetry/toin.py)"]
        Providers["Provider System<br/>(headroom/providers/)"]
        Tokenizer["Tokenizer Registry<br/>(headroom/tokenizers/)"]
    end
    
    HeadroomClient --> Pipeline
    CompressAPI --> Pipeline
    ProxyServer --> Pipeline
    
    Pipeline --> CacheAligner
    Pipeline --> Router
    
    Router --> SmartCrusher
    Router --> CodeCompressor
    Router --> SearchComp
    Router --> LogComp
    
    SmartCrusher --> CCRStore
    CodeCompressor --> CCRStore
    
    SmartCrusher --> TOIN
    Pipeline --> Providers
    Pipeline --> Tokenizer
```

**Sources:** [headroom/transforms/pipeline.py:64-77](), [headroom/transforms/content_router.py:1-33](), [headroom/compress.py:162-201](), [headroom/client.py:41-90]()

### Data Flow Through the Architecture

The following diagram shows how a request flows through Headroom's architecture, from entry to LLM API call. Note that the high-performance `SmartCrusher` is now implemented in Rust.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Entry as "headroom.compress() / Proxy"
    participant Pipeline as "TransformPipeline"
    participant Router as "ContentRouter"
    participant Compressor as "SmartCrusher (headroom._core)"
    participant CCR as "CompressionCache"
    participant CacheAlign as "CacheAligner"
    participant Provider as "LLM Provider API"
    
    Client->>Entry: messages + model
    Entry->>Pipeline: apply(messages, model)
    
    Note over Pipeline: Stage 1: Cache Optimization
    Pipeline->>CacheAlign: apply(messages)
    CacheAlign-->>Pipeline: aligned messages
    
    Note over Pipeline: Stage 2: Content-Aware Compression
    Pipeline->>Router: apply(messages)
    Router->>Router: _detect_content()
    Router->>Compressor: crush(json_content)
    Note right of Compressor: Rust-backed via PyO3
    Compressor->>CCR: get/set (Two-tier)
    Compressor-->>Router: CrushResult
    Router-->>Pipeline: TransformResult
    
    Pipeline-->>Entry: TransformResult
    Entry->>Provider: forward optimized messages
    Provider-->>Entry: LLM response
    Entry-->>Client: response + headroom metrics
```

**Sources:** [headroom/transforms/pipeline.py:111-147](), [headroom/transforms/content_router.py:116-168](), [headroom/transforms/smart_crusher.py:1-42](), [headroom/config.py:15-20]()

---

## Transform Pipeline Architecture

The `TransformPipeline` class orchestrates multiple transforms in sequence. Each transform implements the `Transform` interface, providing a unified protocol for message modification [headroom/transforms/base.py:1-40]().

### Pipeline Execution Flow

The pipeline executes transforms in a specific order to ensure prefix stability before content compression [headroom/transforms/pipeline.py:111-147]().

1.  **Tool Interceptors**: Optional interceptors like `ToolResultInterceptorTransform` run first to shrink content before main compression [headroom/transforms/pipeline.py:124-130]().
2.  **Cache Aligner**: Normalizes prefixes (dates, UUIDs, whitespace) to maximize provider-side KV cache hits [headroom/config.py:29-57]().
3.  **Content Router**: Intelligently routes content to specialized compressors (SmartCrusher for JSON, CodeAwareCompressor for code, etc.) [headroom/transforms/content_router.py:1-20]().

**Note:** The pipeline prioritizes "live-zone-only" compression; message-list mutation (dropping history) has been retired as a core pipeline stage [headroom/transforms/pipeline.py:73-77]().

For details on the pipeline's stages and how transforms are orchestrated, see [Transform Pipeline](#3.1).

**Sources:** [headroom/transforms/pipeline.py:64-147](), [headroom/config.py:29-101](), [headroom/transforms/base.py:1-40]()

---

## Content-Aware Compression Layer

The compression layer uses **intelligent content routing** to select the optimal compression strategy for each content type.

### ContentRouter: Strategy Selection

The `ContentRouter` analyzes content using a backend that delegates to Rust for high-performance detection [headroom/transforms/content_router.py:116-121](). It handles mixed content by splitting messages into sections, routing each to the appropriate compressor, and reassembling the results [headroom/transforms/content_router.py:3-5]().

**Routing Strategy:**
- **Content Type Detection**: Detects `JSON_ARRAY`, `SOURCE_CODE`, `SEARCH_RESULTS`, `LOGS`, etc. [headroom/transforms/content_detector.py:62-63]().
- **Specialized Compressors**: Routes to `SmartCrusher`, `CodeAwareCompressor`, `LogCompressor`, or `SearchCompressor` [headroom/transforms/content_router.py:7-13]().
- **Read-Protection**: Detects shell commands like `cat` or `sed` to protect critical file reads from lossy compression [headroom/transforms/content_router.py:173-182]().

For a detailed breakdown of content routing and the three-stage optimization process, see [Transform Pipeline](#3.1).

**Sources:** [headroom/transforms/content_router.py:1-33](), [headroom/transforms/content_router.py:116-121](), [headroom/transforms/content_router.py:173-182]()

---

## Specialized Compressor Implementations

Headroom employs a suite of specialized compressors, each tailored to a specific content type to maximize compression efficiency and preserve semantic integrity.

### SmartCrusher: JSON Compression

`SmartCrusher` is the primary engine for JSON array compression. The Python implementation has been retired in favor of a Rust-backed version via PyO3 for maximum performance [headroom/transforms/smart_crusher.py:1-15]().

- **Relevance Scoring**: Uses hybrid BM25 and embedding-based scoring to determine which items to keep [headroom/config.py:104-125]().
- **Anchor Selection**: Dynamically preserves items at specific positions (front, back, middle) based on content patterns like logs or search results [headroom/config.py:148-179]().
- **CCR Sentinels**: When rows are dropped, a sentinel `_ccr_dropped` is injected to allow the LLM to request original data [headroom/transforms/smart_crusher.py:70-78]().

For an in-depth look at `SmartCrusher` and its statistical analysis approach, see [SmartCrusher: JSON & Tool Output Compression](#3.2.1).

**Sources:** [headroom/config.py:104-179](), [headroom/transforms/smart_crusher.py:1-42](), [headroom/transforms/smart_crusher.py:70-98]()

### Code & Text Utilities

- **CodeAwareCompressor**: Handles source code by preserving AST structure [headroom/transforms/__init__.py:181-186]().
- **SearchCompressor**: Specialized for `grep/ripgrep` results [headroom/transforms/__init__.py:153-161]().
- **LogCompressor**: Optimized for build/test logs [headroom/transforms/__init__.py:162-164]().

For more details on these and other specialized compressors, refer to [Compression Strategies](#3.2).

**Sources:** [headroom/transforms/__init__.py:132-194](), [headroom/transforms/content_router.py:7-13]()

---

## CCR: Compress-Cache-Retrieve System

Headroom implements a reversible compression mechanism through the `CompressionCache`.

- **Content-Addressed Cache**: Maps content hashes to compressed versions to avoid re-compressing identical messages across turns [headroom/transforms/content_router.py:38-46]().
- **TTL and Eviction**: Supports TTL-based expiration and manual clearing of the cache [tests/test_transforms_content_router.py:38-70]().
- **Retrieval Markers**: Injects markers into compressed output that the LLM can use to trigger the `headroom_retrieve` tool [headroom/transforms/smart_crusher.py:28-34]().

For a complete explanation of the reversible compression mechanism, including retrieval marker injection and BM25 search, see [CCR: Compress-Cache-Retrieve System](#3.3).

**Sources:** [headroom/transforms/content_router.py:38-46](), [headroom/transforms/smart_crusher.py:28-34](), [tests/test_transforms_content_router.py:38-70]()

---

## Provider System

The `Provider` abstraction layer encapsulates model-specific behaviors like tokenization and context limits [headroom/transforms/pipeline.py:83-84]().

- **Token Counting**: The pipeline fetches a `Tokenizer` calibrated for specific models (e.g., `tiktoken` for OpenAI, estimation for Anthropic) [headroom/transforms/pipeline.py:149-168]().
- **Context Limits**: Uses model-specific limits to guide compression aggressiveness [headroom/config.py:23-25]().

For more information on the provider abstraction layer and how it enables token counting and cost estimation, refer to [Provider System](#7).

**Sources:** [headroom/transforms/pipeline.py:149-168](), [headroom/config.py:23-25](), [headroom/providers/__init__.py]()

---

