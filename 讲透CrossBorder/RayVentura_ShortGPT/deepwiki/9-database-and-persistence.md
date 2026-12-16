<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 9 Database and Persistence · fetched 2026-11-17 -->

# Database and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.txt](CHANGES.txt)
- [runShortGPT.py](runShortGPT.py)
- [setup.py](setup.py)
- [shortGPT/api_utils/eleven_api.py](shortGPT/api_utils/eleven_api.py)
- [shortGPT/audio/edge_voice_module.py](shortGPT/audio/edge_voice_module.py)
- [shortGPT/config/api_db.py](shortGPT/config/api_db.py)
- [shortGPT/database/content_database.py](shortGPT/database/content_database.py)
- [shortGPT/database/db_document.py](shortGPT/database/db_document.py)
- [shortGPT/utils/cli.py](shortGPT/utils/cli.py)
- [shortGPT/utils/requirements.py](shortGPT/utils/requirements.py)

</details>



This document explains the database and persistence layer in ShortGPT, which handles storing and retrieving various types of data including content metadata, API keys, and configuration settings. The system uses lightweight document-oriented databases to ensure data persistence across application runs.

## Overview

ShortGPT employs a document-based storage approach built on TinyDB and TinyMongo, providing a simple yet effective persistence mechanism without requiring external database servers. The database system manages three primary types of data:

1. Content information (scripts, metadata, generation status)
2. API keys for external services
3. Asset metadata and references

```mermaid
graph TD
    User["User Application"] --> DB["ShortGPT Database System"]
    
    subgraph "Database Components"
        DBDoc["TinyMongoDocument"] --> ContentDB["ContentDatabase"]
        DBDoc --> ApiKeyDB["ApiKeyManager"]
        DBDoc --> AssetDB["AssetDatabase"]
    end
    
    DB --> DBDoc
    
    subgraph "Storage"
        Files[".database Directory"] 
    end
    
    DBDoc --> Files
```

Sources: [shortGPT/database/db_document.py:1-120](), [shortGPT/database/content_database.py:1-28](), [shortGPT/config/api_db.py:1-38]()

## Core Database Technologies

ShortGPT relies on two key database technologies:

| Technology | Purpose | Implementation |
|------------|---------|----------------|
| TinyDB | Lightweight JSON document database | Provides base storage functionality |
| TinyMongo | MongoDB-like interface to TinyDB | Offers familiar document database operations |

These libraries are specified as dependencies in the project's setup file:

```python
install_requires=[
    # Other dependencies...
    'tinydb',
    'tinymongo',
    # Other dependencies...
]
```

Sources: [setup.py:25-31]()

## Database Document System

The foundation of the persistence layer is the `TinyMongoDocument` class, which implements the `AbstractDatabaseDocument` interface.

### Document Abstraction

The `AbstractDatabaseDocument` interface defines the core operations for database documents:

```mermaid
classDiagram
    class AbstractDatabaseDocument {
        <<abstract>>
        +_save(data)*
        +_get(key)*
        +_getId()*
        +_delete()*
        +__str__()*
    }
    
    class TinyMongoDocument {
        -_lock: threading.Lock
        -collection
        -collection_name: str
        -document_id: str
        +exists()
        +_save(data)
        +_get(key)
        +_delete(key)
        +_getId()
        +__str__()
    }
    
    AbstractDatabaseDocument <|-- TinyMongoDocument
```

Sources: [shortGPT/database/db_document.py:8-33]()

### TinyMongoDocument Implementation

The `TinyMongoDocument` class provides a thread-safe implementation of the document interface using TinyMongo:

- Implements a global connection to the database with `TINY_MONGO_DATABASE = TinyMongoClient("./.database")`
- Uses thread locks to ensure atomic operations: `_lock = threading.Lock()`
- Supports hierarchical key access with dot notation (e.g., `parent.child`)
- Handles document existence verification and creation

Key operations:
- `_save(data)`: Stores data in the document, supporting nested paths
- `_get(key)`: Retrieves data by key, supporting nested paths
- `_delete(key)`: Removes a key from the document
- `exists()`: Checks if the document exists in the collection

Sources: [shortGPT/database/db_document.py:45-120]()

## Content Database System

The content database manages documents related to content generation tasks.

```mermaid
classDiagram
    class ContentDatabase {
        -content_collection
        +instanciateContentDataManager(id, content_type, new)
        +getContentDataManager(id, content_type)
        +createContentDataManager(content_type)
    }
    
    class ContentDataManager {
        +contains data manipulation methods
    }
    
    class TinyMongoDocument {
        +document operations
    }
    
    ContentDatabase ..> ContentDataManager: creates
    ContentDataManager --> TinyMongoDocument: uses
```

The `ContentDatabase` class provides methods to:
- Create new content documents with unique UUIDs
- Retrieve existing content documents
- Instantiate content data managers associated with specific documents

