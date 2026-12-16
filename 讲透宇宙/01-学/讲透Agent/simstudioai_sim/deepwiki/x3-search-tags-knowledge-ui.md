<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · extra page Search, Tags & Knowledge UI · fetched 2026-11-13 -->

# Search, Tags & Knowledge UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sim/app/api/knowledge/[id]/documents/[documentId]/chunks/route.ts](apps/sim/app/api/knowledge/[id]/documents/[documentId]/chunks/route.ts)
- [apps/sim/app/api/knowledge/[id]/documents/route.ts](apps/sim/app/api/knowledge/[id]/documents/route.ts)
- [apps/sim/app/api/knowledge/[id]/route.ts](apps/sim/app/api/knowledge/[id]/route.ts)
- [apps/sim/app/api/knowledge/route.ts](apps/sim/app/api/knowledge/route.ts)
- [apps/sim/app/api/knowledge/search/route.ts](apps/sim/app/api/knowledge/search/route.ts)
- [apps/sim/app/api/knowledge/utils.test.ts](apps/sim/app/api/knowledge/utils.test.ts)
- [apps/sim/app/api/knowledge/utils.ts](apps/sim/app/api/knowledge/utils.ts)
- [apps/sim/app/workspace/[workspaceId]/components/folders/folder-context-menu.tsx](apps/sim/app/workspace/[workspaceId]/components/folders/folder-context-menu.tsx)
- [apps/sim/app/workspace/[workspaceId]/components/index.ts](apps/sim/app/workspace/[workspaceId]/components/index.ts)
- [apps/sim/app/workspace/[workspaceId]/components/resource/resource-not-found.tsx](apps/sim/app/workspace/[workspaceId]/components/resource/resource-not-found.tsx)
- [apps/sim/app/workspace/[workspaceId]/components/resource/resource.tsx](apps/sim/app/workspace/[workspaceId]/components/resource/resource.tsx)
- [apps/sim/app/workspace/[workspaceId]/components/resource/selection-label.ts](apps/sim/app/workspace/[workspaceId]/components/resource/selection-label.ts)
- [apps/sim/app/workspace/[workspaceId]/files/components/file-row-context-menu/file-row-context-menu.tsx](apps/sim/app/workspace/[workspaceId]/files/components/file-row-context-menu/file-row-context-menu.tsx)
- [apps/sim/app/workspace/[workspaceId]/files/files.tsx](apps/sim/app/workspace/[workspaceId]/files/files.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/chunk-context-menu/chunk-context-menu.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/chunk-context-menu/chunk-context-menu.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/delete-chunk-modal/delete-chunk-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/delete-chunk-modal/delete-chunk-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/document-tags-modal/document-tags-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/document-tags-modal/document-tags-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/document.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/document.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/add-documents-modal/add-documents-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/add-documents-modal/add-documents-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/base-tags-modal/base-tags-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/base-tags-modal/base-tags-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/document-context-menu/document-context-menu.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/document-context-menu/document-context-menu.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/rename-document-modal/rename-document-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/[id]/components/rename-document-modal/rename-document-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/components/create-base-modal/create-base-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/components/create-base-modal/create-base-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/components/delete-knowledge-base-modal/delete-knowledge-base-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/components/delete-knowledge-base-modal/delete-knowledge-base-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/components/edit-knowledge-base-modal/edit-knowledge-base-modal.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/components/edit-knowledge-base-modal/edit-knowledge-base-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/components/knowledge-base-context-menu/knowledge-base-context-menu.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/components/knowledge-base-context-menu/knowledge-base-context-menu.tsx)
- [apps/sim/app/workspace/[workspaceId]/knowledge/hooks/use-knowledge-upload.ts](apps/sim/app/workspace/[workspaceId]/knowledge/hooks/use-knowledge-upload.ts)
- [apps/sim/app/workspace/[workspaceId]/knowledge/knowledge.tsx](apps/sim/app/workspace/[workspaceId]/knowledge/knowledge.tsx)
- [apps/sim/app/workspace/[workspaceId]/settings/components/api-keys/components/create-api-key-modal/create-api-key-modal.tsx](apps/sim/app/workspace/[workspaceId]/settings/components/api-keys/components/create-api-key-modal/create-api-key-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/tables/components/table-context-menu/table-context-menu.tsx](apps/sim/app/workspace/[workspaceId]/tables/components/table-context-menu/table-context-menu.tsx)
- [apps/sim/app/workspace/[workspaceId]/tables/tables.tsx](apps/sim/app/workspace/[workspaceId]/tables/tables.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/help-modal/help-modal.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/help-modal/help-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workspace-header/components/create-workspace-modal/create-workspace-modal.tsx](apps/sim/app/workspace/[workspaceId]/w/components/sidebar/components/workspace-header/components/create-workspace-modal/create-workspace-modal.tsx)
- [apps/sim/blocks/blocks/api_trigger.ts](apps/sim/blocks/blocks/api_trigger.ts)
- [apps/sim/blocks/blocks/chat_trigger.ts](apps/sim/blocks/blocks/chat_trigger.ts)
- [apps/sim/blocks/blocks/condition.ts](apps/sim/blocks/blocks/condition.ts)
- [apps/sim/blocks/blocks/input_trigger.ts](apps/sim/blocks/blocks/input_trigger.ts)
- [apps/sim/blocks/blocks/knowledge.ts](apps/sim/blocks/blocks/knowledge.ts)
- [apps/sim/blocks/blocks/manual_trigger.ts](apps/sim/blocks/blocks/manual_trigger.ts)
- [apps/sim/blocks/blocks/memory.ts](apps/sim/blocks/blocks/memory.ts)
- [apps/sim/blocks/blocks/schedule.ts](apps/sim/blocks/blocks/schedule.ts)
- [apps/sim/hooks/use-webhook-management.ts](apps/sim/hooks/use-webhook-management.ts)
- [apps/sim/lib/api/contracts/knowledge/search.ts](apps/sim/lib/api/contracts/knowledge/search.ts)
- [apps/sim/lib/billing/core/billing-attribution.ts](apps/sim/lib/billing/core/billing-attribution.ts)
- [apps/sim/lib/knowledge/__integration__/kb-block-search.integration.ts](apps/sim/lib/knowledge/__integration__/kb-block-search.integration.ts)
- [apps/sim/lib/knowledge/__integration__/search-latency.integration.ts](apps/sim/lib/knowledge/__integration__/search-latency.integration.ts)
- [apps/sim/lib/knowledge/access/availability.ts](apps/sim/lib/knowledge/access/availability.ts)
- [apps/sim/lib/knowledge/access/predicate.test.ts](apps/sim/lib/knowledge/access/predicate.test.ts)
- [apps/sim/lib/knowledge/access/predicate.ts](apps/sim/lib/knowledge/access/predicate.ts)
- [apps/sim/lib/knowledge/application/contexts.test.ts](apps/sim/lib/knowledge/application/contexts.test.ts)
- [apps/sim/lib/knowledge/application/contexts.ts](apps/sim/lib/knowledge/application/contexts.ts)
- [apps/sim/lib/knowledge/application/documents.test.ts](apps/sim/lib/knowledge/application/documents.test.ts)
- [apps/sim/lib/knowledge/application/search.test.ts](apps/sim/lib/knowledge/application/search.test.ts)
- [apps/sim/lib/knowledge/application/search.ts](apps/sim/lib/knowledge/application/search.ts)
- [apps/sim/lib/knowledge/documents/pdf-ocr-chunking.test.ts](apps/sim/lib/knowledge/documents/pdf-ocr-chunking.test.ts)
- [apps/sim/lib/knowledge/knowledge-base-reference.ts](apps/sim/lib/knowledge/knowledge-base-reference.ts)
- [apps/sim/lib/knowledge/search/budget.test.ts](apps/sim/lib/knowledge/search/budget.test.ts)
- [apps/sim/lib/knowledge/search/budget.ts](apps/sim/lib/knowledge/search/budget.ts)
- [apps/sim/lib/knowledge/search/diagnostics.ts](apps/sim/lib/knowledge/search/diagnostics.ts)
- [apps/sim/lib/knowledge/search/queries.test.ts](apps/sim/lib/knowledge/search/queries.test.ts)
- [apps/sim/lib/knowledge/search/queries.ts](apps/sim/lib/knowledge/search/queries.ts)
- [apps/sim/lib/knowledge/tags/service.test.ts](apps/sim/lib/knowledge/tags/service.test.ts)
- [apps/sim/lib/knowledge/tags/service.ts](apps/sim/lib/knowledge/tags/service.ts)
- [apps/sim/lib/knowledge/types.ts](apps/sim/lib/knowledge/types.ts)
- [apps/sim/tools/knowledge/create_document.ts](apps/sim/tools/knowledge/create_document.ts)
- [apps/sim/tools/knowledge/index.ts](apps/sim/tools/knowledge/index.ts)
- [apps/sim/tools/knowledge/search.ts](apps/sim/tools/knowledge/search.ts)
- [apps/sim/tools/knowledge/types.ts](apps/sim/tools/knowledge/types.ts)
- [apps/sim/tools/knowledge/upload_chunk.ts](apps/sim/tools/knowledge/upload_chunk.ts)
- [apps/sim/tools/knowledge/upsert_document.ts](apps/sim/tools/knowledge/upsert_document.ts)
- [apps/sim/tools/memory/add.ts](apps/sim/tools/memory/add.ts)
- [apps/sim/tools/memory/delete.ts](apps/sim/tools/memory/delete.ts)
- [apps/sim/tools/memory/get_all.ts](apps/sim/tools/memory/get_all.ts)
- [apps/sim/tools/memory/types.ts](apps/sim/tools/memory/types.ts)
- [turbo.json](turbo.json)

