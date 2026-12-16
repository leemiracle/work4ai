<!-- source: DeepWiki mcp.deepwiki.com · repo simonw/llm · page 6 Data Management · fetched 2026-11-19 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/logging.md](docs/logging.md)
- [llm/migrations.py](llm/migrations.py)

</details>



The LLM system implements robust data persistence for conversation logs, vector embeddings, and user configuration. Data is stored in platform-specific user directories managed through SQLite databases and structured configuration files. 

For detailed information, refer to the child pages:
- **[Logging System and Database Schema](#6.1)**: Documenting `logs.db`, the content-addressed message store, FTS search, and schema migrations (`llm/migrations.py`).
- **[Embedding System](#6.2)**: Explaining vector embeddings, `embeddings.db`, batch processing, collections, and similarity search.
- **[Configuration Files](#6.3)**: Detailing `keys.json`, `aliases.json`, `model_options.json`, and template directories.

## User Data Directory and Storage Architecture

LLM centralizes all persistent state within a single user data directory. The path can be discovered or overridden via environment variables or CLI utilities.

```mermaid
graph TB
    subgraph "User Data Directory"
        UserDir["LLM User Directory"]
        LogsDB["logs.db<br/>(conversations, responses, tools)"]
        EmbedDB["embeddings.db<br/>(vector collections)"]
        KeysJson["keys.json<br/>(API keys)"]
        AliasesJson["aliases.json<br/>(model aliases)"]
        ModelOptions["model_options.json<br/>(defaults)"]
        TemplatesDir["templates/<br/>(prompt templates)"]
    end
    
    UserDir --> LogsDB
    UserDir --> EmbedDB
    UserDir --> KeysJson
    UserDir --> AliasesJson
    UserDir --> ModelOptions
    UserDir --> TemplatesDir
```

Sources: [docs/logging.md:1-16]()

## Core Persistence Subsystems

### Logging System

The logging subsystem records interactions to `logs.db` by default. It manages conversations, responses, token usage metrics, and prompt attachments. 

For full details on the logging architecture, FTS5 search indexing, and migration history, see [Logging System and Database Schema](#6.1).

Sources: [docs/logging.md:1-47](), [llm/migrations.py:1-53]()

### Embedding System

Vector embeddings and semantic search collections are managed in a separate database (`embeddings.db`). This supports high-performance similarity search and batch embedding operations via `llm embed`.

For details on embedding models and storage, see [Embedding System](#6.2).

Sources: [docs/logging.md:1-14]()

### Configuration Management

User preferences, API keys, custom aliases, and system prompts are stored as lightweight JSON files or template text files within the data directory.

For details on configuration file formats, see [Configuration Files](#6.3).

Sources: [docs/logging.md:1-16]()

---

