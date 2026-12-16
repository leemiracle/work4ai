<!-- source: DeepWiki mcp.deepwiki.com · repo rotki/rotki · extra page Database Upgrades and Migrations · fetched 2026-11-12 -->

# Database Upgrades and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.rst](docs/api.rst)
- [rotkehlchen/api/rest.py](rotkehlchen/api/rest.py)
- [rotkehlchen/api/server.py](rotkehlchen/api/server.py)
- [rotkehlchen/api/v1/resources.py](rotkehlchen/api/v1/resources.py)
- [rotkehlchen/api/v1/schemas.py](rotkehlchen/api/v1/schemas.py)
- [rotkehlchen/chain/ethereum/constants.py](rotkehlchen/chain/ethereum/constants.py)
- [rotkehlchen/chain/ethereum/modules/harvest_finance/decoder.py](rotkehlchen/chain/ethereum/modules/harvest_finance/decoder.py)
- [rotkehlchen/chain/ethereum/types.py](rotkehlchen/chain/ethereum/types.py)
- [rotkehlchen/chain/manager.py](rotkehlchen/chain/manager.py)
- [rotkehlchen/data/global.db](rotkehlchen/data/global.db)
- [rotkehlchen/data/globaldb_v2_v3_assets.sql](rotkehlchen/data/globaldb_v2_v3_assets.sql)
- [rotkehlchen/data_migrations/common.py](rotkehlchen/data_migrations/common.py)
- [rotkehlchen/data_migrations/constants.py](rotkehlchen/data_migrations/constants.py)
- [rotkehlchen/data_migrations/manager.py](rotkehlchen/data_migrations/manager.py)
- [rotkehlchen/data_migrations/migrations/migration_1.py](rotkehlchen/data_migrations/migrations/migration_1.py)
- [rotkehlchen/data_migrations/migrations/migration_10.py](rotkehlchen/data_migrations/migrations/migration_10.py)
- [rotkehlchen/data_migrations/migrations/migration_11.py](rotkehlchen/data_migrations/migrations/migration_11.py)
- [rotkehlchen/data_migrations/migrations/migration_21.py](rotkehlchen/data_migrations/migrations/migration_21.py)
- [rotkehlchen/data_migrations/migrations/migration_22.py](rotkehlchen/data_migrations/migrations/migration_22.py)
- [rotkehlchen/data_migrations/migrations/migrations_13.py](rotkehlchen/data_migrations/migrations/migrations_13.py)
- [rotkehlchen/data_migrations/migrations/migrations_18.py](rotkehlchen/data_migrations/migrations/migrations_18.py)
- [rotkehlchen/db/constants.py](rotkehlchen/db/constants.py)
- [rotkehlchen/db/dbhandler.py](rotkehlchen/db/dbhandler.py)
- [rotkehlchen/db/filtering.py](rotkehlchen/db/filtering.py)
- [rotkehlchen/db/history_events.py](rotkehlchen/db/history_events.py)
- [rotkehlchen/db/minimized_schema.py](rotkehlchen/db/minimized_schema.py)
- [rotkehlchen/db/schema.py](rotkehlchen/db/schema.py)
- [rotkehlchen/db/settings.py](rotkehlchen/db/settings.py)
- [rotkehlchen/db/updates.py](rotkehlchen/db/updates.py)
- [rotkehlchen/db/upgrade_manager.py](rotkehlchen/db/upgrade_manager.py)
- [rotkehlchen/db/upgrades/v34_v35.py](rotkehlchen/db/upgrades/v34_v35.py)
- [rotkehlchen/db/upgrades/v35_v36.py](rotkehlchen/db/upgrades/v35_v36.py)
- [rotkehlchen/db/upgrades/v36_v37.py](rotkehlchen/db/upgrades/v36_v37.py)
- [rotkehlchen/db/upgrades/v37_v38.py](rotkehlchen/db/upgrades/v37_v38.py)
- [rotkehlchen/db/upgrades/v38_v39.py](rotkehlchen/db/upgrades/v38_v39.py)
- [rotkehlchen/db/upgrades/v39_v40.py](rotkehlchen/db/upgrades/v39_v40.py)
- [rotkehlchen/db/upgrades/v40_v41.py](rotkehlchen/db/upgrades/v40_v41.py)
- [rotkehlchen/db/upgrades/v41_v42.py](rotkehlchen/db/upgrades/v41_v42.py)
- [rotkehlchen/db/upgrades/v43_v44.py](rotkehlchen/db/upgrades/v43_v44.py)
- [rotkehlchen/db/upgrades/v52_v53.py](rotkehlchen/db/upgrades/v52_v53.py)
- [rotkehlchen/globaldb/asset_updates/__init__.py](rotkehlchen/globaldb/asset_updates/__init__.py)
- [rotkehlchen/globaldb/asset_updates/manager.py](rotkehlchen/globaldb/asset_updates/manager.py)
- [rotkehlchen/globaldb/asset_updates/parsers.py](rotkehlchen/globaldb/asset_updates/parsers.py)
- [rotkehlchen/globaldb/asset_updates/types.py](rotkehlchen/globaldb/asset_updates/types.py)
- [rotkehlchen/globaldb/migrations/manager.py](rotkehlchen/globaldb/migrations/manager.py)
- [rotkehlchen/globaldb/migrations/migration3.py](rotkehlchen/globaldb/migrations/migration3.py)
- [rotkehlchen/globaldb/minimized_schema.py](rotkehlchen/globaldb/minimized_schema.py)
- [rotkehlchen/globaldb/schema.py](rotkehlchen/globaldb/schema.py)
- [rotkehlchen/globaldb/upgrades/manager.py](rotkehlchen/globaldb/upgrades/manager.py)
- [rotkehlchen/globaldb/upgrades/v16_v17.py](rotkehlchen/globaldb/upgrades/v16_v17.py)
- [rotkehlchen/globaldb/upgrades/v2_v3.py](rotkehlchen/globaldb/upgrades/v2_v3.py)
- [rotkehlchen/globaldb/utils.py](rotkehlchen/globaldb/utils.py)
- [rotkehlchen/rotkehlchen.py](rotkehlchen/rotkehlchen.py)
- [rotkehlchen/serialization/serialize.py](rotkehlchen/serialization/serialize.py)
- [rotkehlchen/tests/api/test_counterparty_asset_mappings.py](rotkehlchen/tests/api/test_counterparty_asset_mappings.py)
- [rotkehlchen/tests/api/test_database.py](rotkehlchen/tests/api/test_database.py)
- [rotkehlchen/tests/api/test_ethereum_transactions.py](rotkehlchen/tests/api/test_ethereum_transactions.py)
- [rotkehlchen/tests/api/test_history_base_entry.py](rotkehlchen/tests/api/test_history_base_entry.py)
- [rotkehlchen/tests/api/test_location_asset_mappings.py](rotkehlchen/tests/api/test_location_asset_mappings.py)
- [rotkehlchen/tests/api/test_misc.py](rotkehlchen/tests/api/test_misc.py)
- [rotkehlchen/tests/api/test_settings.py](rotkehlchen/tests/api/test_settings.py)
- [rotkehlchen/tests/data/data_migration_v0.db](rotkehlchen/tests/data/data_migration_v0.db)
- [rotkehlchen/tests/data/pnl_debug.json](rotkehlchen/tests/data/pnl_debug.json)
- [rotkehlchen/tests/data/v34_rotkehlchen.db](rotkehlchen/tests/data/v34_rotkehlchen.db)
- [rotkehlchen/tests/data/v35_rotkehlchen.db](rotkehlchen/tests/data/v35_rotkehlchen.db)
- [rotkehlchen/tests/data/v36_rotkehlchen.db](rotkehlchen/tests/data/v36_rotkehlchen.db)
- [rotkehlchen/tests/data/v37_rotkehlchen.db](rotkehlchen/tests/data/v37_rotkehlchen.db)
- [rotkehlchen/tests/data/v38_rotkehlchen.db](rotkehlchen/tests/data/v38_rotkehlchen.db)
- [rotkehlchen/tests/data/v39_rotkehlchen.db](rotkehlchen/tests/data/v39_rotkehlchen.db)
- [rotkehlchen/tests/data/v40_rotkehlchen.db](rotkehlchen/tests/data/v40_rotkehlchen.db)
- [rotkehlchen/tests/data/v41_rotkehlchen.db](rotkehlchen/tests/data/v41_rotkehlchen.db)
- [rotkehlchen/tests/data/v43_rotkehlchen.db](rotkehlchen/tests/data/v43_rotkehlchen.db)
- [rotkehlchen/tests/data_migrations/test_migration_21.py](rotkehlchen/tests/data_migrations/test_migration_21.py)
- [rotkehlchen/tests/data_migrations/test_migration_22.py](rotkehlchen/tests/data_migrations/test_migration_22.py)
- [rotkehlchen/tests/data_migrations/test_migrations.py](rotkehlchen/tests/data_migrations/test_migrations.py)
- [rotkehlchen/tests/db/test_db.py](rotkehlchen/tests/db/test_db.py)
- [rotkehlchen/tests/db/test_db_upgrades.py](rotkehlchen/tests/db/test_db_upgrades.py)
- [rotkehlchen/tests/db/test_history_events.py](rotkehlchen/tests/db/test_history_events.py)
- [rotkehlchen/tests/fixtures/assets.py](rotkehlchen/tests/fixtures/assets.py)
- [rotkehlchen/tests/fixtures/globaldb.py](rotkehlchen/tests/fixtures/globaldb.py)
- [rotkehlchen/tests/unit/globaldb/test_asset_updates.py](rotkehlchen/tests/unit/globaldb/test_asset_updates.py)
- [rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py](rotkehlchen/tests/unit/globaldb/test_globaldb_consistency.py)
- [rotkehlchen/tests/unit/globaldb/test_migrations.py](rotkehlchen/tests/unit/globaldb/test_migrations.py)
- [rotkehlchen/tests/unit/globaldb/test_upgrades.py](rotkehlchen/tests/unit/globaldb/test_upgrades.py)
- [rotkehlchen/tests/unit/test_data_updates.py](rotkehlchen/tests/unit/test_data_updates.py)
- [rotkehlchen/tests/unit/test_indexers.py](rotkehlchen/tests/unit/test_indexers.py)
- [rotkehlchen/tests/utils/data_migrations.py](rotkehlchen/tests/utils/data_migrations.py)
- [rotkehlchen/tests/utils/globaldb.py](rotkehlchen/tests/utils/globaldb.py)
- [rotkehlchen/types.py](rotkehlchen/types.py)
- [rotkehlchen/utils/progress.py](rotkehlchen/utils/progress.py)