</details>



This page documents the vector and hybrid search queries, tag definitions, the knowledge base user interface (UI) components including bases, documents, chunks, related modals, and the Knowledge block with its tools in Sim Studio. It covers implementation details, data flows, key classes/functions, and integration points to give a technical understanding of how knowledge management operates within Sim.

---

## Purpose and Scope

The Knowledge subsystem in Sim enables AI agent workflows to integrate domain knowledge via vector/hybrid search over ingested documents broken into chunks, using tagged metadata for filtering. This section elaborates on:

- The vector and hybrid search query mechanisms.
- Tag definitions and their data structures.
- The Knowledge UI, covering the bases, documents, chunks views, and the modals for editing and managing these entities.
- The Knowledge block and its operations available in workflows.

---

## 1. Vector & Hybrid Search Queries

The knowledge base supports two primary search query modes:

- **Vector Search**: Semantic similarity search over document chunks using vector embeddings stored in PostgreSQL’s `pgvector` extension.
- **Hybrid Search**: Combines vector search with traditional full-text/keyword search for improved precision, using a reciprocal rank fusion (RRF) technique.

### Implementation

The search machinery consists of layered components executing SQL queries with embedding similarity conditions, full-text search, and tag-based structured filtering.

Key components/files involved:

- **API Route**: The REST API endpoint `POST /api/knowledge/search` is implemented in `apps/sim/app/api/knowledge/search/route.ts`. It handles request validation using Zod contracts, applies authorization via internal session authentication, and delegates the operation to the knowledgeOperations search use case. See [apps/sim/app/api/knowledge/search/route.ts:1-23]().

