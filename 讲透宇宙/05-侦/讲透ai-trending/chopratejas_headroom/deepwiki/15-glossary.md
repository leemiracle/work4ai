<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [RUST_DEV.md](RUST_DEV.md)
- [crates/headroom-core/Cargo.toml](crates/headroom-core/Cargo.toml)
- [crates/headroom-core/src/transforms/live_zone.rs](crates/headroom-core/src/transforms/live_zone.rs)
- [crates/headroom-core/src/transforms/mod.rs](crates/headroom-core/src/transforms/mod.rs)
- [crates/headroom-proxy/Cargo.toml](crates/headroom-proxy/Cargo.toml)
- [crates/headroom-proxy/src/bedrock/invoke.rs](crates/headroom-proxy/src/bedrock/invoke.rs)
- [crates/headroom-proxy/src/bedrock/invoke_streaming.rs](crates/headroom-proxy/src/bedrock/invoke_streaming.rs)
- [crates/headroom-proxy/src/bedrock/mod.rs](crates/headroom-proxy/src/bedrock/mod.rs)
- [crates/headroom-proxy/src/config.rs](crates/headroom-proxy/src/config.rs)
- [crates/headroom-proxy/src/lib.rs](crates/headroom-proxy/src/lib.rs)
- [crates/headroom-proxy/src/proxy.rs](crates/headroom-proxy/src/proxy.rs)
- [crates/headroom-proxy/tests/common/mod.rs](crates/headroom-proxy/tests/common/mod.rs)
- [crates/headroom-py/src/lib.rs](crates/headroom-py/src/lib.rs)
- [docs/content/docs/api-reference.mdx](docs/content/docs/api-reference.mdx)
- [docs/content/docs/ccr.mdx](docs/content/docs/ccr.mdx)
- [docs/content/docs/context-management.mdx](docs/content/docs/context-management.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/installation.mdx](docs/content/docs/installation.mdx)
- [docs/content/docs/memory.mdx](docs/content/docs/memory.mdx)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/config.py](headroom/config.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/outcome.py](headroom/proxy/outcome.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [headroom/transforms/read_lifecycle.py](headroom/transforms/read_lifecycle.py)
- [headroom/transforms/smart_crusher.py](headroom/transforms/smart_crusher.py)
- [llms.txt](llms.txt)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_proxy/test_header_safe_transforms.py](tests/test_proxy/test_header_safe_transforms.py)
- [tests/test_request_outcome.py](tests/test_request_outcome.py)
- [tests/test_streaming_usage_parser.py](tests/test_streaming_usage_parser.py)
- [tests/test_transforms/test_pipeline_waste_signal_limit.py](tests/test_transforms/test_pipeline_waste_signal_limit.py)
- [tests/test_transforms/test_read_lifecycle.py](tests/test_transforms/test_read_lifecycle.py)
- [tests/test_transforms/test_smart_crusher_attribution.py](tests/test_transforms/test_smart_crusher_attribution.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)

</details>



This glossary defines the core technical terms, domain-specific jargon, and architectural concepts used within the Headroom codebase. It serves as a reference for onboarding engineers to understand how natural language optimization concepts map to specific code entities, including where key elements are implemented and how data flows through the system.

---

## Core System Concepts

### CCR (Compress-Cache-Retrieve)
A reversible compression mechanism ensuring no original data is lost during compression. When Headroom compresses content (like tool outputs or conversation history), it caches the original data in a persistent `CompressionStore`. In the compressed messages, it injects a "retrieval marker" which allows the LLM to invoke the `headroom_retrieve` retrieval tool to fetch the full original data if needed, enabling transparent lossless decompression on demand.

- **Purpose:** Preserve fidelity and enable reversible compression. [README.md:82-82]()
- **Key Components:**
  - `CCRToolInjector`: Inserts retrieval markers into compressed prompts. [headroom/proxy/server.py:73-73]()
  - `CCRResponseHandler`: Expands retrieval markers on LLM output. [headroom/proxy/server.py:72-72]()
  - `ContextTracker`: Tracks multi-turn context and compression metadata. [headroom/proxy/server.py:74-74]()
- **Storage:** Managed by `CompressionStore` (see `get_compression_store`). [headroom/proxy/server.py:68-68]()
- **File References:** Implemented mainly in `headroom/ccr.py`; integration points visible in proxy server at [headroom/proxy/server.py:69-78]().

---

### Transform Pipeline
A modular pipeline orchestrating multiple transformation steps to optimize LLM context usage. It applies a staged optimization approach to processing request messages:

