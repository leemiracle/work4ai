<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [hindsight-api-slim/hindsight_api/api/http.py](hindsight-api-slim/hindsight_api/api/http.py)
- [hindsight-api-slim/hindsight_api/config.py](hindsight-api-slim/hindsight_api/config.py)
- [hindsight-api-slim/hindsight_api/engine/cross_encoder.py](hindsight-api-slim/hindsight_api/engine/cross_encoder.py)
- [hindsight-api-slim/hindsight_api/engine/embeddings.py](hindsight-api-slim/hindsight_api/engine/embeddings.py)
- [hindsight-api-slim/hindsight_api/engine/interface.py](hindsight-api-slim/hindsight_api/engine/interface.py)
- [hindsight-api-slim/hindsight_api/engine/llm_wrapper.py](hindsight-api-slim/hindsight_api/engine/llm_wrapper.py)
- [hindsight-api-slim/hindsight_api/engine/memories/base.py](hindsight-api-slim/hindsight_api/engine/memories/base.py)
- [hindsight-api-slim/hindsight_api/engine/memories/pg/documents.py](hindsight-api-slim/hindsight_api/engine/memories/pg/documents.py)
- [hindsight-api-slim/hindsight_api/engine/memories/postgres.py](hindsight-api-slim/hindsight_api/engine/memories/postgres.py)
- [hindsight-api-slim/hindsight_api/engine/memory_engine.py](hindsight-api-slim/hindsight_api/engine/memory_engine.py)
- [hindsight-api-slim/hindsight_api/engine/providers/litellm_llm.py](hindsight-api-slim/hindsight_api/engine/providers/litellm_llm.py)
- [hindsight-api-slim/hindsight_api/engine/providers/openai_compatible_llm.py](hindsight-api-slim/hindsight_api/engine/providers/openai_compatible_llm.py)
- [hindsight-api-slim/hindsight_api/engine/retain/orchestrator.py](hindsight-api-slim/hindsight_api/engine/retain/orchestrator.py)
- [hindsight-api-slim/hindsight_api/engine/transfer/__init__.py](hindsight-api-slim/hindsight_api/engine/transfer/__init__.py)
- [hindsight-api-slim/hindsight_api/engine/transfer/export.py](hindsight-api-slim/hindsight_api/engine/transfer/export.py)
- [hindsight-api-slim/hindsight_api/engine/transfer/importer.py](hindsight-api-slim/hindsight_api/engine/transfer/importer.py)
- [hindsight-api-slim/hindsight_api/engine/transfer/schema.py](hindsight-api-slim/hindsight_api/engine/transfer/schema.py)
- [hindsight-api-slim/tests/test_admin_bank_transfer.py](hindsight-api-slim/tests/test_admin_bank_transfer.py)
- [hindsight-api-slim/tests/test_document_tags_partial_patch.py](hindsight-api-slim/tests/test_document_tags_partial_patch.py)
- [hindsight-api-slim/tests/test_document_transfer.py](hindsight-api-slim/tests/test_document_transfer.py)
- [hindsight-api-slim/tests/test_llm_strict_schema.py](hindsight-api-slim/tests/test_llm_strict_schema.py)
- [hindsight-api-slim/tests/test_local_cross_encoder.py](hindsight-api-slim/tests/test_local_cross_encoder.py)
- [hindsight-api-slim/tests/test_memories_extension.py](hindsight-api-slim/tests/test_memories_extension.py)
- [hindsight-api-slim/tests/test_openai_compatible_response_hardening.py](hindsight-api-slim/tests/test_openai_compatible_response_hardening.py)
- [hindsight-api-slim/tests/test_per_operation_llm_config.py](hindsight-api-slim/tests/test_per_operation_llm_config.py)
- [hindsight-api-slim/tests/test_retain_document_tag_reads.py](hindsight-api-slim/tests/test_retain_document_tag_reads.py)
- [hindsight-api-slim/tests/test_tag_scope.py](hindsight-api-slim/tests/test_tag_scope.py)
- [hindsight-cli/src/api.rs](hindsight-cli/src/api.rs)
- [hindsight-cli/src/commands/memory.rs](hindsight-cli/src/commands/memory.rs)
- [hindsight-cli/src/main.rs](hindsight-cli/src/main.rs)
- [hindsight-clients/go/api/openapi.yaml](hindsight-clients/go/api/openapi.yaml)
- [hindsight-clients/python/.openapi-generator/FILES](hindsight-clients/python/.openapi-generator/FILES)
- [hindsight-clients/python/hindsight_client/hindsight_client.py](hindsight-clients/python/hindsight_client/hindsight_client.py)
- [hindsight-clients/python/hindsight_client_api/__init__.py](hindsight-clients/python/hindsight_client_api/__init__.py)
- [hindsight-clients/python/hindsight_client_api/models/__init__.py](hindsight-clients/python/hindsight_client_api/models/__init__.py)
- [hindsight-clients/rust/src/lib.rs](hindsight-clients/rust/src/lib.rs)
- [hindsight-clients/typescript/generated/sdk.gen.ts](hindsight-clients/typescript/generated/sdk.gen.ts)
- [hindsight-clients/typescript/generated/types.gen.ts](hindsight-clients/typescript/generated/types.gen.ts)
- [hindsight-clients/typescript/src/index.ts](hindsight-clients/typescript/src/index.ts)
- [hindsight-control-plane/src/lib/api.ts](hindsight-control-plane/src/lib/api.ts)
- [hindsight-docs/docs/developer/configuration.mdx](hindsight-docs/docs/developer/configuration.mdx)
- [hindsight-docs/docs/developer/models.mdx](hindsight-docs/docs/developer/models.mdx)
- [hindsight-docs/src/data/llmProviders.json](hindsight-docs/src/data/llmProviders.json)
- [hindsight-docs/static/openapi.json](hindsight-docs/static/openapi.json)
- [hindsight-embed/hindsight_embed/env.example](hindsight-embed/hindsight_embed/env.example)
- [hindsight-system-tests/tests/test_77_onnx_reranker.py](hindsight-system-tests/tests/test_77_onnx_reranker.py)
- [skills/hindsight-docs/references/developer/configuration.md](skills/hindsight-docs/references/developer/configuration.md)
- [skills/hindsight-docs/references/developer/models.md](skills/hindsight-docs/references/developer/models.md)
- [skills/hindsight-docs/references/faq.md](skills/hindsight-docs/references/faq.md)
- [skills/hindsight-docs/references/openapi.json](skills/hindsight-docs/references/openapi.json)