- **Search Use Case**: The main search logic is implemented in `lib/knowledge/application/search.ts`. It is responsible for applying defaults, resolving access scopes, generating embedding vectors, orchestrating retrieval legs, reranking results, usage billing enforcement, and error handling. The search supports both vector-only and hybrid retrieval modes with optional reranking models. See [apps/sim/lib/knowledge/application/search.ts:1-141]().

- **Queries Builder**: Detailed construction of SQL queries, including hybrid retrieval legs (vector, keyword, and tags), document visibility predicates, and deadline-bounded search stages occurs in `lib/knowledge/search/queries.ts`. This file manages how search candidates are gathered, ranked, and fused. See [apps/sim/lib/knowledge/search/queries.ts:1-175]().

- **Diagnostics and Instrumentation**: The search system's performance and progress metrics are tracked in `lib/knowledge/search/diagnostics.ts` enabling timing annotations across search stages. See [apps/sim/lib/knowledge/search/diagnostics.ts:1-160]().

### Search Input Parameters Overview

- `knowledgeBaseIds`: An array of knowledge base UUIDs to scope the search [apps/sim/lib/knowledge/application/search.ts:88-90]().
- `query`: Optional text query for keyword/full-text matching [apps/sim/lib/knowledge/application/search.ts:89]().
- `tagFilters`: Optional structured tag filters specifying conditions on tag value fields [apps/sim/lib/knowledge/application/search.ts:91-92]().
- `searchMode`: Specifies retrieval mode, either `'vector'`, `'hybrid'` or `'auto'` with eventual fallback [apps/sim/lib/knowledge/application/search.ts:93]().
- `topK`: Number of search results to return [apps/sim/lib/knowledge/application/search.ts:90]().
- Other flags include `vectorBudgetMs` (timeout for vector leg), reranker enablement, and usage tracking options.

