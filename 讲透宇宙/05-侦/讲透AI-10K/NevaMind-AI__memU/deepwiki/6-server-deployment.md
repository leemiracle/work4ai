<!-- source: DeepWiki mcp.deepwiki.com · repo NevaMind-AI/memU · page 6 Server Deployment · fetched 2026-11-19 -->

# Server Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides an overview of deploying MemU as a server application in production environments. It covers the deployment architecture, available deployment modes (development vs production), and the configuration system that controls runtime behavior.

For detailed CLI command reference, see [memu-server CLI](#6.1). For environment variables and production configuration specifics, see [Environment Variables](#6.2). For step-by-step PostgreSQL setup instructions, see [Self-Hosting Guide](#6.3).

---

## Deployment Architecture

MemU provides a command-line server entry point that initializes the `MemoryService` with production-appropriate settings. The server can run in multiple modes depending on the storage backend and configuration provided.

### Server Entry Point Diagram

```mermaid
graph TB
    CLI["memu-server CLI<br/>(pyproject.toml:80)"]
    MAIN["memu.server.cli:main()"]
    ENV["Environment Variables<br/>MEMU_* prefix"]
    CONFIG["Configuration Loading<br/>LLMProfilesConfig<br/>DatabaseConfig<br/>MemorizeConfig<br/>RetrieveConfig<br/>UserConfig<br/>BlobConfig"]
    SERVICE["MemoryService"]
    API["REST API Endpoints<br/>/memorize<br/>/retrieve<br/>/crud"]
    
    CLI --> MAIN
    ENV --> CONFIG
    CONFIG --> SERVICE
    MAIN --> SERVICE
    SERVICE --> API
    
    subgraph "Configuration Models"
        LLMCONF["LLMProfilesConfig"]
        DBCONF["DatabaseConfig"]
        MEMCONF["MemorizeConfig"]
        RETCONF["RetrieveConfig"]
        USERCONF["UserConfig"]
        BLOBCONF["BlobConfig"]
    end
    
    CONFIG --> LLMCONF
    CONFIG --> DBCONF
    CONFIG --> MEMCONF
    CONFIG --> RETCONF
    CONFIG --> USERCONF
    CONFIG --> BLOBCONF
```

**Sources:** [pyproject.toml:80]()

---

## Deployment Modes

MemU supports two primary deployment modes, controlled by the `DatabaseConfig` settings. The deployment mode is determined by the `metadata_store.provider` field.

| Mode | Metadata Store | Vector Index | Use Case | Persistence |
|------|---------------|--------------|----------|-------------|
| **Development** | `inmemory` | `bruteforce` | Local testing, development | No (transient) |
| **Production** | `postgres` | `pgvector` | Production deployments | Yes (PostgreSQL) |

The `vector_index` configuration automatically follows the metadata store unless explicitly overridden. When `metadata_store.provider="postgres"`, the system defaults to `vector_index.provider="pgvector"` using the same DSN.

**Sources:** [pyproject.toml:70]()

---

## Storage Backend Selection

The `MemoryService` uses a factory pattern to instantiate the appropriate storage backend based on configuration. This is critical for moving from a local SQLite or In-Memory setup to a robust PostgreSQL production environment.

```mermaid
graph TB
    SERVICE["MemoryService.__init__"]
    FACTORY["build_database()"]
    DBCONFIG["DatabaseConfig"]
    
    SERVICE --> FACTORY
    DBCONFIG --> FACTORY
    
    FACTORY --> INMEM["InMemoryDatabase<br/>+ InMemoryState<br/>+ Repositories"]
    FACTORY --> POSTGRES["PostgresDatabase<br/>+ SQLAlchemy Session<br/>+ pgvector"]
    
    INMEM --> DICT["Dict-based Storage<br/>No persistence"]
    POSTGRES --> PG["PostgreSQL<br/>+ Alembic migrations<br/>+ Vector search"]
```

Production deployments typically require the `postgres` optional dependency group to be installed: `pip install memu-py[postgres]`.

**Sources:** [pyproject.toml:70]()

---

## Configuration System

MemU's configuration system uses Pydantic models for type-safe configuration with validation. All configuration is injected at `MemoryService` initialization.

### Configuration Flow Diagram

```mermaid
graph LR
    INIT["MemoryService.__init__"]
    
    subgraph "Core Configuration Objects"
        LLMPROF["llm_profiles<br/>LLMProfilesConfig"]
        DBCFG["database_config<br/>DatabaseConfig"]
        BLOBCFG["blob_config<br/>BlobConfig"]
        MEMCFG["memorize_config<br/>MemorizeConfig"]
        RETCFG["retrieve_config<br/>RetrieveConfig"]
        USRCFG["user_config<br/>UserConfig"]
    end
    
    subgraph "Initialized Components"
        LLMCLIENT["LLM Client Cache"]
        DB["Database Instance"]
        FS["Blob Storage"]
        PIPES["PipelineManager"]
    end
    
    INIT --> LLMPROF
    INIT --> DBCFG
    INIT --> BLOBCFG
    INIT --> MEMCFG
    INIT --> RETCFG
    INIT --> USRCFG
    
    LLMPROF --> LLMCLIENT
    DBCFG --> DB
    BLOBCFG --> FS
    MEMCFG --> PIPES
    RETCFG --> PIPES
    USRCFG --> DB
```

Each configuration parameter can be passed as a typed Pydantic model instance, a dictionary (validated at runtime), or `None` (uses default values).

---

## Multi-Tenancy Support

MemU supports multi-tenancy through the `UserConfig` system, which defines a user scope model that is merged into all entity tables (Resource, MemoryItem, MemoryCategory).

### Multi-Tenancy Isolation Diagram

```mermaid
graph TB
    USERCONFIG["UserConfig"]
    USERMODEL["User Scope Model<br/>(e.g. user_id)"]
    DATABASE["Database Initialization"]
    
    USERCONFIG --> USERMODEL
    USERMODEL --> DATABASE
    
    subgraph "Dynamic Model Generation"
        RESOURCE["Resource Table<br/>+ scope fields"]
        ITEM["MemoryItem Table<br/>+ scope fields"]
        CATEGORY["MemoryCategory Table<br/>+ scope fields"]
    end
    
    DATABASE --> RESOURCE
    DATABASE --> ITEM
    DATABASE --> CATEGORY
    
    subgraph "Unique Indexes"
        IDX1["(user_id, resource_id)"]
        IDX2["(user_id, item_id)"]
        IDX3["(user_id, category_name)"]
    end
    
    RESOURCE --> IDX1
    ITEM --> IDX2
    CATEGORY --> IDX3
```

This ensures that data is isolated by the fields defined in the `UserConfig` model, such as `user_id` or `tenant_id`.

---

## Dependencies and Requirements

### Python Dependencies

MemU requires Python 3.13+ and includes several production dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `pydantic` | >=2.12.4 | Configuration models and validation |
| `sqlmodel` | >=0.0.27 | ORM and SQL integration |
| `alembic` | >=1.14.0 | Database migrations |
| `openai` | >=2.8.0 | Default LLM SDK client |
| `httpx` | >=0.28.1 | HTTP client backend for custom LLMs |

### Build System

MemU uses Maturin for building Rust+Python hybrid packages. Performance-critical components are implemented in Rust and exposed via the `memu._core` module.

```toml
[build-system]
requires = ["maturin>=1.0,<2.0"]
build-backend = "maturin"
```

**Sources:** [pyproject.toml:10-41]()

---

## Next Steps

- **[memu-server CLI](#6.1)** — Document the memu-server command-line interface and its options.
- **[Environment Variables](#6.2)** — List all supported environment variables for configuration and secrets management.
- **[Self-Hosting Guide](#6.3)** — Step-by-step guide for self-hosting memU with PostgreSQL and vector search.

**Sources:** [pyproject.toml:1-81](), [CHANGELOG.md:1-70]()

---

