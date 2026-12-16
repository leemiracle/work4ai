<!-- source: DeepWiki mcp.deepwiki.com · repo coderamp-labs/gitingest · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [release-please-config.json](release-please-config.json)
- [requirements.txt](requirements.txt)

</details>



This page describes what gitingest is, what problem it solves, the four ways users interact with it, and the two major internal subsystems that power all of those interfaces. It is intended as an entry point to the rest of the wiki.

For detailed documentation of individual subsystems, see the pages linked throughout this document.

---

## What gitingest does

Gitingest converts a Git repository — identified by a URL or a local path — into a single, structured text artifact suitable for use as context in a large-language-model (LLM) prompt. The output is a `(summary, tree, content)` tuple:

| Field | Contents |
|---|---|
| `summary` | File count, total size, estimated token count |
| `tree` | ASCII directory tree of all included files |
| `content` | Concatenated file contents with path headers |

The core logic is a Python package (`gitingest`) that can be consumed directly, via a CLI command, or through a self-hosted web application. An optional browser extension lets users reach the web application by changing `github.com` to `gitingest.com` in any GitHub URL.

Sources: [README.md:1-56]()

---

## User-facing interfaces

There are four ways to invoke gitingest. All four ultimately delegate to the same core library functions. For full documentation of each interface, see page [2](#2).

| Interface | Entry point | Documented on |
|---|---|---|
| CLI | `gitingest` shell command → `gitingest.__main__:main` | [2.1](#2.1) |
| Python API | `from gitingest import ingest, ingest_async` | [2.4](#2.4) |
| Web application | HTTP via FastAPI at `src/server/main.py` | [2.2](#2.2) |
| Browser extension | URL rewrite: `hub` → `ingest` | [2.3](#2.3) |

Sources: [README.md:110-201](), [pyproject.toml:56-57]()

---

## Top-level architecture

**Diagram: Interfaces → Core library mapping**

```mermaid
graph TD
    CLI["CLI\n(gitingest.__main__:main)"]
    PYAPI["Python API\n(gitingest.__init__: ingest / ingest_async)"]
    WEB["Web Browser\n(HTTP POST /api/ingest)"]
    EXT["Browser Extension\n(URL rewrite: hub → ingest)"]

    subgraph server["src/server/"]
        FASTAPI["main.py\n(FastAPI app)"]
        QP["query_processor.py\n(process_query)"]
        S3["s3_utils.py\n(S3 / MinIO cache)"]
    end

    subgraph core["src/gitingest/"]
        ENTRY["entrypoint.py\n(ingest_async)"]
        PARSER["query_parser.py\n(parse_remote_repo / parse_local_dir_path)"]
        CLONE["clone.py\n(clone_repo)"]
        INGEST["ingestion.py\n(ingest_query)"]
        FORMAT["output_formatters.py\n(format_summary / format_tree / format_content)"]
    end

    CLI --> ENTRY
    PYAPI --> ENTRY
    EXT --> FASTAPI
    WEB --> FASTAPI
    FASTAPI --> QP
    QP --> S3
    QP --> ENTRY
    ENTRY --> PARSER
    PARSER --> CLONE
    CLONE --> INGEST
    INGEST --> FORMAT
    FORMAT --> OUT["tuple[str, str, str]\n(summary, tree, content)"]
```

Sources: [README.md:44-56](), [pyproject.toml:1-57]()

---

## Core processing pipeline

The four-stage pipeline is orchestrated by `entrypoint.py`. All inputs — whether from the CLI, the Python API, or the web server — pass through the same sequence. For detailed coverage of each stage, see page [3](#3).

**Diagram: Data flow through src/gitingest/**

```mermaid
flowchart LR
    INPUT["Raw input\n(URL or local path)"]
    PARSE["query_parser.py\nparse_remote_repo\nparse_local_dir_path\n→ IngestionQuery"]
    CLONE["clone.py\nclone_repo\n(sparse checkout)"]
    FS["Local filesystem\n(TMP_BASE_PATH or given path)"]
    IGNORE["entrypoint.py\n_apply_gitignores\n(DEFAULT_IGNORE_PATTERNS\n+ .gitignore\n+ .gitingestignore)"]
    TRAVERSE["ingestion.py\ningest_query\n(FileSystemNode traversal)"]
    FORMAT["output_formatters.py\nformat_summary\nformat_tree\nformat_content\n(tiktoken token count)"]
    RESULT["(summary, tree, content)"]

    INPUT --> PARSE
    PARSE -->|"remote URL"| CLONE
    PARSE -->|"local path"| FS
    CLONE --> FS
    FS --> IGNORE
    IGNORE --> TRAVERSE
    TRAVERSE --> FORMAT
    FORMAT --> RESULT
```

Sources: [README.md:153-200]()

---

## Web server (optional)

The web server is an optional component defined in `src/server/`. It is not required to use the Python API or CLI. When running, it accepts HTTP requests, optionally checks an S3-compatible cache (MinIO or AWS S3), and delegates to the core library if no cached result exists. For full details, see page [4](#4).

**Diagram: HTTP request flow through src/server/**

```mermaid
sequenceDiagram
    participant Browser
    participant main.py as "main.py (FastAPI)"
    participant "routers/ingest.py" as Router
    participant "query_processor.py" as QP
    participant "s3_utils.py" as S3
    participant "entrypoint.py" as Core

    Browser->>"main.py (FastAPI)": "POST /api/ingest"
    "main.py (FastAPI)"->>"routers/ingest.py": "_perform_ingestion"
    "routers/ingest.py"->>"query_processor.py": "process_query(...)"
    "query_processor.py"->>"s3_utils.py": "get_metadata_from_s3 (cache check)"
    alt "Cache hit"
        "s3_utils.py"-->>"query_processor.py": "S3Metadata"
        "query_processor.py"-->>"routers/ingest.py": "IngestSuccessResponse (cached)"
    else "Cache miss"
        "query_processor.py"->>"entrypoint.py": "ingest_async"
        "entrypoint.py"-->>"query_processor.py": "summary, tree, content"
        "query_processor.py"->>"s3_utils.py": "upload_to_s3 / upload_metadata_to_s3"
        "query_processor.py"-->>"routers/ingest.py": "IngestSuccessResponse"
    end
    "routers/ingest.py"-->>Browser: "JSON response"
```

Sources: [README.md:205-320]()

---

## Key dependencies

The package is split into a core set of dependencies and an optional `server` extra. The `mcp` extra (not shown) provides Model Context Protocol support.

| Dependency | Role | Required for |
|---|---|---|
| `click` | CLI argument parsing | Core |
| `gitpython` | Git operations (`clone`, `checkout`, ref resolution) | Core |
| `httpx` | HTTP requests (repo existence check, GitHub API) | Core |
| `pathspec` | `.gitignore`-style pattern matching | Core |
| `tiktoken` | Token count estimation in `output_formatters.py` | Core |
| `pydantic` | `IngestionQuery`, `CloneConfig`, request/response models | Core |
| `loguru` | Structured logging across all modules | Core |
| `fastapi` | HTTP server and routing | `server` extra |
| `uvicorn` | ASGI server runtime | `server` extra |
| `slowapi` | Rate limiting (10 req/min per IP) | `server` extra |
| `boto3` | S3 / MinIO storage in `s3_utils.py` | `server` extra |
| `sentry-sdk` | Error tracking and performance monitoring | `server` extra |
| `prometheus-client` | Metrics endpoint (`ingest_counter`) | `server` extra |

Sources: [pyproject.toml:7-54](), [requirements.txt:1-15]()

---

## Installation

```bash
# Core library and CLI only
pip install gitingest

# Core + web server dependencies
pip install gitingest[server]
```

The `gitingest` CLI entry point is declared in [pyproject.toml:56-57]() as:

```
gitingest = "gitingest.__main__:main"
```

The package supports Python 3.8 through 3.13 and is tested on Ubuntu, macOS, and Windows in CI. For CI/CD and deployment details, see page [5](#5).

Sources: [pyproject.toml:1-36](), [README.md:60-96]()

---

## Repository layout

| Path | Contents |
|---|---|
| `src/gitingest/` | Core library: parsing, cloning, ingestion, formatting |
| `src/server/` | Optional web application (FastAPI) |
| `src/server/routers/` | HTTP route handlers |
| `src/server/templates/` | Jinja2 HTML templates |
| `src/server/static/` | CSS, JavaScript |
| `tests/` | pytest test suite |
| `Dockerfile` | Multi-stage Docker image |
| `compose.yml` | Docker Compose (app, app-dev, minio) |
| `pyproject.toml` | Package metadata, dependencies, tool configuration |

Sources: [pyproject.toml:67-68](), [README.md:205-320]()

---