### Search Flow Summary

1. The API endpoint parses input and authorizes the request.
2. `searchKnowledge` resolves the workspace and organization context, access grants, and prepares search parameters.
3. Multiple retrieval "legs" run in parallel or sequentially:
   - Vector leg: nearest neighbors search using `pgvector` similarity indexes.
   - Keyword leg: full-text search using PostgreSQL text search.
   - Tags leg: tag filters executed with SQL predicates.
4. Search candidates from all legs are fused using Reciprocal Rank Fusion (RRF) for result ordering.
5. Optionally, the results are re-scored by a reranker model if enabled and credentials available.
6. The final ordered list of chunks and documents is returned with metadata such as similarity scores, chunk indices, source URLs, tags, and token counts.
7. Execution budgets and timeouts ensure responsiveness under load.

---

## 2. Tag Definitions

Tags serve as key-value metadata filters on knowledge bases and documents to enable faceted search and refinement.

### Tag Definition Model

- Tags are defined as slots, each slot having a specific data type.
- Available slots include:
  - Text tags: `tag1` through `tag7`
  - Number tags: `number1` through `number5`
  - Date tags: `date1` through `date3`
  - Boolean tags: `boolean1` through `boolean3`
- These slots are enumerated in the constant `ALL_TAG_SLOTS` [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx:46-50]().
- `getFieldTypeForSlot` maps the tag slot to its field type enabling corresponding UI input types and filter operators.
- The tag definitions carry constraints such as optional allowed values and display labels to drive UI display and filtering logic.
- Tag filters are resolved to SQL predicates via `getStructuredTagFilters` used in search queries.

### Tag Loading and Usage

- The React hook `useKnowledgeBaseTagDefinitions` provides the tag schema and definitions for a knowledge base, enabling dynamic rendering of tag filters or tag modals in UI [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx:121-124]().
- Tag-related components like `BaseTagsModal` and `DocumentTagsModal` depend on these definitions to render the field inputs and validate user data.

---

## 3. Knowledge Base UI

The UI organizes the Knowledge data into a hierarchy and offers rich interactions for users to manage knowledge bases, documents, and chunks.

### 3.1 KnowledgeBase.tsx

- Located at `apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx`.
- Implements a React client component managing:
  - Displaying the list of documents in a knowledge base with pagination (default 50 per page).
  - Sorting documents by several keys, including creation date, token counts, and indexing status using `kbDocumentSortParams`.
  - Filtering documents via tag-based filters, status filters, and connector sync states.
  - Bulk document actions such as deletion and export triggered via toolbar buttons.
  - Interaction with connector lists showing source sync status, enabling adding or deleting connectors.
  - Inline renaming of knowledge bases and documents with hooks like `useInlineRename`.