</details>



This wiki page defines codebase-specific terms, jargon, and abbreviations used throughout the Hindsight repository. It serves as a technical reference bridging high-level biomimetic memory concepts with their corresponding classes, functions, and database schemas in the codebase.

---

## Core Operations

### Retain

The ingestion pipeline responsible for absorbing unstructured text or files into a Memory Bank. This involves input parsing, chunking, LLM-based fact extraction, entity resolution, embedding generation, and persistent storage using either append or delta modes.

- **Implementation**: Orchestrated primarily by `MemoryEngine.retain` in `hindsight_api.engine.memory_engine`, coordinating extraction, entity resolution, and database writes [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-213]().
- **Delta Retain**: An incremental retain mode that processes only new or modified document slices to optimize update latency.
- **Degenerate Fact**: Empty or malformed extracted facts that are filtered out during extraction validation.
- **Append Monotonicity**: Ensuring appended records maintain strict logical ordering without backward mutation.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-213]()

### Recall

The retrieval subsystem that queries stored memory units and observations using a multi-strategy approach (`TEMPR`) combining semantic vectors, BM25 text search, graph traversal, and temporal filters.

- **Implementation**: Executed via `MemoryEngine.recall`, which applies query budgeting, filtering, and scoring algorithms to return ranked memories and entities [hindsight-api-slim/hindsight_api/engine/memory_engine.py:120-190]().

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:120-190]()

### Reflect

An autonomous multi-step reasoning loop that leverages recall, mental models, directives, and bank disposition traits to synthesize structured responses or execute complex agentic workflows.

- **Implementation**: Driven by reflection routines and agent runners in the engine layer, utilizing modular tools like recall, mental model search, and observation lookups [hindsight-api-slim/hindsight_api/engine/memory_engine.py:185-210]().

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:185-210]()

---

## Memory Concepts and Fact Types

### Memory Bank

A logical isolation boundary containing stored memories, configuration overrides, missions, dispositions, and entity registries.

- **Implementation**: Represented as rows in the database, managed via `MemoryEngine` bank utilities supporting cloning, aliasing, and stats caching [hindsight-api-slim/hindsight_api/engine/memory_engine.py:95-116]().

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:95-116]()

### Fact Types

Memories stored in Hindsight are categorized into distinct fact types:
- **World Facts**: General, objective knowledge extracted from inputs.
- **Experience Facts**: Episodic, event-bound memories tied to specific occurrences.
- **Observations**: Higher-level synthesized insights produced by background consolidation.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:45-50]()

### Observation

