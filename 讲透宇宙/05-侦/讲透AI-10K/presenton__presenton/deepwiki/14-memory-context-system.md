<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 14 Memory & Context System · fetched 2026-11-19 -->

# Memory & Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)
- [.gitignore](.gitignore)

</details>



The **Memory & Context System** in Presenton provides a persistent, long-term storage layer for presentation-related data and conversational history. Powered by the `mem0` framework, this system enables the AI to "remember" previous interactions, user preferences, and specific document context across different sessions. It bridges the gap between ephemeral LLM prompts and a persistent knowledge base, allowing for more coherent multi-turn generation and editing.

### System Architecture Overview

The memory system is built on a vector-based retrieval architecture that uses a combination of **Qdrant** (for vector storage) and **SQLite** (for metadata). It is integrated into the backend service layer, specifically within the presentation generation and chat workflows.

The system distinguishes between two primary scopes:
1.  **Presentation Context**: Memories specific to a single presentation ID, including slide content and uploaded source documents.
2.  **Conversation Context**: Memories tied to a user's chat history, used to maintain continuity during AI-assisted editing.

Title: Memory System Integration Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Document Text"]
        ChatHistory["Chat History"]
    end

    subgraph "Code Entity Space"
        Mem0Client["mem0_oss_memory.py: Mem0OSSMemory"]
        ContextStore["PresentationContextStore"]
        MemoryService["Mem0PresentationMemoryService"]
        MemLayer["memory_layer.py"]
    end

    subgraph "Storage Layer"
        Qdrant["Qdrant (Vector DB)"]
        SQLite["SQLite (Metadata)"]
    end

    UserPrompt --> MemLayer
    MemLayer --> ContextStore
    ContextStore --> MemoryService
    MemoryService --> Mem0Client
    Mem0Client --> Qdrant
    Mem0Client --> SQLite
```
Sources: [.github/workflows/test-all.yml:46-48](), [.gitignore:14-33]()

---

### [Mem0 Memory Architecture](#14.1)

The core of the memory system is the `mem0` Open Source Service (OSS) implementation. This layer handles the heavy lifting of embedding text, managing vector indices, and performing similarity searches.

*   **Implementation**: Centered around `mem0_oss_memory.py`, which implements a shared singleton pattern to ensure consistent access to the memory backend across the FastAPI application.
*   **Dependencies**: Utilizes `spaCy` for natural language processing and local models for embedding generation, stored in `.fastembed_cache`.
*   **Configuration**: Controlled via environment variables such as `MEM0_ENABLED`, `MEM0_TOP_K` (to limit retrieval results), and `MEM0_MAX_CONTEXT_CHARS` (to prevent context window overflow).

For details on the underlying engine and configuration, see [Mem0 Memory Architecture](#14.1).

Sources: [.gitignore:14-33](), [.github/workflows/test-all.yml:46-48]()

---

### [Presentation Context Store](#14.2)

The **Presentation Context Store** is the functional interface used by the presentation generation pipeline to save and retrieve domain-specific knowledge.

*   **Data Ingestion**: When a user uploads documents via the `DocumentsLoader`, the text is processed and stored as vector memories associated with the presentation.
*   **Slide Synchronization**: As slides are saved or updated, the `memory_layer.py` ensures that the latest slide content is indexed, allowing the AI to "search" through existing slides during chat-based editing.
*   **Retrieval**: During generation, the `Mem0PresentationMemoryService` queries the vector store to find the most relevant snippets of information to inject into the LLM's system prompt.

For details on how documents and slides are converted into searchable memory, see [Presentation Context Store](#14.2).

Sources: [.github/workflows/test-all.yml:46-48]()

---

### Integration with Code Entities

The memory system is deeply woven into the backend services to provide a seamless "Context-Aware" experience.

| Code Entity | Responsibility | File Reference |
| :--- | :--- | :--- |
| `Mem0OSSMemory` | Low-level client for Qdrant/SQLite interaction. | `mem0_oss_memory.py` |
| `Mem0PresentationMemoryService` | Orchestrates memory operations for specific presentations. | `memory_layer.py` |
| `PresentationContextStore` | High-level API for storing/retrieving slide and doc context. | `context_store.py` |
| `ChatHistoryMessageModel` | SQL schema for persistent chat logs linked to memory. | `database/models.py` |

Title: Memory and Data Relationship
```mermaid
erDiagram
    PRESENTATION ||--o{ MEMORY_ENTRY : "has context"
    PRESENTATION ||--o{ CHAT_HISTORY : "contains"
    MEMORY_ENTRY {
        string vector_id
        string content
        string namespace
    }
    CHAT_HISTORY {
        string message_id
        string role
        string content
    }
    MEMORY_ENTRY }|--|| QDRANT_COLLECTION : "stored in"
```
Sources: [.github/workflows/test-all.yml:46-48](), [.gitignore:18-19]()

---

