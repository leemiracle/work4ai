<!-- source: DeepWiki mcp.deepwiki.com · repo coderamp-labs/gitingest · page 2 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/gitingest/__init__.py](src/gitingest/__init__.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This document provides an overview of the different ways users can interact with the gitingest system to ingest Git repositories and local directories. It covers the four primary user interfaces and how they converge on the core processing pipeline.

For detailed documentation of each interface, see [CLI](#2.1), [Web Interface](#2.2), [Browser Extensions](#2.3), and [Python Package API](#2.4). For information about the underlying processing pipeline that all interfaces use, see [Core Processing Pipeline](#3).

## Interface Architecture Overview

The gitingest system provides four distinct user interfaces that all converge on the same core processing engine through the `entrypoint.py` module:

### Interface Types and Entry Points

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["gitingest command<br/>Click CLI"]
        WEB["Web Interface<br/>FastAPI Server"]
        EXT["Browser Extensions<br/>Chrome/Firefox/Edge"]
        PY["Python Package<br/>ingest() / ingest_async()"]
    end
    
    subgraph "Core Entry Points"
        MAIN["__main__.py<br/>CLI entry point"]
        SERVER["server/main.py<br/>FastAPI app"]
        ASYNC["entrypoint.ingest_async()"]
        SYNC["entrypoint.ingest()"]
    end
    
    subgraph "Processing Pipeline"
        PARSE["query_parser.parse_query()"]
        CLONE["clone.clone_repo()"]
        INGEST["ingestion.ingest_query()"]
    end
    
    CLI --> MAIN
    WEB --> SERVER
    EXT --> SERVER
    PY --> ASYNC
    PY --> SYNC
    
    MAIN --> ASYNC
    SERVER --> ASYNC
    SYNC --> ASYNC
    
    ASYNC --> PARSE
    PARSE --> CLONE
    CLONE --> INGEST
```

**Sources:** [README.md:101-142](), [README.md:144-194](), [README.md:89-99](), [src/gitingest/entrypoint.py:21-98]()

### Interface Comparison

| Interface | Entry Point | Authentication | Output Format | Use Case |
|-----------|-------------|----------------|---------------|----------|
| CLI | `gitingest` command | `--token` or `GITHUB_TOKEN` | File or stdout | Automation, scripting |
| Web | `https://gitingest.com` | GitHub login | HTML page | Manual exploration |
| Browser Extension | URL replacement | GitHub cookies | Redirect to web | Quick access |
| Python Package | `ingest()` / `ingest_async()` | `token` parameter | Tuple return | Programmatic use |

**Sources:** [README.md:116-142](), [README.md:159-172](), [README.md:89-99]()

## Core Processing Integration

All interfaces ultimately call the same processing functions through a common pathway:

### Processing Flow Through Interfaces

```mermaid
graph LR
    subgraph "Interface Layer"
        CLI_MAIN["__main__.py<br/>main()"]
        WEB_API["server/main.py<br/>/api/ingest"]
        PY_SYNC["entrypoint.ingest()"]
        PY_ASYNC["entrypoint.ingest_async()"]
    end
    
    subgraph "Parameter Processing"
        RESOLVE["resolve_token()"]
        PARSE_QUERY["parse_query()"]
        APPLY_IGNORE["_apply_gitignores()"]
        CLONE_CTX["_clone_repo_if_remote()"]
    end
    
    subgraph "Core Processing"
        INGEST_QUERY["ingest_query()"]
        WRITE_OUTPUT["_write_output()"]
    end
    
    CLI_MAIN --> PY_ASYNC
    WEB_API --> PY_ASYNC
    PY_SYNC --> PY_ASYNC
    
    PY_ASYNC --> RESOLVE
    PY_ASYNC --> PARSE_QUERY
    PY_ASYNC --> APPLY_IGNORE
    PY_ASYNC --> CLONE_CTX
    
    CLONE_CTX --> INGEST_QUERY
    INGEST_QUERY --> WRITE_OUTPUT
```

**Sources:** [src/gitingest/entrypoint.py:21-98](), [src/gitingest/entrypoint.py:100-171](), [src/gitingest/entrypoint.py:174-209]()

## Common Parameters and Options

All interfaces support the same core set of parameters, with interface-specific variations in how they're specified:

### Shared Parameters

| Parameter | CLI Flag | Python Argument | Web Form | Description |
|-----------|----------|-----------------|----------|-------------|
| Source | Positional | `source` | URL input | Repository URL or local path |
| Max File Size | `--max-file-size` | `max_file_size` | Not exposed | Maximum file size for ingestion |
| Include Patterns | `--include` | `include_patterns` | Not exposed | Files to include |
| Exclude Patterns | `--exclude` | `exclude_patterns` | Not exposed | Files to exclude |
| Branch | `--branch` | `branch` | URL fragment | Git branch to use |
| Tag | `--tag` | `tag` | URL fragment | Git tag to use |
| Include Gitignored | `--include-gitignored` | `include_gitignored` | Checkbox | Include .gitignore files |
| Include Submodules | `--include-submodules` | `include_submodules` | Checkbox | Include Git submodules |
| Token | `--token` | `token` | GitHub OAuth | Authentication token |
| Output | `--output` | `output` | Not applicable | Output destination |

**Sources:** [src/gitingest/entrypoint.py:21-74](), [src/gitingest/entrypoint.py:100-153]()

## Authentication Handling

All interfaces use the same authentication resolution mechanism through the `resolve_token()` function:

### Token Resolution Priority

```mermaid
graph TD
    START["Interface receives request"]
    PARAM["Check explicit token parameter"]
    ENV["Check GITHUB_TOKEN environment variable"]
    NONE["Proceed without token"]
    
    START --> PARAM
    PARAM -->|"Token provided"| USE_PARAM["Use provided token"]
    PARAM -->|"No token"| ENV
    ENV -->|"Token found"| USE_ENV["Use environment token"]
    ENV -->|"No token"| NONE
    
    USE_PARAM --> RESOLVE["resolve_token()"]
    USE_ENV --> RESOLVE
    NONE --> RESOLVE
```

**Sources:** [src/gitingest/entrypoint.py:75](), [README.md:116-128](), [README.md:159-172]()

## Error Handling and Output

Each interface handles errors and output differently while maintaining consistent core functionality:

- **CLI**: Exits with error codes, writes to stderr, supports stdout output with `-`
- **Web**: Returns HTTP error responses, displays errors in HTML
- **Browser Extension**: Redirects to web interface, inherits web error handling
- **Python Package**: Raises exceptions, returns structured tuples

The `_write_output()` function provides unified output handling for file and stdout targets, used by CLI and Python interfaces.

**Sources:** [src/gitingest/entrypoint.py:250-269](), [README.md:133-142](), [README.md:174-183]()

---

