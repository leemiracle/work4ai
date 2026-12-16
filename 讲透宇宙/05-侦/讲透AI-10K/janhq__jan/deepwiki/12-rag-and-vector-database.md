<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 12 RAG and Vector Database · fetched 2026-11-19 -->

# RAG and Vector Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/browser/extensions/rag.ts](core/src/browser/extensions/rag.ts)
- [extensions/rag-extension/settings.json](extensions/rag-extension/settings.json)
- [extensions/rag-extension/src/index.ts](extensions/rag-extension/src/index.ts)
- [web-app/src/components/CitationLink.tsx](web-app/src/components/CitationLink.tsx)
- [web-app/src/components/Citations.tsx](web-app/src/components/Citations.tsx)
- [web-app/src/hooks/useAttachmentNames.ts](web-app/src/hooks/useAttachmentNames.ts)
- [web-app/src/hooks/useAttachments.ts](web-app/src/hooks/useAttachments.ts)
- [web-app/src/lib/citation-parser.ts](web-app/src/lib/citation-parser.ts)
- [web-app/src/lib/grounding.ts](web-app/src/lib/grounding.ts)
- [web-app/src/routes/settings/attachments.tsx](web-app/src/routes/settings/attachments.tsx)
- [web-app/src/services/rag/default.ts](web-app/src/services/rag/default.ts)
- [web-app/src/services/rag/types.ts](web-app/src/services/rag/types.ts)

</details>



Jan implements a Retrieval-Augmented Generation (RAG) system that allows users to chat with their local documents privately. The system consists of a multi-stage pipeline: document ingestion, automated parsing, text chunking, vector embedding storage, and context-aware retrieval during inference.

The architecture leverages a Rust-based backend for performance-intensive tasks like document parsing and vector similarity search, while the TypeScript-based Service Hub orchestrates the flow between the UI and the inference engine.

## High-Level Architecture

The RAG system bridges the gap between raw files on the user's disk and the context window of a Large Language Model.

### RAG Pipeline Data Flow: Natural Language to Code

```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["User Document Upload"] --> B1["Document Parser"]
        B1 --> C1["Vector Embedding Storage"]
        C1 --> D1["Chunk Retrieval & Citations"]
    end

    subgraph "Code Entity Space"
        A2["ProjectFiles.tsx"] --> B2["parser.rs"]
        B2 --> C2["VectorDBExtension"]
        C2 --> D2["RagExtension"]
    end

    A1 -.-> A2
    B1 -.-> B2
    C1 -.-> C2
    D1 -.-> D2
```
Sources:
- [web-app/src/containers/ProjectFiles.tsx:294-296]()
- [extensions/rag-extension/src/index.ts:17-28]()
- [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:13-53]()
- [web-app/src/services/rag/default.ts:6-21]()

---

## Document Processing and Chunking

Jan supports a wide array of file formats including PDFs, Office documents (`.docx`, `.pptx`, `.xlsx`), and over 150 programming language source files and data formats [web-app/src/containers/ProjectFiles.tsx:117-253](). When a file is attached to a chat, Jan makes a strategic decision between inline text inclusion and embedding ingestion based on token ratios and file sizes [extensions/rag-extension/src/index.ts:26-27]().

For deep technical details on the parsing pipeline, text chunking algorithms, supported file types, context manager, and ingestion logic, see [Document Processing and Chunking](#12.1).

Sources:
- [web-app/src/containers/ProjectFiles.tsx:117-253]()
- [web-app/src/hooks/useAttachments.ts:17]()
- [extensions/rag-extension/src/index.ts:26-27]()

---

## Vector Database Plugin

Jan uses a specialized Tauri plugin, `tauri-plugin-vector-db`, to manage vector embeddings locally via SQLite. It integrates with `sqlite-vec` to provide vector search capabilities, supporting both Approximate Nearest Neighbor (ANN) search and linear scanning.

### RAG and Vector DB Integration: Natural Language to Code

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_RAG["RAG Service Hub"]
        NL_DB["Vector Database Plugin"]
    end

    subgraph "Code Entity Space"
        CE_RAG["DefaultRAGService"] --> CE_RAG_FILE["web-app/src/services/rag/default.ts"]
        CE_DB["VectorDBExtension"] --> CE_DB_FILE["extensions/rag-extension/src/index.ts"]
    end

    NL_RAG -.-> CE_RAG
    NL_DB -.-> CE_DB
```
Sources:
- [extensions/rag-extension/src/index.ts:79-99]()
- [web-app/src/services/rag/default.ts:6-21]()

For details on collection management, ANN search availability checks, sqlite-vec integration, and the RAG extension TypeScript API, see [Vector Database Plugin](#12.2).

Sources:
- [extensions/rag-extension/src/index.ts:79-99]()
- [extensions/rag-extension/src/index.ts:201]()
- [web-app/src/services/rag/default.ts:21-61]()

---

## Code Entity Map: RAG Components

This table maps high-level RAG concepts to their specific implementations in the codebase.

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Parsing Engine** | `parse_document` | [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59]() |
| **Vector Extension** | `VectorDBExtension` | [extensions/rag-extension/src/index.ts:6]() |
| **RAG Service** | `DefaultRAGService` | [web-app/src/services/rag/default.ts:6]() |
| **RAG Extension** | `RagExtension` | [extensions/rag-extension/src/index.ts:17]() |
| **Retrieval Tool** | `RETRIEVE` | [extensions/rag-extension/src/index.ts:14]() |
| **UI File List** | `ProjectFiles` | [web-app/src/containers/ProjectFiles.tsx:21]() |
| **RAG Settings Hook** | `useAttachments` | [web-app/src/hooks/useAttachments.ts:46]() |
| **Citation Display** | `Citations` | [web-app/src/components/Citations.tsx:159]() |

Sources:
- [src-tauri/plugins/tauri-plugin-rag/src/parser.rs:59]()
- [web-app/src/services/rag/default.ts:6]()
- [extensions/rag-extension/src/index.ts:17]()
- [web-app/src/containers/ProjectFiles.tsx:21]()
- [web-app/src/hooks/useAttachments.ts:46]()
- [web-app/src/components/Citations.tsx:159]()

---