</details>



This document details the implementation of Rotki's database versioning and migration system, explaining the mechanisms used to manage schema changes and data migrations for both the user database (encrypted, per-user data) and the global database (shared asset data). It provides insight into the upgrade manager, migration functions, and how breaking versions are handled, ensuring smooth upgrades and data integrity preservation.

---

## Purpose and Scope

Rotki maintains two separate SQLite databases:

- **User Database**: Stores encrypted user-specific data like transactions, balances, and settings.
- **Global Database**: Contains shared asset definitions and price oracle information, unencrypted and system-wide.

This upgrade system:

- Detects the current DB version on startup/login.
- Applies incremental upgrades if the current version is behind the software's expected version.
- Creates backups for potentially destructive or breaking upgrades.
- Supports recovery from interrupted upgrades via backups.
- Separately manages user DB and global DB upgrades.
- Reports progress to the user interface during long migrations.

---

## Database Versioning

Rotki tracks three key version constants:

| Database        | Constant Name              | Current Version | Location                          |
|-----------------|---------------------------|-----------------|---------------------------------|
| User Database   | `ROTKEHLCHEN_DB_VERSION`  | 51              | `rotkehlchen/db/settings.py:44` |
| Transient DB    | `ROTKEHLCHEN_TRANSIENT_DB_VERSION` | 2     | `rotkehlchen/db/settings.py:45` |
| Global Database | `GLOBAL_DB_VERSION`        | 7               | `rotkehlchen/globaldb/utils.py` |

