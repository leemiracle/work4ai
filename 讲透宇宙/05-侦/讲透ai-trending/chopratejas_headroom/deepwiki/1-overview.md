<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/docs/api-reference.mdx](docs/content/docs/api-reference.mdx)
- [docs/content/docs/ccr.mdx](docs/content/docs/ccr.mdx)
- [docs/content/docs/context-management.mdx](docs/content/docs/context-management.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/installation.mdx](docs/content/docs/installation.mdx)
- [docs/content/docs/memory.mdx](docs/content/docs/memory.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cache/__init__.py](headroom/cache/__init__.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/models/__init__.py](headroom/models/__init__.py)
- [headroom/providers/__init__.py](headroom/providers/__init__.py)
- [headroom/telemetry/beacon.py](headroom/telemetry/beacon.py)
- [headroom/transforms/__init__.py](headroom/transforms/__init__.py)
- [llms.txt](llms.txt)
- [pyproject.toml](pyproject.toml)
- [sql/create_proxy_telemetry_v2.sql](sql/create_proxy_telemetry_v2.sql)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_issue_746_tool_search.py](tests/test_issue_746_tool_search.py)
- [tests/test_openai_tool_search_deferral.py](tests/test_openai_tool_search_deferral.py)
- [uv.lock](uv.lock)

</details>



Headroom is a context optimization layer for LLM applications that reduces token usage by 50-90% through intelligent compression, caching, and context management. It operates as middleware between your application and LLM providers (OpenAI, Anthropic, Google, Bedrock, etc.), transforming message content to minimize tokens while preserving semantic meaning and ensuring reversible compression.

## Purpose and Scope

Every tool call, log line, DB read, RAG chunk, and file injected into a prompt contains significant boilerplate. Headroom strips this noise locally and losslessly.

**Core Value Proposition:**
- **Cost Reduction**: 50-90% token savings on real workloads [README.md:11-11](), [README.md:39-40]().
- **Zero Code Changes**: Works as a transparent proxy or drop-in wrapper for popular agents like Claude Code, Cursor, and Codex [README.md:49-50]().
- **Reversible Compression**: LLMs can retrieve original data via CCR (Compress-Cache-Retrieve) [README.md:55-55]().
- **Accuracy Preserving**: Designed for agentic workflows with zero accuracy loss [headroom/__init__.py:10-10]().
- **Output Token Reduction**: Trims ceremony, restated code, and deep "thinking" in model responses [README.md:54-54]().

Sources: [pyproject.toml:5-8](), [README.md:1-55](), [headroom/__init__.py:1-10]()

---

## System Architecture

Headroom consists of several layers ranging from user-facing integrations to high-performance Rust-backed compression engines.

### System Components and Code Entities
The following diagram bridges the high-level architecture to specific code entities within the repository.

```mermaid
graph TB
    subgraph "Entry Layer [Natural Language Space]"
        CLI["CLI: headroom.cli.main"]
        SDK["SDK: HeadroomClient"]
        Proxy["Proxy: headroom.proxy.server"]
        MCP["MCP Server: headroom_mcp"]
    end
    
    subgraph "Orchestration [Code Entity Space]"
        Pipeline["TransformPipeline<br/>headroom.transforms.pipeline.TransformPipeline"]
        Router["ContentRouter<br/>headroom.transforms.content_router.ContentRouter"]
    end
    
    subgraph "Compression Engines [Rust & Python]"
        SmartCrusher["SmartCrusher (Rust-backed)<br/>headroom.transforms.smart_crusher.SmartCrusher"]
        Kompress["Kompress (ML-based)<br/>headroom.transforms.kompress"]
        CodeAware["CodeAwareCompressor<br/>headroom.transforms.code_compressor.CodeAwareCompressor"]
        SearchCompressor["SearchCompressor<br/>headroom.transforms.search_compressor.SearchCompressor"]
        LogCompressor["LogCompressor<br/>headroom.transforms.log_compressor.LogCompressor"]
        ImageCompressor["ImageCompressor<br/>headroom.image.compressor.ImageCompressor"]
    end
    
    subgraph "Memory & Learning"
        CCRStore["CompressionCache<br/>headroom.cache.compression_cache.CompressionCache"]
        TOIN["ToolIntelligenceNetwork<br/>headroom.toin"]
        Memory["HierarchicalMemory<br/>headroom.memory.hierarchical.HierarchicalMemory"]
    end
    
    subgraph "Provider Layer"
        OpenAI["OpenAIProvider<br/>headroom.providers.openai.OpenAIProvider"]
        Anthropic["AnthropicProvider<br/>headroom.providers.anthropic.AnthropicProvider"]
        LiteLLM["LiteLLMProvider<br/>headroom.providers.litellm.LiteLLMProvider"]
        Google["GoogleProvider<br/>headroom.providers.google.GoogleProvider"]
    end
    
    CLI --> Pipeline
    SDK --> Pipeline
    Proxy --> Pipeline
    MCP --> Pipeline
    
    Pipeline --> Router
    Router --> SmartCrusher
    Router --> Kompress
    Router --> CodeAware
    Router --> SearchCompressor
    Router --> LogCompressor
    Router --> ImageCompressor
    
    SmartCrusher -.-> CCRStore
    SmartCrusher -.-> TOIN
    
    Pipeline --> OpenAI
    Pipeline --> Anthropic
    Pipeline --> LiteLLM
    Pipeline --> Google
    
    Memory -- manages --> CCRStore
    Memory -- manages --> TOIN
```

