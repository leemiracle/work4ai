<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 11 Marketplace & Export/Import · fetched 2026-11-13 -->

# Marketplace & Export/Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/marketplaces/chatflows/Context Chat Engine.json](packages/server/marketplaces/chatflows/Context Chat Engine.json)
- [packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json](packages/server/marketplaces/chatflows/Conversational Retrieval QA Chain.json)
- [packages/server/marketplaces/chatflows/Local QnA.json](packages/server/marketplaces/chatflows/Local QnA.json)

</details>



This section covers the mechanisms for distributing, moving, and managing data within Flowise. This includes the Marketplace for pre-built templates, the Export/Import system for workspace portability, and the Document Store for centralized vector data management.

## System Overview

Flowise provides a robust set of features to handle the lifecycle of chatflows and related entities. While the canvas allows for manual creation, these systems enable users to leverage community knowledge, migrate between environments, and manage large-scale document ingestion.

### High-Level Interaction Diagram

The following diagram illustrates how the Marketplace, Export/Import service (`exportImportService`), and Document Store (`documentStoreService`) interact with core database entities (`databaseEntities`).

"Marketplace & Data Management Flow"
```mermaid
graph TD
    subgraph "Marketplace_Space"
        MP_JSON["JSON Templates"] -- "Import" --> CF_ENTITY["ChatFlow Entity"]
    end

    subgraph "Export_Import_Space"
        UI_EXP["ProfileSection UI"] -- "Trigger" --> EXP_SRV["exportImportService"]
        EXP_SRV -- "Fetch/Save" --> DB_ENTITIES["databaseEntities"]
        DB_ENTITIES -- "Serialize" --> EXP_JSON["ExportData.json"]
    end

    subgraph "Document_Store_Space"
        DS_UI["DocumentStoreDetail UI"] -- "Configure" --> DS_SRV["documentStoreService"]
        DS_SRV -- "Load/Split" --> DS_CHUNKS["DocumentStoreFileChunk"]
        DS_CHUNKS -- "Upsert" --> VS_PROV["Vector Store Providers"]
    end

    CF_ENTITY --> DB_ENTITIES["databaseEntities"]
    DB_ENTITIES --> DS_SRV["documentStoreService"]
```
Sources: [packages/server/src/services/export-import/index.ts:48-64](), [packages/server/src/services/documentstore/index.ts:110-113](), [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:57-71](), [packages/server/src/utils/index.ts:51-51]()

---

## Marketplace & Template Flows

The Marketplace serves as a repository of pre-configured chatflow templates. These templates demonstrate best practices for various use cases like RAG (Retrieval Augmented Generation), SQL agents, and conversational chains.

*   **Storage**: Templates are stored as static JSON files within the server package (e.g., `packages/server/marketplaces/`).
*   **Preview**: Users can preview the node structure and configuration before importing using the `MarketplaceCanvas` component.
*   **Import**: Importing a template creates a new `ChatFlow` entity in the user's workspace, duplicating the node logic and layout defined in the JSON file.