1. **Compression:** Uses specialized compressors to shrink various content types.
2. **Cache Alignment:** Adjusts message prefixes to maximize prefix cache hits at the LLM provider.
3. **Context Management:** Applies intelligent dropping or memory injection to respect context length limits.

- **Key Class:** `TransformPipeline` coordinates running transforms sequentially. [headroom/transforms/content_router.py:185-185]()
- **Extension Framework:** `PipelineExtensionManager` manages plugins/extensions that can hook into pipeline stages. [headroom/proxy/server.py:96-96]()
- **File References:** Orchestration integration at [headroom/proxy/server.py:185-185]().

---

### TOIN (Tool Intelligence Network)
A privacy-aware distributed learning system that improves compression decisions based on real-world usage patterns. TOIN stores *ToolSignatures* (cryptographically hashed structural fingerprints of tool outputs) and learns semantic patterns of JSON fields or non-JSON content to recommend better compression strategies.

- **Data Models:** 
  - `ToolSignature`: Structural hash describing fields and shape.
  - `FieldSemantics`: Learned types and importance of JSON fields during compression.
  - `CompressionHint`: Recommendations for compression tweaks.
- **Privacy:** All data is SHA256 hashed to avoid exposing sensitive information. [headroom/transforms/content_router.py:38-38]()
- **Integration:** Compression routines call TOIN APIs to record feedback and receive hints. [headroom/proxy/server.py:177-177]()
- **File References:** Implementation primarily in `headroom/telemetry/toin.py` [headroom/proxy/server.py:177-177]().

---

## Natural Language Space to Code Entity Space

The following diagrams map core natural language concepts to the exact code classes, modules, and functions that implement them, aiding deeper understanding of the system architecture and data flow.

### Diagram 1: Optimization Request Flow

This diagram tracks how an input message from a user or agent enters the proxy and flows through Headroom’s internal pipeline until it yields a compressed prompt ready for the LLM provider:

```mermaid
graph TD
    User["User/Agent Request"] --> Proxy["headroom.proxy.server.HeadroomProxy"]
    Proxy --> Pipeline["headroom.transforms.TransformPipeline"]

    subgraph "Transform Pipeline"
        Pipeline --> Router["headroom.transforms.ContentRouter"]
        Router --> Detector["headroom.transforms.content_detector.detect_content_type"]

        Router -- "JSON Array" --> SC["headroom.transforms.SmartCrusher"]
        Router -- "Source Code" --> CA["headroom.transforms.CodeAwareCompressor"]
        Router -- "Text / Logs" --> KC["headroom.transforms.KompressCompressor"]
    end

    SC --> RustCore["headroom._core.SmartCrusher (Rust)"]
    CA --> TS["tree-sitter (CodeAwareCompressor)"]
    KC --> KompressModel["ML-based Text Compressor (Kompress-base)"]

    Router --> Result["headroom.config.TransformResult"]
    Result --> Proxy
```

- **Flow Details:**
  - `HeadroomProxy` in the proxy server wraps incoming requests. [headroom/proxy/server.py:1-22]()
  - `TransformPipeline` sequences multiple transforms. [headroom/proxy/server.py:185-185]()
  - `ContentRouter` detects content type and dispatches to the appropriate compressor. [headroom/transforms/content_router.py:1-20]()
  - `SmartCrusher` compresses JSON arrays using statistical and structural analysis. [headroom/transforms/content_router.py:9-9]()
  - `CodeAwareCompressor` compresses source code preserving AST structures via `tree-sitter`. [headroom/transforms/content_router.py:180-181]()
  - `Kompress-v2-base` ML model compresses plain text and logs. [headroom/transforms/content_router.py:12-13]()

**Sources:** [headroom/proxy/server.py:1-200](), [headroom/transforms/content_router.py:1-48](), [README.md:58-85]().

---

### Diagram 2: Proxy Handler & Protocol Architecture

This diagram shows protocol-specific handlers within the proxy server, how they integrate with core proxy logic, and how compression mechanisms fit into the system:

