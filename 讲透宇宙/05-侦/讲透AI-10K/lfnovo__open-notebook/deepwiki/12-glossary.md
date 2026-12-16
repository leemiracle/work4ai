<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/2-CORE-CONCEPTS/ai-context-rag.md](docs/2-CORE-CONCEPTS/ai-context-rag.md)
- [docs/2-CORE-CONCEPTS/chat-vs-transformations.md](docs/2-CORE-CONCEPTS/chat-vs-transformations.md)
- [docs/2-CORE-CONCEPTS/index.md](docs/2-CORE-CONCEPTS/index.md)
- [docs/2-CORE-CONCEPTS/notebooks-sources-notes.md](docs/2-CORE-CONCEPTS/notebooks-sources-notes.md)
- [docs/3-USER-GUIDE/chat-effectively.md](docs/3-USER-GUIDE/chat-effectively.md)
- [docs/3-USER-GUIDE/citations.md](docs/3-USER-GUIDE/citations.md)
- [open_notebook/database/migrate.py](open_notebook/database/migrate.py)
- [open_notebook/database/repository.py](open_notebook/database/repository.py)
- [open_notebook/domain/base.py](open_notebook/domain/base.py)
- [open_notebook/domain/notebook.py](open_notebook/domain/notebook.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_domain.py](tests/test_domain.py)
- [tests/test_repository_insert.py](tests/test_repository_insert.py)
- [tests/test_search_api.py](tests/test_search_api.py)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive reference for terms, jargon, and domain-specific concepts used within the Open Notebook codebase. It is designed to help onboarding engineers navigate the technical language and architectural patterns of the system.

## Core Domain Entities

These entities represent the primary data structures within the system, managed via the `ObjectModel` base class.

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **Notebook** | The top-level organizational unit. Acts as a container for Sources, Notes, and Chat Sessions. | [open_notebook/domain/notebook.py:20-26]() |
| **Source** | Research material ingested into a Notebook. Contains extracted `full_text` and metadata. | [open_notebook/domain/notebook.py:34-46]() |
| **Note** | User-created content or AI-generated summaries associated with a Notebook. | [open_notebook/domain/notebook.py:52-68]() |
| **Insight** | AI-generated transformations applied to a specific Source, stored as first-class records. | [open_notebook/domain/notebook.py:85-92]() |
| **ChatSession** | A persisted conversation thread within a Notebook, managed by LangGraph. | [open_notebook/domain/notebook.py:140-157]() |

Sources: [open_notebook/domain/notebook.py:20-157]()

## Technical Jargon & Abbreviations

### AI & LLM Space
*   **Esperanto**: The internal abstraction library used to provide a unified interface for multiple AI providers (OpenAI, Anthropic, Ollama, etc.). [pyproject.toml:42-42]()
*   **Model Provisioning**: The process of dynamically selecting and configuring a LangChain-compatible model instance based on user settings or overrides. [tests/test_domain.py:18-18]()
*   **Vectorization**: The process of converting text chunks into high-dimensional numerical vectors (embeddings) using configured embedding models. [tests/test_search_api.py:131-154]()
*   **Prompting Engine**: The `ai-prompter` library used to manage Jinja2-based templates for LLM interactions. [pyproject.toml:41-41]()

### Infrastructure & Patterns
*   **ObjectModel**: A Pydantic-based base class that implements a Repository-like pattern for SurrealDB, providing `save()`, `get()`, and `get_all()` methods. [open_notebook/domain/base.py:32-37]()
*   **Surreal Commands**: A background task queue system where commands (like embedding or transformations) are submitted to SurrealDB and processed by an async worker. [pyproject.toml:45-45](), [open_notebook/domain/notebook.py:8-8]()
*   **Repository Pattern**: An abstraction layer over SurrealDB queries (`repo_query`, `repo_create`, `repo_update`, `repo_delete`) ensuring safe parameterization and connection management. [open_notebook/database/repository.py:103-190]()

Sources: [pyproject.toml:41-45](), [open_notebook/domain/notebook.py:8-8](), [open_notebook/domain/base.py:32-37](), [open_notebook/database/repository.py:103-190](), [tests/test_domain.py:18-18](), [tests/test_search_api.py:131-154]()

## Natural Language to Code Mapping

The following diagrams bridge the gap between conceptual system behavior and the specific code entities responsible for them.

### Chat Execution Workflow
This diagram shows how a user query flows through the domain and model integration logic.

```mermaid
graph LR
    Input[""User asks a question""] --> NotebookCtx["Notebook.get_context()"]
    
    subgraph "Domain Context Building"
        NotebookCtx --> GetSrc["Notebook.get_sources()"]
        NotebookCtx --> GetNotes["Notebook.get_notes()"]
    end
    
    subgraph "Model Integration"
        GetSrc --> MM["ModelManager"]
        MM --> ESP["esperanto (Library)"]
    end
    
    ESP --> AI["AI Provider Endpoint"]
    AI --> Output[""AI Response""]
```
Sources: [pyproject.toml:42-42](), [open_notebook/domain/notebook.py:34-82](), [tests/test_domain.py:18-18]()

### Notebook Deletion (Cascade Logic)
This diagram illustrates the cascade deletion preview and execution logic implemented in the domain layer to handle resources.

```mermaid
graph TD
    User[""Delete Notebook""] -- "notebook.get_delete_preview()" --> Preview["open_notebook/domain/notebook.py"]
    Preview -- "Calculates" --> Counts["note_count, exclusive_source_count"]
    
    User -- "notebook.delete()" --> DB_Logic["open_notebook/domain/base.py"]
    
    subgraph "Cascade Operations"
        DB_Logic --> DN["Delete linked Notes"]
        DB_Logic --> CS["Check reference counts for Sources"]
        CS -- "Exclusive" --> DS["Delete Exclusive Source"]
        CS -- "Shared" --> US["Unlink Source"]
    end
```
Sources: [open_notebook/domain/notebook.py:165-179](), [open_notebook/domain/base.py:32-37]()

## Data Flow & Implementation Details

### Repository Pattern (`ObjectModel`)
The system avoids direct DB drivers in domain logic. Instead, it uses `ObjectModel` to wrap repository functions.

| Method | Implementation Detail | Source |
| :--- | :--- | :--- |
| `get(id)` | Parses table name from ID and instantiates the correct subclass via `_get_class_by_table_name`. | [open_notebook/domain/base.py:106-127]() |
| `save()` | Validates the Pydantic model and performs either `repo_create` or `repo_update`. Updates timestamps. | [open_notebook/domain/base.py:154-171]() |
| `get_all(order_by)` | Implements regex-based validation on `order_by` strings to prevent SurrealQL injection. | [open_notebook/domain/base.py:40-71]() |

Sources: [open_notebook/domain/base.py:40-171]()

### Configuration & Persistence
The system uses environment variables and SurrealDB for persistent storage.

*   **Environment Configuration**: Configured via `.env` or environment variables such as `SURREAL_URL`, `OPEN_NOTEBOOK_ENCRYPTION_KEY`, and `OPEN_NOTEBOOK_CHUNK_SIZE`. [.env.example:10-24](), [.env.example:66-67]()
*   **Database Management**: SurrealDB is used as the primary data store, managed asynchronously through `db_connection()`. [open_notebook/database/repository.py:87-101]()

Sources: [.env.example:10-67](), [open_notebook/database/repository.py:87-101]()