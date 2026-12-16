<!-- source: DeepWiki mcp.deepwiki.com · repo lobehub/lobehub · page 6 Knowledge Base and RAG System · fetched 2026-11-13 -->

# Knowledge Base and RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.i18nrc.js](.i18nrc.js)
- [apps/server/src/routers/lambda/__tests__/document.test.ts](apps/server/src/routers/lambda/__tests__/document.test.ts)
- [apps/server/src/routers/lambda/__tests__/file.test.ts](apps/server/src/routers/lambda/__tests__/file.test.ts)
- [apps/server/src/routers/lambda/__tests__/integration/file.updateFile.integration.test.ts](apps/server/src/routers/lambda/__tests__/integration/file.updateFile.integration.test.ts)
- [apps/server/src/routers/lambda/document.test.ts](apps/server/src/routers/lambda/document.test.ts)
- [apps/server/src/routers/lambda/document.ts](apps/server/src/routers/lambda/document.ts)
- [apps/server/src/routers/lambda/file/queries.ts](apps/server/src/routers/lambda/file/queries.ts)
- [apps/server/src/services/document/__tests__/htmlDocument.test.ts](apps/server/src/services/document/__tests__/htmlDocument.test.ts)
- [apps/server/src/services/document/__tests__/index.test.ts](apps/server/src/services/document/__tests__/index.test.ts)
- [apps/server/src/services/document/editorData.test.ts](apps/server/src/services/document/editorData.test.ts)
- [apps/server/src/services/document/editorData.ts](apps/server/src/services/document/editorData.ts)
- [apps/server/src/services/document/index.ts](apps/server/src/services/document/index.ts)
- [apps/server/src/services/file/__tests__/index.test.ts](apps/server/src/services/file/__tests__/index.test.ts)
- [apps/server/src/services/file/index.ts](apps/server/src/services/file/index.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/__tests__/knowledgeBase.test.ts](apps/server/src/services/toolExecution/serverRuntimes/__tests__/knowledgeBase.test.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/__tests__/pageAgent.htmlGuard.test.ts](apps/server/src/services/toolExecution/serverRuntimes/__tests__/pageAgent.htmlGuard.test.ts)
- [apps/server/src/services/toolExecution/serverRuntimes/knowledgeBase.ts](apps/server/src/services/toolExecution/serverRuntimes/knowledgeBase.ts)
- [docs/development/database-schema.dbml](docs/development/database-schema.dbml)
- [packages/context-engine/src/providers/KnowledgeInjector.ts](packages/context-engine/src/providers/KnowledgeInjector.ts)
- [packages/database/migrations/0086_video_generation_schema.sql](packages/database/migrations/0086_video_generation_schema.sql)
- [packages/database/migrations/0109_migrate_unique_constraints.sql](packages/database/migrations/0109_migrate_unique_constraints.sql)
- [packages/database/migrations/0155_document_likes.sql](packages/database/migrations/0155_document_likes.sql)
- [packages/database/migrations/0183_project_order_and_agent_signals.sql](packages/database/migrations/0183_project_order_and_agent_signals.sql)
- [packages/database/migrations/meta/_journal.json](packages/database/migrations/meta/_journal.json)
- [packages/database/src/models/__tests__/document.test.ts](packages/database/src/models/__tests__/document.test.ts)
- [packages/database/src/models/__tests__/documentLike.test.ts](packages/database/src/models/__tests__/documentLike.test.ts)
- [packages/database/src/models/__tests__/documentTransfer.test.ts](packages/database/src/models/__tests__/documentTransfer.test.ts)
- [packages/database/src/models/__tests__/file.test.ts](packages/database/src/models/__tests__/file.test.ts)
- [packages/database/src/models/__tests__/knowledgeBase.test.ts](packages/database/src/models/__tests__/knowledgeBase.test.ts)
- [packages/database/src/models/document.ts](packages/database/src/models/document.ts)
- [packages/database/src/models/file.ts](packages/database/src/models/file.ts)
- [packages/database/src/models/knowledgeBase.ts](packages/database/src/models/knowledgeBase.ts)
- [packages/database/src/repositories/knowledge/index.test.ts](packages/database/src/repositories/knowledge/index.test.ts)
- [packages/database/src/schemas/__tests__/agentSignals.test.ts](packages/database/src/schemas/__tests__/agentSignals.test.ts)
- [packages/database/src/schemas/agent.ts](packages/database/src/schemas/agent.ts)
- [packages/database/src/schemas/agentEvals.ts](packages/database/src/schemas/agentEvals.ts)
- [packages/database/src/schemas/agentInboxMessage.ts](packages/database/src/schemas/agentInboxMessage.ts)
- [packages/database/src/schemas/agentMail.ts](packages/database/src/schemas/agentMail.ts)
- [packages/database/src/schemas/agentSkill.ts](packages/database/src/schemas/agentSkill.ts)
- [packages/database/src/schemas/apiKey.ts](packages/database/src/schemas/apiKey.ts)
- [packages/database/src/schemas/asyncTask.ts](packages/database/src/schemas/asyncTask.ts)
- [packages/database/src/schemas/chatGroup.ts](packages/database/src/schemas/chatGroup.ts)
- [packages/database/src/schemas/file.ts](packages/database/src/schemas/file.ts)
- [packages/database/src/schemas/generation.ts](packages/database/src/schemas/generation.ts)
- [packages/database/src/schemas/index.ts](packages/database/src/schemas/index.ts)
- [packages/database/src/schemas/message.ts](packages/database/src/schemas/message.ts)
- [packages/database/src/schemas/project.ts](packages/database/src/schemas/project.ts)
- [packages/database/src/schemas/rag.ts](packages/database/src/schemas/rag.ts)
- [packages/database/src/schemas/rbac.ts](packages/database/src/schemas/rbac.ts)
- [packages/database/src/schemas/relations.ts](packages/database/src/schemas/relations.ts)
- [packages/database/src/schemas/session.ts](packages/database/src/schemas/session.ts)
- [packages/database/src/schemas/task.ts](packages/database/src/schemas/task.ts)
- [packages/database/src/schemas/topic.ts](packages/database/src/schemas/topic.ts)
- [packages/database/src/schemas/userMemories/index.ts](packages/database/src/schemas/userMemories/index.ts)
- [packages/database/src/utils/idGenerator.ts](packages/database/src/utils/idGenerator.ts)
- [packages/prompts/src/prompts/files/__snapshots__/knowledgeBase.test.ts.snap](packages/prompts/src/prompts/files/__snapshots__/knowledgeBase.test.ts.snap)
- [packages/prompts/src/prompts/files/index.ts](packages/prompts/src/prompts/files/index.ts)
- [packages/prompts/src/prompts/files/knowledgeBase.test.ts](packages/prompts/src/prompts/files/knowledgeBase.test.ts)
- [packages/prompts/src/prompts/files/knowledgeBase.ts](packages/prompts/src/prompts/files/knowledgeBase.ts)
- [packages/types/src/files/index.ts](packages/types/src/files/index.ts)
- [packages/types/src/files/upload.ts](packages/types/src/files/upload.ts)
- [packages/types/src/index.ts](packages/types/src/index.ts)
- [packages/types/src/knowledgeBase/index.ts](packages/types/src/knowledgeBase/index.ts)
- [packages/types/src/project/index.ts](packages/types/src/project/index.ts)
- [src/features/DeleteTopicConfirm/Content.tsx](src/features/DeleteTopicConfirm/Content.tsx)
- [src/features/DeleteTopicConfirm/index.test.tsx](src/features/DeleteTopicConfirm/index.test.tsx)
- [src/features/DeleteTopicConfirm/index.tsx](src/features/DeleteTopicConfirm/index.tsx)
- [src/features/ResourceLibrary/index.tsx](src/features/ResourceLibrary/index.tsx)
- [src/features/ResourceManager/components/Explorer/index.test.tsx](src/features/ResourceManager/components/Explorer/index.test.tsx)
- [src/services/__tests__/upload.test.ts](src/services/__tests__/upload.test.ts)
- [src/services/electron/desktopNotification.ts](src/services/electron/desktopNotification.ts)
- [src/services/upload.ts](src/services/upload.ts)
- [src/store/file/slices/upload/action.test.ts](src/store/file/slices/upload/action.test.ts)
- [src/store/file/slices/upload/action.ts](src/store/file/slices/upload/action.ts)

