<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · extra page Document Ingestion & Processing · fetched 2026-11-19 -->

# Document Ingestion & Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sim/background/knowledge-connector-directory-sync.test.ts](apps/sim/background/knowledge-connector-directory-sync.test.ts)
- [apps/sim/background/knowledge-connector-directory-sync.ts](apps/sim/background/knowledge-connector-directory-sync.ts)
- [apps/sim/background/knowledge-processing.test.ts](apps/sim/background/knowledge-processing.test.ts)
- [apps/sim/background/knowledge-processing.ts](apps/sim/background/knowledge-processing.ts)
- [apps/sim/lib/chunkers/json-yaml-chunker.test.ts](apps/sim/lib/chunkers/json-yaml-chunker.test.ts)
- [apps/sim/lib/chunkers/json-yaml-chunker.ts](apps/sim/lib/chunkers/json-yaml-chunker.ts)
- [apps/sim/lib/file-parsers/yaml-parser.test.ts](apps/sim/lib/file-parsers/yaml-parser.test.ts)
- [apps/sim/lib/file-parsers/yaml-parser.ts](apps/sim/lib/file-parsers/yaml-parser.ts)
- [apps/sim/lib/knowledge/__integration__/dormant-search-processing.integration.ts](apps/sim/lib/knowledge/__integration__/dormant-search-processing.integration.ts)
- [apps/sim/lib/knowledge/__integration__/embedding-insert-batches.integration.ts](apps/sim/lib/knowledge/__integration__/embedding-insert-batches.integration.ts)
- [apps/sim/lib/knowledge/__integration__/processing-lock-scope.integration.ts](apps/sim/lib/knowledge/__integration__/processing-lock-scope.integration.ts)
- [apps/sim/lib/knowledge/connectors/external-group-sync.test.ts](apps/sim/lib/knowledge/connectors/external-group-sync.test.ts)
- [apps/sim/lib/knowledge/connectors/external-group-sync.ts](apps/sim/lib/knowledge/connectors/external-group-sync.ts)
- [apps/sim/lib/knowledge/documents/document-indexing-usage.test.ts](apps/sim/lib/knowledge/documents/document-indexing-usage.test.ts)
- [apps/sim/lib/knowledge/documents/document-processing-source.test.ts](apps/sim/lib/knowledge/documents/document-processing-source.test.ts)
- [apps/sim/lib/knowledge/documents/document-processor-secret-provenance.test.ts](apps/sim/lib/knowledge/documents/document-processor-secret-provenance.test.ts)
- [apps/sim/lib/knowledge/documents/document-processor.ts](apps/sim/lib/knowledge/documents/document-processor.ts)
- [apps/sim/lib/knowledge/documents/pdf-text-layer.test.ts](apps/sim/lib/knowledge/documents/pdf-text-layer.test.ts)
- [apps/sim/lib/knowledge/documents/pdf-text-layer.ts](apps/sim/lib/knowledge/documents/pdf-text-layer.ts)
- [apps/sim/lib/knowledge/documents/processing-queue.test.ts](apps/sim/lib/knowledge/documents/processing-queue.test.ts)
- [apps/sim/lib/knowledge/documents/processing-recovery-policy.ts](apps/sim/lib/knowledge/documents/processing-recovery-policy.ts)
- [apps/sim/lib/knowledge/documents/service.ts](apps/sim/lib/knowledge/documents/service.ts)
- [apps/sim/lib/tokenization/estimators.ts](apps/sim/lib/tokenization/estimators.ts)
- [apps/sim/lib/tokenization/index.ts](apps/sim/lib/tokenization/index.ts)
- [packages/db/drizzle.config.ts](packages/db/drizzle.config.ts)
- [packages/db/maintenance/index.ts](packages/db/maintenance/index.ts)
- [packages/db/maintenance/search-retirement-health.test.ts](packages/db/maintenance/search-retirement-health.test.ts)
- [packages/db/maintenance/search-retirement-health.ts](packages/db/maintenance/search-retirement-health.ts)
- [packages/db/maintenance/search-retirement.integration.ts](packages/db/maintenance/search-retirement.integration.ts)
- [packages/db/maintenance/search-retirement.ts](packages/db/maintenance/search-retirement.ts)
- [packages/db/package.json](packages/db/package.json)
- [packages/db/script-migrations-paused-billing-attribution.test.ts](packages/db/script-migrations-paused-billing-attribution.test.ts)
- [packages/db/script-migrations/0016_backfill_search_vectors.integration.ts](packages/db/script-migrations/0016_backfill_search_vectors.integration.ts)
- [packages/db/script-migrations/0027_retire_search_embeddings.integration.ts](packages/db/script-migrations/0027_retire_search_embeddings.integration.ts)
- [packages/db/script-migrations/0027_retire_search_embeddings.ts](packages/db/script-migrations/0027_retire_search_embeddings.ts)
- [packages/db/script-migrations/0028_maintain_search_retirement.ts](packages/db/script-migrations/0028_maintain_search_retirement.ts)
- [packages/db/script-migrations/0029_retire_all_search_embeddings.ts](packages/db/script-migrations/0029_retire_all_search_embeddings.ts)
- [packages/db/script-migrations/index.ts](packages/db/script-migrations/index.ts)
- [packages/db/scripts/push.test.ts](packages/db/scripts/push.test.ts)
- [packages/db/scripts/push.ts](packages/db/scripts/push.ts)
- [packages/db/vitest.config.ts](packages/db/vitest.config.ts)

