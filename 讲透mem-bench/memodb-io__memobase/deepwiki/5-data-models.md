<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 5 Data Models · fetched 2026-11-18 -->

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/api/api.py](src/server/api/api.py)
- [src/server/api/memobase_server/__init__.py](src/server/api/memobase_server/__init__.py)
- [src/server/api/memobase_server/controllers/__init__.py](src/server/api/memobase_server/controllers/__init__.py)
- [src/server/api/memobase_server/controllers/profile.py](src/server/api/memobase_server/controllers/profile.py)
- [src/server/api/memobase_server/llms/embeddings/jina_embedding.py](src/server/api/memobase_server/llms/embeddings/jina_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/openai_embedding.py](src/server/api/memobase_server/llms/embeddings/openai_embedding.py)
- [src/server/api/memobase_server/models/database.py](src/server/api/memobase_server/models/database.py)
- [src/server/api/memobase_server/models/response.py](src/server/api/memobase_server/models/response.py)
- [src/server/api/memobase_server/prompts/event_tagging.py](src/server/api/memobase_server/prompts/event_tagging.py)
- [src/server/api/memobase_server/prompts/organize_profile.py](src/server/api/memobase_server/prompts/organize_profile.py)
- [src/server/api/memobase_server/prompts/summary_profile.py](src/server/api/memobase_server/prompts/summary_profile.py)
- [src/server/api/tests/test_api.py](src/server/api/tests/test_api.py)

</details>



This page provides an architectural overview of the data models used throughout Memobase. The system uses three main categories of models:

1.  **Database Models** (page 5.1): SQLAlchemy ORM models that map to PostgreSQL tables.
2.  **Blob Models** (page 5.3): Pydantic models for different types of input data.
3.  **API Response Models** (page 5.4): Pydantic models for API responses.

