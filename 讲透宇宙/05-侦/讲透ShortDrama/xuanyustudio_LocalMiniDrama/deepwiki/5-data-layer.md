<!-- source: DeepWiki mcp.deepwiki.com · repo xuanyustudio/LocalMiniDrama · page 5 Data Layer · fetched 2026-11-12 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend-node/migrations/01_init.sql
- backend-node/migrations/09_scene_prop_libraries.sql
- backend-node/migrations/22_library_source_id.sql
- backend-node/src/db/migrate.js
- backend-node/src/services/libraryDedup.js

</details>



The Data Layer of LocalMiniDrama is built on a local **SQLite** architecture, managed through the `better-sqlite3` driver. It provides a persistent, relational storage system for the entire production pipeline—from high-level drama metadata to granular storyboard prompts and asynchronous task statuses.

## Overview and Persistence Strategy

LocalMiniDrama uses a single-file SQLite database (typically `data.db`) to ensure project portability and low-latency access for the Node.js backend. The system employs a "Service-Repository" pattern where services interact with the database to manage the lifecycle of media assets and AI-generated content.

### Core Data Entities

The system bridges natural language concepts (like "Dramas" and "Characters") into structured SQL entities.

**Entity Mapping: Natural Language to Code Space**

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Drama Project"]
        B["Episode"]
        C["Storyboard Shot"]
        D["Character Identity"]
    end

    subgraph "Code Entity Space (SQLite Tables)"
        A1["Table: dramas"]
        B1["Table: episodes"]
        C1["Table: storyboards"]
        D1["Table: characters"]
        E1["Table: character_libraries"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- E1
    
    A1 -- "1:N" --> B1
    B1 -- "1:N" --> C1
    D1 -- "N:M" --> B1
```
*Sources: [backend-node/migrations/01_init.sql:3-83](), [backend-node/src/db/migrate.js:101-150]()*

---

## Database Schema and Migrations

The database evolution is managed through a sequence of SQL migration files located in the `backend-node/migrations/` directory. 

### Migration Execution
At startup, the system executes `runMigrations` to apply incremental `.sql` files in alphanumeric order [backend-node/src/db/migrate.js:36-56](). To prevent runtime errors caused by missing columns in older databases, the system also implements an idempotent `ensureAllColumns` safety net [backend-node/src/db/migrate.js:99-115]().

### Key Table Groups
*   **Project Structure**: `dramas`, `episodes`, and `storyboards` form the hierarchical core of the application [backend-node/migrations/01_init.sql:3-60]().
*   **Asset Management**: `characters`, `scenes`, and `props` store drama-specific metadata, while `character_libraries`, `scene_libraries`, and `prop_libraries` act as global reusable repositories [backend-node/migrations/01_init.sql:231-280]().
*   **Generation Lifecycle**: `image_generations` and `video_generations` track the history and parameters of every AI call, linking them back to `storyboard_id` [backend-node/migrations/01_init.sql:167-215]().
*   **Infrastructure**: `ai_service_configs` stores provider credentials and model mappings [backend-node/migrations/01_init.sql:132-150](), while `async_tasks` manages long-running polling operations [backend-node/migrations/01_init.sql:152-165]().

For detailed field definitions and the full migration list, see **[Database Schema and Migrations](#5.1)**.

---

## Library Deduplication and Identity

To maintain consistency across multiple episodes, the system uses a "Source ID" strategy to link drama-specific assets to global library items. This prevents the redundant creation of the same character or scene in the global library.

**Deduplication Logic Flow**

```mermaid
flowchart TD
    Start["Asset Creation (e.g., Character)"] --> Extract["Extract identityKeys (source_id, image_url, local_path)"]
    Extract --> Query["findExistingLibraryItem()"]
    Query -- "Match Found" --> Update["updateLibraryItem() (Merge Metadata)"]
    Query -- "No Match" --> Insert["insertLibraryItem() (New Global Entry)"]
    
    subgraph "Identity Logic (libraryDedup.js)"
        Extract
        Query
    end
```
*Sources: [backend-node/src/services/libraryDedup.js:57-91](), [backend-node/migrations/22_library_source_id.sql:1-70]()*

The `libraryDedup.js` service normalizes paths and generates unique keys based on file hashes or URLs to ensure that an asset is only stored once [backend-node/src/services/libraryDedup.js:46-55]().

---

## Drama Import and Export

LocalMiniDrama supports full project portability via a ZIP-based format. This system allows users to move entire dramas between different installations of the software while maintaining all relational integrity.

### Portability Mechanism
*   **project.json**: A manifest file (v1.3) that contains the serialized state of the `dramas`, `episodes`, `storyboards`, and asset tables.
*   **ID Mapping**: Since auto-increment IDs in SQLite may differ between machines, the `dramaImportService` uses an index-mapping strategy to re-link foreign keys during restoration.
*   **Media Bundling**: All local files referenced in `local_path` columns are packaged into the ZIP and extracted into the new environment's static storage.

For details on the ZIP structure and restoration logic, see **[Drama Import and Export](#5.2)**.

---
**Sources:**
*   `backend-node/src/db/migrate.js`
*   `backend-node/migrations/01_init.sql`
*   `backend-node/migrations/09_scene_prop_libraries.sql`
*   `backend-node/migrations/22_library_source_id.sql`
*   `backend-node/src/services/libraryDedup.js`

---

