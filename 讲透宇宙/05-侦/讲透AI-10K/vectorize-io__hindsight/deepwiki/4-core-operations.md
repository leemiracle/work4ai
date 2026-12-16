<!-- source: DeepWiki mcp.deepwiki.com · repo vectorize-io/hindsight · page 4 Core Operations · fetched 2026-11-19 -->

# Core Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hindsight-api-slim/hindsight_api/api/http.py](hindsight-api-slim/hindsight_api/api/http.py)
- [hindsight-api-slim/hindsight_api/engine/memory_engine.py](hindsight-api-slim/hindsight_api/engine/memory_engine.py)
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
- [hindsight-docs/static/openapi.json](hindsight-docs/static/openapi.json)
- [skills/hindsight-docs/references/openapi.json](skills/hindsight-docs/references/openapi.json)

</details>



This page introduces the three fundamental memory operations in Hindsight—**Retain**, **Recall**, and **Reflect**—and describes the supporting features that enable an intelligent, context-aware memory system. These core operations form the complete memory lifecycle: storing structured facts, retrieving them through a sophisticated multi-search system, and generating disposition-aware, grounded responses.

These operations are coordinated by the central `MemoryEngine` which orchestrates data flow between the database, LLM providers, and background worker services [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164](). Supporting features such as memory banks, mental models, directives, observations, tagging, entity resolution, and webhooks complement these operations to provide a rich, customizable platform for agent memory.

