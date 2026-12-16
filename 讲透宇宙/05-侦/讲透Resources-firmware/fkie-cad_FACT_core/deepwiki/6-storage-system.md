<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/FACT_core · page 6 Storage System · fetched 2026-11-16 -->

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/storage/db_interface_common.py](src/storage/db_interface_common.py)
- [src/storage/db_interface_frontend.py](src/storage/db_interface_frontend.py)
- [src/storage/query_conversion.py](src/storage/query_conversion.py)
- [src/test/integration/storage/helper.py](src/test/integration/storage/helper.py)
- [src/test/integration/storage/test_db_interface_common.py](src/test/integration/storage/test_db_interface_common.py)
- [src/test/integration/storage/test_db_interface_frontend.py](src/test/integration/storage/test_db_interface_frontend.py)
- [src/test/integration/storage/test_db_interface_stats.py](src/test/integration/storage/test_db_interface_stats.py)

</details>



The Storage System provides persistent storage for firmware objects, extracted files, analysis results, and metadata in FACT. It manages both structured data (PostgreSQL database) and binary file storage (filesystem). The system handles relationships between firmware and their contained files, virtual file paths, analysis plugin results, and statistics.

For information about the analysis pipeline that writes to storage, see [Backend Analysis System](#5). For details about how the web interface queries storage, see [Web Interface](#4).

## Overview

The Storage System consists of two primary components:

1. **Database Storage (PostgreSQL)**: Stores structured metadata, analysis results, and relationships
2. **Binary File Storage (Filesystem)**: Stores actual firmware and file binaries via `FSOrganizer`

All database access is mediated through specialized interface classes that provide read-only or read-write access depending on the component's role. The system uses SQLAlchemy ORM for database operations and supports complex queries through a MongoDB-style query conversion system.

**Sources**: [src/storage/db_interface_common.py:1-396](), [src/storage/db_interface_frontend.py:1-492]()

## Storage Architecture

```mermaid
graph TB
    subgraph "Backend Services"
        UnpackSched["UnpackingScheduler"]
        AnalysisSched["AnalysisScheduler"]
        BackendDB["BackendDbInterface<br/>(write operations)"]
        FSOrg["FSOrganizer<br/>(file storage)"]
    end
    
    subgraph "Frontend Services"
        WebRoutes["Web Route Components"]
        RestAPI["REST API"]
        FrontendDB["FrontEndDbInterface<br/>(read-only)"]
    end
    
    subgraph "Common Layer"
        CommonDB["DbInterfaceCommon<br/>(shared operations)"]
        ReadOnlyDB["ReadOnlyDbInterface<br/>(base class)"]
    end
    
    subgraph "Storage Layer"
        PostgreSQL[("PostgreSQL Database")]
        FileSystem[("Filesystem<br/>firmware_file_storage/<br/>docker_mount/")]
    end
    
    subgraph "Database Tables"
        FirmwareEntry["FirmwareEntry<br/>(vendor, device_name, version)"]
        FileObjectEntry["FileObjectEntry<br/>(uid, file_name, size)"]
        AnalysisEntry["AnalysisEntry<br/>(plugin, result, summary)"]
        VirtualFilePath["VirtualFilePath<br/>(parent_uid, file_path)"]
        StatsEntry["StatsEntry<br/>(aggregated statistics)"]
    end
    
    BackendDB --> CommonDB
    FrontendDB --> CommonDB
    CommonDB --> ReadOnlyDB
    
    UnpackSched --> BackendDB
    UnpackSched --> FSOrg
    AnalysisSched --> BackendDB
    WebRoutes --> FrontendDB
    RestAPI --> FrontendDB
    
    BackendDB --> PostgreSQL
    FrontendDB --> PostgreSQL
    FSOrg --> FileSystem
    
    PostgreSQL --> FirmwareEntry
    PostgreSQL --> FileObjectEntry
    PostgreSQL --> AnalysisEntry
    PostgreSQL --> VirtualFilePath
    PostgreSQL --> StatsEntry
    
    FileObjectEntry -.is_firmware flag.-> FirmwareEntry
    FileObjectEntry -.included_files_table.-> FileObjectEntry
    AnalysisEntry -.uid foreign key.-> FileObjectEntry
    VirtualFilePath -.file_uid foreign key.-> FileObjectEntry
```

The architecture enforces separation of concerns: backend components use `BackendDbInterface` for write operations, while frontend components use `FrontEndDbInterface` for optimized read-only queries. All interfaces inherit from `DbInterfaceCommon`, which provides shared functionality like object retrieval, virtual file path resolution, and summary aggregation.

**Sources**: [src/storage/db_interface_frontend.py:45-492](), [src/storage/db_interface_common.py:41-396](), [src/storage/schema.py]() (referenced in imports)

## Database Interface Hierarchy

The database interfaces form a hierarchy where each level adds functionality:

| Interface Class | Access Mode | Primary Users | Key Responsibilities |
|----------------|-------------|---------------|---------------------|
| `ReadOnlyDbInterface` | Read-only | Base class | Session management, connection pooling |
| `DbInterfaceCommon` | Read-only | All components | Object retrieval, VFP queries, summaries, tag collection |
| `FrontEndDbInterface` | Read-only | Web interface, REST API | Search, HIDs, file trees, statistics queries, browse operations |
| `BackendDbInterface` | Read-write | Backend schedulers | Insert/update objects, analysis results, firmware uploads |
| `StatsUpdateDbInterface` | Read-write | Stats updater | Aggregate statistics, count operations, distribution calculations |
| `ComparisonDbInterface` | Read-write | Comparison system | Store/retrieve comparison results |
| `AdminDbInterface` | Read-write | Admin operations | Delete firmware, remove objects |

**Sources**: [src/storage/db_interface_common.py:41-42](), [src/storage/db_interface_frontend.py:45]()

## Core Data Models

### Primary Entities

The storage system manages four primary entity types represented as database tables:

**FirmwareEntry**
- Represents uploaded firmware images
- Fields: `vendor`, `device_name`, `device_class`, `version`, `device_part`, `release_date`, `firmware_tags`, `submission_date`
- Inherits from `FileObjectEntry` (firmware is a special type of file object with `is_firmware=True`)

**FileObjectEntry**
- Represents any file in the system (firmware or extracted files)
- Fields: `uid` (primary key, SHA256 hash), `file_name`, `size`, `depth`, `comments`
- Relationships: `included_files` (files contained within), `root_firmware` (parent firmware objects), `analysis_entries`

**AnalysisEntry**
- Stores results from analysis plugins
- Fields: `uid` (foreign key to FileObjectEntry), `plugin` (plugin name), `result` (JSONB), `summary` (array), `tags` (JSONB), `plugin_version`, `analysis_date`, `system_version`
- Composite primary key: (`uid`, `plugin`)

**VirtualFilePath**
- Maps file locations within parent containers
- Fields: `file_uid` (the file's UID), `parent_uid` (container's UID), `file_path` (path string like "/bin/busybox")
- A file can have multiple VFPs if it appears in multiple containers or at multiple paths

**Sources**: [src/storage/schema.py]() (referenced), [src/storage/db_interface_common.py:67-95](), [src/storage/db_interface_frontend.py:197-208]()

### Relationships

```mermaid
erDiagram
    FirmwareEntry ||--o{ FileObjectEntry : "is_a (is_firmware flag)"
    FirmwareEntry ||--o{ FileObjectEntry : "fw_files_table (contains)"
    FileObjectEntry ||--o{ FileObjectEntry : "included_files_table (parent-child)"
    FileObjectEntry ||--o{ AnalysisEntry : "has analysis results"
    FileObjectEntry ||--o{ VirtualFilePath : "has virtual paths"
    
    FirmwareEntry {
        string uid PK
        string vendor
        string device_name
        string version
        string device_class
        date release_date
        array firmware_tags
    }
    
    FileObjectEntry {
        string uid PK
        string file_name
        int size
        int depth
        bool is_firmware
        jsonb comments
    }
    
    AnalysisEntry {
        string uid PK,FK
        string plugin PK
        jsonb result
        array summary
        jsonb tags
        string plugin_version
    }
    
    VirtualFilePath {
        string file_uid FK
        string parent_uid FK
        string file_path
    }
```

The `fw_files_table` association table tracks all files recursively contained in a firmware (flattened hierarchy), while `included_files_table` maintains the direct parent-child relationships. Virtual file paths allow a file to exist at multiple locations or in multiple parent containers.

**Sources**: [src/storage/schema.py]() (referenced in imports), [src/test/integration/storage/test_db_interface_common.py:83-92]()

## Database Operations

### Common Operations

The `DbInterfaceCommon` class provides fundamental operations used by all components:

```mermaid
graph LR
    subgraph "Object Retrieval"
        exists["exists(uid)"]
        get_object["get_object(uid)"]
        get_firmware["get_firmware(uid)"]
        get_file_object["get_file_object(uid)"]
    end
    
    subgraph "Relationship Queries"
        get_all_files_in_fw["get_all_files_in_fw(fw_uid)"]
        get_parent_fw["get_parent_fw(uid)"]
        get_objects_by_uid_list["get_objects_by_uid_list(uid_list)"]
    end
    
    subgraph "Virtual File Paths"
        get_vfps["get_vfps(uid, parent_uid, root_uid)"]
        get_vfps_for_uid_list["get_vfps_for_uid_list(uid_list)"]
        get_file_tree_path["get_file_tree_path(uid, root_uid)"]
    end
    
    subgraph "Analysis & Summary"
        get_analysis["get_analysis(uid, plugin)"]
        get_summary["get_summary(fo, plugin)"]
        get_complete_object["get_complete_object_including_all_summaries(uid)"]
    end
```

**Key Methods**:
- `exists(uid)`: Check if object exists in database
- `get_object(uid)`: Retrieve firmware or file object by UID
- `get_all_files_in_fw(fw_uid)`: Get all files recursively contained in firmware
- `get_vfps(uid, parent_uid, root_uid)`: Get virtual file paths with optional filtering
- `get_summary(fo, plugin)`: Aggregate summary data from file and all included files

**Sources**: [src/storage/db_interface_common.py:42-396](), [src/test/integration/storage/test_db_interface_common.py:17-365]()

### Frontend-Specific Operations

The `FrontEndDbInterface` extends common operations with UI-focused queries:

| Operation | Purpose | Key Features |
|-----------|---------|--------------|
| `get_hid(uid, root_uid)` | Generate human-readable identifier | Converts UIDs to paths or firmware names |
| `get_data_for_nice_list(uid_list, root_uid)` | Prepare file list for display | Includes size, mime-type, virtual paths with HIDs |
| `generic_search(search_dict, ...)` | MongoDB-style search | Supports regex, ranges, nested JSON queries |
| `generate_file_tree_level(uid, root_uid, parent_uid)` | Build file tree nodes | Creates hierarchical view with virtual folders |
| `get_file_tree_data(uid_list, parent_uid)` | Bulk fetch tree data | Optimized query for file tree rendering |
| `find_missing_analyses()` | Detect incomplete analysis | Finds files lacking parent firmware's plugins |
| `find_failed_analyses()` | Detect analysis failures | Lists files with `failed` key in results |

**Sources**: [src/storage/db_interface_frontend.py:46-492](), [src/test/integration/storage/test_db_interface_frontend.py:1-661]()

## Human-Readable Identifiers (HIDs)

FACT uses UIDs (SHA256 hashes) internally but displays human-readable identifiers (HIDs) to users:

**Firmware HID Format**: `{vendor} {device_name} -{device_part} {version} ({device_class})`
- Example: `"test_vendor test_router - 0.1 (Router)"`

**File Object HID Format**: Virtual file path from root firmware
- Example: `"test_vendor test_router - 0.1 (Router) | /bin/busybox"`

The `get_hid()` method generates HIDs dynamically, and `get_hid_dict()` efficiently generates HIDs for multiple UIDs in batch.

**Sources**: [src/storage/db_interface_frontend.py:53-75](), [src/test/integration/storage/test_db_interface_frontend.py:43-76]()

## Query System

The storage system supports MongoDB-style queries that are converted to SQL:

### Supported Query Operators

| Operator | Description | Example |
|----------|-------------|---------|
| Direct match | Exact value | `{'vendor': 'Cisco'}` |
| `$regex` | Regular expression | `{'file_name': {'$regex': '.*\\.elf'}}` |
| `$like` | Case-insensitive substring | `{'file_name': {'$like': 'kernel'}}` |
| `$lt`, `$gt` | Comparison | `{'size': {'$lt': 1000000}}` |
| `$in` | Value in list | `{'vendor': {'$in': ['Cisco', 'Netgear']}}` |
| `$ne` | Not equal | `{'device_class': {'$ne': 'Router'}}` |
| `$contains` | Array/dict contains | `{'firmware_tags': {'$contains': 'vulnerable'}}` |
| `$overlap` | Array overlap | `{'tags': {'$overlap': ['tag1', 'tag2']}}` |
| `$or` | Logical OR | `{'$or': {'vendor': 'Cisco', 'size': {'$lt': 1000}}}` |

### Nested Analysis Queries

Analysis results are stored as JSONB and support nested queries:

```python
# Query for specific analysis result value
{'processed_analysis.file_type.mime': 'application/x-executable'}

# Query nested structures
{'processed_analysis.crypto_material.keys.private': True}

# Query arrays in results
{'processed_analysis.software_components.summary': {'$contains': 'OpenSSL'}}
```

The query conversion system in `query_conversion.py` translates these MongoDB-style queries into SQLAlchemy query objects with appropriate joins and filters.

**Sources**: [src/storage/query_conversion.py:1-189](), [src/test/integration/storage/test_db_interface_frontend.py:121-358]()

## Search Caching

Binary search results (YARA scans) are cached in the `SearchCacheEntry` table to avoid re-running expensive searches:

- `uid` (primary key): Unique identifier for cached query
- `query`: Original search query string
- `yara_rule`: YARA rule that was executed
- `match_data`: JSONB containing match locations and details

The frontend can retrieve cached queries with `get_query_from_cache(query_id)` and browse all cached queries with `search_query_cache(offset, limit)`.

**Sources**: [src/storage/db_interface_frontend.py:379-401](), [src/test/integration/storage/test_db_interface_frontend.py:582-613]()

## Statistics Storage

The `StatsEntry` table stores pre-computed aggregate statistics:

- `name` (primary key): Statistic identifier (e.g., "file_type_distribution")
- `data` (JSONB): Statistic data structure

The `StatsUpdateDbInterface` provides methods to compute and store statistics:
- `get_count()`: Count firmware or file objects with optional filters
- `get_sum()`: Sum numeric fields (e.g., total storage size)
- `get_avg()`: Calculate averages
- `count_distinct_values()`: Count occurrences of distinct values
- `count_distinct_in_analysis()`: Count distinct values in analysis results
- `count_values_in_summary()`: Aggregate summary data across objects

**Sources**: [src/storage/db_interface_stats.py]() (referenced), [src/test/integration/storage/test_db_interface_stats.py:1-361]()

## File Storage System

Binary files are stored on the filesystem by `FSOrganizer` in two directories:

1. **`firmware_file_storage/`**: Permanent storage for all firmware and extracted files
   - Organized by first 2 characters of UID (e.g., `ab/abcd1234...`)
   
2. **`docker_mount/`**: Temporary storage for files being processed by Docker-based unpacking
   - Files are moved to permanent storage after unpacking completes

The `FSOrganizer` handles file storage operations, path generation, and cleanup. Binary files are referenced by their UID in the database but stored as physical files for efficient access by analysis plugins.

For detailed information, see [File Storage](#6.5).

**Sources**: Referenced from architecture context, detailed in subsection 6.5

## Related Subsections

This overview introduces the storage system's architecture and main components. For detailed information, see:

- [Database Schema](#6.1) - Detailed table structures and relationships
- [Database Interfaces](#6.2) - Complete interface documentation
- [Query System](#6.3) - Query conversion and search implementation
- [Virtual File Paths](#6.4) - VFP structure and file tree generation
- [File Storage](#6.5) - FSOrganizer and binary file management

---

