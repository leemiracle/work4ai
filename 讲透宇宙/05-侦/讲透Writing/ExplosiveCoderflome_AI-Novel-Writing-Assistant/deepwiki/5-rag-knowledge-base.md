<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 5 RAG & Knowledge Base · fetched 2026-11-12 -->

# RAG & Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/knowledge.ts
- client/src/components/knowledge/KnowledgeBindingPanel.tsx
- client/src/components/knowledge/KnowledgeDocumentPicker.tsx
- client/src/lib/textFile.ts
- client/src/pages/knowledge/KnowledgePage.tsx
- client/src/pages/knowledge/components/KnowledgeDocumentDetailDialog.tsx
- client/src/pages/knowledge/components/KnowledgeDocumentsTab.tsx
- client/src/pages/knowledge/components/KnowledgeOpsTab.tsx
- client/src/pages/knowledge/components/knowledgeRagUi.ts
- docs/wiki/rag/knowledge-and-context-assembly.md
- server/src/routes/rag.ts
- server/src/services/knowledge/KnowledgeService.ts
- server/src/services/rag/RagIndexService.ts
- server/tests/knowledgeServiceStatus.test.js
- server/tests/ragJobListing.test.js

</details>



The Retrieval-Augmented Generation (RAG) system provides the AI Novel Writing Assistant with a "long-term memory" and reference capability. It allows the generation pipeline to retrieve relevant context from uploaded documents—such as world settings, plot references, or character bibles—to ensure consistency and depth during the creative process.

### System Overview

The RAG architecture consists of a document management frontend, a background indexing worker, and a vector-based retrieval service. Documents are processed into semantic chunks, converted into high-dimensional vectors (embeddings), and stored in a vector database for efficient similarity searching.

#### Core Components and Data Flow

The following diagram illustrates how natural language documents are transformed into searchable code entities within the system.

**Document Ingestion to Vector Space**
```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        A["Raw .txt File"] -- "readTextFile()" --> B["Normalized Text"]
        B -- "createKnowledgeDocument()" --> C["KnowledgeDocument (API)"]
    end

    subgraph "Processing & Code Entity Space (Server)"
        C -- "RagIndexJob" --> D["RagIndexService"]
        D -- "splitRagChunks()" --> E["Text Chunks"]
        E -- "EmbeddingService.embedTexts()" --> F["Vectors (Float32Array)"]
        F -- "VectorStoreService.upsertPointBatch()" --> G[("Qdrant Collection")]
    end

    subgraph "Retrieval Space"
        H["Generation Prompt"] -- "VectorStoreService.search()" --> G
        G -- "Top-K Results" --> I["Context Blocks"]
        I --> J["LLM Generator"]
    end
```
**Sources:** [client/src/lib/textFile.ts:183-210](), [server/src/services/rag/RagIndexService.ts:173-189](), [server/src/services/rag/EmbeddingService.ts:5-10](), [client/src/api/knowledge.ts:135-142]().

---

### Knowledge Document Management

The system manages knowledge through a versioned document model. Users can upload `.txt` files, which the system automatically decodes using a multi-candidate encoding detection strategy (UTF-8, GB18030, etc.) and a scoring heuristic to prevent "mojibake" (corrupted text) [client/src/lib/textFile.ts:1-55]().

Key features include:
- **Versioning:** Every document can have multiple versions stored in `KnowledgeDocumentVersion`. Only one version is "active" and indexed for RAG at a time [server/src/services/knowledge/KnowledgeService.ts:162-171]().
- **Binding:** Documents can be bound to specific Novels or Worlds, ensuring the AI retrieves context relevant to the current project [client/src/api/knowledge.ts:184-208]().
- **Status Control:** Documents transition between `enabled`, `disabled`, and `archived`. Archiving a document triggers a cleanup of its existing vector chunks [server/src/services/knowledge/KnowledgeService.ts:48-52](), [docs/wiki/rag/knowledge-and-context-assembly.md:19-20]().

For details, see [Knowledge Document Management](#5.1).

**Sources:** [client/src/lib/textFile.ts:183-210](), [server/src/services/knowledge/KnowledgeService.ts:117-173](), [client/src/pages/knowledge/components/KnowledgeDocumentsTab.tsx:113-158]().

---

### RAG Indexing Pipeline

The indexing pipeline is an asynchronous process that transforms text into a searchable vector index. This process is governed by `RagIndexJob` and monitored via the `KnowledgeOpsTab` [client/src/pages/knowledge/components/KnowledgeOpsTab.tsx:94-172]().

#### Indexing Workflow
1. **Chunking:** Text is split into segments based on `chunkSize` and `chunkOverlap` settings (defaults: 800/120) [server/src/services/rag/RagIndexService.ts:9-10](), [client/src/pages/knowledge/KnowledgePage.tsx:72-73]().
2. **Embedding:** Chunks are processed by `EmbeddingService` in adaptive batches (e.g., 64) to generate vectors [server/src/services/rag/RagIndexService.ts:173-189]().
3. **Storage:** Vectors are upserted into **Qdrant** via `VectorStoreService` [server/src/services/rag/RagIndexService.ts:6-7]().

**System Health & Monitoring**
The `getRagHealth` API monitors the connectivity and status of the embedding provider and the Qdrant instance [server/src/routes/rag.ts:96-123]().

**RAG System Configuration (Default Settings)**
| Config Key | Code Identifier | Default Value |
| :--- | :--- | :--- |
| Provider | `ragForm.embeddingProvider` | `openai` |
| Chunk Size | `ragForm.chunkSize` | `800` |
| Vector Store | `ragForm.qdrantUrl` | `http://127.0.0.1:6333` |
| Final Top-K | `ragForm.finalTopK` | `8` |

For details, see [RAG Indexing Pipeline](#5.2).

**Sources:** [server/src/services/rag/RagIndexService.ts:37-58](), [client/src/pages/knowledge/KnowledgePage.tsx:53-81](), [server/src/routes/rag.ts:96-123]().

---

### Retrieval & Recall Testing

Before using a document in generation, authors can use the **Recall Test** feature in the `KnowledgeDocumentDetailDialog`. This allows manual verification of retrieval quality by inspecting returned chunks and their similarity scores [client/src/pages/knowledge/components/KnowledgeDocumentDetailDialog.tsx:106-152]().

**Retrieval Logic Flow**
```mermaid
sequenceDiagram
    participant U as User/Pipeline
    participant V as VectorStoreService
    participant Q as Qdrant DB

    U->>V: search(queryText, filters)
    Note right of V: RagIndexService.utils.normalizeRagText()
    V->>V: Generate Query Vector
    V->>Q: POST /collections/{name}/points/search
    Note over Q: Cosine Similarity
    Q-->>V: List of Point IDs & Payloads
    V-->>U: KnowledgeRecallTestResult (Hits + Scores)
```
**Sources:** [server/src/services/rag/RagIndexService.ts:9-10](), [client/src/api/knowledge.ts:173-182](), [client/src/pages/knowledge/components/KnowledgeDocumentDetailDialog.tsx:127-152]().

---

