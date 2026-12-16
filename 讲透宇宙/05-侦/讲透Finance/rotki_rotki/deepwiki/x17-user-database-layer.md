<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page User Database Layer · fetched 2026-11-12 -->

# User Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.rst](docs/api.rst)
- [rotkehlchen/api/rest.py](rotkehlchen/api/rest.py)
- [rotkehlchen/api/server.py](rotkehlchen/api/server.py)
- [rotkehlchen/api/v1/resources.py](rotkehlchen/api/v1/resources.py)
- [rotkehlchen/api/v1/schemas.py](rotkehlchen/api/v1/schemas.py)
- [rotkehlchen/chain/manager.py](rotkehlchen/chain/manager.py)
- [rotkehlchen/db/dbhandler.py](rotkehlchen/db/dbhandler.py)
- [rotkehlchen/db/filtering.py](rotkehlchen/db/filtering.py)
- [rotkehlchen/db/history_events.py](rotkehlchen/db/history_events.py)
- [rotkehlchen/db/minimized_schema.py](rotkehlchen/db/minimized_schema.py)
- [rotkehlchen/db/schema.py](rotkehlchen/db/schema.py)
- [rotkehlchen/db/settings.py](rotkehlchen/db/settings.py)
- [rotkehlchen/db/snapshots.py](rotkehlchen/db/snapshots.py)
- [rotkehlchen/db/upgrade_manager.py](rotkehlchen/db/upgrade_manager.py)
- [rotkehlchen/db/upgrades/v52_v53.py](rotkehlchen/db/upgrades/v52_v53.py)
- [rotkehlchen/db/utils.py](rotkehlchen/db/utils.py)
- [rotkehlchen/rotkehlchen.py](rotkehlchen/rotkehlchen.py)
- [rotkehlchen/serialization/serialize.py](rotkehlchen/serialization/serialize.py)
- [rotkehlchen/tests/api/test_ethereum_transactions.py](rotkehlchen/tests/api/test_ethereum_transactions.py)
- [rotkehlchen/tests/api/test_history_base_entry.py](rotkehlchen/tests/api/test_history_base_entry.py)
- [rotkehlchen/tests/api/test_settings.py](rotkehlchen/tests/api/test_settings.py)
- [rotkehlchen/tests/api/test_snapshots.py](rotkehlchen/tests/api/test_snapshots.py)
- [rotkehlchen/tests/data/pnl_debug.json](rotkehlchen/tests/data/pnl_debug.json)
- [rotkehlchen/tests/db/test_db.py](rotkehlchen/tests/db/test_db.py)
- [rotkehlchen/tests/db/test_db_upgrades.py](rotkehlchen/tests/db/test_db_upgrades.py)
- [rotkehlchen/tests/db/test_history_events.py](rotkehlchen/tests/db/test_history_events.py)
- [rotkehlchen/tests/fixtures/db.py](rotkehlchen/tests/fixtures/db.py)
- [rotkehlchen/tests/utils/database.py](rotkehlchen/tests/utils/database.py)
- [rotkehlchen/types.py](rotkehlchen/types.py)
- [rotkehlchen/utils/snapshots.py](rotkehlchen/utils/snapshots.py)

</details>



## Purpose and Scope

The User Database Layer provides encrypted, per-user data persistence for Rotki. This page documents the `DBHandler` class, SQLCipher encryption, settings management, query range tracking, and event storage in the user database.

For information about the global asset database shared across all users, see [Global Asset Database](3.3.2). For database schema upgrades, see [Database Upgrades and Migrations](3.3.3).

---

## Architecture Overview

The User Database Layer centers on the `DBHandler` class, which manages two encrypted SQLite databases per user: the main persistent database and a transient database for caching.

### System to Entity Mapping: Core Storage

```mermaid
graph TB
    subgraph "Application Layer"
        RestAPI["RestAPI (rotkehlchen/api/rest.py)"]
        Rotkehlchen["Rotkehlchen Core (rotkehlchen/rotkehlchen.py)"]
        DataHandler["DataHandler (rotkehlchen/data_handler.py)"]
    end
    
    subgraph "Database Handler Entity"
        DBHandler["DBHandler (rotkehlchen/db/dbhandler.py)"]
        UserWrite["user_write() context manager"]
        ConnRead["conn.read_ctx() context manager"]
    end
    
    subgraph "Database Files"
        UserDB[("USERDB_NAME ('rotkehlchen.db')<br/>SQLCipher Encrypted")]
        TransientDB[("TRANSIENT_DB_NAME ('rotkehlchen_transient.db')<br/>SQLCipher Encrypted")]
    end
    
    subgraph "Specialized Handlers"
        Settings["DBSettings (rotkehlchen/db/settings.py)"]
        HistoryEvents["DBHistoryEvents (rotkehlchen/db/history_events.py)"]
        EvmTx["DBEvmTx (rotkehlchen/db/evmtx.py)"]
        Addressbook["DBAddressbook (rotkehlchen/db/addressbook.py)"]
    end
    
    RestAPI --> Rotkehlchen
    Rotkehlchen --> DataHandler
    DataHandler --> DBHandler
    
    DBHandler --> UserWrite
    DBHandler --> ConnRead
    UserWrite --> UserDB
    ConnRead --> UserDB
    
    DBHandler --> TransientDB
    
    DBHandler --> Settings
    DBHandler --> HistoryEvents
    DBHandler --> EvmTx
    DBHandler --> Addressbook
```