The data models implement strict multi-tenancy through composite primary keys and support semantic search via `pgvector` embeddings. For details on how these models are processed in the memory pipeline, see [Memory Processing Pipeline](#3.4).

## Architecture Overview

Memobase uses PostgreSQL with the `pgvector` extension for persistent storage. The database schema enforces multi-tenancy through composite primary keys `(id, project_id)` on all user-scoped entities.

### Complete Entity Relationship Diagram

```mermaid
erDiagram
    "Project" ||--o{ "User" : "contains"
    "Project" ||--|| "ProjectBilling" : "has"
    "Billing" ||--o{ "ProjectBilling" : "tracks"
    
    "User" ||--o{ "GeneralBlob" : "creates"
    "User" ||--o{ "BufferZone" : "has"
    "User" ||--o{ "UserProfile" : "has"
    "User" ||--o{ "UserEvent" : "has"
    "User" ||--o{ "UserEventGist" : "has"
    
    "GeneralBlob" ||--|| "BufferZone" : "buffered in"
    "UserEvent" ||--o{ "UserEventGist" : "summarized as"
    
    "Project" {
        string project_id PK
        string project_secret
        string profile_config
        string status
        datetime created_at
        datetime updated_at
    }
    
    "User" {
        UUID id PK
        string project_id PK,FK
        dict additional_fields
        datetime created_at
        datetime updated_at
    }
    
    "GeneralBlob" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        string blob_type
        dict blob_data
        dict additional_fields
        datetime created_at
        datetime updated_at
    }
    
    "BufferZone" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        UUID blob_id FK
        string blob_type
        string status
        int token_size
        datetime created_at
        datetime updated_at
    }
    
    "UserProfile" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        string content
        dict attributes
        datetime created_at
        datetime updated_at
    }
    
    "UserEvent" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        dict event_data
        Vector embedding
        datetime created_at
        datetime updated_at
    }
    
    "UserEventGist" {
        UUID id PK
        string project_id PK,FK
        UUID user_id FK
        UUID event_id FK
        dict gist_data
        Vector embedding
        datetime created_at
        datetime updated_at
    }
```
Sources: [src/server/api/memobase_server/models/database.py:127-628]()

## Model Categories

### Database Models (ORM)

The database layer uses SQLAlchemy dataclasses with the following table structure:

| Table | Primary Key | Purpose |
|-------|-------------|---------|
| `projects` | `project_id` | Project configuration and settings [src/server/api/memobase_server/models/database.py:186-210]() |
| `billings` | `id` | Usage tracking and billing information [src/server/api/memobase_server/models/database.py:127-149]() |
| `project_billings` | `(project_id, billing_id)` | Links projects to billing records [src/server/api/memobase_server/models/database.py:153-182]() |
| `users` | `(id, project_id)` | User entities within a project [src/server/api/memobase_server/models/database.py:245-282]() |
| `general_blobs` | `(id, project_id)` | Raw input data (chat, doc, etc.) [src/server/api/memobase_server/models/database.py:285-335]() |
| `buffer_zones` | `(id, project_id)` | Staging area for blob processing [src/server/api/memobase_server/models/database.py:345-408]() |
| `user_profiles` | `(id, project_id)` | Structured user facts by topic/subtopic [src/server/api/memobase_server/models/database.py:418-455]() |
| `user_events` | `(id, project_id)` | Interaction records with embeddings [src/server/api/memobase_server/models/database.py:458-511]() |
| `user_event_gists` | `(id, project_id)` | Event summaries with embeddings [src/server/api/memobase_server/models/database.py:514-567]() |

All user-scoped tables use composite primary keys `(id, project_id)` with foreign key constraints that cascade deletions. This ensures data isolation between projects. For details, see [Database Models](#5.1).

Sources: [src/server/api/memobase_server/models/database.py:127-628]()

### Blob Models (Input)

Blob models define the structure of input data. The `BlobType` enum specifies supported types:

```python
class BlobType(StrEnum):
    chat = "chat"      # Conversations
    doc = "doc"        # Documents
    summary = "summary" # Summaries
```
Sources: [src/server/api/memobase_server/models/blob.py:7-14]()

Each blob type has a corresponding Pydantic model (e.g., `ChatBlob`, `DocBlob`) that validates and structures the data. See [Blob Types](#5.3) for details.

### Response Models (Output)

API responses follow a consistent pattern using the `BaseResponse` class:

```python
class BaseResponse(BaseModel):
    data: Optional[dict] = None
    errno: CODE = CODE.SUCCESS  # 0 = success
    errmsg: str = ""
```
Sources: [src/server/api/memobase_server/models/response.py:251-255]()

Specialized response types include `UserDataResponse`, `UserProfileResponse`, and `UserEventsDataResponse`. See [API Response Models](#5.4) for the complete list.

## Multi-Tenancy Architecture

Memobase enforces strict data isolation between projects through composite primary keys.

### Composite Key Pattern

```mermaid
graph LR
    subgraph "Single-Tenant Tables"
        projects["projects<br/>PK: project_id"]
        billings["billings<br/>PK: id"]
    end
    
    subgraph "Multi-Tenant Tables"
        users["users<br/>PK: (id, project_id)"]
        general_blobs["general_blobs<br/>PK: (id, project_id)"]
        buffer_zones["buffer_zones<br/>PK: (id, project_id)"]
        user_profiles["user_profiles<br/>PK: (id, project_id)"]
        user_events["user_events<br/>PK: (id, project_id)"]
        user_event_gists["user_event_gists<br/>PK: (id, project_id)"]
    end
    
    projects -->|"FK: project_id"| users
    users -->|"FK: (user_id, project_id)"| general_blobs
    users -->|"FK: (user_id, project_id)"| buffer_zones
    users -->|"FK: (user_id, project_id)"| user_profiles
    users -->|"FK: (user_id, project_id)"| user_events
    users -->|"FK: (user_id, project_id)"| user_event_gists
```

All foreign key constraints include `project_id` and are configured with `ondelete="CASCADE"`. This ensures deleting a user removes all associated data across all multi-tenant tables.

Sources: [src/server/api/memobase_server/models/database.py:279-282](), [src/server/api/memobase_server/models/database.py:445-455]()

## Profile and Event Structure

### Profile Attributes

Profiles in the `user_profiles` table use a hierarchical `attributes` JSONB field containing `topic` and `sub_topic`.

```python
class ProfileAttributes(BaseModel):
    topic: str = Field(..., description="The topic of the profile")
    sub_topic: str = Field(..., description="The sub-topic of the profile")
```
Sources: [src/server/api/memobase_server/models/response.py:66-69]()

The system provides logic to `truncate_profiles` based on `topic_limits` or `max_token_size`. For details, see [User Profiles and Events](#5.2).

Sources: [src/server/api/memobase_server/controllers/profile.py:10-72]()

### Event Structure

Events in the `user_events` table contain rich metadata in the `event_data` field, including `event_tags` and `profile_delta`.

```python
class EventData(BaseModel):
    profile_delta: Optional[list[ProfileDelta]] = Field(
        None, description="List of profile data"
    )
    event_tip: Optional[str] = Field(None, description="Event tip")
    event_tags: Optional[list[EventTag]] = Field(None, description="List of event tags")
```
Sources: [src/server/api/memobase_server/models/response.py:103-109]()

## Vector Embeddings

The `user_events` and `user_event_gists` tables include `pgvector` columns for semantic search.

```mermaid
graph TB
    subgraph "Embedding Storage"
        UserEvent["UserEvent table"]
        UserEventGist["UserEventGist table"]
    end
    
    subgraph "Vector Column"
        embedding1["embedding: Vector(CONFIG.embedding_dim)"]
        embedding2["embedding: Vector(CONFIG.embedding_dim)"]
    end
    
    subgraph "Embedding Generation"
        providers["openai_embedding<br/>jina_embedding"]
    end
    
    subgraph "Search Operations"
        search_events["search_user_events()"]
        search_gists["search_user_event_gists()"]
    end
    
    UserEvent --> embedding1
    UserEventGist --> embedding2
    
    providers --> embedding1
    providers --> embedding2
    
    embedding1 --> search_events
    embedding2 --> search_gists
```

The embedding dimension is validated at startup with `check_legal_embedding_dim` to ensure configuration matches the database schema.

Sources: [src/server/api/memobase_server/models/database.py:56-99](), [src/server/api/memobase_server/llms/embeddings/openai_embedding.py:7-21](), [src/server/api/memobase_server/llms/embeddings/jina_embedding.py:13-34]()

---