Additionally, the minimum supported user DB version is:

- `MIN_SUPPORTED_USER_DB_VERSION = 26` defined in [rotkehlchen/db/upgrade_manager.py:40]()

### Version Storage

Versions are stored in the `settings` table inside each database as:

```sql
CREATE TABLE settings (
    name VARCHAR[24] NOT NULL PRIMARY KEY,
    value TEXT
);
INSERT INTO settings(name, value) VALUES('version', '51');
```

The `DBHandler` reads the current version from this table on startup and decides if upgrades are necessary.

---

## Upgrade Manager Architecture

The core component managing user database upgrades is the `DBUpgradeManager` class ([rotkehlchen/db/upgrade_manager.py:44-113]()). It manages the iteration over upgrade steps, applies them, and handles errors and backups.

### Components and Data Flow

```mermaid
graph TB
    DBHandler["DBHandler"]
    UpgradeManager["DBUpgradeManager"]
    UpgradesList["UPGRADES_LIST"]
    ProgressHandler["DBUpgradeProgressHandler"]
    
    DBHandler -->|"creates and calls"| UpgradeManager
    UpgradeManager -->|"iterates through"| UpgradesList
    UpgradeManager -->|"reports progress via"| ProgressHandler
    
    UpgradesList -->|"contains"| UpgradeRecord1["UpgradeRecord<br/>from_version: 26<br/>function: upgrade_v26_to_v27<br/>kwargs: breaking_upgrade: False"]
    UpgradesList -->|"contains"| UpgradeRecord2["UpgradeRecord<br/>from_version: 27<br/>function: upgrade_v27_to_v28<br/>kwargs: breaking_upgrade: False"]
    UpgradesList -->|"contains"| UpgradeRecordN["UpgradeRecord<br/>from_version: 50<br/>function: upgrade_v50_to_v51<br/>kwargs: breaking_upgrade: True"]
    
    UpgradeRecord1 -->|"executes"| V26V27["upgrade_v26_to_v27<br/>(db, progress_handler)<br/>Recreate balancer/uniswap events"]
    UpgradeRecord2 -->|"executes"| V27V28["upgrade_v27_to_v28<br/>(db, progress_handler)<br/>Add version to yearn_vaults_events"]
    UpgradeRecordN -->|"executes"| V50V51["upgrade_v50_to_v51<br/>(db, progress_handler)<br/>Transform group_identifier to bytes"]
```