**Sources:** [rotkehlchen/db/dbhandler.py:180-182](), [rotkehlchen/db/dbhandler.py:321-347](), [rotkehlchen/rotkehlchen.py:66-74]()

---

## DBHandler Class

The `DBHandler` class is the primary interface to the user database, managing connections, encryption, and data access.

### Initialization

The initialization process detects the SQLCipher environment, unlocks the database, and ensures the schema is up to date.

```mermaid
graph LR
    Constructor["DBHandler.__init__()"] --> DetectVersion["detect_sqlcipher_version()"]
    DetectVersion --> Connect["_connect()"]
    Connect --> UnlockDB["unlock_database()"]
    UnlockDB --> CheckUpgrades["_check_unfinished_upgrades()"]
    CheckUpgrades --> RunUpgrades["DBUpgradeManager.run_upgrades()"]
    RunUpgrades --> CreateSchema["executescript(DB_SCRIPT_CREATE_TABLES)"]
```

| Parameter | Purpose |
|-----------|---------|
| `user_data_dir` | Path to the user's data directory [rotkehlchen/db/dbhandler.py:322]() |
| `password` | User password for SQLCipher encryption [rotkehlchen/db/dbhandler.py:323]() |
| `sql_vm_instructions_cb` | SQLite VM instruction callback limit for safety [rotkehlchen/db/dbhandler.py:326]() |
| `resume_from_backup` | Boolean to trigger recovery from a backup file [rotkehlchen/db/dbhandler.py:327]() |

**Sources:** [rotkehlchen/db/dbhandler.py:321-347](), [rotkehlchen/db/dbhandler.py:484-493]()

### Database Connections

`DBHandler` maintains two distinct `DBConnection` objects [rotkehlchen/db/dbhandler.py:458-470]():

1.  **Persistent Connection (`self.conn`)**: Points to `USERDB_NAME` ("rotkehlchen.db"). Stores all financial data, settings, and credentials [rotkehlchen/db/dbhandler.py:37]().
2.  **Transient Connection (`self.conn_transient`)**: Points to `TRANSIENT_DB_NAME` ("rotkehlchen_transient.db"). Stores non-critical caches like `key_value_cache` [rotkehlchen/db/dbhandler.py:182]().

**Sources:** [rotkehlchen/db/dbhandler.py:37](), [rotkehlchen/db/dbhandler.py:182](), [rotkehlchen/db/dbhandler.py:458-470]()

---

## SQLCipher Encryption

### Encryption Setup

The user database uses SQLCipher for transparent encryption. The `unlock_database` utility applies the necessary PRAGMAs to the connection.

```mermaid
graph TB
    Password["User Password"] --> Protect["protect_password_sqlcipher()"]
    Protect --> PreparedPW["Escaped Password String"]
    PreparedPW --> UnlockDB["unlock_database()"]
    
    UnlockDB --> PragmaKey["PRAGMA key='...'"]
    
    SQLCipherVer{"SQLCipher Version"} 
    PragmaKey --> SQLCipherVer
    SQLCipherVer -->|"Version 3"| KDFIter["PRAGMA kdf_iter=KDF_ITER"]
    SQLCipherVer -->|"Version 4"| Skip["Skip kdf_iter"]
    
    KDFIter --> CipherSettings["PRAGMA cipher_page_size=4096"]
    Skip --> CipherSettings
    
    CipherSettings --> TestQuery["SELECT COUNT(*) FROM sqlite_master"]
    TestQuery -->|Success| Unlocked["Database Unlocked"]
    TestQuery -->|Fail| AuthError["AuthenticationError"]
```

**Sources:** [rotkehlchen/db/utils.py:102-105](), [rotkehlchen/db/dbhandler.py:484-493](), [rotkehlchen/db/constants.py:59]()

### Password Change

Rotki allows users to rekey their databases. This operation is performed on both the persistent and transient databases to maintain consistency.

```mermaid
sequenceDiagram
    participant User
    participant RestAPI
    participant DBHandler
    
    User->>RestAPI: PATCH /users/{name}/password
    RestAPI->>DBHandler: change_password(new_password)
    DBHandler->>DBHandler: _change_password('conn', new_password)
    Note over DBHandler: Executes PRAGMA rekey='...'
    DBHandler->>DBHandler: _change_password('conn_transient', new_password)
    DBHandler->>RestAPI: Success
```

**Sources:** [rotkehlchen/db/dbhandler.py:497-532](), [rotkehlchen/api/rest.py:206]()

---

## Database Schema

### Core Tables

The user database contains over 60 tables. Key categories include:

