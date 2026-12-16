<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · page 10 ML and AI Components · fetched 2026-11-19 -->

# ML and AI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [hindsight-api-slim/hindsight_api/config.py](hindsight-api-slim/hindsight_api/config.py)
- [hindsight-api-slim/hindsight_api/engine/cross_encoder.py](hindsight-api-slim/hindsight_api/engine/cross_encoder.py)
- [hindsight-api-slim/hindsight_api/engine/embeddings.py](hindsight-api-slim/hindsight_api/engine/embeddings.py)
- [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py](hindsight-api-slim/hindsight_api/engine/llm_wrapper.py)
- [hindsight-api-slim/hindsight_api/engine/providers/litellm_llm.py](hindsight-api-slim/hindsight_api/engine/providers/litellm_llm.py)
- [hindsight-api-slim/hindsight_api/engine/providers/openai_compatible_llm.py](hindsight-api-slim/hindsight_api/engine/providers/openai_compatible_llm.py)
- [hindsight-api-slim/tests/test_llm_strict_schema.py](hindsight-api-slim/tests/test_llm_strict_schema.py)
- [hindsight-api-slim/tests/test_local_cross_encoder.py](hindsight-api-slim/tests/test_local_cross_encoder.py)
- [hindsight-api-slim/tests/test_openai_compatible_response_hardening.py](hindsight-api-slim/tests/test_openai_compatible_response_hardening.py)
- [hindsight-api-slim/tests/test_per_operation_llm_config.py](hindsight-api-slim/tests/test_per_operation_llm_config.py)
- [hindsight-docs/docs/developer/configuration.mdx](hindsight-docs/docs/developer/configuration.mdx)
- [hindsight-docs/docs/developer/models.mdx](hindsight-docs/docs/developer/models.mdx)
- [hindsight-docs/src/data/llmProviders.json](hindsight-docs/src/data/llmProviders.json)
- [hindsight-embed/hindsight_embed/env.example](hindsight-embed/hindsight_embed/env.example)
- [hindsight-system-tests/tests/test_77_onnx_reranker.py](hindsight-system-tests/tests/test_77_onnx_reranker.py)
- [skills/hindsight-docs/references/developer/configuration.md](skills/hindsight-docs/references/developer/configuration.md)
- [skills/hindsight-docs/references/developer/models.md](skills/hindsight-docs/references/developer/models.md)
- [skills/hindsight-docs/references/faq.md](skills/hindsight-docs/references/faq.md)

</details>



## Purpose and Scope

This page provides a high-level overview of Hindsight’s ML/AI architecture. Hindsight decouples model roles so that reasoning, vectorization, and ranking can be configured and evolved independently: LLMs handle fact extraction and answer synthesis, embedding models produce vectors for semantic search, and cross-encoders score query–document pairs to refine candidate ranking [skills/hindsight-docs/references/developer/models.md:4-18](). 

