<!-- source: DeepWiki mcp.deepwiki.com · repo Chainlit/chainlit · page 6 Data Layer · fetched 2026-11-19 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chainlit/data/chainlit_data_layer.py](backend/chainlit/data/chainlit_data_layer.py)
- [backend/chainlit/data/sql_alchemy.py](backend/chainlit/data/sql_alchemy.py)
- [backend/tests/data/conftest.py](backend/tests/data/conftest.py)
- [backend/tests/data/test_chainlit_data_layer.py](backend/tests/data/test_chainlit_data_layer.py)
- [backend/tests/data/test_sql_alchemy.py](backend/tests/data/test_sql_alchemy.py)

</details>



The Data Layer provides persistent storage and retrieval capabilities for Chainlit applications, abstracting over multiple storage backends including SQL databases, NoSQL databases, and cloud storage providers. This layer handles user sessions, conversation threads, message steps, file elements, and user feedback with a pluggable system.

For implementation details and deep dives, see the child pages:
- [Data Layer Abstraction](#6.1) — BaseDataLayer interface, @queue_until_user_message, and the data layer factory
- [Database Implementations](#6.2) — ChainlitDataLayer, SQLAlchemyDataLayer, DynamoDBDataLayer, LiteralDataLayer
- [Storage Providers](#6.3) — BaseStorageClient, S3/GCS/Azure clients, and signed URLs
- [Data Model](#6.4) — Entity relationship model: User, Thread, Step, Element, Feedback schema

## Architecture Overview

The data layer follows a provider pattern with a common interface defined in `BaseDataLayer` [backend/chainlit/data/base.py:20-21]() and multiple backend implementations. The global data layer instance is initialized via `get_data_layer()` [backend/chainlit/data/__init__.py:14-111](), which detects configuration from environment variables like `DATABASE_URL` or `LITERAL_API_KEY`.

The system bridges natural language conversation flows to concrete code entities and database connectors through specific classes:

Title: DataLayerArchitectureAndEntityFlow
```mermaid
graph TB
    subgraph ApplicationAndContext
        Session["WebsocketSession"]
        Context["ChainlitContext"]
        Emitter["ChainlitEmitter"]
    end
    
    subgraph DataLayerAbstraction
        BaseDataLayer["BaseDataLayer"]
        Factory["get_data_layer()"]
    end
    
    subgraph ConcreteImplementations
        CPG["ChainlitDataLayer"]
        SQLA["SQLAlchemyDataLayer"]
        DDB["DynamoDBDataLayer"]
        LAI["LiteralDataLayer"]
    end
    
    subgraph StorageAndPersistence
        DB["DATABASE_URL"]
        Storage["BaseStorageClient"]
    end
    
    Session --> Factory
    Context --> BaseDataLayer
    Emitter --> BaseDataLayer
    
    Factory --> BaseDataLayer
    BaseDataLayer <|-- CPG
    BaseDataLayer <|-- SQLA
    BaseDataLayer <|-- DDB
    BaseDataLayer <|-- LAI
    
    CPG --> DB
    SQLA --> DB
    DDB --> DB
    
    CPG --> Storage
    SQLA --> Storage
    DDB --> Storage
```

Sources: [backend/chainlit/data/base.py:20-111](), [backend/chainlit/data/__init__.py:14-111](), [backend/chainlit/data/chainlit_data_layer.py:40-50](), [backend/chainlit/data/sql_alchemy.py:37-46]()

## Base Interface and Core Operations

The `BaseDataLayer` abstract class defines the standard interface for all persistence operations. It ensures that the rest of the framework can interact with data without knowing the underlying storage technology.

Title: DataLayerApiToCodeEntitiesMapping
```mermaid
graph LR
    subgraph CodeEntities
        User["PersistedUser"]
        Thread["ThreadDict"]
        Step["StepDict"]
        Element["ElementDict"]
        Feedback["Feedback"]
    end

    subgraph BaseDataLayerAPI
        U_Ops["get_user() / create_user()"]
        T_Ops["get_thread() / update_thread() / list_threads()"]
        S_Ops["create_step() / update_step() / delete_step()"]
        E_Ops["create_element() / get_element()"]
        F_Ops["upsert_feedback() / delete_feedback()"]
    end

    U_Ops -.-> User
    T_Ops -.-> Thread
    S_Ops -.-> Step
    E_Ops -.-> Element
    F_Ops -.-> Feedback
```

| Category | Key Methods | Purpose |
| :--- | :--- | :--- |
| **Users** | `get_user`, `create_user` | Persist and retrieve `PersistedUser` objects [backend/chainlit/user.py:24-30]() |
| **Threads** | `get_thread`, `update_thread`, `list_threads` | Manage the conversation container [backend/chainlit/data/base.py:85-103]() |
| **Steps** | `create_step`, `update_step`, `delete_step` | Handle the lifecycle of `StepDict` (messages/logs) [backend/chainlit/data/base.py:61-74]() |
| **Elements** | `create_element`, `get_element` | Store file attachments and media [backend/chainlit/data/base.py:45-54]() |
| **Feedback** | `upsert_feedback`, `delete_feedback` | Manage user ratings and comments [backend/chainlit/data/base.py:31-43]() |

For details on the abstraction and factory, see [Data Layer Abstraction](#6.1).

Sources: [backend/chainlit/user.py:24-30](), [backend/chainlit/data/base.py:31-103]()

## Persistence Lifecycle

Chainlit employs a unique "Queue-Until-User-Message" pattern. Operations that create data (like steps or elements) are often decorated with `@queue_until_user_message()` [backend/chainlit/data/utils.py:11-12]().

1.  **Session Start**: User connects via WebSocket.
2.  **Early Interaction**: The bot might generate steps or elements before the user speaks (e.g., in `on_chat_start`).
3.  **Queuing**: These operations are held in a local queue to avoid polluting the database with abandoned sessions where a user never interacts.
4.  **First Message**: Once the user sends their first message, the queue is flushed to the configured `BaseDataLayer` [backend/chainlit/data/utils.py:19-29]().

Sources: [backend/chainlit/data/base.py:45-73](), [backend/chainlit/data/utils.py:11-29](), [backend/chainlit/data/chainlit_data_layer.py:154-155]()

## Implementation Varieties

Chainlit supports several built-in implementations:

*   **ChainlitDataLayer**: Uses `asyncpg` for high-performance direct PostgreSQL access [backend/chainlit/data/chainlit_data_layer.py:40-49](). This implementation handles database queries directly using `execute_query` [backend/chainlit/data/chainlit_data_layer.py:59-76]().
*   **SQLAlchemyDataLayer**: A flexible SQL backend supporting multiple dialects like SQLite and PostgreSQL via `AsyncEngine` [backend/chainlit/data/sql_alchemy.py:37-60](). It uses `execute_sql` for database interactions [backend/chainlit/data/sql_alchemy.py:78-103]().
*   **DynamoDBDataLayer**: A NoSQL implementation for AWS environments.
*   **LiteralDataLayer**: (Deprecated) Integration with the Literal AI platform [backend/chainlit/data/literalai.py:43-52]().

For deep dives into these backends, see [Database Implementations](#6.2).

Sources: [backend/chainlit/data/chainlit_data_layer.py:40-76](), [backend/chainlit/data/sql_alchemy.py:37-103]()

## Storage and Files

While databases store metadata (IDs, timestamps, names), actual file bytes (images, PDFs) are handled by `BaseStorageClient` implementations.

*   **S3StorageClient**: AWS S3 integration [backend/chainlit/data/__init__.py:67-75]().
*   **GCSStorageClient**: Google Cloud Storage integration [backend/chainlit/data/__init__.py:77-84]().
*   **AzureBlobStorageClient**: Azure Blob Storage integration [backend/chainlit/data/__init__.py:86-94]().

When an `Element` is created, the data layer uploads the file to the storage provider and saves the resulting `url` or `objectKey` in the database [backend/chainlit/data/chainlit_data_layer.py:180-205](). Elements can be initialized from a `path`, `content` (bytes/str), or an existing `url` [backend/chainlit/element.py:104-105]().

For details, see [Storage Providers](#6.3).

Sources: [backend/chainlit/data/__init__.py:67-94](), [backend/chainlit/data/chainlit_data_layer.py:180-205](), [backend/chainlit/element.py:104-105]()

## Data Schema

The system operates on five primary entities:
1.  **User**: Authentication and identity, stored as `PersistedUser` [backend/chainlit/user.py:24-30]().
2.  **Thread**: A conversation session containing steps and elements [backend/chainlit/types.py:21-22]().
3.  **Step**: An individual message, tool call, or logic step, represented by `StepDict` [backend/chainlit/step.py:14-15]().
4.  **Element**: A file attachment (Image, PDF, etc.) represented by `ElementDict` [backend/chainlit/element.py:49-66]().
5.  **Feedback**: User-provided ratings (upvote/downvote) and comments [backend/chainlit/types.py:15-17]().

For the full schema and relationships, see [Data Model](#6.4).

Sources: [backend/chainlit/user.py:24-30](), [backend/chainlit/types.py:15-22](), [backend/chainlit/step.py:14-15](), [backend/chainlit/element.py:49-66]()

---