</details>



This page documents the implementation and internal flow of the document ingestion and processing pipeline within the Sim Studio codebase. This pipeline is a critical part of the Knowledge Base & Embeddings subsystem (section 11.8) and covers how uploaded or connector-synced documents are ingested, parsed, chunked, tokenized, processed asynchronously, and gated for indexing with respect to usage and billing policies.

---

## 1. Purpose and Scope

The document ingestion and processing pipeline enables the Sim platform to efficiently extract and prepare content from various document sources—uploaded files or synced connector documents—to be indexed and made searchable or usable by AI workflows.

This pipeline performs multiple important transformations and controls:

- Robust file parsing with fallback strategies.
- Text chunking employing different chunking strategies (e.g., token-based, recursive, sentence, regex).
- Token count estimation for quotas and billing.
- Asynchronous processing with retry and continuation logic via Trigger.dev.
- Usage gating enforcing billing and quota limits (`checkIngestionUsageLimits`).
- Error classification and handling for permanent, retriable, or quota errors.
- Integration with secret provenance for secure file content handling.

Sources: `apps/sim/lib/knowledge/documents/service.ts:39-174`(), `apps/sim/lib/knowledge/documents/document-processor.ts:160-211`()

---

## 2. Overview of the Pipeline Components

The ingestion and processing pipeline is composed of the following key logical components:

### 2.1 Document Processor (`document-processor.ts`)

- Responsible for parsing raw document bytes into raw text.
- Applies chunking strategies to break text into manageable pieces for embedding and indexing.
- Supports multiple chunking strategies including `TokenChunker`, `SentenceChunker`, `RecursiveChunker`, `RegexChunker`, and a fallback `TextChunker`.
- Manages parser selection and fallbacks, PDF page counting, and OCR execution.
- Entry point: `processDocument` function.

### 2.2 Tokenization & Chunking

- Provides numeric token length estimation of text chunks.
- Enforces chunk size limits to control maximum number of document chunks (`MAX_DOCUMENT_CHUNKS`).
- Enables billing and quota calculation based on token counts.

### 2.3 Processing Queue & Background Jobs (`knowledge-processing.ts`)

- Orchestrates asynchronous document processing jobs via Trigger.dev.
- Implements a retry policy with exponential backoff and specialized error handling for provider capacity and quota exhaustion.
- Handles continuation scheduling for deferred processing when limits are reached.

### 2.4 Indexing & Usage Gates

- Enforces billing attribution and usage limits gating.
- Uses `checkIngestionUsageLimits` to gate document ingestion early.
- Ensures embedding capacity constraints via `assertKnowledgeEmbeddingCapacity`.
- Coordinates storage quota checks to prevent surpassing allotted storage.

Sources: `apps/sim/lib/knowledge/documents/service.ts:39-174`(), `apps/sim/lib/knowledge/documents/document-processor.ts:1-209`(), `apps/sim/background/knowledge-processing.ts:42-91`()

---

## 3. Implementation Details by Module

### 3.1 Document Processor in `document-processor.ts`