Synthetic memory entries synthesized by the background consolidation loop by merging, clustering, and deduplicating related facts over time.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:45-50]()

### Mental Model / Knowledge Page

A cached reflection representing a structured, continuously updated knowledge synthesis of specific domains or entities within a bank.

- **Implementation**: Stored in database tables, refreshed automatically or via explicit calls using the reflect pipeline [hindsight-api-slim/hindsight_api/engine/memory_engine.py:190-196]().

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:190-196]()

### Disposition

A set of numeric personality traits (such as skepticism, literalism, and empathy) configured per bank that steer prompt assembly, memory weighting, and reasoning style during reflect operations.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:100-115]()

### Mission

A natural language specification defining a bank's core purpose or a consolidation task's objective, steering both extraction and reflection prompts.

Sources: [skills/hindsight-docs/references/developer/models.md]()

### Curation State

Metadata tracking the validation, active status, and invalidation lifecycle of memories and observations.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-50]()

---

## Retrieval and Storage Jargon

### TEMPR

The composite multi-strategy retrieval architecture acronym:
- **T**emporal: Window filtering by occurrence time.
- **E**ntity: Graph traversal via entity links and spreading activation.
- **M**eaning: Semantic vector similarity search via `pgvector` / `DiskANN`.
- **P**roximity: Spatiotemporal and contextual closeness weighting.
- **R**ank: Fusion of scoring streams using Reciprocal Rank Fusion (`RRF`).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:4-10]()

### RRF (Reciprocal Rank Fusion)

A rank-aggregation algorithm that combines ordered lists from multiple retrieval arms into a single unified relevance score without requiring raw score normalization.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:130-140]()

### HNSW & DiskANN

- **HNSW**: Hierarchical Navigable Small World, an in-memory Approximate Nearest Neighbor index provided by `pgvector`.
- **DiskANN**: Disk-based vector index accessed through `pgvectorscale` for scaling to large vector volumes.

Sources: [skills/hindsight-docs/references/developer/configuration.md:1-50]()

### pg0

An embedded PostgreSQL distribution bundled with Hindsight for zero-configuration local development, activated via `HINDSIGHT_API_DATABASE_URL=pg0`.

Sources: [skills/hindsight-docs/references/developer/configuration.md:23-35]()

### Consolidation

A background maintenance routine that synthesizes observations from disparate facts, deduplicates redundant records, and updates knowledge representations.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:45-50]()

### Entity Resolution & Graph Maintenance Queue

The pipeline stage during retain that identifies entity mentions (PERSON, ORG, LOCATION), resolves them to canonical names using trigram matching, and maintains entity co-occurrence and causal links via background queues.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-15]()

### Spreading Activation

Graph search heuristic propagating activation through entity links with exponential decay during entity retrieval and graph recall.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:4-10]()

### Volume Tiers

Storage classification schemes for migration, index optimization, and data archival across database volumes.

Sources: [skills/hindsight-docs/references/developer/configuration.md:20-50]()

---

## Architecture and Configuration Jargon

### ConfigResolver & StaticConfigProxy

- **ConfigResolver**: Merges global, tenant, and bank-level configuration hierarchies.
- **StaticConfigProxy**: A read-only proxy wrapping `HindsightConfig` that forbids access to bank-configurable fields from global scopes, enforcing explicit bank-resolved lookups.

Sources: [hindsight-api-slim/hindsight_api/config.py:60-90]()

### CrossLoopSemaphore & Cache Affinity

- **CrossLoopSemaphore**: Concurrency limiter bounding parallel LLM provider calls per scope.
- **Cache Affinity**: Mechanisms pinning requests to provider prompt caches using provider-specific headers or keys (`xai_conv_id`, `openai_prompt_cache_key`).

Sources: [hindsight-api-slim/hindsight_api/config.py:74-86](), [hindsight-api-slim/hindsight_api/engine/providers/openai_compatible_llm.py:40-46]()

### DataAccessOps & Fold Plan

- **DataAccessOps**: Database abstraction layer decoupling business logic from SQL dialect differences (PostgreSQL vs Oracle).
- **Fold Plan**: Retain pipeline batching logic that coalesces append and delta updates.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-100]()

### TenantExtension

Interface defining multi-tenancy rules, schema isolation, and authorization hooks for pluggable tenant management modules.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:60-100]()

### Memory Defense

A security extension that inspects incoming text for secret leaks, prompt injection, or size anomalies, enforcing allow, redact, or block rules.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:60-70]()

### Slim vs Full Packages

