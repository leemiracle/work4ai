<!-- source: DeepWiki mcp.deepwiki.com · repo coderamp-labs/gitingest · page 3 Core Processing Pipeline · fetched 2026-11-19 -->

# Core Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/gitingest/entrypoint.py](src/gitingest/entrypoint.py)
- [src/gitingest/utils/ignore_patterns.py](src/gitingest/utils/ignore_patterns.py)

</details>



## Purpose and Scope

This document describes the core data processing pipeline that transforms user input into formatted output suitable for Large Language Models (LLMs). The pipeline consists of four main stages: query parsing, repository cloning, content ingestion, and output formatting.

For information about specific user interfaces that feed into this pipeline, see [User Interfaces](#2). For details about the web application that wraps this pipeline, see [Web Application Architecture](#4). For information about Git operations used by the pipeline, see [Git Operations](#6.1).

## Pipeline Overview

The core processing pipeline follows a linear flow from user input to formatted output, with each stage having specific responsibilities and well-defined interfaces.

### High-Level Pipeline Flow

```mermaid
graph LR
    INPUT["User Input"] --> PARSE["parse_query()"]
    PARSE --> CLONE["clone_repo()"]
    CLONE --> INGEST["ingest_query()"]
    INGEST --> FORMAT["format_node()"]
    FORMAT --> OUTPUT["Formatted Output"]
    
    PARSE --> QUERY["IngestionQuery"]
    QUERY --> INGEST
    
    CLONE --> LOCALPATH["Local Repository"]
    LOCALPATH --> INGEST
    
    INGEST --> FSNODE["FileSystemNode"]
    FSNODE --> FORMAT
```

Sources: [src/gitingest/query_parser.py:26-93](), [src/gitingest/ingestion.py:17-81]()

### Pipeline Components and Data Flow

```mermaid
graph TB
    subgraph "Input Processing"
        INPUT["source: str"]
        PATTERNS["include_patterns, ignore_patterns"]
        CONFIG["max_file_size, from_web, token"]
    end
    
    subgraph "Query Parser"
        PARSEQUERY["parse_query()"]
        PARSEREMOTE["_parse_remote_repo()"]
        PARSELOCAL["_parse_local_dir_path()"]
        PARSEPATTERNS["_parse_patterns()"]
    end
    
    subgraph "Data Structures"
        INGESTIONQUERY["IngestionQuery"]
        FSSTATS["FileSystemStats"]
        FSNODE["FileSystemNode"]
    end
    
    subgraph "Content Ingestion"
        INGESTQUERY["ingest_query()"]
        PROCESSNODE["_process_node()"]
        PROCESSFILE["_process_file()"]
        PROCESSSYM["_process_symlink()"]
    end
    
    subgraph "Pattern Matching"
        SHOULDINCLUDE["_should_include()"]
        SHOULDEXCLUDE["_should_exclude()"]
        PATHSPEC["PathSpec"]
    end
    
    INPUT --> PARSEQUERY
    PATTERNS --> PARSEQUERY
    CONFIG --> PARSEQUERY
    
    PARSEQUERY --> PARSEREMOTE
    PARSEQUERY --> PARSELOCAL
    PARSEQUERY --> PARSEPATTERNS
    
    PARSEREMOTE --> INGESTIONQUERY
    PARSELOCAL --> INGESTIONQUERY
    PARSEPATTERNS --> INGESTIONQUERY
    
    INGESTIONQUERY --> INGESTQUERY
    INGESTQUERY --> PROCESSNODE
    PROCESSNODE --> PROCESSFILE
    PROCESSNODE --> PROCESSSYM
    
    PROCESSNODE --> SHOULDINCLUDE
    PROCESSNODE --> SHOULDEXCLUDE
    SHOULDINCLUDE --> PATHSPEC
    SHOULDEXCLUDE --> PATHSPEC
    
    PROCESSNODE --> FSSTATS
    PROCESSFILE --> FSNODE
    PROCESSSYM --> FSNODE
```

Sources: [src/gitingest/query_parser.py:26-93](), [src/gitingest/ingestion.py:17-81](), [src/gitingest/utils/ingestion_utils.py:13-88]()

## Query Parsing Stage

The query parsing stage transforms raw user input into structured `IngestionQuery` objects through the `parse_query()` function.

### Query Parsing Components

| Component | Function | Input | Output |
|-----------|----------|-------|---------|
| `parse_query()` | Main entry point | `source: str`, patterns, config | `IngestionQuery` |
| `_parse_remote_repo()` | Remote repository parsing | URL or slug | `IngestionQuery` (remote) |
| `_parse_local_dir_path()` | Local path parsing | File path | `IngestionQuery` (local) |
| `_parse_patterns()` | Pattern validation | Pattern strings | `set[str]` |

Sources: [src/gitingest/query_parser.py:26-93](), [src/gitingest/query_parser.py:96-208](), [src/gitingest/query_parser.py:316-332](), [src/gitingest/query_parser.py:272-313]()

### Remote Repository Parsing Flow

```mermaid
graph TB
    SOURCE["source: str"] --> UNQUOTE["unquote()"]
    UNQUOTE --> URLPARSE["urlparse()"]
    
    URLPARSE --> HASSCHEME{"has scheme?"}
    HASSCHEME -->|Yes| VALIDATESCHEME["_validate_url_scheme()"]
    HASSCHEME -->|No| CHECKDOMAIN{"has domain?"}
    
    VALIDATESCHEME --> VALIDATEHOST["_validate_host()"]
    CHECKDOMAIN -->|Yes| VALIDATEHOST
    CHECKDOMAIN -->|No| TRYDOMAINS["try_domains_for_user_and_repo()"]
    
    TRYDOMAINS --> KNOWNHOSTS["KNOWN_GIT_HOSTS"]
    KNOWNHOSTS --> CHECKREPO["check_repo_exists()"]
    
    VALIDATEHOST --> GETUSERREPO["_get_user_and_repo_from_path()"]
    GETUSERREPO --> GENERATEID["uuid.uuid4()"]
    GENERATEID --> CREATEQUERY["IngestionQuery"]
    
    CREATEQUERY --> PARSEREMAINING["parse remaining URL parts"]
    PARSEREMAINING --> CONFIGBRANCH["_configure_branch_or_tag()"]
    CONFIGBRANCH --> FETCHREFS["fetch_remote_branches_or_tags()"]
```

Sources: [src/gitingest/query_parser.py:96-208](), [src/gitingest/query_parser.py:335-364](), [src/gitingest/query_parser.py:211-269]()

### Pattern Processing

The pattern processing system handles both include and ignore patterns using the `pathspec` library for gitignore-style pattern matching.

```mermaid
graph LR
    PATTERNS["include_patterns, ignore_patterns"] --> PARSEPATTERNS["_parse_patterns()"]
    PARSEPATTERNS --> SPLIT["re.split(',| ', p)"]
    SPLIT --> NORMALIZE["normalize paths"]
    NORMALIZE --> VALIDATE["_is_valid_pattern()"]
    VALIDATE --> PATTERNSET["set[str]"]
    
    PATTERNSET --> DEFAULTIGNORE["DEFAULT_IGNORE_PATTERNS"]
    DEFAULTIGNORE --> COMBINEPATTERNS["combine patterns"]
    COMBINEPATTERNS --> FINALPATTERNS["final pattern sets"]
```

Sources: [src/gitingest/query_parser.py:272-313](), [src/gitingest/query_parser.py:66-77]()

## Content Ingestion Stage

The content ingestion stage processes the file system using the `ingest_query()` function, which orchestrates recursive directory traversal and file processing.

### Ingestion Process Flow

```mermaid
graph TD
    INGESTQUERY["ingest_query()"] --> CHECKPATH["check path.exists()"]
    CHECKPATH --> PATHTYPE{"path type?"}
    
    PATHTYPE -->|File| CREATEFILENODE["FileSystemNode (FILE)"]
    PATHTYPE -->|Directory| CREATEDIRNODE["FileSystemNode (DIRECTORY)"]
    
    CREATEFILENODE --> FORMATNODE["format_node()"]
    CREATEDIRNODE --> PROCESSNODE["_process_node()"]
    
    PROCESSNODE --> LIMITCHECK["limit_exceeded()"]
    LIMITCHECK --> ITERDIR["path.iterdir()"]
    
    ITERDIR --> CHECKEXCLUDE["_should_exclude()"]
    CHECKEXCLUDE --> CHECKINCLUDE["_should_include()"]
    
    CHECKINCLUDE --> ITEMTYPE{"item type?"}
    ITEMTYPE -->|File| PROCESSFILE["_process_file()"]
    ITEMTYPE -->|Directory| PROCESSNODE
    ITEMTYPE -->|Symlink| PROCESSSYM["_process_symlink()"]
    
    PROCESSFILE --> UPDATESTATS["update FileSystemStats"]
    PROCESSSYM --> UPDATESTATS
    UPDATESTATS --> SORTCHILDREN["sort_children()"]
    
    SORTCHILDREN --> FORMATNODE
```

Sources: [src/gitingest/ingestion.py:17-81](), [src/gitingest/ingestion.py:84-138]()

### File Processing Components

| Component | Purpose | Limits Checked |
|-----------|---------|----------------|
| `_process_file()` | Process individual files | `MAX_FILES`, `MAX_TOTAL_SIZE_BYTES`, `max_file_size` |
| `_process_symlink()` | Process symbolic links | File count only |
| `limit_exceeded()` | Check traversal limits | `MAX_DIRECTORY_DEPTH`, `MAX_FILES`, `MAX_TOTAL_SIZE_BYTES` |

Sources: [src/gitingest/ingestion.py:170-213](), [src/gitingest/ingestion.py:141-168](), [src/gitingest/ingestion.py:215-246]()

### Pattern Matching System

The pattern matching system uses `PathSpec` with gitignore-style wildcards to determine file inclusion/exclusion.

```mermaid
graph LR
    PATH["file/directory path"] --> RELATIVEPATH["_relative_or_none()"]
    RELATIVEPATH --> PATHSPEC["PathSpec.from_lines()"]
    
    PATHSPEC --> SHOULDINCLUDE["_should_include()"]
    PATHSPEC --> SHOULDEXCLUDE["_should_exclude()"]
    
    SHOULDINCLUDE --> MATCHFILE["spec.match_file()"]
    SHOULDEXCLUDE --> MATCHFILE
    
    MATCHFILE --> INCLUDERESULT["include: bool"]
    MATCHFILE --> EXCLUDERESULT["exclude: bool"]
    
    INCLUDERESULT --> PROCESSNODE["_process_node()"]
    EXCLUDERESULT --> PROCESSNODE
```

Sources: [src/gitingest/utils/ingestion_utils.py:13-40](), [src/gitingest/utils/ingestion_utils.py:43-66]()

## File System Node Structure

The `FileSystemNode` class represents the hierarchical structure of processed files and directories.

### Node Type Hierarchy

```mermaid
graph TD
    FSNODE["FileSystemNode"] --> NODETYPE{"type"}
    
    NODETYPE --> FILETYPE["FileSystemNodeType.FILE"]
    NODETYPE --> DIRTYPE["FileSystemNodeType.DIRECTORY"]
    NODETYPE --> SYMTYPE["FileSystemNodeType.SYMLINK"]
    
    FILETYPE --> FILEPROPS["name, size, content, path_str"]
    DIRTYPE --> DIRPROPS["name, children[], file_count, dir_count"]
    SYMTYPE --> SYMPROPS["name, target, path_str"]
    
    DIRPROPS --> CHILDREN["children: list[FileSystemNode]"]
    CHILDREN --> SORTCHILDREN["sort_children()"]
```

Sources: [src/gitingest/ingestion.py:55-62](), [src/gitingest/ingestion.py:118-134]()

## Processing Statistics and Limits

The system tracks processing statistics through `FileSystemStats` and enforces configurable limits.

### Limit Enforcement

| Limit Type | Configuration | Check Function |
|------------|---------------|----------------|
| Directory Depth | `MAX_DIRECTORY_DEPTH` | `limit_exceeded()` |
| File Count | `MAX_FILES` | `limit_exceeded()` |
| Total Size | `MAX_TOTAL_SIZE_BYTES` | `limit_exceeded()` |
| Individual File Size | `max_file_size` | `_process_file()` |

Sources: [src/gitingest/ingestion.py:215-246](), [src/gitingest/ingestion.py:188-196]()

## Error Handling and Edge Cases

The pipeline includes comprehensive error handling for various edge cases:

### Query Parsing Errors

```mermaid
graph LR
    PARSEQUERY["parse_query()"] --> INVALIDPATTERN["InvalidPatternError"]
    PARSEQUERY --> VALUEERROR["ValueError (invalid repo)"]
    PARSEQUERY --> RUNTIMEERROR["RuntimeError (fetch failed)"]
    
    INVALIDPATTERN --> PATTERNVALIDATION["_is_valid_pattern()"]
    VALUEERROR --> TRYDOMAINS["try_domains_for_user_and_repo()"]
    RUNTIMEERROR --> FETCHREFS["fetch_remote_branches_or_tags()"]
```

Sources: [src/gitingest/query_parser.py:310-311](), [src/gitingest/query_parser.py:363-364](), [src/gitingest/query_parser.py:251-255]()

### Ingestion Errors

```mermaid
graph LR
    INGESTQUERY["ingest_query()"] --> PATHNOTFOUND["path not found"]
    INGESTQUERY --> NOTFILE["not a file"]
    INGESTQUERY --> NOCONTENT["no content"]
    
    PATHNOTFOUND --> VALUEERROR1["ValueError"]
    NOTFILE --> VALUEERROR2["ValueError"]
    NOCONTENT --> VALUEERROR3["ValueError"]
```

Sources: [src/gitingest/ingestion.py:43-45](), [src/gitingest/ingestion.py:49-51](), [src/gitingest/ingestion.py:64-66]()

The core processing pipeline provides a robust, configurable system for transforming user input into structured repository content suitable for LLM consumption, with comprehensive error handling and resource management throughout the process.

---