Sources: [headroom/__init__.py:126-191](), [headroom/transforms/__init__.py:72-119](), [headroom/providers/__init__.py:45-68](), [README.md:64-73](), [pyproject.toml:66-79]()

---

## Integration Modes

Headroom supports multiple integration modes to fit different developer workflows:

| Mode | Implementation | Best For |
| :--- | :--- | :--- |
| **Transparent Proxy** | `headroom proxy` | Existing CLI tools (Claude Code, Aider, Cursor) [README.md:49-49]() |
| **Direct SDK** | `HeadroomClient` | Custom Python/TS applications [headroom/__init__.py:18-30]() |
| **One-Function API** | `headroom.compress.compress` | Stateless, low-config compression [headroom/compress.py:162-201]() |
| **Framework Wrappers** | `HeadroomAgnoModel` | Agno agentic workflows [pyproject.toml:109-109]() |
| **MCP Server** | `headroom_mcp` | MCP-compatible clients like Cursor or Claude [README.md:51-51]() |
| **Agent Wrap** | `headroom wrap <agent>` | One-command wrapping for specific agents [README.md:50-50]() |

### Proxy Data Flow
When running as a proxy, Headroom intercepts LLM requests, applies the `TransformPipeline`, and forwards optimized payloads to the provider.

```mermaid
sequenceDiagram
    participant Agent as "Agent (e.g. Claude Code)"
    participant Proxy as "headroom.proxy.server"
    participant Pipeline as "TransformPipeline"
    participant LLM as "LLM Provider (Anthropic/OpenAI)"

    Agent->>Proxy: POST /v1/chat/completions (Full Context)
    Proxy->>Pipeline: apply(messages)
    Pipeline->>Pipeline: Route & Compress
    Pipeline-->>Proxy: Optimized Messages
    Proxy->>LLM: POST /v1/chat/completions (Compressed)
    LLM-->>Proxy: Response
    Proxy-->>Agent: Response
```

Sources: [README.md:49-51](), [headroom/__init__.py:128-128](), [headroom/compress.py:162-201]()

---

## The Transform Pipeline

The `TransformPipeline` is the central orchestration engine. It executes transforms in a specific, deterministic order to maximize both compression and cache stability.

1.  **CacheAligner**: Normalizes prefixes (e.g., dates, UUIDs) in messages to maximize provider-level cache hits [headroom/__init__.py:127-127]().
2.  **ContentRouter**: Analyzes message content (JSON, Code, Logs, Text, Images) and routes each segment to the most efficient compressor [README.md:79-79]().
3.  **Specialized Compressors**:
    *   **SmartCrusher**: A Rust-backed engine that uses statistical analysis to compress JSON arrays while preserving errors and anomalies [headroom/__init__.py:126-126]().
    *   **Kompress**: An ML-based text compressor (ModernBERT) fine-tuned for agentic traces [README.md:70-70](), [pyproject.toml:98-109]().
    *   **CodeAwareCompressor**: Uses AST-aware slicing via `tree-sitter` to shrink source code [pyproject.toml:94-97](), [headroom/transforms/__init__.py:103-105]().
    *   **ImageCompressor**: Optimizes image tokens using ML-based routing and OCR [pyproject.toml:149-163]().
4.  **Intelligent Context Management**: Enforces token limits and rolling window management for long conversations [headroom/__init__.py:9-9]().

Sources: [headroom/__init__.py:126-128](), [README.md:79-82](), [pyproject.toml:48-62](), [headroom/transforms/__init__.py:72-119]()

---

## CCR: Compress-Cache-Retrieve

Compression in Headroom is not just "deletion." The **CCR (Compress-Cache-Retrieve)** system ensures that if an LLM needs the original, uncompressed data, it can retrieve it.

*   **CompressionCache**: A local cache that stores original content for retrieval [headroom/cache/__init__.py:90-90]().
*   **Retrieval Markers**: Headroom injects a tool definition (`headroom_retrieve`) into the system prompt, allowing the model to call back for original bytes [README.md:55-55]().
*   **Reversibility**: Originals are cached locally so the model can ask for them whenever needed [README.md:82-82]().

Sources: [README.md:55-55](), [README.md:82-82](), [headroom/cache/__init__.py:90-90]()

---

## Performance & Observability

Headroom is designed for high-performance agentic workflows:
*   **Latency**: Core compression adds minimal overhead to the request path [README.md:11-11]().
*   **Local-First**: Execution happens locally; your data stays on your machine [README.md:65-65]().
*   **Telemetry**: Headroom collects only local, aggregate telemetry (tokens saved, ratios) for the `/stats` endpoint. **Nothing is sent to Headroom Labs** unless explicitly configured via OTel [headroom/telemetry/beacon.py:1-12]().
*   **Dashboard**: A live savings dashboard is available to monitor performance when the proxy is running [README.md:102-102]().

Sources: [README.md:11-11](), [headroom/telemetry/beacon.py:1-12](), [README.md:102-102]()

---