- Integrates with React contexts for permissions (`useUserPermissionsContext`) and posthog analytics events.
- Contains several modals:
  - `CreateBaseModal`, `EditKnowledgeBaseModal`, `DeleteKnowledgeBaseModal`
  - `BaseTagsModal` for base-level tag management
  - `AddDocumentsModal` and `AddConnectorModal` for importing data and connectors
- Uses resource list UI patterns shared across the app with `Resource` components, selection management, and drag-and-drop folder navigation [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx:1-182]().

### 3.2 Document.tsx

- Located at `apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/document.tsx`.
- Displays a single document's metadata:
  - Name, document icon, indexing status badges (e.g., enabled, disabled, failed).
  - Tokens count, source information, sync connector info.
  - Tags associated with the document, editable via `DocumentTagsModal`.
- Displays the document chunks in a searchable and sortable resource table supporting:
  - Free text chunk search with debounced URL syncing.
  - Sorting by chunk content, index, token count, and status.
  - Inline chunk editing using `ChunkEditor`.
- Includes modals for chunk management:
  - `DeleteChunkModal` for confirmation dialogs.
- Manages chunk deletion, update, and bulk chunk operations with React Query mutation hooks [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/document.tsx:80-194]().

### 3.3 Chunk Editor and Related UI Components

- `ChunkEditor` provides chunk content editing with token count display and validation. [Imported in document.tsx]
- `ChunkContextMenu` supplies context menu items for chunk-level actions such as delete or copy.
- Modals guard destructive operations and promote safety.

### 3.4 Modals and Context Menus

The knowledge UI uses modals extensively to edit tags, rename entities, or perform import/export workflows:

- `BaseTagsModal` for knowledge base tag schema configuration.
- `DocumentTagsModal` for document tag editing.
- Connector management appears via `AddConnectorModal`.
- Context menus on bases, documents, and chunks provide action menus contextual to user permissions and selection state.

---

## 4. Knowledge Block & Tools

The Knowledge block exposes knowledge management capabilities to AI workflows as discrete operations.

### KnowledgeBlock Configuration

- Defined in `apps/sim/blocks/blocks/knowledge.ts`.
- Supports many distinct operations:

| Operation       | Description                                       |
|-----------------|-------------------------------------------------|
| `search`        | Perform vector or hybrid search                  |
| `list_documents`| Enumerate documents in a knowledge base         |
| `get_document`  | Retrieve detailed document info                   |
| `create_document`| Create a new document                             |
| `upsert_document`| Create or update an existing document            |
| `delete_document`| Delete a document                                |
| `list_chunks`   | List document chunks                              |
| `upload_chunk`  | Add a chunk to a document                         |
| `update_chunk`  | Edit a chunk                                     |
| `delete_chunk`  | Delete a chunk                                   |
| `list_tags`     | List tag definitions on the knowledge base       |
| `list_connectors`| List connectors syncing into the knowledge base |
| `get_connector` | Details of a specific connector                   |
| `trigger_sync`  | Start sync operation on a connector               |

- Canonical configuration fields include:
  - Knowledge base selectors: `knowledgeBaseSelector` (basic) and `manualKnowledgeBaseId` (advanced).
  - Document selectors consistently reference knowledge base context.
  - Parameters for queries, tag filters, limits (`topK`), and retrieval modes (`auto`, `hybrid`, `vector`).
- Supports advanced and basic modes for field inputs with conditional rendering logic.
- Integrates with API and service layers to perform underlying CRUD and search operations [apps/sim/blocks/blocks/knowledge.ts:15-172]().

---

## 5. Data Flow and Mermaid Diagrams

### Data Entities and Flow Overview

```mermaid
graph TD
  subgraph KnowledgeSystem
    KB[KnowledgeBases]
    Docs[Documents]
    Chunks[Chunks]
    Connectors[Connectors (External Sync)]
  end

  Connectors --> Docs
  KB --> Docs --> Chunks
  Users[Users & AI Workflows] --> KB
  Users --> Connectors
  Users --> SearchUI[Search UI & Knowledge Block]
  SearchUI -->|Query + Tag Filters| SearchEngine[Vector & Hybrid Search Engine]
  SearchEngine --> Docs
  SearchEngine --> Chunks
  KB --> Tags[Tag Definitions]

```

