<!-- source: DeepWiki mcp.deepwiki.com · repo headroomlabs-ai/headroom · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [.release-please-manifest.json](.release-please-manifest.json)
- [.releasemetadata](.releasemetadata)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/content/docs/proxy.mdx](docs/content/docs/proxy.mdx)
- [headroom/__init__.py](headroom/__init__.py)
- [headroom/cli/proxy.py](headroom/cli/proxy.py)
- [headroom/compress.py](headroom/compress.py)
- [headroom/config.py](headroom/config.py)
- [headroom/proxy/handlers/anthropic.py](headroom/proxy/handlers/anthropic.py)
- [headroom/proxy/handlers/gemini.py](headroom/proxy/handlers/gemini.py)
- [headroom/proxy/handlers/openai.py](headroom/proxy/handlers/openai.py)
- [headroom/proxy/handlers/streaming.py](headroom/proxy/handlers/streaming.py)
- [headroom/proxy/helpers.py](headroom/proxy/helpers.py)
- [headroom/proxy/models.py](headroom/proxy/models.py)
- [headroom/proxy/server.py](headroom/proxy/server.py)
- [headroom/transforms/content_detector.py](headroom/transforms/content_detector.py)
- [headroom/transforms/content_router.py](headroom/transforms/content_router.py)
- [headroom/transforms/pipeline.py](headroom/transforms/pipeline.py)
- [plugins/headroom-agent-hooks/.claude-plugin/plugin.json](plugins/headroom-agent-hooks/.claude-plugin/plugin.json)
- [plugins/headroom-agent-hooks/.github/plugin/plugin.json](plugins/headroom-agent-hooks/.github/plugin/plugin.json)
- [plugins/openclaw/package.json](plugins/openclaw/package.json)
- [plugins/opencode/package.json](plugins/opencode/package.json)
- [pyproject.toml](pyproject.toml)
- [sdk/typescript/package.json](sdk/typescript/package.json)
- [server.json](server.json)
- [tests/test_anthropic_pre_upstream_backpressure.py](tests/test_anthropic_pre_upstream_backpressure.py)
- [tests/test_cli_proxy_env.py](tests/test_cli_proxy_env.py)
- [tests/test_compress_api.py](tests/test_compress_api.py)
- [tests/test_compression_safety_rails.py](tests/test_compression_safety_rails.py)
- [tests/test_content_router_exclude_tools.py](tests/test_content_router_exclude_tools.py)
- [tests/test_gemini_ccr_continuation_usage.py](tests/test_gemini_ccr_continuation_usage.py)
- [tests/test_proxy/test_gemini_savings_profile.py](tests/test_proxy/test_gemini_savings_profile.py)
- [tests/test_transforms/test_content_router.py](tests/test_transforms/test_content_router.py)
- [tests/test_transforms_content_detection.py](tests/test_transforms_content_detection.py)
- [tests/test_transforms_content_router.py](tests/test_transforms_content_router.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout Headroom. It serves as a technical reference for engineers to understand the mapping between conceptual optimization strategies and their implementation in the code.

## Core Optimization Concepts

### Live Zone
The "Live Zone" refers to the suffix of an LLM conversation—typically the latest user message and recent tool outputs—that has not yet been "frozen" into the provider's prefix cache [headroom/proxy/server.py:7-7](). In the current architecture, compression is primarily targeted at the Live Zone to avoid "cache bleeding" (invalidating the provider's KV cache by changing historical bytes) [headroom/proxy/handlers/anthropic.py:20-22]().

### Frozen Prefix
The stable, leading portion of a conversation history. Headroom's `CacheAligner` ensures that this prefix remains byte-faithful to maximize the hit rate of provider-side features like Anthropic's Prompt Caching or OpenAI's prefix caching [headroom/proxy/server.py:184-184]().

### CCR (Compress-Cache-Retrieve)
A reversible compression architecture. Instead of just deleting data, Headroom replaces large content (like tool outputs) with a short unique hash (a CCR marker). The original content is stored in a `CompressionStore` [headroom/proxy/server.py:71-72](). If the LLM needs the full data, it can call the `headroom_retrieve` tool, which is automatically injected into the request [headroom/proxy/server.py:72-76]().

### SmartCrusher
The primary algorithm for compressing structured JSON arrays. It uses relevance scoring to keep "interesting" items (errors, matches, unique entries) while aggressively sub-sampling repetitive or low-signal data [headroom/transforms/content_router.py:9-9](). It is implemented in both Python [headroom/transforms/content_router.py:9-9]() and high-performance Rust in `headroom-core`.

### Kompress
An ML-based compressor used for prose and plain text. It identifies and retains high-information tokens while removing redundant ones [headroom/transforms/content_router.py:12-13](). The model is auto-downloaded from HuggingFace (`chopratejas/kompress-v2-base`) on first use.

Sources: [headroom/proxy/server.py:7-184](), [headroom/proxy/handlers/anthropic.py:20-22](), [headroom/transforms/content_router.py:9-13]()

## System Architecture Mapping