</details>



The Knowledge Base and Retrieval-Augmented Generation (RAG) system in LobeHub provides a robust infrastructure for enabling AI agents to interact effectively with private data sources such as file uploads, web content crawls, and internal documents. It transforms unstructured content into semantically indexed knowledge that can be retrieved contextually during chat interactions.

The system's core pipeline comprises several stages: file ingestion (upload or crawl), document parsing and chunking, vector embedding and similarity indexing, and retrieval-augmented generation integrated in the chat workflow.

As a parent page, this section provides a high-level overview of the major subsystems. For deep technical details, consult the child pages linked throughout.

---

### System Overview

At a high level, the RAG pipeline translates raw natural language documents into machine-accessible semantic chunks represented as embeddings. These embeddings empower agents to execute similarity-based retrievals and inject relevant external knowledge into AI conversations.

The following diagram connects the natural language concepts—like files, knowledge bases, and semantic search—to the concrete database tables and services in the LobeHub codebase:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A_NL["User Uploads Files or URLs"]
        B_NL["Organize into Knowledge Bases"]
        C_NL["Semantic Vector Search of Chunks"]
        D_NL["Context Injection into Chat"]
    end

    subgraph "CodeEntitySpace"
        global_files["global_files (content deduplication)"]
        files["files (user file ownership)"]
        knowledgeBases["knowledgeBases (collections)"]
        documents["documents (parsed file content)"]
        chunks["chunks (document fragments)"]
        chunk_embeddings["chunk_embeddings (vector index)"]
        ChatService["ChatService (retrieval in chat)"]
    end

    A_NL --> files
    B_NL --> knowledgeBases
    C_NL --> chunk_embeddings
    D_NL --> ChatService

    files -.->|"references"| documents
    documents -.->|"split into"| chunks
    chunks -.->|"indexed as"| chunk_embeddings
    knowledgeBases -.->|"contain"| documents
    chunk_embeddings -.->|"used by"| ChatService
