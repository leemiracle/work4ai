<!-- source: DeepWiki mcp.deepwiki.com · repo t59688/arboris-novel · extra page Database Initialization · fetched 2026-11-12 -->

# Database Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/db/init_db.py
- backend/app/db/system_config_defaults.py

</details>



This document describes the database initialization process in Arboris, including schema creation, default data loading, and the mechanisms that ensure the system is ready for operation on first launch. It covers the logic, code entities, and configuration involved in setting up the database layer.

For details on database models and table structures, see [Database Models](#4.2.1).  
For information about session management and connection pooling, see [Session Management](#4.2.2).  
For database backend configuration and migration, see [Database Configuration and Migration](#6.3).

---

## Purpose and Scope

This page explains:

- How Arboris initializes its database schema and tables.
- How default data (such as the admin user, system configuration, and prompts) is loaded.
- The code entities and files responsible for these tasks.
- How the initialization process adapts to different database backends (SQLite, MySQL).

---

## Overview of the Initialization Process

The database initialization is performed by the asynchronous function `init_db()` in `backend/app/db/init_db.py`. This function is responsible for:

1. Ensuring the physical database exists (creating it if necessary).
2. Creating all tables as defined by the ORM models.
3. Ensuring at least one admin user exists.
4. Synchronizing default system configuration values.
5. Loading default prompt templates from the `prompts/` directory.

### High-Level Initialization Flow

```mermaid
flowchart TD
    "init_db()"["init_db() (backend/app/db/init_db.py)"]
    "EnsureDB"["Ensure DB Exists (_ensure_database_exists)"]
    "CreateTables"["Create Tables (Base.metadata.create_all)"]
    "EnsureAdmin"["Ensure Admin User"]
    "SyncConfig"["Sync SystemConfig Defaults"]
    "LoadPrompts"["Load Default Prompts"]

    "init_db()" --> "EnsureDB"
    "init_db()" --> "CreateTables"
    "init_db()" --> "EnsureAdmin"
    "init_db()" --> "SyncConfig"
    "init_db()" --> "LoadPrompts"
```
Sources: [backend/app/db/init_db.py:20-71]()

---

## Code Entities and Their Roles

| Code Entity / File                | Role                                                                                 |
|-----------------------------------|--------------------------------------------------------------------------------------|
| `init_db()`                       | Main entry point for database initialization.                                        |
| `_ensure_database_exists()`       | Ensures the physical database exists (creates DB file or schema as needed).          |
| `Base.metadata.create_all`        | Creates all tables as defined by ORM models.                                         |
| `User` (model)                    | Represents user accounts, including admin.                                           |
| `SystemConfig` (model)            | Stores system-wide configuration key-value pairs.                                    |
| `Prompt` (model)                  | Stores prompt templates for LLM interactions.                                        |
| `SYSTEM_CONFIG_DEFAULTS`          | List of default system configuration entries.                                        |
| `_ensure_default_prompts()`       | Loads prompt templates from the `prompts/` directory into the database.              |
| `AsyncSessionLocal`, `engine`     | Provide async DB session and engine for operations.                                  |

Sources: [backend/app/db/init_db.py](), [backend/app/db/system_config_defaults.py]()

---

## Detailed Steps in Initialization

### 1. Ensuring Database Existence

- For SQLite: Ensures the parent directory for the database file exists.
- For MySQL: Connects to the server and issues a `CREATE DATABASE IF NOT EXISTS` statement.

This is handled by `_ensure_database_exists()`.

#### Diagram: Database Existence Check

```mermaid
flowchart TD
    "init_db()"["init_db()"]
    "ensure_database_exists"["_ensure_database_exists()"]
    "settings.sqlalchemy_database_uri"["settings.sqlalchemy_database_uri"]
    "SQLitePath"["Path Handling (SQLite)"]
    "MySQLCreate"["CREATE DATABASE (MySQL)"]

    "init_db()" --> "ensure_database_exists"
    "ensure_database_exists" --> "settings.sqlalchemy_database_uri"
    "ensure_database_exists" --> "SQLitePath"
    "ensure_database_exists" --> "MySQLCreate"
```
Sources: [backend/app/db/init_db.py:73-107]()

---

### 2. Creating Tables

- Uses `Base.metadata.create_all` within an async context to create all tables defined by ORM models.

Sources: [backend/app/db/init_db.py:26-28]()

---

### 3. Ensuring Default Admin User

- Checks if any user with `is_admin=True` exists.
- If not, creates a default admin user using credentials from `settings`.
- Handles possible race conditions (e.g., concurrent startups) with error handling.

Sources: [backend/app/db/init_db.py:31-49]()

---

### 4. Synchronizing System Configuration Defaults

- Iterates over `SYSTEM_CONFIG_DEFAULTS` (from `system_config_defaults.py`).
- For each entry:
  - Retrieves the value from `settings`.
  - If not present in the DB, inserts it.
  - If present, updates the description if needed.

#### Table: Example SystemConfig Defaults

| Key                        | Value Source (settings attribute) | Description                                 |
|----------------------------|-----------------------------------|---------------------------------------------|
| `llm.api_key`              | `openai_api_key`                  | Default LLM API Key                         |
| `smtp.server`              | `smtp_server`                     | SMTP server address                         |
| `auth.allow_registration`  | `allow_registration`              | Whether user self-registration is allowed   |
| ...                        | ...                               | ...                                         |

Sources: [backend/app/db/init_db.py:50-67](), [backend/app/db/system_config_defaults.py:24-110]()

---

### 5. Loading Default Prompts

- Scans the `prompts/` directory for `.md` files.
- For each file not already present in the `Prompt` table, loads its content as a new prompt entry.

Sources: [backend/app/db/init_db.py:109-123]()

---

## Bridging System Concepts to Code Entities

### Diagram: System Initialization to Code Mapping

```mermaid
flowchart TD
    "ArborisDBInit"["Database Initialization (System Concept)"]
    "init_db_py"["init_db.py"]
    "init_db_func"["init_db()"]
    "ensure_db_func"["_ensure_database_exists()"]
    "BaseMeta"["Base.metadata.create_all"]
    "UserModel"["User (models.User)"]
    "SystemConfigModel"["SystemConfig (models.SystemConfig)"]
    "PromptModel"["Prompt (models.Prompt)"]
    "SystemConfigDefaults"["SYSTEM_CONFIG_DEFAULTS"]

    "ArborisDBInit" --> "init_db_py"
    "init_db_py" --> "init_db_func"
    "init_db_func" --> "ensure_db_func"
    "init_db_func" --> "BaseMeta"
    "init_db_func" --> "UserModel"
    "init_db_func" --> "SystemConfigModel"
    "init_db_func" --> "PromptModel"
    "init_db_func" --> "SystemConfigDefaults"
```
Sources: [backend/app/db/init_db.py](), [backend/app/db/system_config_defaults.py]()

---

### Diagram: Data Flow for Default Data Loading

```mermaid
flowchart TD
    "settings"["settings (core.config.Settings)"]
    "SYSTEM_CONFIG_DEFAULTS"["SYSTEM_CONFIG_DEFAULTS"]
    "init_db()"["init_db()"]
    "SystemConfig"["SystemConfig (models.SystemConfig)"]
    "prompts_dir"["prompts/ directory"]
    "Prompt"["Prompt (models.Prompt)"]

    "settings" --> "SYSTEM_CONFIG_DEFAULTS"
    "SYSTEM_CONFIG_DEFAULTS" --> "init_db()"
    "init_db()" --> "SystemConfig"
    "prompts_dir" --> "init_db()"
    "init_db()" --> "Prompt"
```
Sources: [backend/app/db/init_db.py](), [backend/app/db/system_config_defaults.py]()

---

## Error Handling and Idempotency

- The initialization process is designed to be idempotent: running it multiple times will not create duplicate data.
- Admin user creation is wrapped in a try/except to handle race conditions (e.g., concurrent startups).
- System configuration and prompts are only inserted if not already present.

Sources: [backend/app/db/init_db.py:44-48](), [backend/app/db/init_db.py:55-66](), [backend/app/db/init_db.py:119-122]()

---

## Summary

- Database initialization in Arboris is managed by `init_db()` in `backend/app/db/init_db.py`.
- The process ensures the database exists, tables are created, a default admin user is present, system configuration is loaded, and prompt templates are imported.
- The process is robust to repeated runs and supports both SQLite and MySQL backends.

---

**Sources:**  
[backend/app/db/init_db.py]()  
[backend/app/db/system_config_defaults.py]()

---

