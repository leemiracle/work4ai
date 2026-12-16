<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · page 5 Data Layer: Schema, Queries & Migrations · fetched 2026-11-16 -->

# Data Layer: Schema, Queries & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/down.sql](_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/down.sql)
- [_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/up.sql](_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/up.sql)
- [_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/down.sql](_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/down.sql)
- [_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql](_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql)
- [_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/down.sql](_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/down.sql)
- [_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql](_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql)
- [_database/sql/migrations_squashed/media_files.sql](_database/sql/migrations_squashed/media_files.sql)
- [crates/schema/public/enums/src/by_table/media_files/media_file_class.rs](crates/schema/public/enums/src/by_table/media_files/media_file_class.rs)
- [crates/schema/public/enums/src/by_table/media_files/mod.rs](crates/schema/public/enums/src/by_table/media_files/mod.rs)

</details>



This section provides a high-level overview of the `artcraft-services` data layer architecture, covering MySQL schema definitions, versioned migrations, the `mysql_queries` crate with `sqlx` offline compilation caches, shared enums, and API request/response contracts.

Sources: [`_database/sql/migrations_squashed/media_files.sql:1-15`](), [`script/rust/sqlx_codegen_database.sh:1-15`]()

---

## 5.1. SQL Migrations & Table Design

The database layer relies on structured MySQL schema migrations stored under `_database/sql/migrations/` alongside manually maintained squashed views such as [`_database/sql/migrations_squashed/media_files.sql`](). Key entities include core operational tables for users, media assets (`media_files`), financial ledgers (`wallets`), analytics/spend events, and authentication challenges. Tables make heavy use of tokenized primary/public identifiers (e.g., `UserToken`, `MediaFileToken`) rather than raw auto-incrementing integers for external APIs, while online DDL statements (`ALGORITHM=INPLACE, LOCK=NONE`) are utilized for heavy schema modifications like composite index additions ([`_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql`]()). The `media_files` table, for instance, includes fields like `maybe_thumbnail_version` ([`_database/sql/migrations/2026-03-17-193249-0000_alter_media_files_add_maybe_thumbnail_version/up.sql`]()) and `maybe_project_type` ([`_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql`]()) to store specific metadata about media assets.

For details, see [SQL Migrations & Table Design](#5.1).

### Diagram: Schema & Entity Mapping Space

```mermaid
title "Schema Entities to Code Struct Mapping"
graph TD
  subgraph "Database Table"
    MF["media_files table"]
    UB["user_bookmarks table"]
  end

  subgraph "Rust Code Entities"
    MFT["MediaFileType enum<br>crates/schema/public/enums/src/by_table/media_files/media_file_type.rs"]
    MFC["MediaFileClass enum<br>crates/schema/public/enums/src/by_table/media_files/media_file_class.rs"]
    MFPT["MediaFileProjectType enum<br>crates/schema/public/enums/src/by_table/media_files/media_file_project_type.rs"]
    UBR["UserBookmark struct<br>crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs"]
  end

  MF -->|"maps column type"| MFT
  MF -->|"maps category"| MFC
  MF -->|"maps project type"| MFPT
  UB -->|"queries & decodes via FromRow"| UBR
```

Sources: [`_database/sql/migrations_squashed/media_files.sql:1-50`](), [`crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:1-50`](), [`_database/sql/migrations/2026-07-03-074740-0000_alter_media_files_add_user_created_at_index/up.sql:1-18`](), [`crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs:1-30`](), [`_database/sql/migrations/2026-07-09-041619-0000_alter_media_files_add_maybe_project_type/up.sql:1-17`]()

---

## 5.2. mysql_queries Crate & sqlx Offline Cache

Database access is encapsulated within the `mysql_queries` crate, organizing queries by operational domain (users, media files, jobs). It implements keyset pagination patterns, dynamic insert builders, and strongly typed `sqlx::FromRow` mappings. To support build environments without a live database connection, `sqlx` offline compilation relies on workspace-root JSON query metadata caches stored in `.sqlx/` (such as `.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json`), which are regenerated using `script/rust/sqlx_codegen_database.sh`.

For details, see [mysql_queries Crate & sqlx Offline Cache](#5.2).

### Diagram: Query Compilation & Offline Cache Pipeline

```mermaid
title "sqlx Query Compilation Pipeline"
graph LR
  Script["script/rust/sqlx_codegen_database.sh"] -->|"cargo sqlx prepare"| LiveDB[(MySQL Development DB)]
  LiveDB -->|"Emits JSON Metadata"| Staging["Staging Directory /tmp/"]
  Staging -->|"Replaces Cache"| RootCache[".sqlx/ Query JSON Cache"]
  RootCache -->|"SQLX_OFFLINE=true"| Compile["mysql_queries Crate Compilation"]
```

Sources: [`script/rust/sqlx_codegen_database.sh:1-65`](), `.sqlx/query-cf2794c87868e77dfaa45bdbe630ae276dbb8c2d041442ba465af0b7a6d61af6.json:1-25`, `crates/schema/database/mysql_queries/src/queries/media_files/get/batch_get_media_files.rs:1-40`

---

## 5.3. Shared Enums, Tokens & API Definitions

Data contracts across the workspace are strictly decoupled using shared crates. The `enums` crate ([`crates/schema/public/enums/src/by_table/media_files/mod.rs`]()) houses domain classifications (such as `MediaFileType` and `MediaFileClass` ([`crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:1-50`]())) with serialization rules and database codecs (`impl_mysql_enum_coders!`). These enums are designed to be robust, with `to_str` and `from_str` implementations and comprehensive test coverage to ensure consistency and prevent issues with database serialization ([`crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:58-194`]()). Alongside domain enums, the `artcraft_api_defs` crate defines request and response payload structures shared between the Rust backend services and frontend applications.

For details, see [Shared Enums, Tokens & API Definitions](#5.3).

Sources: [`crates/schema/public/enums/src/by_table/media_files/media_file_class.rs:1-194`](), [`crates/schema/public/enums/src/by_table/media_files/mod.rs:1-9`](), `crates/schema/database/mysql_queries/src/queries/users/user_bookmarks/list_user_bookmarks_result.rs:1-20`

---