### Diagram 1: Natural Language Search Flow to Code Entities

```mermaid
graph TD
  NLQuery["NaturalLanguageSearchQuery"] -->|"APIRequest"| KnowledgeSearchRoute["POST /api/knowledge/search (apps/sim/app/api/knowledge/search/route.ts)"]
  KnowledgeSearchRoute -->|"Invokes"| SearchUseCase["searchKnowledge() (lib/knowledge/application/search.ts)"]
  SearchUseCase -->|"Calls"| RetrievalQuery["retrieveKnowledgeSearch() (lib/knowledge/search/queries.ts)"]
  RetrievalQuery -->|"Executes"| VectorSearchQuery["VectorSearchQuery (pgvector HNSW index)"]
  RetrievalQuery -->|"Executes"| FullTextSearchQuery["FullTextSearchQuery (tsvector)"]
  RetrievalQuery -->|"Applies"| TagFilterLogic["getStructuredTagFilters (SQL Predicates)"]

  RetrievalQuery -.->|"Returns Chunks & Documents"| SearchResults["SearchResults (Chunks & Documents)"]
```

### Diagram 2: Knowledge Base and Tag Management to Code Entities

```mermaid
graph TD
  UserUI["KnowledgeBase Component (apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx)"] -->|"Fetches KB"| useKnowledgeBasesList["useKnowledgeBasesList (hook, apps/sim/hooks/kb/use-knowledge.ts)"]
  UserUI -->|"Mutates KB"| mutateKnowledgeBase["useUpdateKnowledgeBase / useDeleteKnowledgeBase mutations (apps/sim/hooks/queries/kb/knowledge.ts)"]
  UserUI -->|"Reads Tag Definitions"| useKnowledgeBaseTagDefinitions["useKnowledgeBaseTagDefinitions (hook)"]
  UserUI -->|"Opens Tag Modal"| BaseTagsModal["BaseTagsModal Component"]

  useKnowledgeBasesList -->|"Queries Service"| KnowledgeService["lib/knowledge/service.ts"]
  useKnowledgeBaseTagDefinitions -->|"Loads Definitions"| TagDefinitionsData["Tag Definitions Data Layer"]
  mutateKnowledgeBase -->|"Calls DB"| KnowledgeService
```

### Diagram 3: Knowledge Block Operations Mapping

```mermaid
graph LR
  KnowledgeBlock["KnowledgeBlock (apps/sim/blocks/blocks/knowledge.ts)"] -->|"Operation: search"| SearchUseCase["searchKnowledge() (lib/knowledge/application/search.ts)"]
  KnowledgeBlock -->|"Operation: list_documents"| listDocumentsUseCase["listKnowledgeDocuments"]
  KnowledgeBlock -->|"Operation: get_document"| getDocumentUseCase["getKnowledgeDocument"]
  KnowledgeBlock -->|"Operation: list_chunks"| listChunksUseCase["listDocumentChunks"]
  KnowledgeBlock -->|"Operation: list_tags"| listTagsUseCase["listKnowledgeTags"]
  KnowledgeBlock -->|"Operation: list_connectors"| listConnectorsUseCase["listKnowledgeConnectors"]
```

---

## 6. Key Classes, Functions and Hooks

- **Hooks**:
  - `useKnowledgeBasesList` — Loads paginated knowledge bases and folders for UI [apps/sim/app/workspace/[workspaceId]/knowledge/knowledge.tsx:88-115]().
  - `useKnowledgeBaseDocuments` — Fetches documents for a knowledge base with filters and pagination [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx:116-121]().
  - `useKnowledgeBaseTagDefinitions` — Retrieves tag definitions for a knowledge base [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx:121-124]().
  - `useDocument`, `useDocumentChunks` — Fetch document details and their chunks [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/document.tsx:64-90]().
  - Mutation hooks: `useUpdateDocument`, `useDeleteDocument`, `useBulkDocumentOperation` for document CRUD [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx:127-134]().