For details on template structure and the marketplace UI, see [Marketplace & Template Flows](#11.1).

**Key Components:**
*   `MarketplaceTable`: UI component for listing available templates.
*   `MarketplaceCanvas`: Specialized canvas component for viewing template structures.
*   `marketplacesService`: Server-side logic for retrieving templates and custom templates [packages/server/src/services/export-import/index.ts:26-26]().

Sources: [packages/server/src/services/export-import/index.ts:135-135]()

---

## Document Store

The Document Store is a centralized feature for managing unstructured data. Unlike standard RAG flows where loaders are tied to a specific chatflow, the Document Store allows for persistent document management that can be reused across multiple flows.

*   **Workflow**: Loaders (e.g., `pdfFile`, `docxFile`) ingest data [packages/server/src/Interface.DocumentStore.ts:197-208](), which is then processed by Text Splitters into chunks.
*   **Persistence**: Chunks are stored in the `DocumentStoreFileChunk` entity [packages/server/src/Interface.DocumentStore.ts:34-41]() before being pushed to a Vector Store.
*   **Status Management**: Stores transition through states like `EMPTY_SYNC`, `SYNCING`, `STALE`, and `UPSERTED` [packages/server/src/Interface.DocumentStore.ts:9-17]().

For details on the document store lifecycle and vector integration, see [Document Store](#11.2).

**Code Reference:**
*   `documentStoreService`: Core logic for CRUD and document processing [packages/server/src/services/documentstore/index.ts:60-108]().
*   `DocumentStoreDTO`: Data transfer object for store configuration and entity conversion [packages/server/src/Interface.DocumentStore.ts:228-248]().
*   `documentStoreController`: Express controller handling API requests for stores and chunks [packages/server/src/controllers/documentstore/index.ts:11-43]().

"Document Store Entity Mapping"
```mermaid
classDiagram
    class DocumentStore {
        +String id
        +String name
        +String loaders
        +String vectorStoreConfig
        +DocumentStoreStatus status
    }
    class DocumentStoreFileChunk {
        +String id
        +String docId
        +String storeId
        +String pageContent
        +String metadata
    }
    class DocumentStoreService {
        +createDocumentStore()
        +deleteLoaderFromDocumentStore()
        +getDocumentStoreFileChunks()
    }
    DocumentStore "1" --> "*" DocumentStoreFileChunk : "contains"
    DocumentStoreService ..> DocumentStore : "manages"
```
Sources: [packages/server/src/services/documentstore/index.ts:110-113](), [packages/server/src/Interface.DocumentStore.ts:19-32](), [packages/server/src/Interface.DocumentStore.ts:34-41]()

---

## Export & Import

Flowise supports full workspace portability through the `exportImportService`. This allows users to backup their entire environment or migrate specific assets between local and production instances.

*   **Scope**: Supports `ChatFlow`, `AgentFlow`, `Assistant`, `Tool`, `Variable`, and `DocumentStore` entities [packages/server/src/services/export-import/index.ts:48-64]().
*   **Mechanism**: The system generates a single `ExportData.json` containing serialized versions of database entities [packages/server/src/services/export-import/index.ts:93-94]().
*   **Selective Export**: The UI allows users to select specific categories of data to include in the export bundle [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:57-71]().

For details on the export utility and API endpoints, see [Export & Import](#11.3).

**Code Reference:**
*   `exportImportService`: Handles the aggregation and parsing of workspace data [packages/server/src/services/export-import/index.ts:94-135]().
*   `ExportInput`: Type definition for selecting which entities to export [packages/server/src/services/export-import/index.ts:32-46]().
*   `exportData` (UI): Utility function to sanitize data before export [packages/ui/src/utils/exportImport.js:108-130]().

"Export Service Logic"
```mermaid
graph LR
    subgraph "UI_Layer"
        UI["ProfileSection.jsx"] -- "onExport(selectedData)" --> U_UTIL["exportImport.js"]
    end
    subgraph "Service_Layer"
        U_UTIL -- "POST /api/v1/export" --> S["exportData()"]
        S --> CFS["chatflowService"]
        S --> TS["toolsService"]
        S --> DSS["documentStoreService"]
        S --> VS["variableService"]
    end
    subgraph "Output"
        CFS & TS & DSS & VS --> JSON["ExportData.json"]
    end
```
Sources: [packages/server/src/services/export-import/index.ts:94-135](), [packages/ui/src/layout/MainLayout/Header/ProfileSection/index.jsx:153-163](), [packages/ui/src/utils/exportImport.js:108-130]()

---

## Child Pages

| Page | Description |
| --- | --- |
| [Marketplace & Template Flows](#11.1) | Detailed guide on pre-built templates and the marketplace UI. |
| [Document Store](#11.2) | Technical deep-dive into document ingestion, chunking, and vector storage. |
| [Export & Import](#11.3) | Guide on the export/import service, data serialization, and workspace sharing. |

---