- The core parser and chunker pipeline accepts raw file bytes and metadata.
- Uses the function `processDocument` to handle file parsing, potential OCR, and chunking.
- Supports multiple chunking strategies selectable via `ChunkingStrategy`: `token`, `sentence`, `recursive`, `regex`.
- Applies configurable chunk size, overlap, and minimum size options.
- Employs fallback from primary parsers to generic text chunking strategy.
- Uses specialized PDF handlers for page count extraction and text assessment.
- Applies OCR on supported image or PDF documents if OCR capability is enabled.
- Handles document size constraints and rate limiting for provider admission.

### Document Parser and Chunker Pipeline

```mermaid
flowchart LR
  A["InputDocumentBytes"] --> B["ParseBufferAndMetadata"]
  B --> C{"FileTypeCheck"}
  C -->|PDF| D["ExtractTextAndPageCountUsingPdfLib"]
  C -->|Others| E["ParseWithRegisteredParsers"]
  D --> F["ApplyOcrIfEnabled"]
  E --> F
  F --> G["ApplyChunkingStrategy (Token/Sentence/Recursive/Regex)"]
  G --> H["EstimateTokens and Enforce MAX_DOCUMENT_CHUNKS"]
  H --> I["OutputChunksAndMetadata"]
```

Sources: `apps/sim/lib/knowledge/documents/document-processor.ts:1-209`()

---

### 3.2 Document Service & Async Processing in `service.ts`

- Coordinates document processing lifecycle with database and storage metadata.
- Implements functions to claim processing work, load document data, and maintain secret provenance for documents.
- Enforces usage limits by calling `checkIngestionUsageLimits` early to gate processing.
- Calls `processDocumentAsync` to perform the parse and chunk pipeline asynchronously.
- Handles embedding generation checkpoints for safe in-progress embedding storage.
- Schedules continuation or retry tasks for provider capacity or quota exhaustion errors returned from processing.
- Updates database states, logs processing outcomes, and records usage events.

### Document Processing Service Orchestration

```mermaid
flowchart TD
  subgraph DocumentProcessingService["DocumentService (service.ts)"]
    A["claimProcessingWork"] --> B["loadDocumentAndMetadata"]
    B --> C["checkUsageAndBillingAttribution"]
    C --> D{"WithinQuotasCheck"}
    D -->|No| E["AbortWithUsageLimitError"]
    D -->|Yes| F["processDocumentAsync"]
    F --> G["generateEmbeddingsAndChunks"]
    G --> H["updateDatabaseWithChunksAndStatus"]
    H --> I{"ErrorEncounteredCheck"}
    I -->|Yes| J["handleProviderOrQuotaContinuations"]
    I -->|No| K["markCompletion"]
    J --> L["scheduleRetryOrContinuationJob"]
  end
```

Sources: `apps/sim/lib/knowledge/documents/service.ts:1-174`(), `apps/sim/background/knowledge-processing.ts:42-91`()

---

### 3.3 Background Processing in `knowledge-processing.ts`

- Defines a Trigger.dev background job handler `runDocumentProcessing`.
- Validates and asserts the processing payload and billing context.
- Attempts document processing with detailed retry policy supporting transient and permanent errors.
- On provider capacity or quota exhaustion errors, schedules continuation jobs with computed delay or fails gracefully after retry limits.
- On success, logs processing outcome and finalizes job.
- On permanent errors, fails job without retry to avoid wasted compute.

### Background Processing Execution Flow

```mermaid
sequenceDiagram
    participant TriggerDev as "TriggerDev Job"
    participant Processor as "runDocumentProcessing"
    participant Service as "processDocumentAsync"
    participant Scheduler as "ContinuationScheduler"

    TriggerDev->>Processor: "Invoke with DocumentProcessingPayload"
    Processor->>Service: "processDocumentAsync(…)"
    Service-->>Processor: "Success or Error"
    alt Success
        Processor->>TriggerDev: "Complete job"
    else Error (provider capacity or quota)
        Processor->>Scheduler: "Schedule Continuation Job"
        Scheduler-->>TriggerDev: "Retry later"
    else Permanent Error
        Processor->>TriggerDev: "Log failure and abort"
    end
```

Sources: `apps/sim/background/knowledge-processing.ts:42-181`()

---

### 3.4 Chunking Strategies & Tokenization

- Implements several chunker classes providing different chunk segmentation:
  - `TokenChunker`: chunks by tokens.
  - `SentenceChunker`: chunks by sentences.
  - `RecursiveChunker`: applies recursive splitting with separators.
  - `RegexChunker`: splits based on regex patterns.
  - `TextChunker`: fallback simple text-based chunking.
