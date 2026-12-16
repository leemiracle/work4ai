<!-- source: DeepWiki mcp.deepwiki.com · repo JoeanAmier/TikTokDownloader · page 7 Data Management · fetched 2026-11-17 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/interface/detail.py](src/interface/detail.py)
- [src/interface/detail_tiktok.py](src/interface/detail_tiktok.py)
- [src/interface/hot.py](src/interface/hot.py)
- [src/interface/info.py](src/interface/info.py)
- [src/interface/search.py](src/interface/search.py)
- [src/manager/cache.py](src/manager/cache.py)
- [src/storage/csv.py](src/storage/csv.py)
- [src/storage/sqlite.py](src/storage/sqlite.py)
- [src/storage/text.py](src/storage/text.py)
- [src/storage/xlsx.py](src/storage/xlsx.py)
- [src/tools/error.py](src/tools/error.py)

</details>



This page documents the data management systems in TikTokDownloader, covering data persistence, caching, deduplication, and file organization strategies. The system implements multi-layered storage with deduplication logic, atomic file operations, and automatic metadata synchronization.

For information about how data is extracted from TikTok APIs, see [Data Extraction](#5.3). For configuration settings related to data storage, see [Configuration System](#2.2). For download execution details, see [Content Downloading](#6).

## Overview of Data Management Architecture

The data management system handles four primary functions:

1. **Record Management** (`RecordManager` class) - Stores metadata in CSV, XLSX, or SQLite formats
2. **Download Deduplication** (`recorder` module) - Tracks downloaded content IDs to prevent duplicates
3. **Cache Synchronization** (`Cache` class) - Manages nickname/mark mappings and file renaming
4. **File Organization** (`Downloader` methods) - Implements folder structures and naming conventions

**Data Management System Architecture**

```mermaid
flowchart TD
    Downloader["Downloader"] -->|"is_downloaded(id_)"| RecorderModule["recorder module"]
    Downloader -->|"storage_folder()"| FolderCreation["Folder creation"]
    Downloader -->|"generate_detail_name()"| NameGeneration["File naming"]
    Downloader -->|"deal_folder_path()"| PathHandling["cache + actual paths"]
    PathHandling -->|"temp file"| TempFolder["cache.joinpath()"]
    PathHandling -->|"final file"| ActualFolder["root.joinpath()"]
    
    Downloader -->|"save_data()"| RecordManager["RecordManager"]
    RecordManager -->|"run()"| LoggerFactory["Logger factory"]
    
    subgraph StorageBackends["Storage Backends"]
        LoggerFactory -->|"csv"| CSVLogger["CSVLogger"]
        LoggerFactory -->|"xlsx"| XLSXLogger["XLSXLogger"]
        LoggerFactory -->|"sql"| SQLLogger["SQLLogger"]
    end
    
    subgraph DatabaseTables["SQLite Tables"]
        RecorderModule -->|"has_id()"| DownloadRecordsTable["download_records"]
        CacheClass["Cache"] -->|"has_cache()"| CacheDataTable["cache_data"]
        SQLLogger -->|"_save()"| MetadataTables["DetailData.db, etc."]
    end
    
    CacheClass -->|"update_cache()"| FileRenaming["File/folder rename"]
    Downloader -->|"recorder.update_id()"| RecorderModule
    Downloader -->|"cache.update_cache()"| CacheClass
```

**Sources**: [src/storage/manager.py:618-640](), [src/manager/cache.py:14-54]()

## Deduplication System

The deduplication system uses the `recorder` module to maintain a SQLite `download_records` table, preventing duplicate downloads.

**Download Recorder Flow**

```mermaid
flowchart LR
    Downloader["Downloader"] -->|"is_downloaded(id_)"| RecorderQuery["recorder.has_id(id_)"]
    RecorderQuery -->|"SQL query"| DownloadRecordsTable["download_records table"]
    DownloadRecordsTable -->|"bool"| DedupeDecision{"Already downloaded?"}
    
    DedupeDecision -->|"False"| ExecuteDownload["Download file"]
    DedupeDecision -->|"True"| SkipDownload["Skip, log message"]
    
    ExecuteDownload -->|"Success"| UpdateRecord["recorder.update_id(id_)"]
    UpdateRecord -->|"INSERT"| DownloadRecordsTable
    
    ExecuteDownload -->|"Failure"| DeleteRecord["recorder.delete_id(id_)"]
    DeleteRecord -->|"DELETE"| DownloadRecordsTable
```

### Deduplication Methods

The `Downloader` class implements three deduplication checks:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `is_downloaded(id_)` | Queries `download_records` table | `await recorder.has_id(id_)` |
| `is_exists(path)` | Checks filesystem for file | `path.is_file()` |
| `is_skip(id_, path)` | Combines both checks | `is_downloaded() or is_exists()` |

### Image Gallery Deduplication

Image galleries (`download_image` method) check each image but skip the entire gallery on first match:

```
for index, img in enumerate(item["downloads"], start=1):
    if await self.is_downloaded(id_):
        skipped.add(id_)
        break  # Stop processing remaining images
    elif self.is_exists(path):
        skipped.add(id_)
        continue  # Check next image
```

### Video Deduplication

Videos (`download_video` method) use the combined check:

```
if await self.is_skip(id_, path):
    skipped.add(id_)
    return
```

**Sources**: Referenced from `src/downloader/download.py` deduplication logic

## File Organization

The file organization system uses the `Downloader` class with `Parameter` configuration to control folder structures and naming.

### Folder Structure by Content Type

The `storage_folder()` method generates folders based on content type:

| Mode | Folder Template | Example |
|------|-----------------|---------|
| `post` | `UID{id_}_{name}_发布作品` | `UID123456_张三_发布作品` |
| `favorite` | `UID{id_}_{name}_喜欢作品` | `UID123456_张三_喜欢作品` |
| `mix` | `MID{id_}_{name}_合集作品` | `MID789_合集名_合集作品` |
| `collection` | `UID{id_}_{name}_收藏作品` | `UID123456_张三_收藏作品` |
| `collects` | `CID{id_}_{name}_收藏夹作品` | `CID999_收藏夹_收藏夹作品` |
| `detail` | `parameter.folder_name` | `Download` |

**Sources**: Referenced from `src/downloader/download.py` folder generation logic

### File Naming Process

**File Name Generation Flow**

```mermaid
flowchart LR
    ItemData["item: dict"] -->|"extract"| NameFormatFields["parameter.name_format"]
    NameFormatFields -->|"fields list"| ExtractValues["Extract field values"]
    ExtractValues -->|"join"| SplitChar["parameter.split"]
    SplitChar -->|"filter"| FilterName["cleaner.filter_name()"]
    FilterName -->|"truncate"| TruncateStr["beautify_string()"]
    TruncateStr -->|"return"| FinalFilename["filename string"]
```

The `generate_detail_name()` method:
1. Extracts fields specified in `parameter.name_format` (e.g., `["id", "desc", "create_time", "nickname"]`)
2. Joins values with `parameter.split` (default: `"_"`)
3. Filters invalid characters via `cleaner.filter_name()`
4. Truncates to maximum length via `beautify_string()`

**Sources**: Referenced from `src/downloader/download.py` naming logic

### Folder Mode Configuration

The `parameter.folder_mode` flag controls work organization:

- `folder_mode=False`: Files stored directly in root folder
- `folder_mode=True`: Each work gets a subfolder matching the filename

Implementation:
```
def create_detail_folder(root: Path, name: str, folder_mode=False) -> Path:
    return root.joinpath(name) if folder_mode else root
```

**Sources**: Referenced from `src/downloader/download.py` folder creation logic

### Two-Stage Download Process

**Atomic Download Flow**

```mermaid
sequenceDiagram
    participant D as "Downloader"
    participant T as "cache_folder"
    participant F as "actual_folder"
    
    D->>D: "deal_folder_path(root, name)"
    D->>T: "cache_path = cache.joinpath(name)"
    D->>F: "actual_path = root.joinpath(name)"
    
    D->>T: "Download file to cache_path"
    
    alt "Integrity check passes"
        D->>D: "save_file(cache_path, actual_path)"
        D->>F: "shutil.move(cache_path, actual_path)"
        D->>D: "recorder.update_id(id_)"
    else "Integrity check fails"
        D->>T: "cache_path.unlink()"
        D->>D: "recorder.delete_id(id_)"
    end
```

The two-stage process:
1. `deal_folder_path()` creates both cache and actual paths
2. Files download to temporary `cache` folder
3. Integrity verification occurs on cached file
4. `save_file()` moves file to actual location
5. `recorder.update_id()` marks download complete

**Sources**: Referenced from `src/downloader/download.py` download flow

## Record Management System

The `RecordManager` class defines metadata schemas and instantiates storage loggers based on the `storage_format` configuration parameter.

### Metadata Schemas

`RecordManager` defines schemas for eight data types stored in SQLite:

| Schema | Field Count | Database File | Primary Key |
|--------|-------------|---------------|-------------|
| `detail` | 30 | DetailData.db | `id` |
| `comment` | 17 | CommentData.db | `cid` |
| `user` | 26 | UserData.db | `sec_uid` |
| `mix` | 30 (reuses detail) | MixData.db | `id` |
| `search_general` | 30 (reuses detail) | SearchData.db | `id` |
| `search_user` | 12 | SearchData.db | `sec_uid` |
| `search_live` | 10 | SearchData.db | `web_rid` |
| `hot` | 8 | BoardData.db | `sentence_id` |

**Sources**: [src/storage/manager.py:20-609]()

### Detail Schema (30 Fields)

**DetailData.db Schema**

```mermaid
classDiagram
    class DetailSchema {
        +TEXT type
        +TEXT collection_time
        +TEXT uid
        +TEXT sec_uid
        +TEXT unique_id
        +TEXT id
        +TEXT desc
        +TEXT text_extra
        +TEXT duration
        +INTEGER height
        +INTEGER width
        +TEXT share_url
        +TEXT create_time
        +TEXT uri
        +TEXT nickname
        +INTEGER user_age
        +TEXT signature
        +TEXT downloads
        +TEXT music_author
        +TEXT music_title
        +TEXT music_url
        +TEXT static_cover
        +TEXT dynamic_cover
        +TEXT tag
        +INTEGER digg_count
        +INTEGER comment_count
        +INTEGER collect_count
        +INTEGER share_count
        +INTEGER play_count
        +TEXT extra
    }
```

The detail schema stores work metadata including author info, statistics, media URLs, and music data.

**Sources**: [src/storage/manager.py:20-173]()

### Comment Schema (17 Fields)

| Field | SQL Type | Description |
|-------|----------|-------------|
| `collection_time` | TEXT | Data collection timestamp |
| `cid` | TEXT | Comment ID (PRIMARY KEY) |
| `create_time` | TEXT | Comment creation timestamp |
| `uid` | TEXT | Commenter user ID |
| `sec_uid` | TEXT | Commenter secure user ID |
| `nickname` | TEXT | Commenter nickname |
| `signature` | TEXT | Commenter signature |
| `user_age` | INTEGER | Commenter age |
| `ip_label` | TEXT | IP geolocation label |
| `text` | TEXT | Comment text content |
| `sticker` | TEXT | Sticker/emoji URL |
| `image` | TEXT | Comment image URL |
| `digg_count` | INTEGER | Like count |
| `reply_comment_total` | INTEGER | Total reply count |
| `reply_id` | TEXT | Parent comment ID |
| `reply_to_reply_id` | TEXT | Target comment ID (nested replies) |

**Sources**: [src/storage/manager.py:174-257]()

### RecordManager Factory Pattern

**RecordManager.run() Workflow**

```mermaid
flowchart TD
    RunMethod["RecordManager.run()"] -->|"input"| InputParams["parameter, folder, type_, blank"]
    InputParams -->|"lookup"| LoggerParamsDict["LoggerParams[type_]"]
    LoggerParamsDict -->|"returns"| SchemaData["SimpleNamespace:<br/>db_name, title_line,<br/>title_type, field_keys"]
    
    InputParams -->|"check"| BlankCheck{"blank == True?"}
    BlankCheck -->|"Yes"| NoOpLogger["BaseTextLogger()"]
    BlankCheck -->|"No"| FormatCheck{"parameter.storage_format"}
    
    FormatCheck -->|"'csv'"| CSVLoggerCreate["CSVLogger()"]
    FormatCheck -->|"'xlsx'"| XLSXLoggerCreate["XLSXLogger()"]
    FormatCheck -->|"'sql'"| SQLLoggerCreate["SQLLogger()"]
    FormatCheck -->|"other"| NoOpLogger
    
    RunMethod -->|"return"| OutputTuple["(root: Path, params: SimpleNamespace, logger: BaseTextLogger)"]
```

The `run()` method returns a tuple containing:
- `root`: Storage root directory path
- `params`: Schema definition from `LoggerParams` dict
- `logger`: Instantiated logger instance

**Sources**: [src/storage/manager.py:618-640]()

## Storage Format Implementations

Three storage formats are implemented via a logger hierarchy inheriting from `BaseTextLogger`.

### Logger Class Hierarchy

**Storage Logger Class Structure**

```mermaid
classDiagram
    BaseTextLogger <|-- CSVLogger
    BaseTextLogger <|-- XLSXLogger
    BaseSQLLogger <|-- SQLLogger
    
    class BaseTextLogger {
        +field_keys: list
        +__aenter__() async
        +__aexit__() async
        +save(data) async
        +_save(data) async
        +_rename(root, type_, old, new_) classmethod
        +__rename_file(old_file, new_file) staticmethod
    }
    
    class CSVLogger {
        +file: TextIOWrapper
        +writer: csv.writer
        +path: Path
        +encode: str
        +__aenter__() async
        +__aexit__() async
        +title() async
        +_save(data) async
    }
    
    class XLSXLogger {
        +book: Workbook
        +sheet: Worksheet
        +path: Path
        +__aenter__() async
        +__aexit__() async
        +title()
        +_save(data) async
    }
    
    class BaseSQLLogger {
        +CHECK_SQL: str
        +UPDATE_SQL: str
        +SHEET_NAME: Pattern
    }
    
    class SQLLogger {
        +db: aiosqlite.Connection
        +cursor: aiosqlite.Cursor
        +name: tuple
        +path: Path
        +__aenter__() async
        +__aexit__() async
        +create() async
        +_save(data) async
        +update_sheet() async
    }
```

**Sources**: [src/storage/text.py:23-61](), [src/storage/csv.py:15-57](), [src/storage/xlsx.py:16-64](), [src/storage/sqlite.py:17-111]()

### CSVLogger Implementation

`CSVLogger` writes CSV files with platform-specific encoding for Excel compatibility.

**Encoding Selection**
- Windows: `UTF-8-SIG` (BOM for Excel)
- Unix/Mac: `UTF-8`

```
encode = "UTF-8-SIG" if system() == "Windows" else "UTF-8"
```

**Implementation Details**
- Opens file in append mode: `self.path.open("a", encoding=self.encode, newline="")`
- Uses Python `csv.writer` module
- Checks file size to write header: `if getsize(self.path) == 0`
- `_save()` method calls `self.writer.writerow(data)`

**Sources**: [src/storage/csv.py:15-57]()

### XLSXLogger Implementation

`XLSXLogger` uses `openpyxl` library for Excel workbook management.

**XLSXLogger Lifecycle**

```mermaid
flowchart LR
    AEnter["__aenter__()"] -->|"check"| PathExists{"path.exists()?"}
    PathExists -->|"Yes"| LoadWorkbook["openpyxl.load_workbook()"]
    PathExists -->|"No"| CreateWorkbook["openpyxl.Workbook()"]
    
    LoadWorkbook -->|"get"| ActiveSheet["book.active"]
    CreateWorkbook -->|"get"| ActiveSheet
    ActiveSheet -->|"check A1"| TitleCheck{"A1.value exists?"}
    TitleCheck -->|"No"| WriteTitle["Write title_line to row 1"]
    
    SaveMethod["_save(data)"] -->|"call"| AppendRow["sheet.append(data)"]
    
    AExit["__aexit__()"] -->|"call"| SaveWorkbook["book.save(path)"]
    SaveWorkbook -->|"call"| CloseWorkbook["book.close()"]
```

**Error Handling**

`_save()` catches `IllegalCharacterError` from `openpyxl` when data contains invalid XML characters:
```
except IllegalCharacterError as e:
    self.console.warning("数据包含非法字符，保存数据失败：{error}")
```

**Sources**: [src/storage/xlsx.py:16-64]()

### SQLLogger Implementation

`SQLLogger` manages SQLite tables with `aiosqlite` for async operations.

**Table Creation**

The `create()` method generates CREATE TABLE SQL from schema:
```
CREATE TABLE IF NOT EXISTS {self.name} (
    {', '.join(f'{column} {type}' for column, type in zip(title_line, title_type))}
);
```

**Data Insertion**

`_save()` uses `REPLACE INTO` for upsert behavior:
```
insert_sql = f"REPLACE INTO {self.name} ({', '.join(title_line)}) VALUES ({', '.join(['?' for _ in title_line])});"
await self.cursor.execute(insert_sql, data)
await self.db.commit()
```

**Table Renaming**

`update_sheet()` handles renaming tables when `mark` changes:
1. Parses `self.name` tuple: `(old_sheet, new_sheet)`
2. Checks if old table exists: `SELECT count(*) FROM sqlite_master WHERE type='table' AND name=?`
3. Executes rename: `ALTER TABLE {old_sheet} RENAME TO {new_sheet}`
4. Sanitizes names via `SHEET_NAME` regex pattern

**Sources**: [src/storage/sqlite.py:17-111]()

### Storage Format Selection

`RecordManager` uses `DataLogger` dict to map format strings:

```python
DataLogger = {
    "csv": CSVLogger,
    "xlsx": XLSXLogger,
    "sql": SQLLogger,
}
```

When `blank=True`, returns `BaseTextLogger` (no-op logger that skips writing).

**Sources**: [src/storage/manager.py:611-616]()

### Type Conversion Decorator

`@convert_to_string` in `BaseTextLogger` normalizes data types for text-based formats:

```python
def convert_to_string(function):
    async def _convert_to_string(self, data, *args, **kwargs):
        for index, value in enumerate(data):
            if isinstance(value, (int, float)):
                data[index] = str(value)
            elif isinstance(value, list):
                data[index] = " ".join(value)
        return await function(self, data, *args, **kwargs)
    return _convert_to_string
```

Conversions:
- `int`/`float` → `str`
- `list` → space-separated `str`
- Other types unchanged

**Sources**: [src/storage/text.py:11-20]()

## Caching System

The `Cache` class manages nickname/mark mappings in the `cache_data` SQLite table, renaming files and folders when metadata changes.

### Cache Database Schema

The `cache_data` table in `TikTokDownloader.db`:

| Column | SQL Type | Purpose |
|--------|----------|---------|
| `id` | TEXT PRIMARY KEY | Content ID (user_id, mix_id, collect_id) |
| `name` | TEXT | Creator nickname or collection name |
| `mark` | TEXT | User-defined mark or fallback name |

**Sources**: Referenced from database schema in `src/manager/database.py`

### Cache Operations Flow

**Cache Update Process**

```mermaid
flowchart TD
    UpdateCache["update_cache()"] -->|"call"| HasCache["has_cache(id_)"]
    HasCache -->|"query"| Database["database.read_mapping_data()"]
    Database -->|"returns"| CacheDict["dict or None"]
    
    CacheDict -->|"if exists"| CheckFile["__check_file()"]
    CheckFile -->|"mark changed"| RenameFolder["__rename_folder()"]
    RenameFolder -->|"Path.rename()"| NewFolderPath["UID{id_}_{new_mark}_suffix"]
    
    CheckFile -->|"mark changed<br/>and self.mark"| ScanFiles1["__scan_file(key='mark')"]
    CheckFile -->|"name changed<br/>and self.name"| ScanFiles2["__scan_file(key='name')"]
    
    ScanFiles1 -->|"solo_mode"| RenameWorksFolder["__rename_works_folder()"]
    ScanFiles1 -->|"all modes"| BatchRename["__batch_rename()"]
    ScanFiles2 -->|"all modes"| BatchRename
    
    BatchRename -->|"call"| RenameFile["__rename_file()"]
    RenameFile -->|"str.replace()"| NewFilename["old_name.replace(old, new)"]
    
    UpdateCache -->|"always"| UpdateDB["database.update_mapping_data()"]
```

**Sources**: [src/manager/cache.py:29-98]()

### Cache Initialization

The `Cache` class constructor accepts flags controlling rename behavior:

```
def __init__(self, parameter, database, mark: bool, name: bool):
    self.mark = mark
    self.name = name
```

Configuration:
- `mark=True`: Rename when `mark` field changes
- `name=True`: Rename when `name` field changes
- Both `False`: Only update database, skip file operations

**Sources**: [src/manager/cache.py:14-27]()

### Rename Operations

The cache system performs three levels of renaming:

**1. Root Folder Rename** (`__rename_folder()`)

Changes root folder when `mark` changes:
```
Old: UID123456_旧备注_发布作品
New: UID123456_新备注_发布作品
```
Implementation: `old_folder.rename(new_folder)`

**2. Works Folder Rename** (`__rename_works_folder()`)

When `folder_mode=True`, renames individual work subfolders:
```
Old: UID123456_新备注_发布作品/7123456_旧昵称_2024-01-01
New: UID123456_新备注_发布作品/7123456_新昵称_2024-01-01
```
Triggered by `__scan_file()` in `solo_mode`

**3. File Rename** (`__rename_file()`)

Updates filenames containing old name/mark:
```
Old: 7123456_作品描述_2024-01-01_旧昵称.mp4
New: 7123456_作品描述_2024-01-01_新昵称.mp4
```
Uses `str.replace()`: `old_file.name.replace(keywords, new_value, 1)`

**Sources**: [src/manager/cache.py:100-211]()

### Retry Mechanism

Rename operations use `@Retry.retry_limited` decorator to handle transient errors:

```
@Retry.retry_limited
def __rename(self, old_: Path, new_: Path, type_="文件") -> bool:
    try:
        old_.rename(new_)
        return True
    except PermissionError:
        return False  # Retry
    except FileExistsError:
        return False  # Skip
    except OSError:
        return True   # Do not retry
```

**Exception Handling**
- `PermissionError`: File locked, return `False` to trigger retry
- `FileExistsError`: Duplicate name exists, return `False` to skip
- `OSError`: Unexpected error, return `True` to stop retrying

**Sources**: [src/manager/cache.py:213-243]()


## Error Handling

TikTokDownloader includes specialized error handling for data management operations:

- `TikTokDownloaderError` - Base exception class for all project errors
- `CacheError` - Specific exception for cache-related issues

The caching system includes retry mechanisms for operations that might fail due to temporary issues like file locks:

- `PrivateRetry.retry_limited` decorator for operations with limited retries
- `PrivateRetry.retry_infinite` decorator for operations that should keep retrying indefinitely

Sources: [src/tools/error.py:4-22](), [src/manager/cache.py:213-243](), [src/storage/text.py:53-61]()

## Integration with Core System

The data management system integrates closely with the TikTok core system, providing both storage and retrieval capabilities for downloaded content metadata.

```mermaid
flowchart TD
    Parameter[Parameter Class] -->|Configures| RecordManager[RecordManager]
    Parameter -->|Configures| Cache[Cache System]
    
    TikTok[TikTok Core] -->|Initializes| RecordManager
    TikTok -->|Initializes| Cache
    
    RecordManager -->|Creates| CSVLogger
    RecordManager -->|Creates| XLSXLogger
    RecordManager -->|Creates| SQLLogger
    
    TikTok -->|Saves Detail Data| LoggerDetail[Detail Logger]
    TikTok -->|Saves Comment Data| LoggerComment[Comment Logger]
    TikTok -->|Saves User Data| LoggerUser[User Logger]
    
    LoggerDetail -->|Writes| StorageSystem[(Storage System)]
    LoggerComment -->|Writes| StorageSystem
    LoggerUser -->|Writes| StorageSystem
    
    TikTok -->|Checks/Updates| Cache
    Cache -->|Manages| FileSystem[(File System)]
    Cache -->|Queries/Updates| Database[(Database)]
```

Sources: [src/storage/manager.py:615-630](), [src/manager/cache.py:14-29]()

This comprehensive data management system ensures that TikTokDownloader can efficiently store, track, and update metadata for all downloaded content, providing users with reliable record-keeping and preventing duplicate downloads.

---

