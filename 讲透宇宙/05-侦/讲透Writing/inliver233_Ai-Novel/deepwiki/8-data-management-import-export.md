<!-- source: DeepWiki mcp.deepwiki.com · repo inliver233/Ai-Novel · page 8 Data Management & Import/Export · fetched 2026-11-12 -->

# Data Management & Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/routes/tables.py
- backend/tests/test_tables_schema_alias.py
- frontend/src/components/prompts/LlmPresetPanel.tsx
- frontend/src/components/prompts/llmConnectionState.test.ts
- frontend/src/components/prompts/llmConnectionState.ts
- frontend/src/pages/ImportPage.tsx
- frontend/src/pages/SearchPage.tsx
- frontend/src/pages/importState.test.ts
- frontend/src/pages/importState.ts

</details>



This section covers the lifecycle of external and internal data within the Ai-Novel ecosystem. It encompasses the ingestion of reference documents, the management of structured numeric data, and the retrieval/distribution of project assets through search and export utilities.

## Overview

The system treats data not just as static storage but as active context for the LLM. Data management is divided into three primary functional areas:

1.  **Knowledge Ingestion**: Transforming raw files (PDF, TXT, etc.) into vector embeddings and structured proposals for the World Book and Story Memory.
2.  **Structured Data**: Managing numeric and tabular information with strict schema enforcement, allowing AI-driven updates to complex datasets (e.g., character stats, inventory).
3.  **Discovery & Portability**: Full-text search across all entity types and the ability to export entire projects as portable bundles.

### System Data Flow

The following diagram illustrates how external data is ingested and flows into the core project entities.

**Data Ingestion and Entity Mapping**
```mermaid
graph TD
    subgraph "External Space"
        "Raw_File[.txt, .pdf]" --> "Upload_Action"
    end

    subgraph "Code Entity Space (Ingestion Pipeline)"
        "Upload_Action" --> "ImportPage"
        "ImportPage" -- "POST /api/projects/:id/imports" --> "ImportDocument_Model[ImportDocument]"
        "ImportDocument_Model" --> "Vector_Ingest_Service"
        "ImportDocument_Model" --> "Proposal_Generator"
    end

    subgraph "Project Knowledge Space"
        "Vector_Ingest_Service" --> "Vector_Store[pgvector/Chroma]"
        "Proposal_Generator" -- "WorldBookProposal" --> "WorldBookEntry_Model[WorldBookEntry]"
        "Proposal_Generator" -- "StoryMemoryProposal" --> "StoryMemory_Model[StoryMemory]"
    end

    "SearchPage" -- "query" --> "FTS_Index_Service"
    "FTS_Index_Service" --> "Project_Bundle_Export"
```
Sources: [frontend/src/pages/ImportPage.tsx:11-24](), [frontend/src/pages/importState.ts:1-15](), [backend/app/api/routes/tables.py:15-18]().

---

## 8.1 Document Import & RAG Ingestion

The ingestion pipeline handles the transition of unstructured text into the project's knowledge base. When a file is uploaded, it creates an `ImportDocument` which tracks the lifecycle from `queued` to `done` [frontend/src/pages/importState.ts:23-32](). 

Key features include:
*   **File-to-Chunk Pipeline**: Automatic segmentation of documents for vector storage.
*   **AI Proposals**: The system generates "proposals" for new World Book entries or Story Memories based on the imported content [frontend/src/pages/ImportPage.tsx:14-16]().
*   **Reconciliation**: The `mergeImportDocuments` utility handles state synchronization between the frontend and backend during long-running ingest tasks [frontend/src/pages/importState.ts:50-76]().

For details, see [Document Import & RAG Ingestion](#8.1).

---

## 8.2 Numeric Tables & AI Updates

Numeric tables provide a way to track structured data that requires more precision than standard prose. This is managed via the `ProjectTable` and `ProjectTableRow` models [backend/app/api/routes/tables.py:16-16]().

Key technical constraints:
*   **Schema Enforcement**: Supports `string`, `number`, `boolean`, `md`, and `json` types [backend/app/api/routes/tables.py:24-24]().
*   **Validation**: Strict row validation ensures data integrity against the defined `ProjectTable.schema_json` [backend/app/api/routes/tables.py:89-149]().
*   **AI Integration**: The `table_ai_update_service` allows the LLM to update specific rows (e.g., deducting gold from an inventory table after a scene) [backend/app/api/routes/tables.py:18-18]().

**Numeric Table Entity Relationship**
```mermaid
classDiagram
    class ProjectTable {
        +String table_key
        +JSON schema_json
        +Integer schema_version
        +Boolean auto_update_enabled
    }
    class ProjectTableRow {
        +Integer row_index
        +JSON data
    }
    class TableAiUpdateService {
        +schedule_table_ai_update_task()
    }

    ProjectTable "1" -- "*" ProjectTableRow : contains
    TableAiUpdateService ..> ProjectTable : updates
```
Sources: [backend/app/api/routes/tables.py:16-18](), [backend/app/api/routes/tables.py:152-168]().

For details, see [Numeric Tables & AI Updates](#8.2).

---

## 8.3 Search, Export & Glossary

The discovery layer provides a unified interface for finding information across the entire project.

*   **Global Search**: The `SearchPage` queries a wide range of entities including Chapters, Outlines, World Book entries, and even specific Memory Evidence [frontend/src/pages/SearchPage.tsx:26-37]().
*   **Full-Text Search (FTS)**: Uses a dedicated indexing service to provide snippets and jump URLs for rapid navigation [frontend/src/pages/SearchPage.tsx:10-17]().
*   **Project Bundles**: Facilitates the export of project data into JSON or Markdown formats for backup or external use.
*   **Glossary**: Manages specialized terminology to ensure consistency in AI generation.

For details, see [Search, Export & Glossary](#8.3).

---

### Related Services & Components

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| **Import Logic** | `frontend/src/pages/importState.ts` | State management for document ingestion. |
| **Table API** | `backend/app/api/routes/tables.py` | Backend CRUD and validation for numeric tables. |
| **Search UI** | `frontend/src/pages/SearchPage.tsx` | Frontend interface for multi-source search. |
| **LLM Access State** | `frontend/src/components/prompts/llmConnectionState.ts` | Logic to verify if LLM is ready for data-driven tasks. |

Sources: [frontend/src/pages/importState.ts:1-15](), [backend/app/api/routes/tables.py:1-20](), [frontend/src/pages/SearchPage.tsx:1-50](), [frontend/src/components/prompts/llmConnectionState.ts:5-14]().

---