- Chunkers enforce maximum chunk counts (`MAX_DOCUMENT_CHUNKS`) and minimize small chunks.
- Chunk size, overlap, and minimum chunk size are configurable.

### Chunker Strategy Class Hierarchy

```mermaid
classDiagram
    class Chunker {
        +chunk(text: string) Chunk[]
    }
    class TokenChunker {
        +chunk(text: string) Chunk[]
    }
    class SentenceChunker {
        +chunk(text: string) Chunk[]
    }
    class RecursiveChunker {
        +chunk(text: string) Chunk[]
    }
    class RegexChunker {
        +chunk(text: string) Chunk[]
    }
    class TextChunker {
        +chunk(text: string) Chunk[]
    }

    Chunker <|-- TokenChunker
    Chunker <|-- SentenceChunker
    Chunker <|-- RecursiveChunker
    Chunker <|-- RegexChunker
    Chunker <|-- TextChunker
```

Sources: `apps/sim/lib/knowledge/documents/document-processor.ts:160-209`()

---

## 4. Data Flow and Code Entity Mapping

These diagrams bridge the natural language understanding of the document ingestion flow with precise codebase entities and functions, aiding contributors in tracing flow and code navigation.

### 4.1 User Upload to Document Processing Mapping

```mermaid
flowchart TD
  UserUpload["UserUploadedFile"]
  WorkspaceFiles["workspaceFilesTable"]
  ProcessingQueue["enqueueKnowledgeDocumentProcessing(documentId, etc)"]
  TriggerJob["Trigger.dev Background Job"]
  RunProcessing["runDocumentProcessing(payload)"]
  ProcessAsync["processDocumentAsync(knowledgeBaseId, documentId, docData, …)"]
  DocumentProcessor["processDocument(rawBytes, options)"]
  Chunkers["TokenChunker / RecursiveChunker / SentenceChunker / RegexChunker"]

  UserUpload -->|API Upload| WorkspaceFiles
  WorkspaceFiles -->|Trigger event| ProcessingQueue
  ProcessingQueue -->|Enqueue job| TriggerJob
  TriggerJob -->|Invoke| RunProcessing
  RunProcessing -->|Async processing| ProcessAsync
  ProcessAsync -->|Parsing + Chunking| DocumentProcessor
  DocumentProcessor --> Chunkers
```

### 4.2 Processing Runtime Controls & Usage Gates

```mermaid
flowchart TD
  RunProcessing["runDocumentProcessing"]
  UsageLimits["checkIngestionUsageLimits"]
  BillingAttribution["assertDocumentProcessingBillingContext"]
  ProviderContinuation["scheduleDocumentProcessingProviderContinuation"]
  QuotaContinuation["scheduleDocumentProcessingQuotaContinuation"]
  StorageQuota["checkStorageQuotaForBillingContext"]

  RunProcessing --> UsageLimits
  RunProcessing --> BillingAttribution
  RunProcessing --> StorageQuota
  RunProcessing -->|Error: Provider capacity| ProviderContinuation
  RunProcessing -->|Error: Quota exhausted| QuotaContinuation
```

Sources: `apps/sim/lib/knowledge/documents/service.ts:1-174`(), `apps/sim/lib/knowledge/documents/document-processor.ts:1-209`(), `apps/sim/background/knowledge-processing.ts:42-91`()

---

## 5. Key Classes and Functions

| Name                                      | Location                                      | Description                                                                                   |
|-------------------------------------------|-----------------------------------------------|-----------------------------------------------------------------------------------------------|
| `processDocument`                         | `lib/knowledge/documents/document-processor.ts` | Parses raw document data, applies chunking strategies, and produces text chunks for indexing. |
| `runDocumentProcessing`                   | `background/knowledge-processing.ts`           | Entry point for async job that manages processing lifecycle and retry policies.                |
| `processDocumentAsync`                     | `lib/knowledge/documents/service.ts`           | Orchestrates async document processing, embedding generation, DB updates, and error handling.  |
| `enqueueKnowledgeDocumentProcessing`     | `lib/knowledge/documents/processing-outbox-event.ts` | Adds document processing jobs to the async queue system.                                      |
| `checkIngestionUsageLimits`               | `lib/billing/core/usage-gate-cache.ts`         | Validates usage quotas and billing attribution to gate ingestion operations.                   |
| `TokenChunker`, `RecursiveChunker`, etc. | `lib/chunkers/`                                 | Various classes implementing different chunking methods.                                     |