- `DBHandler` creates an instance of `DBUpgradeManager` when connecting to the DB.
- The manager consults the `UPGRADES_LIST`, a sequence of `UpgradeRecord`s representing incremental upgrades.
- Each upgrade is executed in sequence, with progress communicated through `DBUpgradeProgressHandler` (used for UI progress updates).

---

## Upgrade Process Flow

The upgrade lifecycle is initiated by the `DBHandler` during user login. The following diagram illustrates the detailed flow of checking for upgrades, managing backups, and executing upgrade functions:

```mermaid
graph TD
    Start["User Login<br/>DBHandler.__init__()"]
    CheckUnfinished["_check_unfinished_upgrades()<br/>Check ongoing_upgrade_from_version"]
    
    Start --> CheckUnfinished
    
    CheckUnfinished -->|"Partial upgrade found"| CheckBackup{"resume_from_backup<br/>parameter?"}
    CheckBackup -->|"False"| RaisePermission["Raise<br/>RotkehlchenPermissionError"]
    CheckBackup -->|"True"| RestoreBackup["Restore from<br/>latest backup"]
    
    CheckUnfinished -->|"No partial upgrade"| Connect["Connect to DB<br/>unlock_database()"]
    RestoreBackup --> Connect
    
    Connect --> RunActions["_run_actions_after_first_connection()"]
    RunActions --> CreateManager["Create DBUpgradeManager"]
    CreateManager --> RunUpgrades["DBUpgradeManager.run_upgrades()"]
    
    RunUpgrades --> CheckVersion{"Current version<br/>vs ROTKEHLCHEN_DB_VERSION"}
    CheckVersion -->|"Equal"| Done["Return fresh_db=False"]
    CheckVersion -->|"Current > Max"| RaiseTooNew["Raise DBUpgradeError<br/>'DB version newer than software'"]
    CheckVersion -->|"Current < Min"| RaiseTooOld["Raise DBUpgradeError<br/>'DB version too old'"]
    
    CheckVersion -->|"Needs upgrade"| IterateUpgrades["Iterate through UPGRADES_LIST"]
    IterateUpgrades --> NextUpgrade{"Next upgrade<br/>in list?"}
    
    NextUpgrade -->|"Yes"| CheckBreaking{"breaking_upgrade<br/>flag?"}
    CheckBreaking -->|"Yes"| CreateBackup["Create backup<br/>{timestamp}_rotkehlchen_db_v{version}.backup"]
    CheckBreaking -->|"No"| SetOngoing["Set ongoing_upgrade_from_version<br/>in settings table"]
    CreateBackup --> SetOngoing
    
    SetOngoing --> ExecuteUpgrade["Execute upgrade function<br/>upgrade_vX_to_vY()"]
    ExecuteUpgrade --> ClearOngoing["Clear ongoing_upgrade_from_version"]
    ClearOngoing --> UpdateVersion["Update version in settings table"]
    UpdateVersion --> NextUpgrade
    
    NextUpgrade -->|"No more"| Done
    
    ExecuteUpgrade -->|"Error"| CatchError["Catch Exception"]
    CatchError --> LogError["Log error details"]
    LogError --> RaiseUpgrade["Raise DBUpgradeError<br/>with original error"]
```