Each content document is managed by a `ContentDataManager` instance, which interfaces with the underlying `TinyMongoDocument`.

Sources: [shortGPT/database/content_database.py:1-28]()

## API Key Management

The `ApiKeyManager` class provides a centralized system for storing and retrieving API keys for external services.

```mermaid
classDiagram
    class ApiProvider {
        <<enumeration>>
        OPENAI
        GEMINI
        ELEVEN_LABS
        PEXELS
    }
    
    class ApiKeyManager {
        +api_key_doc_manager: TinyMongoDocument
        +get_api_key(key)
        +set_api_key(key, value)
    }
    
    ApiKeyManager --> ApiProvider: uses
    ApiKeyManager --> TinyMongoDocument: stores keys in
```

Key features:
- Defines an enum `ApiProvider` for supported external services
- Uses a `TinyMongoDocument` to persist API keys
- Falls back to environment variables if keys aren't found in the database
- Provides static methods for getting and setting API keys

Sources: [shortGPT/config/api_db.py:1-38]()

## Database File Structure

The database files are stored in a `.database` directory in the project root. This directory contains collections and documents stored as JSON files with the following structure:

```
.database/
├── api_db/
│   └── api_keys/
│       └── key_doc.json
├── content_db/
│   └── content_documents/
│       └── [document_id].json
└── other_collections/
```

The ShortGPT system initializes and connects to this database automatically upon startup.

Sources: [shortGPT/database/db_document.py:42]()

## Data Flow and Operations

The following diagram shows the typical data flow when saving and retrieving information from the database:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Document as "TinyMongoDocument"
    participant Storage as "TinyDB Storage"
    
    Client->>Document: _save(data)
    activate Document
    Document->>Document: Acquire Lock
    Document->>Storage: Update JSON document
    Storage-->>Document: Confirm save
    Document->>Document: Release Lock
    Document-->>Client: Operation result
    deactivate Document
    
    Client->>Document: _get(key)
    activate Document
    Document->>Document: Acquire Lock
    Document->>Storage: Retrieve document
    Storage-->>Document: Return document
    Document->>Document: Extract requested data
    Document->>Document: Release Lock
    Document-->>Client: Requested data
    deactivate Document
```

Each database operation is made thread-safe through the use of a threading lock, ensuring data integrity when multiple operations occur concurrently.

Sources: [shortGPT/database/db_document.py:46-99]()

## Integration With Other Systems

The database system integrates with several other components of ShortGPT:

```mermaid
graph TD
    subgraph "ShortGPT Components"
        ContentEngines["Content Engines"]
        AssetManagement["Asset Management"]
        UIComponents["UI Components"]
    end
    
    subgraph "Database System"
        ContentDB["ContentDatabase"]
        ApiKeyDB["ApiKeyManager"]
        AssetDB["AssetDatabase"]
    end
    
    ContentEngines --> ContentDB: "store/retrieve content data"
    AssetManagement --> AssetDB: "manage asset metadata"
    UIComponents --> ApiKeyDB: "configure API keys"
    UIComponents --> ContentDB: "save/load content"
    
    subgraph "External Services"
        OpenAI["OpenAI/GPT"]
        ElevenLabs["ElevenLabs"]
        Pexels["Pexels API"]
        Gemini["Gemini API"]
    end
    
    ApiKeyDB -.-> OpenAI: "provides authentication"
    ApiKeyDB -.-> ElevenLabs: "provides authentication"
    ApiKeyDB -.-> Pexels: "provides authentication"
    ApiKeyDB -.-> Gemini: "provides authentication"
```

Sources: [shortGPT/config/api_db.py:6-11](), [setup.py:25-42]()

## Best Practices

When working with the database system in ShortGPT, follow these guidelines:

1. **Use existing interfaces**: Interact with the database through the provided classes (`TinyMongoDocument`, `ContentDatabase`, `ApiKeyManager`) rather than direct database access.

2. **Thread safety**: The database operations are designed to be thread-safe. Avoid implementing your own database access without proper synchronization.

3. **Document ID management**: Content documents use UUID-based IDs. Don't create custom IDs for content documents.

4. **API key handling**: Use the `ApiKeyManager` class for all API key operations to benefit from both database and environment variable fallback.

5. **Error handling**: Check for document existence before performing operations, and handle exceptions that might arise from database operations.

Sources: [shortGPT/database/db_document.py:46-60](), [shortGPT/database/content_database.py:9-25](), [shortGPT/config/api_db.py:13-37]()

## Environment Variables Integration

The database system integrates with environment variables through the dotenv package:

```python
from dotenv import load_dotenv
load_dotenv('./.env')
```

This allows API keys to be stored in a `.env` file as an alternative to the database, providing flexibility in deployment scenarios.

Sources: [shortGPT/config/api_db.py:3-5]()

## Related Systems

For information about asset management, which also uses the database system, see [Asset Management](#4).

For details on API key configuration, which interfaces with the API key database, see [API Key Management](#8).

---