Sources: `apps/sim/lib/knowledge/documents/service.ts:39-40`(), `apps/sim/lib/knowledge/documents/document-processor.ts:160-209`(), `apps/sim/background/knowledge-processing.ts:42-45`()

---

## 6. Processing Lifecycle and Retry Logic

- Processing tasks have a maximum number of attempts defined by `MAX_PROCESSING_ATTEMPTS`.
- Errors are classified as:
  - Permanent errors: cause processing to abort without retry.
  - Provider capacity deferrals: trigger scheduling of provider continuation jobs with backoff delay.
  - Quota exhaustion errors: schedule quota continuation jobs to retry after quotas reset.
- Retry policies apply exponential backoff and ensure no message/data loss.
- Continuations use Trigger.dev scheduled tasks to resume processing transparently.
- Transient database errors cause special retry scheduling with longer delays.
- Various error types are recognized by helper functions such as `isPermanentDocumentProcessingError` or `isUsageLimitDocumentProcessingError`.

Sources: `apps/sim/background/knowledge-processing.ts:102-171`(), `apps/sim/lib/knowledge/documents/service.ts:118-123`()

---

## 7. Secret Provenance Integration

- Document ingestion integrates with secret provenance tracking for security.
- Secret provenance objects associate document fields and chunk contents with secrets to ensure PII safety and auditing.
- Implemented via `loadKnowledgeDocumentSecretRegistry`, `bindKnowledgeDocumentFieldSecretProvenance`.
- Secret provenance is persisted alongside documents and embeddings to maintain traceability.
- This enables audit trails of sensitive data usage within processed documents.

Sources: `apps/sim/lib/knowledge/documents/service.ts:165-174`()

---

## 8. Usage Gates for Indexing

- Documents are gated for indexing by usage and billing policies.
- `checkIngestionUsageLimits` verifies quota compliance before computation-intensive embedding generation proceeds.
- Storage quota management via `checkStorageQuotaForBillingContext` ensures storage limits are respected.
- When gating conditions fail, processing is aborted early to prevent wasted computation.
- Billing attribution context is validated strictly before document processing start.
- On failure of these usage gates, errors propagate to control flow to retry or abort.

Sources: `apps/sim/lib/knowledge/documents/service.ts:39-48`()

---

## Summary Diagram: End-to-End Processing Flow

The following diagram synthesizes the entire document ingestion, processing, and indexing pipeline architecture linking user actions, async jobs, parsing, chunking, embedding, and usage gating.

```mermaid
flowchart TD
  subgraph UserAction
    A["UploadDocumentOrConnectorSync"]
  end

  subgraph Ingestion
    B["DocumentStorageMetadata"]
    C["EnqueueDocumentProcessing"]
    D["TriggerDevBackgroundJob"]
    E["runDocumentProcessing"]
  end

  subgraph ParsingChunking
    F["ParseDocumentBytes"]
    G["ApplyChunkingStrategy"]
    H["TokenizeAndEstimateTokens"]
    I["BindSecretProvenance"]
  end

  subgraph EmbeddingIndexing
    J["GenerateEmbeddings"]
    K["InsertChunksIntoDb"]
    L["RecordUsageAndBilling"]
  end

  subgraph UsageBillingGates
    M["CheckUsageLimits"]
    N["CheckProviderCapacity"]
    O["ScheduleContinuationsIfNeeded"]
  end

  A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L
  E --> M --> |LimitExceeded| O
  E --> N --> |ProviderCapacity| O
  O --> D
```

Sources: `apps/sim/lib/knowledge/documents/service.ts:1-174`(), `apps/sim/background/knowledge-processing.ts:42-181`()

---

# Summary

The Document Ingestion & Processing subsystem of Sim Studio achieves robust, scalable, and secure preparation of document content for AI workflows by employing a modular pipeline of parsing, chunking, tokenization, and asynchronous processing with integrated billing and usage gates. Key classes and functions orchestrate this lifecycle, ensuring efficiency and compliance with system resource constraints.

This detailed understanding of the pipeline's components, workflows, and code entity mappings allows contributors to maintain, extend, and troubleshoot document processing with full visibility into its architecture.

---

