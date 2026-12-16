<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 6 Storage and Data Management · fetched 2026-11-19 -->

# Storage and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/plugins/db/fsdb/db.go](internal/plugins/db/fsdb/db.go)
- [internal/plugins/db/fsdb/db_test.go](internal/plugins/db/fsdb/db_test.go)
- [internal/plugins/db/fsdb/storage.go](internal/plugins/db/fsdb/storage.go)

</details>



Fabric utilizes a file-system based storage architecture to manage its core data entities: **Patterns**, **Sessions**, and **Contexts**. This design prioritizes transparency and portability, allowing users to manage their AI augmentation data using standard file-system tools while providing a robust programmatic API through the `fsdb` package.

As a parent page, this section provides a high-level overview of the storage design philosophy, data flow, and core entities. For deep technical details, refer to the child pages:
- **[Storage Architecture Overview](#6.1)**
- **[File System Database](#6.2)**
- **[Pattern Storage and Discovery](#6.3)**

---

## Storage Design Philosophy

The storage layer is built around the `fsdb` (File System Database) package (`internal/plugins/db/fsdb/db.go`). Instead of a relational database, Fabric treats the directory structure as the primary source of truth. Each data type is managed by a specific entity (`PatternsEntity`, `SessionsEntity`, `ContextsEntity`) that coordinates CRUD operations and filesystem interactions [internal/plugins/db/fsdb/db.go:22-33](). The `StorageEntity` struct [internal/plugins/db/fsdb/storage.go:18-23]() provides foundational methods for file system operations like `GetNames` [internal/plugins/db/fsdb/storage.go:70-103](), `Save` [internal/plugins/db/fsdb/storage.go:140-160](), and `Load` [internal/plugins/db/fsdb/storage.go:162-171]().

### Core Data Entities

| Entity | Role | Code Symbol |
| :--- | :--- | :--- |
| **Patterns** | System and custom prompts used to guide AI behavior, supporting template variables and extensions. | `PatternsEntity` [internal/plugins/db/fsdb/db.go:22-27]() |
| **Sessions** | Persistent chat histories that allow for multi-turn conversations. | `SessionsEntity` [internal/plugins/db/fsdb/db.go:29-30]() |
| **Contexts** | Reusable blocks of information provided to the AI to ground its responses. | `ContextsEntity` [internal/plugins/db/fsdb/db.go:32-33]() |

Sources: [internal/plugins/db/fsdb/db.go:22-33](), [internal/plugins/db/fsdb/storage.go:18-23](), [internal/plugins/db/fsdb/storage.go:70-103](), [internal/plugins/db/fsdb/storage.go:140-171]()

---

## Data Flow and API Layer

Fabric exposes its storage through a unified API consumed by both the CLI and the REST API server. The `fsdb.Db` struct [internal/plugins/db/fsdb/db.go:38-48]() acts as the central access point, holding references to `Patterns`, `Sessions`, and `Contexts` entities. The `Configure` method [internal/plugins/db/fsdb/db.go:50-91]() initializes directories and sets appropriate file permissions to ensure data privacy [internal/plugins/db/fsdb/db.go:81-88]().

Diagram: Storage Initialization and Configuration
```mermaid
graph TD
    UserInvocation[""User Invocation""] --> NewDbFunc[""fsdb.NewDb(dir string)""]
    NewDbFunc --> DbStruct[""fsdb.Db""]
    DbStruct -- ""Manages"" --> PatternsRef[""fsdb.PatternsEntity""]
    DbStruct -- ""Manages"" --> SessionsRef[""fsdb.SessionsEntity""]
    DbStruct -- ""Manages"" --> ContextsRef[""fsdb.ContextsEntity""]
    ConfigCall[""db.Configure()""] --> MkdirOp[""os.MkdirAll(o.Dir, 0700)""]
    ConfigCall --> LoadEnv[""db.LoadEnvFile()""]
    ConfigCall --> PatConfig[""db.Patterns.Configure()""]
    ConfigCall --> SessConfig[""db.Sessions.Configure()""]
    ConfigCall --> ContConfig[""db.Contexts.Configure()""]
    ConfigCall --> SessPrivate[""db.Sessions.MakePrivate()""]
    ConfigCall --> ContPrivate[""db.Contexts.MakePrivate()""]
```
Sources: [internal/plugins/db/fsdb/db.go:16-36](), [internal/plugins/db/fsdb/db.go:50-91]()

For details on the database API layer, see **[Storage Architecture Overview](#6.1)**.

---

## Pattern Management

Patterns are a core entity in Fabric's storage system. They are managed by the `PatternsEntity` [internal/plugins/db/fsdb/db.go:22-27](), which handles their storage, retrieval, and organization. Patterns can be stored in a system-wide directory or a user-defined custom directory specified by the `CUSTOM_PATTERNS_DIRECTORY` environment variable [internal/plugins/db/fsdb/db.go:59-67](). The `StorageEntity` methods like `GetNames` [internal/plugins/db/fsdb/storage.go:70-103]() are used to discover available patterns.

Diagram: Pattern Storage Hierarchy
```mermaid
graph TD
    FabricDataDir[""Fabric Data Directory""] --> PatternsDir[""patterns/""]
    PatternsDir --> PatternItem1[""pattern_name_1/""]
    PatternsDir --> PatternItem2[""pattern_name_2/""]
    subgraph Custom Patterns
        CustomEnv[""CUSTOM_PATTERNS_DIRECTORY""] --> CustomPatternDir[""/path/to/my_custom_patterns/""]
        CustomPatternDir --> SystemFile[""my_pattern_name/system.md""]
    end
    PatternItem1 --> SystemMD1[""system.md""]
    PatternItem1 --> ExampleMD1[""example.md""]
    PatternItem2 --> SystemMD2[""system.md""]
```
Sources: [internal/plugins/db/fsdb/db.go:22-27](), [internal/plugins/db/fsdb/db.go:59-67](), [internal/plugins/db/fsdb/storage.go:70-103]()

For detailed documentation on how patterns are organized and discovered, see **[Pattern Storage and Discovery](#6.3)**.

---

## Session and Context Management

Sessions and Contexts are managed by `SessionsEntity` [internal/plugins/db/fsdb/db.go:29-30]() and `ContextsEntity` [internal/plugins/db/fsdb/db.go:32-33]() respectively. These entities leverage the underlying `StorageEntity` [internal/plugins/db/fsdb/storage.go:18-23]() to perform file-based operations. Crucially, session and context data, which can contain private text, are stored with strict file permissions (`0700` for directories, `0600` for files) to ensure user privacy. The `MakePrivate` method [internal/plugins/db/fsdb/storage.go:39-56]() is called during configuration to enforce these permissions [internal/plugins/db/fsdb/db.go:81-88]().

Sources: [internal/plugins/db/fsdb/db.go:29-33](), [internal/plugins/db/fsdb/db.go:81-88](), [internal/plugins/db/fsdb/storage.go:18-23](), [internal/plugins/db/fsdb/storage.go:39-56]()

For more information on the file-system implementation details, see **[File System Database](#6.2)**.

---

**Child Pages:**
* [Storage Architecture Overview](#6.1) — Explain the overall storage design philosophy, the db.go API layer, and how the fsdb package provides file-system backed persistence.
* [File System Database](#6.2) — Document the file-system based storage approach (fsdb) for patterns, sessions, and contexts, including the db.go API layer.
* [Pattern Storage and Discovery](#6.3) — Explain how patterns are stored, organized, and discovered in the file system, including the custom patterns directory.

---