**Detailed Steps:**

1. **Check for unfinished upgrades** by querying the `ongoing_upgrade_from_version` setting.
2. **If unfinished and `resume_from_backup` not true**, raise an error to inform the user.
3. **If unfinished and `resume_from_backup` true**, restore the most recent backup matching the previous version.
4. **Unlock and connect to the DB.**
5. **Create an instance of `DBUpgradeManager`.**
6. **Compare DB version with expected version:**
   - If versions match: No upgrades needed.
   - If DB version too new: Raise an error.
   - If DB version too old: Raise an error.
7. **If upgrade needed, iterate over each required upgrade:**
   - If the upgrade is breaking, create a timestamped backup file.
   - Set `ongoing_upgrade_from_version` to mark upgrade in progress.
   - Execute the upgrade function.
   - Clear `ongoing_upgrade_from_version`.
   - Update the `version` setting to new version.
8. **On error during upgrade:**
   - Log detailed error with stack trace.
   - Raise `DBUpgradeError` with context.
   - `ongoing_upgrade_from_version` remains set to indicate an interrupted upgrade.

---

## Backup and Recovery System

Before performing breaking upgrades, Rotki creates a backup of the user database to enable recovery if the upgrade fails or the process is interrupted.

### Backup Creation

Backups follow this naming convention:

```
{unix_timestamp}_rotkehlchen_db_v{version}.backup
```

Example: `1699876543_rotkehlchen_db_v50.backup`

Backups are only created for upgrades marked with `breaking_upgrade=True`.

### Backup Restoration

If an unfinished upgrade is detected:

- If `resume_from_backup` is `False`, an exception is raised prompting user action.
- If `resume_from_backup` is `True`, the system copies the most recent matching backup over the current DB and retries the upgrade process.

### Backup Management

- Backups are stored in the user data directory.
- The system does not delete backups automatically; users must manage old backups.
- Backups are identified via a regex pattern `DB_BACKUP_RE` matching the file naming scheme.

---

## Individual Upgrade Functions

Database upgrades are implemented as small standalone functions. These:

- Receive a `DBHandler` and a `DBUpgradeProgressHandler` instance.
- Execute schema changes (e.g., `ALTER TABLE`, `CREATE TABLE`, `DROP TABLE`).
- Perform data migrations as needed.
- Report progress steps to the UI for user feedback.

Example skeleton function signature from [rotkehlchen/db/upgrades/v26_v27.py:3-43]() :

```python
def upgrade_v26_to_v27(
    db: DBHandler,
    progress_handler: DBUpgradeProgressHandler,
) -> None:
    """Upgrade the DB from v26 to v27
    
    - Recreates balancer events, uniswap events, amm_swaps
    - Deletes balancer pools
    """
    progress_handler.set_total_steps(2)
    
    with db.user_write() as cursor:
        cursor.execute('DELETE FROM used_query_ranges WHERE name LIKE "uniswap%"')
        cursor.execute('DELETE FROM used_query_ranges WHERE name LIKE "balancer%"')
        # Other schema/data updates
    
    progress_handler.new_step()
```

