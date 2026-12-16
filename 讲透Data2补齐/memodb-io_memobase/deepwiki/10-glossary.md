<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 10 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/api-reference/events/search_events_by_tags.mdx](docs/site/api-reference/events/search_events_by_tags.mdx)
- [docs/site/api-reference/utility/usage.mdx](docs/site/api-reference/utility/usage.mdx)
- [docs/site/docs.json](docs/site/docs.json)
- [docs/site/features/event/event_tag.mdx](docs/site/features/event/event_tag.mdx)
- [docs/site/openapi.json](docs/site/openapi.json)
- [src/client/memobase/__init__.py](src/client/memobase/__init__.py)
- [src/client/memobase/core/async_entry.py](src/client/memobase/core/async_entry.py)
- [src/client/memobase/core/entry.py](src/client/memobase/core/entry.py)
- [src/client/memobase/core/user.py](src/client/memobase/core/user.py)
- [src/client/tests/conftest.py](src/client/tests/conftest.py)
- [src/client/tests/test_blob.py](src/client/tests/test_blob.py)
- [src/client/tests/test_user.py](src/client/tests/test_user.py)
- [src/client/tests/test_user_async.py](src/client/tests/test_user_async.py)
- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/api_layer/docs/event.py](src/server/api/memobase_server/api_layer/docs/event.py)
- [src/server/api/memobase_server/connectors.py](src/server/api/memobase_server/connectors.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/controllers/buffer.py](src/server/api/memobase_server/controllers/buffer.py)
- [src/server/api/memobase_server/controllers/buffer_background.py](src/server/api/memobase_server/controllers/buffer_background.py)
- [src/server/api/memobase_server/controllers/modal/chat/__init__.py](src/server/api/memobase_server/controllers/modal/chat/__init__.py)
- [src/server/api/memobase_server/controllers/modal/chat/extract.py](src/server/api/memobase_server/controllers/modal/chat/extract.py)
- [src/server/api/memobase_server/controllers/modal/chat/merge.py](src/server/api/memobase_server/controllers/modal/chat/merge.py)
- [src/server/api/memobase_server/controllers/modal/chat/organize.py](src/server/api/memobase_server/controllers/modal/chat/organize.py)
- [src/server/api/memobase_server/controllers/modal/chat/summary.py](src/server/api/memobase_server/controllers/modal/chat/summary.py)
- [src/server/api/memobase_server/controllers/modal/chat/types.py](src/server/api/memobase_server/controllers/modal/chat/types.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/env.py](src/server/api/memobase_server/env.py)
- [src/server/api/memobase_server/llms/__init__.py](src/server/api/memobase_server/llms/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/llms/openai_model_llm.py](src/server/api/memobase_server/llms/openai_model_llm.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/extract_profile.py](src/server/api/memobase_server/prompts/extract_profile.py)
- [src/server/api/memobase_server/prompts/merge_profile.py](src/server/api/memobase_server/prompts/merge_profile.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/memobase_server/prompts/utils.py](src/server/api/memobase_server/prompts/utils.py)
- [src/server/api/memobase_server/prompts/zh_extract_profile.py](src/server/api/memobase_server/prompts/zh_extract_profile.py)
- [src/server/api/memobase_server/prompts/zh_merge_profile.py](src/server/api/memobase_server/prompts/zh_merge_profile.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the Memobase system. It serves as a reference for onboarding engineers to understand the relationships between high-level concepts and their implementation in the codebase.

## Core Concepts

### Blob
A **Blob** is the primary unit of raw data ingestion in Memobase. It represents unstructured or semi-structured information about a user (e.g., a chat transcript, a document, or a summary) before it has been processed into the long-term memory structures (Profiles and Events).

*   **ChatBlob**: Represents a dialogue between a user and an assistant. [src/client/memobase/core/entry.py:10]()
*   **SummaryBlob**: Represents a pre-summarized piece of information. [src/client/memobase/core/blob.py:2]()
*   **DocBlob**: Represents a static document. [src/server/api/tests/test_api.py:168]()

### Profile
A **Profile** is a structured, long-term memory entity. It is organized into a hierarchy of `topic` and `sub_topic` with a specific `memo` (content). Profiles are continuously updated and merged as new Blobs are processed.

*   **Implementation**: Represented by `UserProfile` in the SDK [src/client/memobase/core/user.py]() and `AIUserProfile` in the API response models [src/server/api/memobase_server/models/response.py:34-38]().
*   **Structure**: Consists of `topic`, `sub_topic`, and `memo`. [src/server/api/memobase_server/env.py:51-53]()

### Event
An **Event** represents a discrete occurrence or a "point in time" memory derived from Blobs. Unlike Profiles, which are stateful and evolve, Events are typically archival and searchable via semantic similarity or tags.

*   **Event Gist**: A short, searchable summary of an event. [src/server/api/memobase_server/models/response.py:99-101]()
*   **Event Tags**: Metadata extracted from events (e.g., emotions, locations) used for filtering. [src/server/api/memobase_server/models/response.py:94-97]()

### Buffer
The **Buffer** is a staging area where Blobs reside before being processed by the LLM pipeline. This allows for batching multiple chat messages into a single processing run to save costs and improve context coherence.

*   **Buffer Status**: Tracks the lifecycle of data in the buffer: `idle`, `processing`, `done`, `failed`. [src/server/api/memobase_server/env.py:59-63]()
*   **Flush**: The act of triggering the transformation of buffered Blobs into Profiles and Events. [src/server/api/memobase_server/api_layer/buffer.py]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Promise** | A wrapper class used internally to handle async LLM results, providing `ok()`, `data()`, and `msg()` methods. | [src/server/api/memobase_server/models/utils.py:7]() |
| **llm_complete** | The core abstraction function for making LLM calls, handling provider routing, billing, and telemetry. | [src/server/api/memobase_server/llms/__init__.py:20-29]() |
| **Project ID** | A unique identifier for a Memobase tenant/application. Defaults to a system-defined ID if not specified. | [src/server/api/memobase_server/models/database.py:8]() |
| **Token Billing** | The mechanism that tracks input/output tokens per project for usage limits. | [src/server/api/memobase_server/controllers/billing.py]() |
| **Sanity Check** | Startup routines that verify LLM and Embedding provider connectivity. | [src/server/api/memobase_server/api/api.py:24-25]() |

---

## Data Flow: Natural Language to Code Entities

The following diagram illustrates how raw user input (Natural Language Space) is transformed into persistent system entities (Code Entity Space).

**Entity Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Chat / Document"]
    end

    subgraph "Code Entity Space (Ingestion)"
        CB["ChatBlob (src/client/memobase/core/entry.py)"]
        BZ["BufferZone (src/server/api/memobase_server/models/database.py)"]
    end

    subgraph "LLM Processing (Controllers)"
        EXT["extract.py (modal/chat/extract.py)"]
        MRG["merge.py (modal/chat/merge.py)"]
    end

    subgraph "Persistent Storage (Models)"
        UP["UserProfile (models/database.py)"]
        UE["UserEvent (models/database.py)"]
    end

    Input -->|"client.insert()"| CB
    CB -->|"Storage"| BZ
    BZ -->|"flush_buffer()"| EXT
    EXT -->|"llm_complete()"| MRG
    MRG -->|"Commit"| UP
    MRG -->|"Commit"| UE
```
**Sources:** [src/client/memobase/core/entry.py:136-143](), [src/server/api/memobase_server/api/api.py:170-173](), [src/server/api/memobase_server/llms/__init__.py:20-29]()

---

## Component Interaction

The following diagram shows the relationship between the API layer, the environment configuration, and the LLM integration.

**System Component Map**
```mermaid
graph LR
    subgraph "API Layer (api.py)"
        R_Blob["/blobs/insert"]
        R_Profile["/users/profile"]
        R_Buffer["/users/buffer/flush"]
    end

    subgraph "Logic & Config (env.py)"
        CONFIG["Config Class (memobase_server/env.py)"]
        LOG["structlog (memobase_server/env.py)"]
    end

    subgraph "LLM Service (llms/)"
        LC["llm_complete (llms/__init__.py)"]
        OC["openai_complete (llms/openai_model_llm.py)"]
        DC["doubao_cache_complete (llms/doubao_cache_llm.py)"]
    end

    R_Blob --> CONFIG
    R_Buffer --> LC
    LC --> OC
    LC --> DC
    CONFIG --> LOG
```
**Sources:** [src/server/api/api.py:88-250](), [src/server/api/memobase_server/env.py:75-125](), [src/server/api/memobase_server/llms/__init__.py:15-29]()

---

## Abbreviations

*   **TPM**: Tokens Per Minute (Rate limiting concept). [src/server/api/memobase_server/llms/__init__.py:19]()
*   **TTL**: Time To Live (Used for caching profiles in Redis). [src/server/api/memobase_server/env.py:91]()
*   **CORS**: Cross-Origin Resource Sharing (Configured in the FastAPI app). [src/server/api/api.py:36-50]()
*   **UUID**: Universally Unique Identifier (Used for all primary keys in models). [src/server/api/memobase_server/models/response.py:9]()

**Sources:** [src/server/api/memobase_server/env.py](), [src/server/api/api.py](), [src/server/api/memobase_server/models/response.py]()