```

**Sources:** [packages/database/src/schemas/file.ts:69-84](), [packages/database/src/schemas/rag.ts:1-26](), [packages/database/src/schemas/index.ts:31-41](), [packages/database/src/models/document.ts:140-184]()

---

### File Management and Storage

LobeHub supports sophisticated file management optimized for multi-tenant and content-addressable storage scenarios. Uploaded files go through a flow where their metadata is stored and deduplicated using content hashes.

The `global_files` table stores immutable deduplicated file content, while the `files` table tracks user ownership and workspace context. Agent-specific access is managed via `agents_files`.

For comprehensive details, see [File Management and Storage](#6.1).

```mermaid
graph TD
    U["UserUpload"] --> FM["FileModel"]
    FM --> GF["global_files"]
    FM --> F["files"]
    F --> AF["agents_files"]
```

**Sources:** [packages/database/src/schemas/file.ts:69-187](), [packages/database/src/schemas/agent.ts:171-195](), [packages/database/src/models/file.ts:70-156]()

---

### Document Processing and Chunking

After ingestion, raw files undergo parsing where they are transformed into documents representing semantic content. Documents support hierarchical folder structures and pages.

The `documents` table holds content, metadata, and statistics like character counts. `DocumentModel` handles scoped access control and creation, while files are segmented into smaller `chunks` for granular retrieval.

For detailed implementation, see [Document Processing and Chunking](#6.2).

```mermaid
graph LR
    F["files"] --> D["documents"]
    D --> C["chunks"]
    C --> AT["asyncTasks (processing jobs)"]
```

**Sources:** [packages/database/src/schemas/file.ts:92-188](), [packages/database/src/models/document.ts:140-184](), [packages/database/src/schemas/rag.ts:1-20](), [packages/database/src/schemas/asyncTask.ts]()

---

### Embeddings, Vector and Full-Text Search

Semantic search is enabled by converting text chunks into high-dimensional vector embeddings stored using `pgvector` extensions in PostgreSQL.

Each embedding in `chunk_embeddings` links back to its source chunk. During a chat turn, the retrieval pipeline executes similarity searches against these vectors to inject relevant context into the AI prompt.

For more information, see [Embeddings, Vector and Full-Text Search](#6.3).

```mermaid
graph TD
    C["chunks"] --> CE["chunk_embeddings (vectors)"]
    CE -->|"SimilaritySearch"| Chat["ChatService"]