### Report Progress

Upgrades use the `progress_handler` with:

- `set_total_steps(n)`: Declare total steps/upgrades to track.
- `new_step()`: After completing each step, increment progress.

### Common Upgrade Patterns

- Schema changes using SQL DDL commands.
- Data transformation between tables or formats.
- Adding or dropping indices.
- Resetting cached query ranges.
- Complex changes like changing data types or splitting/merging tables.

### Complex Upgrade Example

The [v32→v33 upgrade](rotkehlchen/db/upgrades/v32_v33.py) involves converting transaction hashes from strings to bytes throughout various tables and requires careful data migration across multiple related tables.

---

## Breaking vs Non-Breaking Upgrades

Upgrades are classified by their impact on schema compatibility:

| Upgrade Type    | Characteristics                                                       | Backup Created? | Rollback Possible?                |
|-----------------|---------------------------------------------------------------------|-----------------|---------------------------------|
| **Breaking**    | - Change schema preventing older software from opening the DB       | Yes             | No — must upgrade or restore    |
|                 | - Add NOT NULL columns without defaults                             |                 |                                 |
|                 | - Change primary keys or column types                               |                 |                                 |
|                 | - Add foreign key constraints requiring data consistency           |                 |                                 |
|                 | - Drop columns or tables                                            |                 |                                 |
| **Non-Breaking**| - Add nullable columns or new tables                                | No              | Yes — backward compatible       |
|                 | - Data cleanup (DELETE operations)                                 |                 |                                 |
|                 | - Add indices or reset query ranges                                |                 |                                 |

Breaking upgrades have `breaking_upgrade=True` in their entry in `UPGRADES_LIST`.

---

## Global Database Upgrades

The global database upgrade system is separate and managed through functions in `globaldb/upgrades/manager.py`, triggered during `GlobalDBHandler` initialization ([rotkehlchen/globaldb/handler.py:164-172]()).

### Key Differences From User DB:

```mermaid
graph LR
    subgraph User_DB_Upgrades
        UserDB["User DB<br/>rotkehlchen.db<br/>SQLCipher encrypted"]
        UserUpgrader["DBUpgradeManager<br/>rotkehlchen/db/upgrade_manager.py"]
        UserVersion["Version Const: ROTKEHLCHEN_DB_VERSION=51"]
        
        UserDB --> UserUpgrader
        UserUpgrader -.->|"checks version"| UserVersion
    end
    
    subgraph Global_DB_Upgrades
        GlobalDB["Global DB<br/>global.db<br/>Unencrypted SQLite"]
        GlobalUpgrader["configure_globaldb()<br/>globaldb/upgrades/manager.py"]
        GlobalVersion["Version Const: GLOBAL_DB_VERSION=7"]
        
        GlobalDB --> GlobalUpgrader
        GlobalUpgrader -.->|"checks version"| GlobalVersion
    end
    
    UserUpgrader -->|"executes on login"| UserLogin["User Login"]
    GlobalUpgrader -->|"executes on init"| AppInit["App Initialization"]
```

- The global DB is upgraded at application initialization.
- Backups are created for the global DB before upgrades.
- Contains shared data, e.g., asset definitions, price oracle data.
- Upgrade functions often modify asset tables or add new asset types (e.g., SolanaTokens).
- Global DB is shared system-wide; no per-user encryption.

---

## Writing New Upgrade Functions

To introduce a new upgrade:

1. **Increment DB Version**

   - Modify version in [rotkehlchen/db/settings.py:44]():  
     ```python
     ROTKEHLCHEN_DB_VERSION = 52  # incremented
     ```

2. **Implement Upgrade Function**

   - Create a new upgrade file, e.g., `rotkehlchen/db/upgrades/v51_v52.py`.
   - Define a function following the pattern:

     ```python
     def upgrade_v51_to_v52(db: DBHandler, progress_handler: DBUpgradeProgressHandler) -> None:
         """Describe the upgrade changes"""
         progress_handler.set_total_steps(n)
         with db.user_write() as cursor:
             # Perform schema changes & data migration
             cursor.execute("ALTER TABLE ...")
         progress_handler.new_step()
         # Additional steps...
     ```

