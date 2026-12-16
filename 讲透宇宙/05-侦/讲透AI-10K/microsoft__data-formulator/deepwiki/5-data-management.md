<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/data-formulator · page 5 Data Management · fetched 2026-11-19 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ComponentType.tsx](src/components/ComponentType.tsx)
- [src/views/DBTableManager.tsx](src/views/DBTableManager.tsx)
- [src/views/UnifiedDataUploadDialog.tsx](src/views/UnifiedDataUploadDialog.tsx)

</details>



## Purpose and Scope

This page documents the data storage, loading, and persistence layer of Data Formulator. The system uses **DuckDB** as its primary storage engine with session-based isolation, provides an extensible **data loader framework** for connecting to external data sources, and implements an **auto-refresh mechanism** for live data tracking.

For information about data transformations and AI-generated code execution, see [Data Transformation Pipeline](#6.3). For details on data lineage and provenance tracking, see [Data Provenance and Derivation](#7.4).

---

## DuckDB Integration and Workspace Storage

Data Formulator uses DuckDB as a session-based SQL engine. Depending on the deployment mode, data is stored in a local workspace directory, an ephemeral temp path, or Azure Blob Storage.

For details, see [DuckDB Integration and Workspace Storage](#5.3).

### Workspace Architecture
The `WorkspaceManager` coordinates storage across different backends. In local mode, it manages a directory containing:
- `workspace.yaml`: Workspace metadata.
- `session_state.json`: The serialized Redux state.
- `*.parquet`: Data tables stored in Parquet format for efficient DuckDB access.

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:68-112](), [src/components/ComponentType.tsx:94-128]()

---

## Database Table Manager

The `DBManagerPane` component is the primary interface for managing the underlying database state. It allows users to view available tables, manage connections, and inspect schema metadata.

For details, see [Database Table Manager](#5.1).

### Component Structure

```mermaid
graph TB
    subgraph "DBManagerPane [src/views/DBTableManager.tsx]"
        TableSelection["DataSourceSidebar<br/>(Sources/Sessions/Knowledge)"]
        MainContent["Table Details Panel"]
    end
    
    subgraph "DataSourceSidebar"
        Tree["VirtualizedCatalogTree<br/>(Browse Tables/Views)"]
        ActionButtons["Import/Export/Reset DB"]
    end
    
    subgraph "Table Details"
        Preview["MultiTablePreview<br/>(Data Grid)"]
        LoaderForm["DataLoaderForm<br/>(Connection Config)"]
    end
    
    TableSelection --> Tree
    MainContent --> Preview
    MainContent --> LoaderForm
```

**Sources:** [src/views/DBTableManager.tsx:88-126](), [src/views/DBTableManager.tsx:185-216]()

---

## External Data Loaders

Data Formulator features a plugin-based architecture for connecting to external data sources including PostgreSQL, MySQL, BigQuery, Snowflake, and cloud storage.

For details, see [External Data Loaders](#5.2).

### Loader Workflow
1. **Discovery**: The frontend queries available loaders via the `CONNECTOR_URLS` [src/views/UnifiedDataUploadDialog.tsx:50]().
2. **Configuration**: The `DataLoaderForm` dynamically renders fields based on `paramDefs` provided by the backend [src/views/DBTableManager.tsx:92]().
3. **Ingestion**: Data is fetched and registered into the local DuckDB instance.

**Sources:** [src/views/DBTableManager.tsx:88-126](), [src/views/UnifiedDataUploadDialog.tsx:54-68]()

---

## Data Refresh and Live Data

To support real-time exploration, Data Formulator implements an auto-refresh mechanism for external sources.

For details, see [Data Refresh and Live Data](#5.4).

### Refresh Propagation
- **Content Hashing**: The system computes hashes to detect changes without downloading entire datasets [src/views/DBTableManager.tsx:978-1030]().
- **Refresh Dialog**: Users are prompted via `RefreshDataDialog` when source data changes are detected.
- **Row Limits**: The system enforces `MAX_IMPORT_ROWS` to maintain performance during live updates.

**Sources:** [src/views/DBTableManager.tsx:1230-1248](), [src/views/UnifiedDataUploadDialog.tsx:55-65]()

---

## Catalog Metadata and Knowledge System

The system maintains a catalog of all accessible data sources and a "Knowledge Store" for user-defined rules and domain-specific context.

For details, see [Catalog Metadata and Knowledge System](#5.5).

### Metadata Sync
The system uses the `sync-catalog-metadata` endpoint to keep the `VirtualizedCatalogTree` up to date with external schemas. This metadata is injected into LLM prompts to help the Analyst Agent understand available data structures.

**Sources:** [src/views/DBTableManager.tsx:100-110](), [src/components/ComponentType.tsx:43-90]()

---

## Data Ingestion Interfaces

The `UnifiedDataUploadDialog` serves as the entry point for all data types, supporting file uploads, URL imports, and AI-powered data extraction.

### Unified Upload Flow

```mermaid
graph LR
    subgraph "UnifiedDataUploadDialog [src/views/UnifiedDataUploadDialog.tsx]"
        TabMenu["UploadTabType<br/>(upload|paste|database|extract)"]
        ChatInterface["DataLoadingChat<br/>(NL Data Extraction)"]
        LocalLink["Local Folder Linking"]
    end
    
    subgraph "Processing [src/data/utils.ts]"
        TextProc["createTableFromText"]
        ObjProc["createTableFromObjectArray"]
    end
    
    TabMenu --> TextProc
    ChatInterface --> ObjProc
    LocalLink --> DuckDB["DuckDB Workspace"]
```

**Sources:** [src/views/UnifiedDataUploadDialog.tsx:68-91](), [src/views/UnifiedDataUploadDialog.tsx:138-187](), [src/data/utils.ts:44]()

---