- **hindsight-api-slim**: Minimal core engine without heavy local ML dependencies, designed for cloud deployments.
- **hindsight-api**: Full engine package embedding local models and cross-encoders.
- **hindsight-all / hindsight-all-slim / hindsight-all-npm**: Bundled distributions and Node.js wrappers for embedded and CLI environments.

Sources: [skills/hindsight-docs/references/developer/configuration.md:1-20]()

### Tag Groups

Compound tag filters supporting logical grouping (e.g., `any`, `all`, `exact`) applied during recall and graph queries.

Sources: [skills/hindsight-docs/references/openapi.json:184-218]()

---

## Ecosystem and Integration Jargon

### Harness & Knowledge Tools

- **Harness**: Adapters connecting Hindsight with external coding agents (Claude Code, Codex, OpenCode, Cursor, etc.).
- **Knowledge Tools**: SDK wrappers exposing memory primitives as agent-consumable tools.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-50]()

### Marker & Transcript

- **Marker**: Provenance annotations tracked during document ingestion.
- **Transcript**: Parsed conversation logs ingested into memory banks.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-50]()

### SecretRef & ProfileManager & DaemonEmbedManager

- **SecretRef**: Externalized secret references resolved at runtime.
- **ProfileManager & DaemonEmbedManager**: Lifecycle and profile controllers for embedded mode (`hindsight-embed`).

Sources: [hindsight-embed/hindsight_embed/env.example:1-50]()

---

## Diagrams

Diagram: "NaturalLanguageToCodeEntityRetain"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Input[""StoreTextAndFiles""] --> Extract[""ExtractFactsAndEntities""]
        Extract --> Embed[""GenerateEmbeddings""]
        Embed --> Store[""StoreFactsAndVectors""]
    end

    subgraph "CodeEntitySpace"
        NL_Input --> API_Retain[""api.http.retainendpoint""]
        API_Retain --> MemoryEngine_Retain[""engine.memory_engine.MemoryEngine.retain()""]
        MemoryEngine_Retain --> RetainOrch[""engine.retain.orchestrator.pre_resolve_phase1()""]
        RetainOrch --> EntityResolve[""engine.retain.entity_processing.resolve_entities()""]
        EntityResolve --> StoreFacts[""engine.retain.fact_storage.store_facts()""]
        StoreFacts --> DB_Write[""engine.db.ops_postgresql""]
    end
```
Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:180-210](), [hindsight-api-slim/hindsight_api/api/http.py:1-50]()

Diagram: "NaturalLanguageToCodeEntityRetrieval"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Query[""WhoIsAlice?""] --> Recall[""RecallRelevantMemories""]
        Recall --> Reflect[""ReflectReasoningLoop""]
    end

    subgraph "CodeEntitySpace"
        Query --> API_Recall[""api.http.RecallRequest""]
        API_Recall --> MemoryEngine_Recall[""engine.memory_engine.MemoryEngine.recall()""]
        MemoryEngine_Recall --> TEMPR[""engine.search.retrieval.TEMPR""]
        TEMPR --> RRF[""engine.search.reranking.apply_combined_scoring()""]
        Reflect --> ReflectAgent[""engine.reflect.run_reflect_agent()""]
    end
```
Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:120-190]()

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:120-190]()

---

## Summary Table of Key Terms

| Term | Description | Code/File Reference |
|---|---|---|
| Memory Bank | Isolated container for memories and config | `memory_engine.py:95-116` |
| Retain | Ingestion pipeline for facts and documents | `memory_engine.py:180-210` |
| Recall | Multi-strategy retrieval subsystem (`TEMPR`) | `memory_engine.py:120-190` |
| Reflect | Autonomous reasoning loop with tools | `memory_engine.py:185-210` |
| Observation | Synthetic insight derived from consolidation | `memory_engine.py:45-50` |
| Mental Model | Auto-refreshed cached knowledge page | `memory_engine.py:190-196` |
| TEMPR | Composite retrieval architecture | `memory_engine.py:4-10` |
| RRF | Reciprocal Rank Fusion ranking algorithm | `memory_engine.py:130-140` |
| ConfigResolver | Hierarchical configuration manager | `config.py:60-90` |
| DaemonEmbedManager | Embedded daemon lifecycle controller | `hindsight_embed/daemon_embed_manager.py` |

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-213](), [hindsight-api-slim/hindsight_api/config.py:60-90]()

---

## References

- [`hindsight-api-slim/hindsight_api/engine/memory_engine.py`]()
- [`hindsight-api-slim/hindsight_api/config.py`]()
- [`skills/hindsight-docs/references/developer/configuration.md`]()