```mermaid
graph LR
    subgraph "Protocol Handlers"
        OH["headroom.proxy.handlers.openai.OpenAIHandlerMixin"]
        AH["headroom.proxy.handlers.anthropic.AnthropicHandlerMixin"]
        GH["headroom.proxy.handlers.gemini.GeminiHandlerMixin"]
    end

    subgraph "Core Proxy Server"
        OH & AH & GH --> Server["headroom.proxy.server.FastAPI App"]
        Server --> Streaming["headroom.proxy.handlers.streaming.StreamingMixin"]
    end

    subgraph "Optimization Layer"
        Streaming --> Pipeline["headroom.transforms.TransformPipeline"]
        Pipeline --> CCR["headroom.ccr.CCRToolInjector"]
        CCR --> Cache["headroom.cache.compression_store.CompressionStore"]
    end

    subgraph "Observability & Rate Limiting"
        Server --> CostTracker["headroom.proxy.cost.CostTracker"]
        Server --> RateLimiter["headroom.proxy.rate_limiter.TokenBucketRateLimiter"]
        Server --> Metrics["headroom.proxy.prometheus_metrics.PrometheusMetrics"]
    end
```

- **Key Points:**
  - Handlers support OpenAI, Anthropic, Gemini API protocols. [headroom/proxy/server.py:97-108]()
  - `StreamingMixin` manages server-sent events and streaming LLM responses. [headroom/proxy/handlers/streaming.py:63-65]()
  - Compressed content flows through the transform pipeline and CCR for reversible compression. [headroom/proxy/server.py:69-78]()
  - `TokenBucketRateLimiter` and `CostTracker` enforce usage budgets. [headroom/proxy/server.py:161-162]()
  - `PrometheusMetrics` expose operational observability. [headroom/proxy/server.py:160-160]()

**Sources:** [headroom/proxy/server.py:65-180](), [headroom/proxy/handlers/openai.py:1-10](), [headroom/proxy/handlers/anthropic.py:1-10]().

---

## Technical Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--------- | :----------- |
| **SmartCrusher** | A Rust-backed compressor for JSON arrays that identifies trivial fields and removes redundancy/errors while preserving schema integrity. | [headroom/transforms/content_router.py:9-9]() |
| **ContentRouter** | Detects content type (code, JSON, plain text, logs, search results) and routes pieces to specialized compressors accordingly. | [headroom/transforms/content_router.py:1-20]() |
| **CacheAligner** | A transform that modifies message prefixes and inserts alignment tokens to maximize LLM provider prefix-cache hits. | [headroom/proxy/server.py:179-179]() |
| **RTK / Lean-CTX** | Context tools used to rewrite shell output or tool outputs to preserve important context for compression. | [headroom/cli/proxy.py:66-68]() |
| **Live Zone** | The mutable subset of conversation history (usually the latest user turn) where compression and memory injection are safely applied. | [headroom/proxy/helpers.py:214-222]() |
| **Semantic Cache** | A cache that stores and retrieves responses based on semantic similarity rather than exact text matching. | [headroom/proxy/server.py:164-164]() |
| **CCR Marker** | A visual/textual indicator (e.g., `⎹retrieval_hash⎸`) injected into compressed content to notify the LLM of hidden data. | [headroom/proxy/models.py:138-138]() |

---

## Domain Abbreviations

| Abbreviation | Expansion | Context/Usage |
|--------------|------------|--------------|
| **AST** | Abstract Syntax Tree | Used by `CodeAwareCompressor` to preserve source code structure. [headroom/transforms/content_router.py:8-8]() |
| **BM25** | Best Matching 25 | Ranking algorithm used for relevance scoring in retrieval and text crushing. [CHANGELOG.md:31-31]() |
| **CCR** | Compress-Cache-Retrieve | Reversible compression system. [headroom/proxy/server.py:69-75]() |
| **HNSW** | Hierarchical Navigable Small World | Algorithm for vector-based similarity search in memory. [README.md:109-109]() |
| **SSE** | Server Sent Events | Protocol for streaming LLM responses. [headroom/proxy/handlers/streaming.py:3-4]() |
| **TTL** | Time To Live | Expiry duration for cached entries. [headroom/proxy/models.py:80-80]() |
| **MPS** | Metal Performance Shaders | Apple-GPU offload for embedding models. [CHANGELOG.md:35-35]() |

---

# Summary

This glossary bridges the conceptual and implementation spaces of Headroom, helping new engineers orient themselves rapidly. By combining precise definitions with the exact file and class references, and carefully designed diagrams showing data flows, it should be straightforward to locate code responsible for key system functions and understand their relation to domain terms.

**Sources:**
- [headroom/proxy/server.py:1-200]()
- [headroom/transforms/content_router.py:1-185]()
- [headroom/proxy/handlers/anthropic.py:1-100]()
- [headroom/proxy/handlers/openai.py:1-100]()
- [headroom/proxy/models.py:1-180]()
- [README.md:1-110]()
- [CHANGELOG.md:1-50]()
- [headroom/cli/proxy.py:1-120]()