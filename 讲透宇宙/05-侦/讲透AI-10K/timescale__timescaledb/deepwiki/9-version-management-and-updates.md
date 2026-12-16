<!-- source: DeepWiki mcp.deepwiki.com · repo timescale/timescaledb · page 9 Version Management and Updates · fetched 2026-11-19 -->

# Version Management and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/label-released-prs.yaml](.github/workflows/label-released-prs.yaml)
- [cmake/GenerateScripts.cmake](cmake/GenerateScripts.cmake)
- [cmake/ScriptFiles.cmake](cmake/ScriptFiles.cmake)
- [scripts/label-released.py](scripts/label-released.py)
- [scripts/test_pg_upgrade.py](scripts/test_pg_upgrade.py)
- [sql/compat.sql](sql/compat.sql)
- [sql/updates/README.md](sql/updates/README.md)
- [sql/updates/post-update.sql](sql/updates/post-update.sql)
- [sql/updates/pre-update.sql](sql/updates/pre-update.sql)
- [sql/updates/pre-version-change.sql](sql/updates/pre-version-change.sql)
- [test/sql/updates/post.catalog.sql](test/sql/updates/post.catalog.sql)
- [test/sql/updates/post.pg_upgrade.sql](test/sql/updates/post.pg_upgrade.sql)
- [test/sql/updates/setup.pg_upgrade.sql](test/sql/updates/setup.pg_upgrade.sql)
- [tsl/test/shared/expected/compat.out](tsl/test/shared/expected/compat.out)
- [tsl/test/shared/sql/compat.sql](tsl/test/shared/sql/compat.sql)

</details>



This document explains the TimescaleDB versioning system, how update paths are generated, and the database migration mechanisms used to transition between versions.

## Version Configuration System

TimescaleDB's version information is centrally managed in `version.config`:

```
version = 2.26.0-dev
previous_version = 2.25.1
```

This configuration file drives:
- Build system versioning (`PROJECT_VERSION_MOD`)
- Update path generation (all updates from `previous_version` forward)
- Extension installation file naming (`timescaledb--2.26.0-dev.sql`)
- Update script generation (`timescaledb--2.25.1--2.26.0-dev.sql`)

The version string follows semantic versioning with an optional `-dev` suffix for development builds.

Sources: [version.config:1-3](), [sql/CMakeLists.txt:1-10]()

## Module Versioning

TimescaleDB consists of multiple loadable modules, each with version-specific naming:

| Module | File Pattern | Purpose |
|--------|--------------|---------|
| Core Extension | `timescaledb-{VERSION}.so` | Apache-licensed core functionality |
| TSL Module | `timescaledb-tsl-{VERSION}.so` | Time-Series Licensed features |
| Loader | `timescaledb.so` | Version-agnostic entry point |

The loader (`timescaledb.so`) is version-agnostic and loads the appropriate versioned modules at runtime, enabling multiple TimescaleDB versions to coexist on the same PostgreSQL installation.

Sources: [sql/CMakeLists.txt:67-76](), [src/loader/bgw_message_queue.c:1-25]()

## Overview

TimescaleDB follows PostgreSQL's extension update mechanism. When a user runs `ALTER EXTENSION timescaledb UPDATE TO 'x.y.z'`, PostgreSQL executes the appropriate update script to modify extension objects and catalog data.

```mermaid
flowchart TD
    A["User runs ALTER EXTENSION timescaledb UPDATE"] --> B["PostgreSQL locates update script\ntimescaledb--X.Y.Z--A.B.C.sql"]
    B --> C["Execute version_check.sql\nVerify START_VERSION"]
    C --> D["Apply catalog migrations\n(latest-dev.sql)"]
    D --> E["Update function definitions\n(SOURCE_FILES)"]
    E --> F["Run post-update validation\n(POST_UPDATE_FILES)"]
    F --> G["Extension updated to new version"]
```

Sources: [sql/CMakeLists.txt:175-263]()

## Update Script Generation