The following diagram bridges the gap between natural language concepts and the specific classes/functions in the codebase.

**Diagram 1: Request Transformation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IncomingLLMRequest"]
        B["OptimizationDecision"]
        C["CompressionPipeline"]
    end

    subgraph "CodeEntitySpace"
        A --> R["headroom.proxy.server"]
        R --> D["headroom.proxy.compression_decision.CompressionDecision"]
        D --> P["headroom.pipeline.TransformPipeline.apply()"]
        P --> CR["headroom.transforms.content_router.ContentRouter"]
        CR --> SC["headroom.transforms.content_router.CompressorRegistry"]
        CR --> K["headroom.transforms.kompress_compressor.KompressCompressor"]
    end
```
Sources: [headroom/proxy/server.py:1-22](), [headroom/transforms/content_router.py:74-80]()

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **AuthMode** | Classification of client credentials (PAYG, OAuth, Subscription). | [headroom/proxy/handlers/openai.py:103-107]() |
| **CacheAligner** | Ensures message blocks are ordered and formatted to match provider cache boundaries. | [headroom/proxy/server.py:184-184]() |
| **ContentRouter** | Multi-stage detector (Magika, Regex) that selects the best compressor for a block. | [headroom/transforms/content_router.py:1-33]() |
| **RTK** | Rust Token Killer: A tool for rewriting CLI output before it reaches the agent. | [headroom/cli/proxy.py:67-70]() |
| **TOIN** | Token Optimization Information Network: Telemetry for tracking compression efficacy. | [headroom/__init__.py:1-12]() |
| **Byte-Faithful** | The invariant that Headroom will not change a single byte of "frozen" content. | [headroom/proxy/handlers/anthropic.py:19-20]() |
| **RequestLog** | A dataclass representing the complete log of a single request, including tokens, latency, and transforms applied. | [headroom/proxy/server.py:180-185]() |
| **CacheEntry** | A dataclass representing a cached response entry, including body, headers, creation time, and TTL. | [headroom/proxy/server.py:185-188]() |
| **ProxyConfig** | A dataclass holding the entire configuration for the Headroom proxy server. | [headroom/proxy/models.py:158-160]() |

Sources: [headroom/proxy/handlers/openai.py:103-107](), [headroom/transforms/content_router.py:1-33](), [headroom/cli/proxy.py:67-70](), [headroom/__init__.py:1-12](), [headroom/proxy/server.py:180-188]()

## Data Flow: Proxy to Provider

This diagram illustrates how a request moves through the proxy's internal handlers to the upstream AI providers, bridging natural language requests to specific route registration and handler entities.

**Diagram 2: Provider Routing & Passthrough**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Req["UserLLMRequest"]
    end

    subgraph "CodeEntitySpace"
        Req --> App["headroom.proxy.server.FastAPI"]
        App --> Router["headroom.providers.proxy_routes.register_provider_routes()"]
        Router --> Anthropic["headroom.proxy.handlers.anthropic"]
        Router --> OpenAI["headroom.proxy.handlers.openai"]
        Router --> Gemini["headroom.proxy.handlers.gemini"]
    end

    Anthropic --> UpstreamAnthropic["AnthropicMessagesAPI"]
    OpenAI --> UpstreamOpenAI["OpenAICompletionAPI"]
    Gemini --> UpstreamGemini["GeminiAPI"]
```
Sources: [headroom/proxy/server.py:100-119](), [headroom/proxy/handlers/anthropic.py:1-4](), [headroom/proxy/handlers/openai.py:1-4]()

## Implementation Details

### Proxy Modes
Headroom operates in two primary modes via the `--mode` flag [headroom/cli/proxy.py:23-24]():
1. **Token Mode (`token`)**: Prioritizes maximum compression, even if it means rewriting parts of the history that might have been cached [headroom/proxy/modes.py:52]().
2. **Cache Mode (`cache`)**: Prioritizes prefix stability. It freezes prior turns to maximize the provider's KV cache hit rate, only compressing the "Live Zone" [headroom/proxy/modes.py:52]().

These are distinct from the SDK modes (`audit`, `optimize`, `simulate`) which apply to `HeadroomClient` usage [headroom/__init__.py:18-22]().

### Project Scoping
To prevent cross-project "leaks" (e.g., seeing code from Project A while working on Project B), Headroom uses project context resolvers. It resolves workspace keys based on headers (`x-headroom-project-id`), the current working directory, or system prompt hints [headroom/proxy/project_context.py:90]().

### Savings Tracking
Headroom persists cumulative savings and session statistics to local storage via the `SavingsTracker` [headroom/proxy/server.py:184-184](). This includes per-provider and per-model attribution [headroom/proxy/cost.py:130-135](), allowing the web dashboard and CLI analytics to display historical performance [headroom/proxy/server.py:88-88]().

Sources: [headroom/cli/proxy.py:23-24](), [headroom/proxy/modes.py:52](), [headroom/__init__.py:18-22](), [headroom/proxy/project_context.py:90](), [headroom/proxy/server.py:88-184](), [headroom/proxy/cost.py:130-135]()