For deep technical details, configuration nuances, and provider-specific capabilities, refer to the child pages:
- [LLM Configuration and Wrapper](#10.1) — Document `llm_wrapper` and `multi_llm`: global vs per-operation settings, `CrossLoopSemaphore`, `parse_llm_json` repair, strict schema enforcement, cache affinity, timeouts, retries, failover routing.
- [LLM Provider Adapters](#10.2) — Document provider adapters: OpenAI compatible and Responses, Anthropic, Gemini/Vertex, LiteLLM, xAI OAuth, Codex, Claude Code, Cursor, llama.cpp; headers, batch APIs, prompt caching, tool use, reasoning tokens, error hardening.
- [Embedding Models](#10.3) — Document embedding providers, dimension auto-detection, batching/coalescing, retry logic, max input tokens, migration implications.
- [Cross-Encoder Rerankers](#10.4) — Document reranker providers, score normalization, candidate caps, and local device/memory handling.
- [Provider Configuration Matrix](#10.5) — Comprehensive matrix of provider options: supported operations, latency, cost, local vs cloud trade-offs, dev vs production recommendations.

Sources: [skills/hindsight-docs/references/developer/models.md:4-18]()

---

## Architecture Overview

Hindsight routes memory operations to specific model interfaces managed by the engine layer. The system uses abstract interfaces such as `LLMInterface`, `Embeddings`, and `CrossEncoderModel` to abstract underlying infrastructure providers [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py:37-45](), [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-194](), [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-160]().

Title: Memory operations mapped to ML components
```mermaid
graph LR
    RETAIN["retain: fact extraction"] --> LLM["LLMInterface"]
    REFLECT["reflect: reasoning and synthesis"] --> LLM
    CONSOLIDATION["consolidation work"] --> LLM
    RECALL["recall: semantic retrieval"] --> EMBEDDINGS["Embeddings.encode"]
    RECALL --> RERANK["CrossEncoderModel: predict"]
```
Sources: [skills/hindsight-docs/references/developer/models.md:8-18](), [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-194](), [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-160]()

Title: Natural language space bridged to code entity space (Operations)
```mermaid
flowchart LR
    NL_EXTRACT["NaturalLanguage: extract facts"] --> RETAIN_OP["retain()"]
    NL_SYNTH["NaturalLanguage: synthesize answers"] --> REFLECT_OP["reflect()"]
    NL_VEC["NaturalLanguage: vectorize text"] --> EMB_CLASS["Embeddings"]
    NL_RANK["NaturalLanguage: score pairs"] --> CE_CLASS["CrossEncoderModel"]
    RETAIN_OP --> LLM_WRAP["llm_wrapper.py"]
    REFLECT_OP --> LLM_WRAP
    EMB_CLASS --> ENCODE_FN["embeddings.py:encode"]
    CE_CLASS --> PREDICT_FN["cross_encoder.py:predict"]
```
Sources: [skills/hindsight-docs/references/developer/models.md:8-18](), [hindsight-api-slim/hindsight_api/engine/embeddings.py:184-194](), [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-170]()

Title: Natural language space bridged to code entity space (Components)
```mermaid
flowchart LR
    NL_FACT["NaturalLanguage: FactExtraction"] --> CODE_RETAIN["hindsight_api/engine/llm_wrapper.py"]
    NL_EMBED["NaturalLanguage: VectorSearch"] --> CODE_EMB["hindsight_api/engine/embeddings.py"]
    CODE_RETAIN --> FN_PARSE["parse_llm_json"]
    CODE_EMB --> FN_ENCODE["Embeddings.encode"]
```
Sources: [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py:1-50](), [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-194]()

---

## LLM Providers and Configuration

LLMs drive fact extraction, entity resolution, mental-model consolidation, and answer generation [skills/hindsight-docs/references/developer/models.md:16-18](). Hindsight supports a wide array of adapters via `llm_wrapper` and `MultiLLMProvider`, handling fallback routing, caching affinity, retry budgets, and strict JSON schema enforcement [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py:37-71](). 

Concurrency is managed globally and per-operation using `CrossLoopSemaphore` instances, ensuring background tasks like mental-model refreshes do not starve interactive user streams [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py:61-105](). For complete adapter documentation and wrapper details, see [LLM Configuration and Wrapper](#10.1) and [LLM Provider Adapters](#10.2).

Title: LLM configuration and wrapper flow
```mermaid
flowchart TD
    CONFIG["HINDSIGHT_API_LLM_*"] --> WRAPPER["llm_wrapper"]
    OP_CONFIG["HINDSIGHT_API_RETAIN_LLM_* / REFLECT_LLM_*"] --> WRAPPER
    WRAPPER --> SEMAPHORE["CrossLoopSemaphore"]
    SEMAPHORE --> PARSE["parse_llm_json"]
```
Sources: [hindsight-api-slim/hindsight_api/config.py:152-170](), [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py:61-105]()

---

## Embedding Models

Embedding providers transform text into dense vectors for semantic similarity searches [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-159](). The `Embeddings` base class auto-detects model dimensions at initialization to align the underlying database schema constraints [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-159](). 

Default configurations utilize local sentence-transformer models (e.g., `BAAI/bge-small-en-v1.5`), while remote options such as OpenAI, Cohere, TEI, and Gemini are fully supported [skills/hindsight-docs/references/developer/models.md:8-12](). For batching, coalescing, and migration guidelines, see [Embedding Models](#10.3).

Sources: [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-159](), [skills/hindsight-docs/references/developer/models.md:8-12]()

---

## Cross-Encoder Rerankers

Cross-encoders evaluate query–document relevance pairs to re-order search candidates [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-154](). Exposed through the `CrossEncoderModel` interface, rerankers handle candidate caps, device memory management, and fallback execution [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-171](). 

For score normalization rules, candidate thresholding, and device execution limits, see [Cross-Encoder Rerankers](#10.4).

Sources: [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-171](), [skills/hindsight-docs/references/developer/models.md:8-15]()

---

## Provider Configuration Matrix

Hindsight relies on discrete model integrations. The configuration matrix outlines trade-offs between local and cloud execution, cost profiles, and latency characteristics across operations [skills/hindsight-docs/references/developer/models.md:20-61]().

Title: Provider routing and module mappings
```mermaid
flowchart LR
    OPENAI_PROV["openai"] --> OAI_MOD["openai_compatible_llm.py"]
    LITELLM_PROV["litellm"] --> LT_MOD["litellm_llm.py: LiteLLMLLM"]
    OAI_MOD --> WRAPPER_MOD["llm_wrapper.py"]
    LOCAL_EMB["local embedding"] --> EMB_MOD["embeddings.py: Embeddings"]
    LOCAL_CE["reranker"] --> CE_MOD["cross_encoder.py: CrossEncoderModel"]
```
Sources: [hindsight-api-slim/hindsight_api/engine/providers/openai_compatible_llm.py:1-20](), [hindsight-api-slim/hindsight_api/engine/providers/litellm_llm.py:1-12](), [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py:1-3](), [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-194](), [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-175]()

| Component | Primary Role | Configuration Reference |
|---|---|---|
| LLM | Fact extraction, reasoning, synthesis | Global/per-operation settings; see [LLM Configuration and Wrapper](#10.1) |
| Embeddings | Vector generation for semantic search | Provider abstraction with dim-detection; see [Embedding Models](#10.3) |
| Cross-Encoder | Candidate scoring and reranking | Query-document pair scoring; see [Cross-Encoder Rerankers](#10.4) |

Sources: [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py:59-105](), [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-194](), [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-175]()

---

## Further Reading

- [LLM Configuration and Wrapper](#10.1) — Concurrency controls, parsing, and multi-LLM strategies.
- [LLM Provider Adapters](#10.2) — Provider-specific headers, prompt caching, and tool use.
- [Embedding Models](#10.3) — Dimension detection, batching, and migration behavior.
- [Cross-Encoder Rerankers](#10.4) — Score normalization and local device limits.
- [Provider Configuration Matrix](#10.5) — Comprehensive comparison of latency, cost, and deployments.

Sources: [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py:59-105](), [hindsight-api-slim/hindsight_api/engine/embeddings.py:153-194](), [hindsight-api-slim/hindsight_api/engine/cross_encoder.py:148-175]()

---