TimescaleDB generates update scripts for all supported version transitions using a modular approach. Rather than maintaining separate scripts for every possible path, it concatenates modfiles with current source code. For details, see [Update Script Generation](#9.1).

### MOD_FILES System

The `MOD_FILES` list in CMakeLists.txt defines all version transitions:

```cmake
set(MOD_FILES
    updates/2.9.0--2.9.1.sql
    updates/2.9.1--2.9.2.sql
    ...
    updates/2.25.0--2.25.1.sql)
```

Each modfile contains schema changes and catalog migrations specific to that version transition. For example, `updates/2.25.0--2.25.1.sql` would contain any breaking changes between those versions.

Sources: [sql/CMakeLists.txt:11-61]()

### Update Script Components

Update scripts are assembled from multiple components:

```mermaid
flowchart LR
    subgraph "Update Script Assembly"
        A["updates/version_check.sql\n(Verify source version)"] --> B["updates/START_VERSION.sql\n(Origin-specific fixes)"]
        B --> C["Transition MOD_FILES\n(Accumulated changes)"]
        C --> D["updates/latest-dev.sql\n(Current dev changes)"]
        D --> E["PRE_INSTALL_FUNCTION_FILES\n(Function definitions)"]
        E --> F["SOURCE_FILES\n(All extension objects)"]
        F --> G["POST_UPDATE_FILES\n(Post-update validation)"]
    end
```

For example, an update from 2.9.0 to 2.26.0-dev includes:
- Version check for 2.9.0
- All modfiles from 2.9.0 through 2.25.1
- Latest development changes
- All current function definitions

Sources: [sql/CMakeLists.txt:218-263]()

### CMake Generation Process

The build system processes modfiles in reverse order to construct update paths:

```mermaid
graph TD
    A["Read version.config\nCURRENT=2.26.0-dev\nPREVIOUS=2.25.1"] --> B["Parse MOD_FILES list\nExtract version transitions"]
    B --> C["For each START_VERSION:\nBuild cumulative update"]
    C --> D["Concatenate:\nversion_check +\norigin fixes +\nmodfiles +\nlatest-dev +\nsource files"]
    D --> E["Generate:\ntimescaledb--START--2.26.0-dev.sql"]
    E --> F["Install to:\nPG_SHAREDIR/extension/"]
```

The generation logic in `sql/CMakeLists.txt` implements this by:

1. Iterating through `MOD_FILES` in reverse (descending version order)
2. Accumulating modfiles into `CURR_MOD_FILES` for each starting version
3. Generating a version-specific check file with `START_VERSION` substituted
4. Concatenating all components using `cat_files()`

Sources: [sql/CMakeLists.cmake:192-263](), [version.config:1-3]()

### Version Check Mechanism

Each update script begins with a version check to prevent applying updates from incorrect starting versions:

```sql
-- updates/version_check.sql (after START_VERSION substitution)
DO $$BEGIN 
  PERFORM from pg_available_extension_versions 
  WHERE name='timescaledb' AND version='@START_VERSION@'; 
  IF NOT FOUND THEN 
    RAISE 'Version @START_VERSION@ not available'; 
  END IF; 
END$$;
```

This ensures that if a user attempts to apply an update script from version X to Y, their database must actually be at version X.

Sources: [sql/CMakeLists.cmake:233-239](), [scripts/test_update_from_version.sh:36-38]()

## Catalog Migrations

Catalog migrations modify the internal metadata tables that track hypertables, chunks, dimensions, and other TimescaleDB objects. These migrations must preserve all existing data while transforming schema.

### Migration Example: Removing dropped Column

The `updates/latest-dev.sql` file contains the most recent catalog migration. For example, rebuilding the `_timescaledb_catalog.chunk` table to remove the `dropped` column:

```sql
-- Create temporary backup
CREATE TABLE _timescaledb_internal.tmp_chunk AS 
  SELECT * from _timescaledb_catalog.chunk WHERE NOT dropped;

-- Drop dependent foreign keys
ALTER TABLE _timescaledb_catalog.chunk_constraint 
  DROP CONSTRAINT chunk_constraint_chunk_id_fkey;
...

-- Drop dependent views
DROP VIEW IF EXISTS timescaledb_information.hypertables;
DROP VIEW IF EXISTS timescaledb_information.chunks;
...

-- Recreate table without dropped column
DROP TABLE _timescaledb_catalog.chunk;
CREATE TABLE _timescaledb_catalog.chunk (
  id integer NOT NULL DEFAULT nextval('_timescaledb_catalog.chunk_id_seq'),
  hypertable_id int NOT NULL,
  schema_name name NOT NULL,
  table_name name NOT NULL,
  compressed_chunk_id integer,
  status integer NOT NULL DEFAULT 0,
  osm_chunk boolean NOT NULL DEFAULT FALSE,
  creation_time timestamptz NOT NULL,
  CONSTRAINT chunk_pkey PRIMARY KEY (id),
  CONSTRAINT chunk_schema_name_table_name_key UNIQUE (schema_name, table_name)
);

-- Restore data
INSERT INTO _timescaledb_catalog.chunk(...)
SELECT id, hypertable_id, ... FROM _timescaledb_internal.tmp_chunk;

-- Recreate indexes and constraints
CREATE INDEX chunk_hypertable_id_idx ON _timescaledb_catalog.chunk (hypertable_id);
...
ALTER TABLE _timescaledb_catalog.chunk 
  ADD CONSTRAINT chunk_compressed_chunk_id_fkey 
  FOREIGN KEY (compressed_chunk_id) REFERENCES _timescaledb_catalog.chunk(id);
```

This migration pattern is necessary because PostgreSQL does not support `ALTER TABLE DROP COLUMN` on catalog tables, requiring a full table rebuild.

Sources: [sql/updates/latest-dev.sql:1-90]()

### Downgrade Migration

The `sql/updates/reverse-dev.sql` file provides the inverse migration to downgrade from the current version to the previous version:

```sql
-- Recreate table WITH dropped column
CREATE TABLE _timescaledb_catalog.chunk (
  ...
  dropped boolean NOT NULL DEFAULT FALSE,
  ...
);

-- Restore data with dropped=false
INSERT INTO _timescaledb_catalog.chunk(..., dropped, ...)
SELECT id, hypertable_id, ..., false, ... FROM _timescaledb_internal.tmp_chunk;
```

This allows emergency rollbacks to the immediate previous version when needed.

Sources: [sql/updates/reverse-dev.sql:1-118]()

### Migration Safety

Catalog migrations follow strict safety protocols:

1. **Transaction Isolation**: All migrations run in a single transaction
2. **Foreign Key Ordering**: Drop dependent foreign keys before modifying tables
3. **View Recreation**: Drop and recreate views that depend on modified tables
4. **Data Preservation**: Always create temporary copies before destructive operations
5. **Sequence Preservation**: Save and restore sequence values to maintain ID continuity

```mermaid
flowchart TD
    A["Begin catalog migration"] --> B["CREATE TABLE tmp_chunk\n(Backup existing data)"]
    B --> C["DROP foreign keys\nDROP dependent views"]
    C --> D["DROP TABLE chunk\nCREATE TABLE chunk\n(New schema)"]
    D --> E["INSERT INTO chunk\nFROM tmp_chunk"]
    E --> F["Recreate indexes,\nconstraints, views"]
    F --> G["DROP TABLE tmp_chunk\n(Cleanup)"]
```

Sources: [sql/updates/latest-dev.sql:6-90]()

## Cross-Module Function Updates

TimescaleDB uses a cross-module function dispatch system to allow the Apache-licensed core to call into TSL-licensed features when available. During updates, function pointers must be refreshed.

### Function Dispatch Mechanism

The `ts_cm_functions` global pointer in `src/cross_module_fn.c` defaults to community stubs:

```c
// Default implementations that error if TSL not loaded
TSDLLEXPORT CrossModuleFunctions ts_cm_functions_default = {
    .compress_chunk = error_no_default_fn_pg_community,
    .decompress_chunk = error_no_default_fn_pg_community,
    ...
};

TSDLLEXPORT CrossModuleFunctions *ts_cm_functions = &ts_cm_functions_default;
```

When the TSL module loads via `ts_module_init()`, it replaces this pointer:

```c
// tsl/src/init.c
Datum ts_module_init(PG_FUNCTION_ARGS)
{
    ts_cm_functions = &tsl_cm_functions;
    ...
}
```

During extension updates, both the core and TSL modules are replaced with new versions, and the function dispatch table is reinitialized.

Sources: [src/cross_module_fn.c:279-398](), [tsl/src/init.c:206-259]()

## Downgrade Support

TimescaleDB supports downgrading to the immediate previous version for emergency rollbacks. This requires enabling `GENERATE_DOWNGRADE_SCRIPT` during build.

### Downgrade Script Generation

When `GENERATE_DOWNGRADE_SCRIPT=ON`, CMake generates a downgrade script:

```cmake
generate_downgrade_script(
    SOURCE_VERSION ${PROJECT_VERSION_MOD}
    TARGET_VERSION ${PREVIOUS_VERSION}
    INPUT_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/updates
    FILES ${CURRENT_REV_FILE})
```

This creates `timescaledb--2.26.0-dev--2.25.1.sql` that reverses changes from `updates/latest-dev.sql` using `updates/reverse-dev.sql`.

Sources: [sql/CMakeLists.cmake:78-93]()

### Downgrade Mechanics

The downgrade script inverts catalog migrations. For example, to reverse removal of the `dropped` column:

```sql
-- reverse-dev.sql recreates the dropped column
CREATE TABLE _timescaledb_catalog.chunk (
  id integer NOT NULL,
  hypertable_id int NOT NULL,
  ...
  dropped boolean NOT NULL DEFAULT FALSE,  -- Re-add dropped column
  ...
);

-- Set dropped=false for all existing chunks
INSERT INTO _timescaledb_catalog.chunk(..., dropped, ...)
SELECT ..., false, ... FROM _timescaledb_internal.tmp_chunk;
```

The downgrade migration must be manually maintained to be the logical inverse of the upgrade.

Sources: [sql/updates/reverse-dev.sql:31-80]()

### Downgrade Limitations

Downgrade scripts have inherent limitations:

1. **Single-step only**: Only immediate previous version supported
2. **Feature loss**: New features from newer version are removed
3. **Data compatibility**: May not preserve data using new features
4. **Manual maintenance**: Requires developers to write inverse migrations

Testing downgrade paths:

```bash
# scripts/test_downgrade.sh
FROM_VERSION=${CURRENT_VERSION} 
TO_VERSION=${PREV_VERSION} 
TEST_REPAIR=false 
./test_update_from_version.sh
```

Sources: [scripts/test_downgrade.sh:1-46]()

## Testing Update Paths

TimescaleDB extensively tests all update paths from supported historical versions to the current version. For details, see [Testing Update Paths](#9.3).

### Test Methodology

The `scripts/test_updates.sh` script tests updates from all supported historical versions:

```bash
# Determine supported versions based on PostgreSQL version
for version in ${ALL_VERSIONS}; do
  if [ "${minor_version}" -le 8 ]; then
    continue  # Not part of any valid update path
  elif [ "${minor_version}" -le 12 ]; then
    if [ "${PG_MAJOR_VERSION}" -le 15 ]; then
        VERSIONS="${VERSIONS} ${version}"
    fi
  ...
done

# Test each version
for version in ${VERSIONS}; do
  FROM_VERSION=${version} ./test_update_from_version.sh
done
```

Minimum supported versions by PostgreSQL version:

| PostgreSQL | Minimum TimescaleDB |
|------------|---------------------|
| PG 14      | 2.5+                |
| PG 15      | 2.9+                |
| PG 16      | 2.13+               |
| PG 17      | 2.17+               |
| PG 18      | 2.23+               |

Sources: [scripts/test_updates.sh:20-64]()

### Update Test Process

For each source version, `test_update_from_version.sh` creates four test databases:

```mermaid
flowchart TD
    A["Create 'baseline' database\nCREATE EXTENSION timescaledb VERSION 'TO_VERSION'"] --> B["Create 'updated' database\nCREATE EXTENSION timescaledb VERSION 'FROM_VERSION'\nALTER EXTENSION timescaledb UPDATE TO 'TO_VERSION'"]
    B --> C["Create 'restored' database\npg_dump updated\npg_restore to restored"]
    C --> D["Create 'repair' database\n(if TEST_REPAIR=true)\nRun integrity checks"]
    D --> E["Compare outputs:\nbaseline vs updated\nbaseline vs restored"]
    E --> F{Outputs match?}
    F -->|Yes| G["Test passes"]
    F -->|No| H["Test fails\nShow diff"]
```

The test scripts execute identical SQL workloads against all databases:

```bash
# test_update_from_version.sh
run_sql_file test/sql/updates/setup.${TEST_VERSION}.sql baseline
run_sql_file test/sql/updates/post.${TEST_VERSION}.sql baseline > post.baseline.log
run_sql_file test/sql/updates/post.${TEST_VERSION}.sql updated > post.updated.log
run_sql_file test/sql/updates/post.${TEST_VERSION}.sql restored > post.restored.log

diff -u post.baseline.log post.updated.log
diff -u post.baseline.log post.restored.log
```

Any difference in output between baseline and updated/restored indicates an update bug.

Sources: [scripts/test_update_from_version.sh:73-140]()

### Test Workloads

The test workloads (`test/sql/updates/setup.v10.sql`, etc.) exercise all major features:

- Creating and configuring hypertables
- Inserting and querying data
- Creating continuous aggregates
- Enabling compression
- Adding policies
- Testing permission systems

After update, the `post.*.sql` scripts verify:
- Catalog consistency
- Data integrity
- Feature functionality
- View definitions
- Function behavior

Sources: [scripts/test_update_from_version.sh:15-16]()

## Background Worker Coordination

Background workers must be notified of extension updates to reload with the new version. TimescaleDB uses a shared memory message queue for coordination.

### Message Queue System

The `bgw_message_queue` in `src/loader/bgw_message_queue.c` implements a circular buffer in shared memory:

```c
typedef struct MessageQueue
{
    pid_t reader_pid;     // Scheduler launcher PID
    slock_t mutex;        // Protects reader_pid
    LWLock *lock;         // Protects queue operations
    uint8 read_upto;      // Next message to read
    uint8 num_elements;   // Current queue size
    BgwMessage buffer[BGW_MQ_MAX_MESSAGES];
} MessageQueue;
```

During updates, user backends send messages to the scheduler:

```c
bool ts_bgw_message_send_and_wait(BgwMessageType message_type, Oid db_oid)
{
    BgwMessage *message = bgw_message_create(message_type, db_oid);
    
    // Enqueue message and wait for acknowledgment
    send_result = queue_add(mq, message);
    if (send_result != MESSAGE_SENT)
        return false;
    
    // Wait for scheduler to acknowledge
    mq_res = ts_shm_mq_wait_for_attach(queue, ack_queue_handle);
    ...
}
```

The scheduler launcher receives messages and restarts affected workers with the new extension version.

Sources: [src/loader/bgw_message_queue.c:38-204](), [src/loader/bgw_message_queue.c:306-329]()

### Update Flow with Workers

```mermaid
flowchart TD
    A["User: ALTER EXTENSION timescaledb UPDATE"] --> B["Update SQL script executes"]
    B --> C["ts_bgw_message_send_and_wait\n(START message)"]
    C --> D["Message queued in shared memory"]
    D --> E["Scheduler launcher reads message"]
    E --> F["Scheduler stops all workers"]
    F --> G["Update script completes"]
    G --> H["Scheduler restarts workers\nwith new version"]
```

Sources: [src/loader/bgw_message_queue.c:306-329]()

## GUC Configuration Management

Some GUCs (Grand Unified Configuration parameters) are registered differently in the TSL module to avoid duplicate registration issues.

### TSL-Specific GUC Registration

Certain GUCs like `bloom1_column_prefix` are only registered in the TSL module after `ts_module_init()`:

```c
// tsl/src/init.c
Datum ts_module_init(PG_FUNCTION_ARGS)
{
    if (register_proc_exit)
    {
        bloom1_column_prefix = default_bloom1_column_prefix;
        DefineCustomStringVariable(
            MAKE_EXTOPTION("bloom1_column_prefix"),
            "bloom filter column prefix",
            "The prefix used for metadata columns...",
            (char **) &bloom1_column_prefix,
            default_bloom1_column_prefix,
            PGC_INTERNAL, 0, NULL, NULL, NULL);
    }
}
```

This prevents issues where parallel workers would attempt to re-register the same GUC when loading the TSL module.

Sources: [tsl/src/init.c:234-256](), [src/guc.c:1-300]()

## Best Practices for Extension Updates

When updating TimescaleDB in production environments:

1. Always back up your database before updating
2. Test updates in a staging environment first
3. Schedule updates during maintenance windows
4. Monitor the update process for errors
5. Verify functionality after updates complete

Sources: [CHANGELOG.md:3-6](), [sql/updates/README.md:1-10]()

## Update Path Compatibility

TimescaleDB maintains update paths from specific minimum versions based on PostgreSQL version:

| PostgreSQL Version | Minimum TimescaleDB Version |
|-------------------|----------------------------|
| PostgreSQL 15     | TimescaleDB 2.9+           |
| PostgreSQL 16     | TimescaleDB 2.13+          |
| PostgreSQL 17     | TimescaleDB 2.17+          |

Sources: [scripts/test_updates.sh:28-60](), [CHANGELOG.md:49-52](), [CHANGELOG.md:511-516]()

## Conclusion

The Extension Update System is a critical component of TimescaleDB that ensures reliable transitions between versions while preserving data integrity. By using a modular approach to generate update scripts and extensive testing, TimescaleDB provides a robust mechanism for evolving the extension over time.

---