| Table Category | Key Tables | Purpose |
|----------------|------------|---------|
| **Settings** | `settings`, `multisettings` | Global and list-based user preferences [rotkehlchen/db/schema.py:172-178]() |
| **Accounts** | `blockchain_accounts`, `xpubs` | Tracking for addresses and HD wallets [rotkehlchen/db/schema.py:154-177]() |
| **Transactions** | `evm_transactions`, `solana_transactions` | Raw chain data for processing [rotkehlchen/db/schema.py:160-213]() |
| **Events** | `history_events`, `history_event_links` | Decoded financial events and their relationships [rotkehlchen/db/schema.py:184-220]() |
| **Metadata** | `tags`, `address_book`, `user_notes` | User-defined labels and annotations [rotkehlchen/db/schema.py:176-189]() |

**Sources:** [rotkehlchen/db/schema.py:1-224](), [rotkehlchen/tests/db/test_db.py:146-224]()

---

## Context Managers for Database Access

Rotki uses specialized context managers to ensure thread safety and transaction integrity.

### Write Context (`user_write`)

The `user_write()` context manager is the standard way to modify the persistent database.

```python
# Usage pattern in rotkehlchen/db/dbhandler.py
with self.user_write() as cursor:
    cursor.execute('INSERT INTO settings(...) VALUES(...)')
    # Auto-commits on exit, rolls back on error
```

It performs two critical side effects [rotkehlchen/db/dbhandler.py:614-622]():
1.  **Transaction Management**: Commits changes to disk.
2.  **Last Write Tracking**: Updates the `last_write_ts` setting in the database.

### Read Context (`read_ctx`)

Provided by the `DBConnection` class, this yields a cursor for read-only operations without starting a formal transaction [rotkehlchen/db/drivers/sqlite.py]().

**Sources:** [rotkehlchen/db/dbhandler.py:614-629](), [rotkehlchen/db/drivers/sqlite.py]()

---

## Settings Management

### Settings Storage

Settings are stored in the `settings` table as string key-value pairs. List-based settings (like active modules) are stored in the `multisettings` table.

| Setting Name | Code Constant | Default Value |
|--------------|---------------|---------------|
| Main Currency | `DEFAULT_MAIN_CURRENCY` | `A_USD` [rotkehlchen/db/settings.py:85]() |
| DB Version | `ROTKEHLCHEN_DB_VERSION` | Current internal version [rotkehlchen/db/settings.py:78]() |
| Premium Sync | `DEFAULT_PREMIUM_SHOULD_SYNC` | `False` [rotkehlchen/db/settings.py:77]() |

### CachedSettings Pattern

To avoid constant disk I/O, Rotki uses a `CachedSettings` singleton. When a setting is updated via `DBHandler.set_settings()`, the cache is invalidated or updated [rotkehlchen/db/dbhandler.py:631-648]().

**Sources:** [rotkehlchen/db/settings.py:72-101](), [rotkehlchen/db/dbhandler.py:631-648]()

---

## History Events Storage

History events represent the "Natural Language Space" of financial actions (e.g., "Trade", "Receive", "Interest") mapped to the "Code Entity Space" of `HistoryEvent` objects.

### Entity to Table Mapping: History

```mermaid
graph LR
    subgraph "Code Entity Space"
        EventObj["HistoryEvent object<br/>(rotkehlchen/history/events/structures/base.py)"]
        EvmEvent["EvmEvent object<br/>(rotkehlchen/history/events/structures/evm_event.py)"]
    end
    
    subgraph "Database Table Space"
        HE["history_events table<br/>(Base data: amount, asset, location)"]
        CEI["chain_events_info table<br/>(Chain data: tx_hash, counterparty)"]
        HEL["history_event_links table<br/>(Relationship data)"]
    end
    
    EventObj --> HE
    EvmEvent --> HE
    EvmEvent --> CEI
    EventObj --> HEL
```

**Sources:** [rotkehlchen/db/history_events.py:1-122](), [rotkehlchen/db/schema.py:184-220]()

### Specialized Handlers

-   **`DBHistoryEvents`**: Manages CRUD for decoded events and complex filtering [rotkehlchen/db/history_events.py:122]().
-   **`DBEvmTx`**: Handles raw EVM transaction storage and receipt logs [rotkehlchen/db/evmtx.py:68]().
-   **`DBAddressbook`**: Manages the user's contact list and address labels [rotkehlchen/db/addressbook.py:69]().

**Sources:** [rotkehlchen/db/dbhandler.py:39-87]()

---

## Database Export and Backup

`DBHandler` supports exporting the encrypted database into a plaintext format for debugging or user-initiated backups.

1.  **`export_unencrypted(path)`**: Uses `sqlcipher_export` to copy data from the encrypted database to a new, unencrypted SQLite file [rotkehlchen/db/dbhandler.py:540-563]().
2.  **`import_unencrypted(data)`**: Replaces the current database with provided plaintext data, immediately re-encrypting it with the user's current password [rotkehlchen/db/dbhandler.py:565-612]().

**Sources:** [rotkehlchen/db/dbhandler.py:540-612]()

---