- **API Handlers**:
  - `POST /api/knowledge/search` — The search route endpoint function uses internal session authentication and delegates to the `searchLiveKnowledge` use case [apps/sim/app/api/knowledge/search/route.ts]().

- **Service Layer**:
  - The knowledge service layer exists in `lib/knowledge/service.ts` managing domain logic, data validation, and database interactions [not shown; referenced in hooks].

- **Knowledge Block**:
  - The declarative configuration of the block `KnowledgeBlock` defining all supported operations and fields is found in `apps/sim/blocks/blocks/knowledge.ts` [apps/sim/blocks/blocks/knowledge.ts]().

---

## 7. Knowledge UI Component Structure

| Component Name           | Description                                   | Location                                                                                     |
|--------------------------|-----------------------------------------------|----------------------------------------------------------------------------------------------|
| `KnowledgeBase`          | Lists knowledge bases with folder, filters   | `app/workspace/[workspaceId]/knowledge/knowledge.tsx` [apps/sim/app/workspace/[workspaceId]/knowledge/knowledge.tsx]() |
| `BaseTagsModal`          | Modal to edit base tags                       | `app/workspace/[workspaceId]/knowledge/[id]/components/base-tags-modal/base-tags-modal.tsx`  |
| `Document`               | Shows document details, chunks, tags         | `app/workspace/[workspaceId]/knowledge/[id]/[documentId]/document.tsx` [apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/document.tsx]() |
| `DocumentTagsModal`      | Modal for document tag management             | `app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/document-tags-modal/document-tags-modal.tsx` |
| `ChunkEditor`            | Editor for document chunks                     | `app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/chunk-editor/chunk-editor.tsx` |
| `ChunkContextMenu`       | Context menu for chunk actions                 | `app/workspace/[workspaceId]/knowledge/[id]/[documentId]/components/chunk-context-menu.tsx`   |
| `CreateBaseModal`        | Create new knowledge base modal               | `app/workspace/[workspaceId]/knowledge/components/create-base-modal/create-base-modal.tsx`  |
| `EditKnowledgeBaseModal` | Edit existing knowledge base                   | `app/workspace/[workspaceId]/knowledge/components/edit-knowledge-base-modal/edit-knowledge-base-modal.tsx` |
| `KnowledgeBaseContextMenu` | Right-click knowledge base action menu      | `app/workspace/[workspaceId]/knowledge/components/knowledge-base-context-menu/knowledge-base-context-menu.tsx` |

---

## Summary

The Sim Studio knowledge subsystem enables rich domain knowledge integration into AI workflows via a scalable vector and hybrid search infrastructure backed by PostgreSQL with vector embeddings. Metadata tagging is central to filtering and search precision. The knowledge UI hierarchy — knowledge bases, documents, chunks — provides intuitive management, editing, and tagging capabilities enhanced by modals and context menus. The Knowledge block exposes this functionality to workflow authors via a rich operation set. All data flows are carefully budgeted, secure, and instrumented for performance tracing.

---

# Sources

- `apps/sim/app/workspace/[workspaceId]/knowledge/[id]/base.tsx`
- `apps/sim/lib/knowledge/search/queries.ts`
- `apps/sim/app/workspace/[workspaceId]/files/files.tsx`
- `apps/sim/lib/knowledge/search/queries.test.ts`
- `apps/sim/lib/knowledge/search/diagnostics.ts`
- `apps/sim/app/workspace/[workspaceId]/knowledge/[id]/[documentId]/document.tsx`
- `apps/sim/lib/knowledge/__integration__/search-latency.integration.ts`
- `apps/sim/app/workspace/[workspaceId]/knowledge/knowledge.tsx`
- `apps/sim/app/api/knowledge/search/route.ts`
- `apps/sim/lib/knowledge/application/search.ts`
- `apps/sim/blocks/blocks/knowledge.ts`

---