For usage examples in client SDKs, see the Python Client ([Python Client](#5.1)) and TypeScript Client ([TypeScript Client](#5.2)). For detailed HTTP API reference, see [API Reference](#9) and `skills/hindsight-docs/references/openapi.json` [skills/hindsight-docs/references/openapi.json:1-50](). For LLM provider configuration and AI component details, see [ML and AI Components](#10).

---

## Operation Flow Overview

Hindsight’s three core operations build upon each other and compose into powerful workflows supporting autonomous reasoning agents and memory management.

The diagram below illustrates the main components involved in each operation and how they map to key code entities and database tables, bridging natural language concepts to the codebase.

### System Interaction Diagram

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    UserInput["UserInputOrDocuments"]
  end

  subgraph "CodeEntitySpace"
    subgraph "RETAINPipeline"
      R1["MemoryEngine.retain()"]
      R2["chunk_content()"]
      R3["extract_facts_from_chunk()"]
      R4["EntityResolver.resolve()"]
      R5["StoreFactsInMemoryUnitsTable"]
      R6["BrokerTaskBackendConsolidation"]
    end

    subgraph "RECALLPipeline"
      C1["MemoryEngine.recall()"]
      C2["TEMPRMultiStrategySearch"]
      C3["apply_combined_scoring()"]
      C4["CrossEncoderReranker()"]
      C5["TokenBudgetFilter"]
      C6["RecallResultModel"]
    end

    subgraph "REFLECTPipeline"
      F1["MemoryEngine.reflect()"]
      F2["run_reflect_agent()"]
      F3["SearchMentalModels"]
      F4["InjectDirectives"]
      F5["LLMSynthesis"]
      F6["ReflectResponse"]
    end
  end

  UserInput --> R1
  R1 --> R2 --> R3 --> R4 --> R5
  R5 --> R6
  R5 -.-> C2
  R6 -.-> C2

  UserInput --> C1
  C1 --> C2 --> C3 --> C4 --> C5 --> C6

  UserInput --> F1
  F1 --> F2
  F2 --> C2
  F3 --> F5
  F4 --> F5
  C6 -.-> F5
  F5 --> F6
```

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164](), [skills/hindsight-docs/references/openapi.json:1-50]()

---

## Composition and Supporting Features Architecture

The second architectural view illustrates how supporting features (such as banks, directives, mental models, observations, and tags) compose during execution within the engine layer.

### Composition and Supporting Features Architecture

```mermaid
graph TB
  subgraph "SystemConfigurationSpace"
    BankConfig["BankConfigResponse"]
    Directives["DirectiveResponse"]
    MentalModels["MentalModelResponse"]
  end

  subgraph "CodeExecutionSpace"
    Engine["MemoryEngine"]
    TagScoping["TagFilterAndScopes"]
    ObservationSynth["ObservationConsolidation"]
    WebhookEmitter["WebhookDeliveryOutbox"]
  end

  BankConfig --> Engine
  Directives --> Engine
  MentalModels --> Engine
  TagScoping --> Engine
  Engine --> ObservationSynth
  Engine --> WebhookEmitter
```

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164](), [hindsight-clients/typescript/generated/types.gen.ts:1-120]()

---

## Operation Characteristics

| Operation | Purpose | Async Support | LLM Usage | Key Components |
|-----------|---------|---------------|-----------|----------------|
| **Retain** | Ingest raw content (text/files), extract structured facts and entities | Yes (flagged async batch mode) | Fact extraction, entity resolution during retain | `MemoryItem`, `extract_facts_from_chunk()`, `EntityResolver` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]() |
| **Recall** | Retrieve relevant memories via 4-way parallel search | No (direct sync call) | N/A (pure retrieval) | `TEMPR` Search (Semantic, BM25, Graph, Temporal), CrossEncoder reranker [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]() |
| **Reflect** | Autonomous multi-step reasoning loop to generate grounded responses | No | Full LLM reasoning with prompt construction | `Mental Models`, `Directives`, `Reflect Agent` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]() |

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Retain - Storing Memories

The **retain** operation ingests raw input—such as natural language documents, chat transcripts, or uploaded files—and transforms them into structured, searchable memories managed by `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details, see [Retain - Storing Memories](#4.1).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Recall - Retrieving Memories

The **recall** operation provides a unified retrieval interface combining multiple strategies in parallel, known as **TEMPR** (Temporal, Entity, Meaning, Proximity, Rank) executed via `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details, see [Recall - Retrieving Memories](#4.2).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Reflect - Generating Responses

The **reflect** operation performs autonomous, multi-step reasoning coordinated through `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details, see [Reflect - Generating Responses](#4.3).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

# Supporting Features

## Memory Banks and Personality

Memory banks act as isolated, multi-tenant containers defining agent personalities and managing configurations within `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details see [Memory Banks and Personality](#4.4).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Mental Models and Knowledge Pages

Mental models are cached reflections of common knowledge or processed memories that integrate directly with `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details see [Mental Models and Knowledge Pages](#4.5).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Directives

Directives are hard-coded rules injected into reflect prompts to enforce policies or constraints via `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details see [Directives](#4.6).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Observations and Consolidation

Observation consolidation synthesizes individual extracted facts into higher-level summarized or inferred facts through background workers managed by `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details see [Observations and Consolidation](#4.7).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Tags and Visibility Scoping

Tags provide flexible scoping and filtering of memories, enforcing multi-user data isolation and context-aware recall/reflect scoping [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details see [Tags and Visibility Scoping](#4.8).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Documents, Attachments and File Processing

Hindsight supports uploading various file formats and converting them into memory facts using parsers and attachment lifecycles coordinated by `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details see [Documents, Attachments and File Processing](#4.9).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Entity Resolution and Graph Maintenance

Entity resolution links references from facts to canonical entities, maintaining a knowledge graph via `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details see [Entity Resolution and Graph Maintenance](#4.10).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

## Webhooks and Event Notifications

Webhooks notify external systems about memory events with outbox patterns and retry policies managed through `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]().

For complete details see [Webhooks and Event Notifications](#4.11).

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

# Summary

Hindsight's memory system combines **Retain**, **Recall**, and **Reflect** operations orchestrated by the `MemoryEngine` [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]() with supporting infrastructure including banks, mental models, directives, observations, tagging, entity resolution, and webhooks. Together, these components enable powerful, efficient, and flexible construction and use of long-term, structured agent memories.

Sources: [hindsight-api-slim/hindsight_api/engine/memory_engine.py:1-164]()

---