```

**Sources:** [packages/database/migrations/meta/_journal.json:42-45](), [packages/database/src/schemas/rag.ts:22-45](), [packages/database/src/schemas/index.ts:31-41]()

---

### Knowledge Base Organization

Knowledge bases function as logical containers aggregating documents and files into reusable, scoped data sources for agents.

The `knowledgeBases` table models libraries, and `agents_knowledge_bases` maps many-to-many relationships between agents and knowledge bases. Visibility is enforced per workspace and user.

See [Knowledge Base Organization](#6.4) for full details.

```mermaid
graph TD
    Agents["agents"]
    KB["knowledgeBases"]
    AKB["agents_knowledge_bases"]
    Docs["documents"]

    Agents -- "links via agents_knowledge_bases" --> KB
    KB -- "contain" --> Docs
```

**Sources:** [packages/database/src/schemas/file.ts:129-148](), [packages/database/src/schemas/agent.ts:145-169]()

---

### Data Flow Architecture

This sequence diagram summarizes the end-to-end data flow from file upload through RAG-based retrieval to AI chat message generation:

```mermaid
sequenceDiagram
    participant U as User
    participant FM as FileModel
    participant F_DB as files table
    participant D_DB as documents table
    participant C_DB as chunks table
    participant CE_DB as chunk_embeddings table
    participant CS as ChatService
    participant M_DB as messages table

    U->>FM: Upload File
    FM->>F_DB: Store file metadata (`FileModel.create`)
    F_DB->>D_DB: DocumentService.processFile (creates document)
    D_DB->>C_DB: DocumentService.chunkDocument (creates chunks)
    C_DB->>CE_DB: EmbeddingService.createEmbeddings (creates embeddings)

    U->>CS: Send Message
    CS->>CE_DB: Vector Similarity Search (Retrieval)
    CE_DB-->>CS: Return Relevant Chunks
    CS->>CS: Augment Prompt with Context
    CS->>M_DB: Store AI Response
    M_DB-->>U: AI Response
```

**Sources:** [packages/database/src/models/file.ts:101-156](), [packages/database/src/models/document.ts:165-184](), [packages/database/src/schemas/rag.ts:1-45](), [packages/database/src/schemas/message.ts](), [packages/database/src/utils/idGenerator.ts:8-51]()

---

## Child Pages

For technical deep dives into each sub-system, consult the following child pages:

- [File Management and Storage](#6.1) — Detailed documentation of the upload process, storage options (S3, RustFS), file schemas, FileModel, agent-file relationships, and the ResourceManager UI.
- [Document Processing and Chunking](#6.2) — Implementation details for the DocumentService, file loaders, parsing pipeline, chunking strategies, and document/chunk schema models.
- [Embeddings, Vector and Full-Text Search](#6.3) — Explanation of the RAG database schema (`chunk_embeddings`), embedding model configurations, vector store search, Elasticsearch sync scripts, and chat retrieval pipeline.
- [Knowledge Base Organization](#6.4) — Coverage of how knowledge bases are created, linked to agents, scoped per user and workspace, and used during context construction for chat turns.

---

# Summary

LobeHub’s Knowledge Base and RAG system constitutes a comprehensive framework to ingest, process, organize, and retrieve unstructured content efficiently for AI agents. Its modular design maps clearly between natural language concepts and rigorous database schemas and service abstractions. This layered structure empowers agents with rich contextual knowledge while enforcing data isolation and security consistent with multi-tenant workspace models.

**Sources:**  
- [packages/database/migrations/meta/_journal.json:42-45]()  
- [packages/database/src/schemas/file.ts:69-188]()  
- [packages/database/src/schemas/agent.ts:145-169]()  
- [packages/database/src/schemas/rag.ts:1-45]()  
- [packages/database/src/schemas/asyncTask.ts]()  
- [packages/database/src/models/document.ts:140-184]()  
- [packages/database/src/models/file.ts:70-156]()  
- [packages/database/src/schemas/message.ts]()  
- [packages/database/src/utils/idGenerator.ts:8-51]()

---