3. **Register Upgrade**

   - Add to `UPGRADES_LIST` in [rotkehlchen/db/upgrade_manager.py:114-164]():

     ```python
     from rotkehlchen.db.upgrades.v51_v52 import upgrade_v51_to_v52
     
     UPGRADES_LIST.append(
         UpgradeRecord(
             from_version=51,
             function=upgrade_v51_to_v52,
             kwargs={'breaking_upgrade': True},  # or False
         )
     )
     ```

4. **Test Thoroughly**

   - Add unit/integration tests for upgrade path in [rotkehlchen/tests/db/test_db_upgrades.py]().

5. **Update Schema Documentation**

   - Reflect schema changes in [rotkehlchen/db/schema.py]() for reference.

---

## Error Handling and Debugging

Upgrade functions and the manager emphasize robust error handling:

- Upgrade functions propagate exceptions.
- `DBUpgradeManager.run_upgrades()` catches exceptions and logs full stack trace with context ([rotkehlchen/db/upgrade_manager.py:96-108]()):

```python
try:
    upgrade_function(self.db, progress_handler)
except BaseException as e:
    error_msg = (f'Failed to upgrade database from version {from_version} '
                 f'to {to_version}: {e!s}')
    log.error(
        f'{error_msg}\nException: {type(e).__name__}\nTraceback:\n'
        + ''.join(traceback.format_tb(e.__traceback__))
    )
    raise DBUpgradeError(error_msg) from e
```

- If an error occurs, the upgrade is interrupted, and `ongoing_upgrade_from_version` remains set for recovery.
- Users can recover by restoring backup and retrying.

**Debugging Tips:**

- Review Rotki logs for full tracebacks.
- Inspect backup files using SQLite tools.
- Test upgrade with realistic data.
- Pay attention to foreign key and data constraints.

---

## Summary

Rotki's database upgrade system:

- Ensures smooth transitions between DB versions.
- Distinguishes between breaking and non-breaking changes.
- Provides backup and recovery for safety.
- Supports detailed progress reporting.
- Contains separate logic and upgrade pathways for user and global databases.
- Uses a modular approach with small focused upgrade functions.

This approach maintains data integrity and provides good user experience during upgrades.

---

# Appendix: Main Files and Classes

| Component | Role | Location | Key Methods/Functions |
|-|-|-|-|
| `DBUpgradeManager` | Orchestrates DB upgrades | `rotkehlchen/db/upgrade_manager.py:44-113` | `run_upgrades()`, manages `UPGRADES_LIST` |
| Upgrade Functions | Incrementally migrate DB schema/data | `rotkehlchen/db/upgrades/vXX_vYY.py` | `upgrade_vXX_to_vYY(db, progress_handler)` |
| Backup Regex Pattern | Finds DB backups for recovery | `rotkehlchen/db/dbhandler.py:193-194` | `DB_BACKUP_RE` |
| Backup and Recovery Logic | Handles interruptions and restores | `rotkehlchen/db/dbhandler.py:231-281` | `_check_unfinished_upgrades()`, backup restore code |
| Global DB Upgrade | Runs global DB migrations on startup | `rotkehlchen/globaldb/upgrades/manager.py` | `configure_globaldb()` |
| Version Constants | Holds DB version info | `rotkehlchen/db/settings.py` and `rotkehlchen/globaldb/utils.py` | `ROTKEHLCHEN_DB_VERSION`, `GLOBAL_DB_VERSION` |

Sources:  
- [rotkehlchen/db/upgrade_manager.py:44-164]()  
- [rotkehlchen/db/dbhandler.py:170-281]()  
- [rotkehlchen/db/upgrades/v26_v27.py:1-50]()  
- [rotkehlchen/db/upgrades/v32_v33.py]()  
- [rotkehlchen/globaldb/upgrades/manager.py]()  
- [rotkehlchen/db/settings.py:40-50]()  
- [rotkehlchen/globaldb/utils.py:10-50]()  

---

This page has been composed to provide developers deep insight into how Rotki handles database migrations, ensuring maintainability and extensibility of the database schema through systematic upgrades and user-friendly recovery options.

---

