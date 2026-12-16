# Page: Overview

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

# Page: User Interfaces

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

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/gitingest/__init__.py](src/gitingest/__init__.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page documents the `gitingest` CLI: how to install it, every available flag, environment-variable authentication, and worked examples. The CLI is a thin wrapper around the same core pipeline that the Python API and web interface use.

For the Python API (`ingest` / `ingest_async`), see [2.4](#2.4). For the web interface, see [2.2](#2.2).

---

## Installation

The CLI is installed as part of the `gitingest` PyPI package. The entry point is declared in `pyproject.toml` and resolves to the `main` function in [src/gitingest/__main__.py]().

```bash
pip install gitingest
```

Using `pipx` is recommended for a globally available command without polluting the system Python environment:

```bash
pipx install gitingest
```

After installation, the `gitingest` command is available on `PATH`.

Sources: [README.md:60-96]()

---

## How the CLI Connects to the Core Pipeline

The diagram below maps the CLI layer to the code entities it calls.

```mermaid
flowchart TD
    shell["\"gitingest <args>\""]
    main["\"__main__.py\nfunction: main (Click command)\""]
    ingest_fn["\"entrypoint.py\nfunction: ingest()\""]
    pipeline["\"Core pipeline\n(parse → clone → ingest → format)\""]
    output["\"Output\nfile or STDOUT\""]

    shell --> main
    main --> ingest_fn
    ingest_fn --> pipeline
    pipeline --> output
```

Sources: [src/gitingest/__init__.py:1-5](), [tests/test_cli.py:11-12]()

---

## Options Reference

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `--output` | `-o` | `PATH` or `-` | `digest.txt` | Destination file path. Pass `-` to write to STDOUT. |
| `--max-size` | | `INTEGER` | `MAX_FILE_SIZE` | Maximum size (bytes) of a single file to include. |
| `--exclude-pattern` | | `TEXT` | _(none)_ | Glob pattern of paths to exclude. Repeatable. |
| `--include-pattern` | | `TEXT` | _(none)_ | Glob pattern of paths to include. Repeatable. |
| `--include-submodules` | | flag | `False` | Also traverse Git submodule directories. |
| `--include-gitignored` | | flag | `False` | Include files listed in `.gitignore`. |
| `--token` | `-t` | `TEXT` | _(none)_ | GitHub Personal Access Token for private repositories. |

`MAX_FILE_SIZE` and `OUTPUT_FILE_NAME` (`digest.txt`) are defined as constants in [src/gitingest/config.py]() and serve as the CLI defaults.

Sources: [tests/test_cli.py:14-36](), [README.md:110-151]()

---

## Invocation Flow

```mermaid
sequenceDiagram
    participant Shell
    participant main as "__main__.main (Click)"
    participant ingest as "entrypoint.ingest()"
    participant file as "Output file / STDOUT"

    Shell->>main: "gitingest <source> [flags]"
    main->>ingest: "source, output, max_size,\nexclude_pattern, include_pattern,\ninclude_submodules, token"
    ingest-->>main: "summary, tree, content"
    alt "--output is a file path"
        main->>file: "write content to file"
        main->>Shell: "print summary to STDOUT"
    else "--output is '-'"
        main->>file: "write content to STDOUT"
        main->>Shell: "print summary to STDERR"
    end
```

When `--output -` is used, the digest content goes to STDOUT and the completion message is written to STDERR, keeping the streams separable for piping. The test in [tests/test_cli.py:62-90]() verifies this exact behaviour.

Sources: [tests/test_cli.py:62-90]()

---

## Authentication for Private Repositories

The CLI supports two authentication methods for GitHub Personal Access Tokens (PATs):

**Inline flag:**
```bash
gitingest https://github.com/username/private-repo --token github_pat_...
```

**Environment variable:**
```bash
export GITHUB_TOKEN=github_pat_...
gitingest https://github.com/username/private-repo
```

When the `--token` flag is not provided, the core library automatically checks the `GITHUB_TOKEN` environment variable. Token format validation is handled by `_GITHUB_PAT_PATTERN` in `git_utils.py` (see [6.1](#6.1) for details on that validation logic).

Sources: [README.md:124-136]()

---

## Default Ignore Behaviour

By default the CLI honours `.gitignore` and `.gitingestignore` files in the repository, plus a built-in `DEFAULT_IGNORE_PATTERNS` list (binary files, build artefacts, common lock files, etc.). Passing `--include-gitignored` disables the `.gitignore` loading step. The `--exclude-pattern` and `--include-pattern` flags are applied on top of the ignore system. See [6.3](#6.3) for a full explanation of pattern matching.

Sources: [README.md:139-145]()

---

## Worked Examples

**Ingest a local directory (default output file `digest.txt`):**
```bash
gitingest /path/to/directory
```

**Ingest a remote GitHub repository:**
```bash
gitingest https://github.com/coderamp-labs/gitingest
```

**Ingest a specific subdirectory of a remote repository:**
```bash
gitingest https://github.com/coderamp-labs/gitingest/tree/main/src/gitingest/utils
```

**Write to a named file:**
```bash
gitingest /path/to/directory --output my_digest.txt
```

**Pipe to another tool (stdout mode):**
```bash
gitingest /path/to/directory --output - | wc -c
```

**Limit file size and exclude test files:**
```bash
gitingest ./ --max-size 50000 --exclude-pattern "tests/"
```

**Include only source files:**
```bash
gitingest ./ --include-pattern "src/"
```

**Private repository with a token:**
```bash
gitingest https://github.com/username/private-repo --token github_pat_...
```

**Private repository with submodules via environment variable:**
```bash
export GITHUB_TOKEN=github_pat_...
gitingest https://github.com/username/repo-with-submodules --include-submodules
```

**Show all available options:**
```bash
gitingest --help
```

Sources: [README.md:110-151](), [tests/test_cli.py:14-99]()

---

## Relationship to the Python API

The CLI and Python API share the same underlying `ingest()` function from [src/gitingest/entrypoint.py](). The CLI translates Click-parsed arguments into keyword arguments for `ingest()` and handles the file/stdout routing itself. Any behaviour documented here (pattern matching, size limits, submodule handling) applies equally to the Python API described in [2.4](#2.4).

Sources: [src/gitingest/__init__.py:1-5](), [tests/test_cli.py:11-12]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/routers/dynamic.py](src/server/routers/dynamic.py)
- [src/server/routers/index.py](src/server/routers/index.py)
- [src/server/templates/components/footer.jinja](src/server/templates/components/footer.jinja)
- [src/server/templates/components/git_form.jinja](src/server/templates/components/git_form.jinja)
- [src/server/templates/components/result.jinja](src/server/templates/components/result.jinja)
- [src/static/js/git.js](src/static/js/git.js)
- [src/static/js/git_form.js](src/static/js/git_form.js)
- [src/static/js/navbar.js](src/static/js/navbar.js)
- [src/static/js/utils.js](src/static/js/utils.js)

</details>



This page covers the self-hosted web application interface for gitingest: its HTML form inputs, result display components, and client-side JavaScript behavior. For the backend routes and API that the form submits to, see [API Processing](#4.3). For the FastAPI server setup and template engine configuration, see [Backend Server](#4.1). For the browser extension that routes GitHub URLs into this interface, see [Browser Extensions](#2.3).

---

## Overview

The web interface is a single-page form application rendered by Jinja2 templates and driven by vanilla JavaScript. A user submits a repository URL, optional filters, and an optional GitHub token. The browser then POSTs to `/api/ingest` and renders the results in-place without a page reload.

There are two top-level templates:

| Template | Route | Description |
|---|---|---|
| `index.jinja` | `GET /` | Home page with example repository buttons |
| `git.jinja` | `GET /{full_path:path}` | Pre-filled form for a specific repository path |

Both templates embed the same `git_form.jinja` and `result.jinja` components.

Sources: [src/server/routers/index.py:1-37](), [src/server/routers/dynamic.py:1-39]()

---

## Page Routing

**Request flow to template diagram:**

```mermaid
flowchart TD
    A["Browser GET /"] --> B["index.py: home()"]
    C["Browser GET /{user}/{repo}"] --> D["dynamic.py: catch_all()"]
    B --> E["index.jinja\n(examples list, default_max_file_size=243)"]
    D --> F["git.jinja\n(repo_url=full_path, default_max_file_size=243)"]
    E --> G["git_form.jinja"]
    F --> G
    G --> H["result.jinja"]
```

Sources: [src/server/routers/index.py:30-37](), [src/server/routers/dynamic.py:32-39]()

The `catch_all` handler in `dynamic.py` takes the raw URL path segment and passes it as `repo_url` to the template context. When the `git.jinja` template is rendered with a non-empty `repo_url`, `git.js` auto-submits the form on `DOMContentLoaded`.

Sources: [src/static/js/git.js:14-33]()

---

## Ingestion Form

The form is defined in `git_form.jinja` with the HTML `id` `ingestForm`. It submits via `onsubmit="handleSubmit(event, true)"` — no traditional form POST occurs; all submission is handled by the JavaScript `fetch` call in `utils.js`.

### Form Fields

```mermaid
flowchart LR
    subgraph "git_form.jinja (id=ingestForm)"
        F1["input[name=input_text]\nGitHub URL or slug"]
        F2["select[id=pattern_type]\nexclude | include"]
        F3["input[id=pattern]\ncomma-separated globs"]
        F4["input[type=range id=file_size]\nlog-scale slider"]
        F5["input[type=hidden id=max_file_size_kb]\nderived KB value"]
        F6["input[type=checkbox id=showAccessSettings]\nPrivate Repository toggle"]
        F7["input[type=password id=token]\nPersonal Access Token"]
    end
    F4 -->|"logSliderToSize()"| F5
    F6 -->|"toggleAccessSettings()"| F7
```

Sources: [src/server/templates/components/git_form.jinja:13-19](), [src/server/templates/components/git_form.jinja:42-84](), [src/server/templates/components/git_form.jinja:87-157]()

#### Field Details

| Field | Element | Default | Notes |
|---|---|---|---|
| Repository URL | `input[name=input_text]` | Template `repo_url` or empty | Required |
| Pattern type | `select[id=pattern_type]` | `exclude` | Controls whether `pattern` is an include or exclude list |
| Pattern | `input[id=pattern]` | Template `pattern` or empty | Comma-separated globs, e.g. `*.md, src/` |
| File size slider | `input[id=file_size]` | Template `default_max_file_size` (243) | Logarithmic range 1–500; display value shown in `span[id=size_value]` |
| Max file size (hidden) | `input[id=max_file_size_kb]` | Computed | Actual KB value written by `logSliderToSize()` before submission |
| Private repository | `input[id=showAccessSettings]` | Unchecked | Reveals the PAT field when checked |
| PAT token | `input[id=token]` | Template `token` or empty | Sent as `password` type; never cached by the server |

Sources: [src/server/templates/components/git_form.jinja:63-84](), [src/server/templates/components/git_form.jinja:87-157]()

#### File Size Slider

The slider uses a non-linear mapping. `logSliderToSize(position)` in `utils.js` converts a slider integer (1–500) to kilobytes using an exponential curve, ranging from approximately 1 KB to 100 MB. The computed value is stored in `max_file_size_kb` just before the form data is collected.

Sources: [src/static/js/utils.js:344-384]()

#### Private Repository / PAT Token

Checking `showAccessSettings` calls `toggleAccessSettings()`, which shows the `accessSettingsContainer` div containing the `token` password input. A tooltip in the form notes that the PAT is used once for cloning and then discarded; it is never stored server-side. A direct link to the GitHub token creation page is provided below the field.

Sources: [src/server/templates/components/git_form.jinja:87-157](), [src/static/js/git_form.js:23-31]()

#### Example Repositories

When the template context includes `show_examples=True` (set on the home page), example repository buttons are rendered below the form. Clicking one calls `submitExample(url)`, which populates `input_text` and re-submits the form.

Sources: [src/server/templates/components/git_form.jinja:162-175]()

---

## Form Submission

**Submission flow diagram:**

```mermaid
sequenceDiagram
    participant User
    participant Form as "ingestForm (git_form.jinja)"
    participant JS as "handleSubmit() (utils.js)"
    participant API as "POST /api/ingest"
    participant Result as "result.jinja sections"

    User->>Form: "Click Ingest or press Enter"
    Form->>JS: "onsubmit → handleSubmit(event, true)"
    JS->>JS: "logSliderToSize() → max_file_size_kb"
    JS->>JS: "collectFormData() → json_data"
    JS->>JS: "showLoading() — show #results-loading"
    JS->>JS: "setButtonLoadingState(true) — spinner"
    JS->>API: "fetch POST /api/ingest (JSON)"
    API-->>JS: "{ summary, tree, content, digest_url }"
    JS->>JS: "handleSuccessfulResponse(data)"
    JS->>Result: "Populate #result-summary, #directory-structure-content, #result-content"
    JS->>Result: "Build clickable <pre> elements in #directory-structure-pre"
    JS->>Result: "showResults() — hide spinner, show #results-section"
    JS->>Result: "scrollIntoView() — smooth scroll"
```

Sources: [src/static/js/utils.js:203-275](), [src/static/js/utils.js:170-201]()

`collectFormData()` reads `input_text`, `token`, `max_file_size` (from the hidden field), `pattern_type`, and `pattern` into a plain JSON object [src/static/js/utils.js:125-140](). The object is serialised and sent as `Content-Type: application/json` to `POST /api/ingest`.

Error responses are rendered inline inside `div[id=results-error]`. Both HTTP-level errors (non-2xx) and application-level `{ error: "..." }` payloads are handled.

Sources: [src/static/js/utils.js:237-274]()

---

## Results Display

The `result.jinja` component contains three state `div` elements, all hidden by default:

| Element ID | Shown when |
|---|---|
| `results-loading` | `showLoading()` is called at submission start |
| `results-section` | `showResults()` is called after a successful API response |
| `results-error` | `showError(msg)` is called on any error |

Sources: [src/server/templates/components/result.jinja:3-13](), [src/static/js/utils.js:105-122]()

### Summary Panel

A read-only `textarea[id=result-summary]` displays the repository statistics string returned by the API (file count, total size, estimated token count). It spans 5 of 12 grid columns on medium-and-above viewports.

Sources: [src/server/templates/components/result.jinja:22-29]()

### Directory Structure Panel

The directory tree occupies 7 of 12 grid columns. It uses two parallel elements:

- `input[type=hidden id=directory-structure-content]` — holds the raw tree string used by `copyText('directory-structure')`.
- `div[id=directory-structure-pre]` → `pre[id=directory-structure-pre]` (inner) — holds one `<pre>` element per line, each with `onclick="toggleFile(this)"`.

`handleSuccessfulResponse()` splits `data.tree` on newlines and creates individual `<pre name="tree-line">` elements for each line [src/static/js/utils.js:183-197]().

Sources: [src/server/templates/components/result.jinja:57-80]()

#### Clickable Tree Lines

`toggleFile(element)` in `utils.js` allows users to exclude or include specific files by clicking them in the directory tree:

1. The clicked `<pre>` element is toggled with CSS classes `line-through` and `text-gray-500` to visually mark it.
2. `getFileName(element)` walks backwards through sibling `<pre>` elements, reconstructing the file path from indentation levels (4 spaces per level).
3. The resolved filename is added to or removed from the comma-separated `input[id=pattern]` value.

The first two tree lines (header and repository root name) are skipped and are not clickable.

Sources: [src/static/js/utils.js:1-55]()

When the user switches `pattern_type` via the dropdown, `changePattern()` in `git_form.js` clears all strikethrough styling and resets the pattern input field to empty, since the semantics of the pattern list have changed.

Sources: [src/static/js/git_form.js:2-21]()

### Files Content Panel

A read-only `textarea[id=result-content]` (CSS class `result-text`) renders the full concatenated file content string. It has a minimum height of 600 px and is user-resizable.

Sources: [src/server/templates/components/result.jinja:96-102]()

---

## Actions

Three action buttons appear in the results section:

| Button | Handler | Behaviour |
|---|---|---|
| **Copy all** | `copyFullDigest()` | Concatenates `directory-structure-content` + `result-text` (textarea) and writes to clipboard |
| **Download** | `downloadFullDigest()` | Creates a temporary `<a href=window.currentDigestUrl download="digest.txt">` and clicks it |
| **Copy** (Directory Structure) | `copyText('directory-structure')` | Reads `input[id=directory-structure-content]` and writes to clipboard |
| **Copy** (Files Content) | `copyText('result-text')` | Reads `.result-text` textarea and writes to clipboard |

`window.currentDigestUrl` is set by `handleSuccessfulResponse()` from `data.digest_url` returned by the API [src/static/js/utils.js:176]().

All copy buttons briefly replace their label with `"Copied!"` (1 second) on success, or `"Failed to copy"` on error. The download button shows `"Downloading..."` then `"Downloaded!"`.

Sources: [src/static/js/utils.js:57-102](), [src/static/js/utils.js:277-342](), [src/server/templates/components/result.jinja:31-55]()

---

## JavaScript Module Summary

```mermaid
flowchart TD
    subgraph "utils.js"
        U1["handleSubmit()"]
        U2["collectFormData()"]
        U3["handleSuccessfulResponse()"]
        U4["toggleFile()"]
        U5["getFileName()"]
        U6["copyText()"]
        U7["copyFullDigest()"]
        U8["downloadFullDigest()"]
        U9["showLoading() / showResults() / showError()"]
        U10["logSliderToSize()"]
        U11["initializeSlider()"]
    end
    subgraph "git_form.js"
        G1["changePattern()"]
        G2["toggleAccessSettings()"]
    end
    subgraph "git.js"
        GJ["DOMContentLoaded auto-submit"]
    end
    subgraph "navbar.js"
        N1["fetchGitHubStars()"]
    end
    U1 --> U2
    U1 --> U9
    U1 --> U3
    U3 --> U4
    U4 --> U5
    GJ --> U1
```

| File | Purpose |
|---|---|
| `src/static/js/utils.js` | Core form submission, result rendering, clipboard/download actions, slider logic |
| `src/static/js/git_form.js` | Pattern-type change handler, PAT visibility toggle |
| `src/static/js/git.js` | Auto-submit on page load when `input_text` is pre-filled |
| `src/static/js/navbar.js` | Fetches live GitHub star count and displays it in the navbar |

Sources: [src/static/js/utils.js:1-412](), [src/static/js/git_form.js:1-44](), [src/static/js/git.js:1-33](), [src/static/js/navbar.js:1-27]()

---

## Keyboard Behaviour

A global `keydown` listener set up by `setupGlobalEnterHandler()` in `utils.js` triggers `handleSubmit()` when the `Enter` key is pressed, unless the focused element is a `<textarea>`. This lets users submit the form by pressing Enter from the URL input or pattern fields without clicking the button.

Sources: [src/static/js/utils.js:387-403]()

---

## Footer

The `footer.jinja` component renders three columns: links to the Chrome Extension and PyPI package on the left, the current application version (linked to its changelog) in the centre, and a Discord link on the right. The version string is injected via the `get_version_info()` server-side helper.

Sources: [src/server/templates/components/footer.jinja:1-34]()

---

# Page: Browser Extensions

# Browser Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page explains how the gitingest browser extensions work, covering their URL-rewriting mechanism and how to point them at a self-hosted instance. The extensions themselves are maintained in a separate open-source repository (`lcandy2/gitingest-extension`) and are not part of the `coderamp-labs/gitingest` codebase. For documentation on the web service that receives extension-generated requests, see [Web Interface](#2.2) and [Backend Server](#4.1).

---

## Overview

The browser extensions provide the fastest path from a GitHub repository page to a gitingest digest. When a user activates the extension on a `github.com` page, the extension rewrites the current URL by substituting `hub` with `ingest` in the hostname, then navigates the browser to that URL. No form filling is required.

The same substitution also works manually in the address bar without any extension installed:

```
github.com/owner/repo  →  gitingest.com/owner/repo
```

---

## Supported Browsers

| Browser | Distribution Channel | Extension ID |
|---|---|---|
| Chrome | Chrome Web Store | `adfjahbijlkjfoicpjkhjicpjpjfaood` |
| Firefox | Firefox Add-ons | `gitingest` (slug) |
| Microsoft Edge | Edge Add-ons | `nfobhllgcekbmpifkjlopfdfdmljmipf` |

All three use the same underlying open-source code from `lcandy2/gitingest-extension`.

Sources: [README.md:32-106]()

---

## URL Rewriting Mechanism

The transformation is a pure string substitution on the hostname segment of the URL. It preserves all path components after the hostname, so branch, tag, subdirectory, and commit references carry through unchanged.

**URL Rewriting: `github.com` → `gitingest.com`**

```mermaid
flowchart LR
    GH["github.com/owner/repo/tree/branch/subpath"]
    EXT["Browser Extension\nlcandy2/gitingest-extension\nreplaces hub with ingest in hostname"]
    GI["gitingest.com/owner/repo/tree/branch/subpath"]

    GH --> EXT --> GI
```

Examples of the substitution:

| Original GitHub URL | Rewritten Gitingest URL |
|---|---|
| `github.com/owner/repo` | `gitingest.com/owner/repo` |
| `github.com/owner/repo/tree/main` | `gitingest.com/owner/repo/tree/main` |
| `github.com/owner/repo/tree/main/src` | `gitingest.com/owner/repo/tree/main/src` |
| `github.com/owner/repo/commit/abc1234` | `gitingest.com/owner/repo/commit/abc1234` |

Sources: [README.md:29]()

---

## Request Flow Through the Server

Once the URL is rewritten, the browser makes a standard HTTP GET request to the gitingest web service. The server's dynamic router catches the path and renders the ingestion UI pre-populated with the repository reference.

**Extension Request Flow**

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Ext as "Extension\n(lcandy2/gitingest-extension)"
    participant DynRouter as "routers/dynamic.py\nGET /{full_path}"
    participant IngestRouter as "routers/ingest.py\nPOST /api/ingest"
    participant Core as "entrypoint.py\ningest_async"

    Browser->>Ext: "User clicks extension on github.com/owner/repo"
    Ext->>Browser: "Navigate to gitingest.com/owner/repo"
    Browser->>DynRouter: "GET /owner/repo"
    DynRouter->>Browser: "Render ingestion form (pre-filled)"
    Browser->>IngestRouter: "POST /api/ingest {input_text: owner/repo, ...}"
    IngestRouter->>Core: "clone_repo + ingest_query"
    Core-->>IngestRouter: "summary, tree, content"
    IngestRouter-->>Browser: "IngestSuccessResponse JSON"
```

The `GET /{full_path}` route in `src/server/routers/dynamic.py` handles the initial page load. The subsequent ingestion is triggered by the frontend form submitting to `POST /api/ingest` in `src/server/routers/ingest.py`, which is identical to the flow described in [API Processing](#4.3).

Sources: [README.md:98-108]()

---

## Configuring a Self-Hosted Instance

The extension's default target is `gitingest.com`. Users who run their own instance (see [Docker Deployment](#5.4)) can configure the extension to point at their own hostname.

The extension settings UI exposes a field for a custom base URL. The rewriting rule changes from:

```
github.com  →  gitingest.com
```

to:

```
github.com  →  <your-custom-host>
```

All path components are still preserved. The self-hosted server must be reachable from the user's browser, and its `ALLOWED_HOSTS` environment variable must include the hostname the server is deployed under. The default value for `ALLOWED_HOSTS` is `"gitingest.com, *.gitingest.com, localhost, 127.0.0.1"`, so a self-hosted deployment will need this updated to accept requests at the custom domain.

**Self-Hosted Extension Configuration**

```mermaid
flowchart LR
    EXT["Browser Extension\nCustom base URL setting"]
    SELFHOST["Self-Hosted Instance\nyour-domain.com\nFastAPI app\nsrc/server/main.py"]
    ALLOWED["ALLOWED_HOSTS env var\nyour-domain.com"]

    EXT -- "rewrites github.com → your-domain.com" --> SELFHOST
    SELFHOST -- "validates against" --> ALLOWED
```

Sources: [README.md:222-228]()

---

## Relationship to the Rest of the System

The extensions are purely a browser-side convenience. They produce no API calls themselves — they only navigate the browser to a different URL. From the server's perspective, a request arriving from the extension is indistinguishable from a user who typed the `gitingest.com` URL directly. The full ingestion path through `src/server/main.py`, `src/server/routers/`, `src/server/query_processor.py`, and `src/gitingest/entrypoint.py` is identical in both cases.

```mermaid
flowchart TD
    EXT["Browser Extension\nURL rewrite only"]
    MANUAL["Manual URL entry\ngitingest.com/owner/repo"]
    FASTAPI["FastAPI App\nsrc/server/main.py\nTrustedHostMiddleware\nrate limit: 10/min"]
    QP["query_processor.py\nprocess_query"]
    ENTRY["entrypoint.py\ningest_async"]

    EXT --> FASTAPI
    MANUAL --> FASTAPI
    FASTAPI --> QP
    QP --> ENTRY
```

For the full server request lifecycle, see [Backend Server](#4.1) and [API Processing](#4.3). For the core ingestion pipeline that runs after the request is accepted, see [Core Processing Pipeline](#3).

Sources: [README.md:29-32]()

---

# Page: Python Package API

# Python Package API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/gitingest/__init__.py](src/gitingest/__init__.py)
- [src/gitingest/entrypoint.py](src/gitingest/entrypoint.py)
- [src/gitingest/utils/ignore_patterns.py](src/gitingest/utils/ignore_patterns.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



This page documents the public Python API exported from the `gitingest` package: the `ingest()` and `ingest_async()` functions. It covers installation, all parameters, return values, authentication, and usage examples including Jupyter notebooks.

For the CLI interface that wraps the same core logic, see [2.1](#2.1). For the web interface, see [2.2](#2.2). For a deeper explanation of the internal pipeline these functions orchestrate, see [3](#3).

---

## Installation

Install from PyPI using `pip`:

```bash
pip install gitingest
```

The core package has no server dependencies. Install `gitingest[server]` only if you intend to self-host the web application.

Sources: [README.md:60-76]()

---

## Exported Symbols

The package's public interface is defined in [src/gitingest/__init__.py:1-5]():

```
gitingest
├── ingest        (synchronous)
└── ingest_async  (asynchronous)
```

Both symbols are re-exported from `entrypoint.py`. Nothing else is part of the public API contract.

Sources: [src/gitingest/__init__.py:1-5]()

---

## Function Reference

### `ingest_async`

Defined at [src/gitingest/entrypoint.py:35-148]().

**Signature:**

```
ingest_async(
    source: str,
    *,
    max_file_size: int = MAX_FILE_SIZE,
    include_patterns: str | set[str] | None = None,
    exclude_patterns: str | set[str] | None = None,
    branch: str | None = None,
    tag: str | None = None,
    include_gitignored: bool = False,
    include_submodules: bool = False,
    token: str | None = None,
    output: str | None = None,
) -> tuple[str, str, str]
```

This is the primary implementation. All parameters after `source` are keyword-only.

---

### `ingest`

Defined at [src/gitingest/entrypoint.py:151-222]().

`ingest` is a thin synchronous wrapper that calls `asyncio.run(ingest_async(...))` with identical parameters and return values. Use `ingest` in scripts and `ingest_async` in async contexts (including Jupyter notebooks).

---

### Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `source` | `str` | *(required)* | A GitHub/remote URL, a domain-less slug (e.g. `owner/repo`), or a local directory path. Trailing `.git` is stripped automatically. |
| `max_file_size` | `int` | `MAX_FILE_SIZE` (~10 MB) | Files larger than this byte limit are skipped during ingestion. |
| `include_patterns` | `str \| set[str] \| None` | `None` | Glob patterns for files to include. When `None`, all files are included. |
| `exclude_patterns` | `str \| set[str] \| None` | `None` | Glob patterns for files to exclude. When `None`, only built-in defaults apply. |
| `branch` | `str \| None` | `None` | Branch to clone. Overrides any branch encoded in the URL. |
| `tag` | `str \| None` | `None` | Tag to clone. If both `tag` and `branch` are supplied, `tag` wins. |
| `include_gitignored` | `bool` | `False` | When `True`, `.gitignore` and `.gitingestignore` patterns are not applied. |
| `include_submodules` | `bool` | `False` | When `True`, Git submodules are recursively cloned and ingested. |
| `token` | `str \| None` | `None` | GitHub Personal Access Token (PAT) for private repositories. Falls back to the `GITHUB_TOKEN` environment variable. |
| `output` | `str \| None` | `None` | File path to write combined output. Pass `"-"` to write to stdout. `None` disables file output. |

Sources: [src/gitingest/entrypoint.py:35-88](), [src/gitingest/entrypoint.py:151-208]()

---

### Return Value

Both functions return `tuple[str, str, str]`:

| Position | Name | Contents |
|---|---|---|
| `[0]` | `summary` | Human-readable statistics: file count, total size, estimated token count. |
| `[1]` | `tree` | ASCII directory tree of all included files. |
| `[2]` | `content` | Concatenated file contents, each file delimited by a separator line. |

Sources: [src/gitingest/entrypoint.py:47-88]()

---

## Call Flow

**Title: ingest / ingest_async Internal Call Flow**

```mermaid
flowchart TD
    caller["Caller\n(ingest or ingest_async)"]
    resolve["resolve_token(token)\ncheck GITHUB_TOKEN env var"]
    detect{"URL or\nlocal path?"}
    parse_remote["parse_remote_repo(source)\n→ IngestionQuery"]
    parse_local["parse_local_dir_path(source)\n→ IngestionQuery"]
    override["_override_branch_and_tag(query)"]
    patterns["process_patterns(\n  exclude_patterns,\n  include_patterns\n)"]
    clone_ctx["_clone_repo_if_remote(query, token)\nasync context manager"]
    gitignore["_apply_gitignores(query)\nload .gitignore + .gitingestignore"]
    ingest_q["ingest_query(query)\n→ summary, tree, content"]
    write["_write_output(tree, content, output)\nfile or stdout"]
    result["return (summary, tree, content)"]

    caller --> resolve
    resolve --> detect
    detect -->|"URL / slug"| parse_remote
    detect -->|"local path"| parse_local
    parse_remote --> override
    parse_local --> patterns
    override --> patterns
    patterns --> clone_ctx
    clone_ctx --> gitignore
    gitignore --> ingest_q
    ingest_q --> write
    write --> result
```

Sources: [src/gitingest/entrypoint.py:89-148]()

---

## Authentication

Token resolution follows this priority order:

1. The `token` parameter passed explicitly to `ingest` / `ingest_async`.
2. The `GITHUB_TOKEN` environment variable (resolved by `resolve_token()` at [src/gitingest/entrypoint.py:91]()).

If neither is set, only public repositories can be accessed. The token is forwarded to the cloning layer, which constructs an authenticated HTTPS URL. For details on token validation and the expected PAT format, see [6.1](#6.1).

**Using the environment variable:**

```python
import os
os.environ["GITHUB_TOKEN"] = "github_pat_..."
summary, tree, content = ingest("https://github.com/username/private-repo")
```

**Passing the token directly:**

```python
summary, tree, content = ingest(
    "https://github.com/username/private-repo",
    token="github_pat_..."
)
```

Sources: [src/gitingest/entrypoint.py:91](), [README.md:168-181]()

---

## Pattern Filtering

`include_patterns` and `exclude_patterns` accept either a single glob string or a set of glob strings. They are passed to `process_patterns()`, which merges them with the built-in `DEFAULT_IGNORE_PATTERNS` loaded from [src/gitingest/utils/ignore_patterns.py:7-168]().

When `include_gitignored=False` (the default), the function additionally calls `_apply_gitignores()` to load `.gitignore` and `.gitingestignore` files found under the repository root. Setting `include_gitignored=True` skips this step entirely.

For full details on pattern matching logic, see [6.3](#6.3).

Sources: [src/gitingest/entrypoint.py:109-138]()

---

## Branch and Tag Selection

The `branch` and `tag` parameters interact with branch/tag information already embedded in the source URL:

- If the URL contains a branch (e.g. `.../tree/main/...`), `branch` overrides it and logs a warning.
- If the URL contains a tag, `tag` overrides it and logs a warning.
- If both `branch` and `tag` are provided, **`tag` wins** and `branch` is set to `None`.

This logic is implemented in `_override_branch_and_tag()` at [src/gitingest/entrypoint.py:225-259]().

Sources: [src/gitingest/entrypoint.py:225-259]()

---

## Output File Behavior

The `output` parameter controls file writing:

| `output` value | Behavior |
|---|---|
| `None` (default) | No file is written; results returned only as the tuple. |
| `"path/to/file.txt"` | Tree and content are written to the given path (UTF-8). |
| `"-"` | Tree and content are written to `stdout`. |

Writing is performed by `_write_output()` at [src/gitingest/entrypoint.py:333-352](), which runs the I/O in a thread executor to remain non-blocking in async contexts.

Note: the `summary` string is **not** written to the file; only `tree` and `content` are written, joined with a newline.

Sources: [src/gitingest/entrypoint.py:143-145](), [src/gitingest/entrypoint.py:333-352]()

---

## Usage Examples

### Synchronous — local directory

```python
from gitingest import ingest

summary, tree, content = ingest("path/to/directory")
print(summary)
```

### Synchronous — remote repository

```python
from gitingest import ingest

summary, tree, content = ingest("https://github.com/coderamp-labs/gitingest")
```

### Synchronous — specific subdirectory

```python
from gitingest import ingest

summary, tree, content = ingest(
    "https://github.com/coderamp-labs/gitingest/tree/main/src/gitingest/utils"
)
```

### Synchronous — with filtering

```python
from gitingest import ingest

summary, tree, content = ingest(
    "https://github.com/coderamp-labs/gitingest",
    include_patterns={"*.py", "*.md"},
    exclude_patterns="tests/",
    max_file_size=5 * 1024 * 1024,  # 5 MB
)
```

### Synchronous — private repository

```python
from gitingest import ingest

summary, tree, content = ingest(
    "https://github.com/username/private-repo",
    token="github_pat_...",
)
```

### Synchronous — write output to file

```python
from gitingest import ingest

summary, tree, content = ingest(
    "https://github.com/coderamp-labs/gitingest",
    output="digest.txt",
)
```

### Asynchronous — with `asyncio.run`

```python
from gitingest import ingest_async
import asyncio

summary, tree, content = asyncio.run(
    ingest_async("https://github.com/coderamp-labs/gitingest")
)
```

### Jupyter notebook

Jupyter notebooks run an event loop by default, so `asyncio.run()` is not needed:

```python
from gitingest import ingest_async

summary, tree, content = await ingest_async("path/to/directory")
```

### Submodules

```python
from gitingest import ingest

summary, tree, content = ingest(
    "https://github.com/username/repo-with-submodules",
    include_submodules=True,
)
```

Sources: [README.md:153-201](), [src/gitingest/entrypoint.py:35-222]()

---

## Relationship to Other Interfaces

**Title: API vs. Other Interfaces — Shared Entry Point**

```mermaid
flowchart TD
    CLI["gitingest CLI\n(__main__.py)"]
    PYAPI["Python API\ningest / ingest_async"]
    WEB["Web Server\nquery_processor.py"]

    ENTRY["entrypoint.py\ningest_async(source, ...)"]

    PARSER["query_parser.py\nparse_remote_repo\nparse_local_dir_path"]
    CLONE["clone.py\nclone_repo"]
    INGEST["ingestion.py\ningest_query"]
    FORMAT["output_formatters.py\nformat_summary / format_tree / format_content"]

    CLI --> ENTRY
    PYAPI --> ENTRY
    WEB --> ENTRY

    ENTRY --> PARSER
    ENTRY --> CLONE
    ENTRY --> INGEST
    INGEST --> FORMAT
```

All three user-facing interfaces ultimately call `ingest_async` in `entrypoint.py`. The Python API is the most direct path — there is no HTTP layer, no rate limiting, and no S3 caching involved.

Sources: [src/gitingest/__init__.py:1-5](), [src/gitingest/entrypoint.py:1-35]()

---

# Page: Core Processing Pipeline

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

# Page: Query Parsing and Validation

# Query Parsing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitingest/query_parser.py](src/gitingest/query_parser.py)
- [src/gitingest/schemas/ingestion.py](src/gitingest/schemas/ingestion.py)
- [src/server/routers/ingest.py](src/server/routers/ingest.py)
- [src/server/routers_utils.py](src/server/routers_utils.py)
- [tests/query_parser/test_git_host_agnostic.py](tests/query_parser/test_git_host_agnostic.py)
- [tests/query_parser/test_query_parser.py](tests/query_parser/test_query_parser.py)

</details>



This document covers the query parsing and validation system that transforms user input into structured `IngestionQuery` objects. The parsing layer handles multiple input formats including remote repository URLs, local file paths, and various pattern specifications for file filtering.

For information about how these parsed queries are used in repository cloning, see [Repository Cloning](#3.2). For details on how the resulting patterns are applied during content extraction, see [Content Ingestion](#3.3).

## Overview

The query parsing system serves as the entry point for all user input processing in gitingest. It normalizes diverse input formats into a consistent `IngestionQuery` data structure that downstream components can reliably consume.

### Query Parsing Flow

```mermaid
graph TD
    UserInput["User Input<br/>(URL, path, patterns)"] --> ParseQuery["parse_query()"]
    ParseQuery --> Detection["Input Type Detection"]
    Detection --> RemoteRepo{"Remote Repository?"}
    Detection --> LocalPath{"Local Path?"}
    
    RemoteRepo -->|Yes| ParseRemote["_parse_remote_repo()"]
    LocalPath -->|Yes| ParseLocal["_parse_local_dir_path()"]
    
    ParseRemote --> URLValidation["URL Validation<br/>_validate_url_scheme()<br/>_validate_host()"]
    ParseRemote --> HostResolution["Host Resolution<br/>try_domains_for_user_and_repo()"]
    ParseRemote --> BranchDetection["Branch/Tag Detection<br/>_configure_branch_or_tag()"]
    
    ParseLocal --> PathResolution["Path Resolution<br/>Path.resolve()"]
    
    URLValidation --> PatternParsing["Pattern Parsing<br/>_parse_patterns()"]
    HostResolution --> PatternParsing
    BranchDetection --> PatternParsing
    PathResolution --> PatternParsing
    
    PatternParsing --> PatternValidation["Pattern Validation<br/>_is_valid_pattern()"]
    PatternValidation --> QueryConstruction["IngestionQuery Construction"]
    
    QueryConstruction --> IngestionQuery["IngestionQuery Object"]
```

**Sources:** [src/gitingest/query_parser.py:26-94]()

### Core Components and Code Entities

```mermaid
graph TB
    subgraph "Main Entry Point"
        ParseQuery[parse_query]
    end
    
    subgraph "Input Type Detection"
        URLParse[urlparse]
        KnownHosts[KNOWN_GIT_HOSTS]
        FromWeb[from_web]
    end
    
    subgraph "Remote Repository Parsing"
        ParseRemoteRepo[_parse_remote_repo]
        ValidateURLScheme[_validate_url_scheme]
        ValidateHost[_validate_host]
        GetUserRepo[_get_user_and_repo_from_path]
        ConfigureBranch[_configure_branch_or_tag]
        TryDomains[try_domains_for_user_and_repo]
    end
    
    subgraph "Local Path Parsing"
        ParseLocalPath[_parse_local_dir_path]
        PathResolve[Path.resolve]
    end
    
    subgraph "Pattern Processing"
        ParsePatterns[_parse_patterns]
        IsValidPattern[_is_valid_pattern]
        DefaultIgnorePatterns[DEFAULT_IGNORE_PATTERNS]
    end
    
    subgraph "Validation Utilities"
        IsValidCommitHash[_is_valid_git_commit_hash]
        LooksLikeGitHost[_looks_like_git_host]
        CheckRepoExists[check_repo_exists]
    end
    
    subgraph "Output"
        IngestionQueryClass[IngestionQuery]
        TmpBasePath[TMP_BASE_PATH]
        UUID[uuid.uuid4]
    end
    
    ParseQuery --> URLParse
    ParseQuery --> KnownHosts
    ParseQuery --> FromWeb
    ParseQuery --> ParseRemoteRepo
    ParseQuery --> ParseLocalPath
    ParseQuery --> ParsePatterns
    
    ParseRemoteRepo --> ValidateURLScheme
    ParseRemoteRepo --> ValidateHost
    ParseRemoteRepo --> GetUserRepo
    ParseRemoteRepo --> ConfigureBranch
    ParseRemoteRepo --> TryDomains
    ParseRemoteRepo --> IsValidCommitHash
    
    ParseLocalPath --> PathResolve
    
    ParsePatterns --> IsValidPattern
    ParsePatterns --> DefaultIgnorePatterns
    
    ValidateHost --> LooksLikeGitHost
    TryDomains --> CheckRepoExists
    
    ParseQuery --> IngestionQueryClass
    ParseRemoteRepo --> TmpBasePath
    ParseRemoteRepo --> UUID
    ParseLocalPath --> UUID
```

**Sources:** [src/gitingest/query_parser.py:1-365](), [src/gitingest/utils/query_parser_utils.py:1-152]()

## Input Type Detection

The system determines the parsing strategy based on input characteristics through the main `parse_query` function:

| Input Type | Detection Logic | Example |
|------------|-----------------|---------|
| Web URL | `from_web=True` OR URL scheme present | `https://github.com/user/repo` |
| Remote Repository | Domain in `KNOWN_GIT_HOSTS` | `github.com/user/repo` |
| Repository Slug | Format `user/repo` | `user/repo` |
| Local Path | None of the above | `/home/user/project` |

The detection logic is implemented in [src/gitingest/query_parser.py:59-64]():

```python
if from_web or urlparse(source).scheme in ("https", "http") or any(h in source for h in KNOWN_GIT_HOSTS):
    query = await _parse_remote_repo(source, token=token)
else:
    query = _parse_local_dir_path(source)
```

**Sources:** [src/gitingest/query_parser.py:58-64](), [src/gitingest/utils/query_parser_utils.py:10-17]()

## Remote Repository Parsing

The `_parse_remote_repo` function handles various repository URL formats and normalizes them into a consistent structure.

### URL Processing Pipeline

```mermaid
graph LR
    RawURL["Raw URL Input"] --> URLDecode["unquote()"]
    URLDecode --> URLParse["urlparse()"]
    URLParse --> SchemeCheck{"Has Scheme?"}
    
    SchemeCheck -->|Yes| ValidateScheme["_validate_url_scheme()"]
    SchemeCheck -->|No| HostCheck{"Has Domain?"}
    
    ValidateScheme --> ValidateHost["_validate_host()"]
    
    HostCheck -->|Yes| ValidateHost
    HostCheck -->|No| DomainGuess["try_domains_for_user_and_repo()"]
    
    ValidateHost --> ExtractUserRepo["_get_user_and_repo_from_path()"]
    DomainGuess --> ExtractUserRepo
    
    ExtractUserRepo --> GenerateMetadata["Generate UUID, slug, local_path"]
    GenerateMetadata --> ParseSubpath["Parse subpath components"]
    
    ParseSubpath --> TypeCheck{"Type: tree/blob?"}
    TypeCheck -->|Yes| RefResolution["Resolve branch/tag/commit"]
    TypeCheck -->|No| BasicQuery["Basic Query Object"]
    
    RefResolution --> ConfigureSubpath["Configure subpath"]
    ConfigureSubpath --> CompleteQuery["Complete Query Object"]
    BasicQuery --> CompleteQuery
```

**Sources:** [src/gitingest/query_parser.py:96-208]()

### Host Validation and Resolution

The system supports known Git hosting services defined in `KNOWN_GIT_HOSTS` and uses heuristics to recognize self-hosted Git services:

- **Known hosts**: `github.com`, `gitlab.com`, `bitbucket.org`, `gitea.com`, `codeberg.org`
- **Heuristic validation**: Hosts starting with `git.`, `gitlab.`, or `github.`

When users provide a repository slug (e.g., `user/repo`), the system attempts to resolve it against known hosts using `try_domains_for_user_and_repo` [src/gitingest/query_parser.py:335-364]().

**Sources:** [src/gitingest/utils/query_parser_utils.py:10-17](), [src/gitingest/utils/query_parser_utils.py:86-104](), [src/gitingest/query_parser.py:335-364]()

### Branch, Tag, and Commit Resolution

The parser handles GitHub-style URL patterns including branch/tag navigation and file/directory references:

```mermaid
graph TD
    URLParts["URL Path Components"] --> TypeExtract["Extract type<br/>(tree, blob, etc.)"]
    TypeExtract --> RefExtract["Extract reference<br/>(branch, tag, commit)"]
    
    RefExtract --> CommitCheck{"40-char hex?"}
    CommitCheck -->|Yes| SetCommit["Set commit field"]
    CommitCheck -->|No| TagLookup["Try tag resolution<br/>_configure_branch_or_tag()"]
    
    TagLookup --> TagFound{"Tag found?"}
    TagFound -->|Yes| SetTag["Set tag field"]
    TagFound -->|No| BranchLookup["Try branch resolution<br/>_configure_branch_or_tag()"]
    
    BranchLookup --> SetBranch["Set branch field"]
    
    SetCommit --> ConfigureSubpath["Configure subpath"]
    SetTag --> ConfigureSubpath
    SetBranch --> ConfigureSubpath
    
    ConfigureSubpath --> FinalQuery["Final Query Object"]
```

The `_configure_branch_or_tag` function [src/gitingest/query_parser.py:211-269]() fetches remote branch/tag lists and performs longest-match resolution for complex branch names like `feature/fix1`.

**Sources:** [src/gitingest/query_parser.py:182-206](), [src/gitingest/query_parser.py:211-269](), [src/gitingest/utils/query_parser_utils.py:20-38]()

## Local Path Parsing

Local path parsing is simpler, handled by `_parse_local_dir_path` [src/gitingest/query_parser.py:316-332]():

```python
def _parse_local_dir_path(path_str: str) -> IngestionQuery:
    path_obj = Path(path_str).resolve()
    slug = path_obj.name if path_str == "." else path_str.strip("/")
    return IngestionQuery(local_path=path_obj, slug=slug, id=str(uuid.uuid4()))
```

The function:
1. Resolves the path to an absolute path using `Path.resolve()`
2. Generates a slug from the path name
3. Creates a unique ID for the query

**Sources:** [src/gitingest/query_parser.py:316-332]()

## Pattern Parsing and Validation

The system processes include and exclude patterns through `_parse_patterns` [src/gitingest/query_parser.py:272-313]():

### Pattern Processing Flow

| Step | Function | Purpose |
|------|----------|---------|
| 1 | Input normalization | Convert string/set to consistent format |
| 2 | Pattern splitting | Split on commas and spaces using `re.split` |
| 3 | Path normalization | Convert Windows paths to Unix-style |
| 4 | Validation | Check for allowed characters using `_is_valid_pattern` |

### Pattern Validation Rules

The `_is_valid_pattern` function [src/gitingest/utils/query_parser_utils.py:41-59]() allows only:
- Alphanumeric characters
- Special characters: `-`, `_`, `.`, `/`, `+`, `*`, `@`

Invalid patterns trigger an `InvalidPatternError` with details about the problematic pattern.

### Pattern Precedence

The system applies patterns in this order:
1. Start with `DEFAULT_IGNORE_PATTERNS`
2. Add custom ignore patterns from user input
3. If include patterns are specified, remove them from ignore patterns (include takes precedence)

**Sources:** [src/gitingest/query_parser.py:272-313](), [src/gitingest/utils/query_parser_utils.py:41-59](), [src/gitingest/query_parser.py:66-77]()

## IngestionQuery Construction

The final step combines parsed components into an `IngestionQuery` object [src/gitingest/query_parser.py:79-93]():

```python
return IngestionQuery(
    user_name=query.user_name,
    repo_name=query.repo_name,
    url=query.url,
    subpath=query.subpath,
    local_path=query.local_path,
    slug=query.slug,
    id=query.id,
    type=query.type,
    branch=query.branch,
    commit=query.commit,
    max_file_size=max_file_size,
    ignore_patterns=ignore_patterns_set,
    include_patterns=parsed_include,
)
```

### Key Query Object Fields

| Field | Type | Purpose |
|-------|------|---------|
| `user_name`, `repo_name` | `str` | Repository identification |
| `url` | `str` | Canonical repository URL |
| `local_path` | `Path` | Local clone/processing path |
| `slug` | `str` | Short identifier for the repository |
| `id` | `str` | Unique query identifier (UUID) |
| `branch`, `tag`, `commit` | `str` | Git reference specification |
| `subpath` | `str` | Directory/file path within repository |
| `max_file_size` | `int` | File size limit for processing |
| `ignore_patterns`, `include_patterns` | `set[str]` | File filtering patterns |

**Sources:** [src/gitingest/query_parser.py:79-93](), [src/gitingest/schemas.py]()

## Error Handling and Validation

The parsing system includes comprehensive error handling for common failure modes:

### Common Validation Errors

| Error Type | Trigger | Example |
|------------|---------|---------|
| `ValueError` | Invalid repository URL structure | `https://github.com/user` |
| `ValueError` | Unknown domain | `https://unknown-host.com/user/repo` |
| `ValueError` | Invalid URL scheme | `ftp://github.com/user/repo` |
| `InvalidPatternError` | Invalid pattern characters | `*.py;rm -rf` |
| `ValueError` | Repository not found | `nonexistent-user/nonexistent-repo` |

### Warning Conditions

The system issues warnings for unsupported features while continuing processing:
- Unsupported URL types (issues, pull requests) [src/gitingest/query_parser.py:168-171]()
- Failed remote branch/tag fetching [src/gitingest/query_parser.py:252-255]()

**Sources:** [src/gitingest/query_parser.py:168-177](), [src/gitingest/query_parser.py:252-255](), [src/gitingest/utils/exceptions.py]()

---

# Page: Repository Cloning

# Repository Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitingest/clone.py](src/gitingest/clone.py)
- [src/gitingest/utils/git_utils.py](src/gitingest/utils/git_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_clone.py](tests/test_clone.py)
- [tests/test_git_utils.py](tests/test_git_utils.py)

</details>



This document covers the Git repository cloning mechanisms within the gitingest system, including authentication, branch handling, and specialized cloning features. The repository cloning component is responsible for downloading remote Git repositories to local temporary directories where they can be processed by the content ingestion pipeline.

For information about parsing user input into cloning parameters, see [Query Parsing and Validation](#3.1). For details on what happens after cloning is complete, see [Content Ingestion](#3.3).

## Overview

The repository cloning system handles the process of downloading Git repositories from remote hosts to local file system locations. It supports various Git operations including shallow clones, sparse checkout, submodule inclusion, and authentication with private repositories.

```mermaid
graph TD
    subgraph "Input"
        CONFIG["CloneConfig"]
        TOKEN["GitHub Token"]
    end
    
    subgraph "Validation"
        ENSURE_GIT["ensure_git_installed()"]
        CHECK_REPO["check_repo_exists()"]
        ENSURE_DIR["ensure_directory()"]
    end
    
    subgraph "Clone Operations"
        BUILD_CMD["Build git clone command"]
        CLONE["git clone execution"]
        SPARSE["sparse-checkout set"]
        CHECKOUT["git checkout commit"]
    end
    
    subgraph "Output"
        LOCAL_PATH["Local Repository Path"]
    end
    
    CONFIG --> CHECK_REPO
    TOKEN --> CHECK_REPO
    CHECK_REPO --> ENSURE_GIT
    ENSURE_GIT --> ENSURE_DIR
    ENSURE_DIR --> BUILD_CMD
    BUILD_CMD --> CLONE
    CLONE --> SPARSE
    SPARSE --> CHECKOUT
    CHECKOUT --> LOCAL_PATH
    
    CONFIG --> BUILD_CMD
    TOKEN --> BUILD_CMD
```

**Repository Cloning Process Flow**

The cloning process follows a structured pipeline that validates inputs, constructs appropriate Git commands, and executes them with proper error handling and timeout management.

Sources: [src/gitingest/clone.py:24-97]()

## CloneConfig Schema

The `CloneConfig` dataclass defines the configuration parameters for repository cloning operations. It encapsulates all necessary information for cloning a repository with specific constraints and options.

| Field | Type | Description |
|-------|------|-------------|
| `url` | `str` | The URL of the Git repository to clone |
| `local_path` | `str` | The local directory where the repository will be cloned |
| `commit` | `str \| None` | The specific commit hash to check out after cloning |
| `branch` | `str \| None` | The branch to clone |
| `tag` | `str \| None` | The tag to clone |
| `subpath` | `str` | The subpath to clone from the repository (default: `"/"`) |
| `blob` | `bool` | Whether the repository is a blob (default: `False`) |
| `include_submodules` | `bool` | Whether to clone submodules (default: `False`) |

```mermaid
graph LR
    subgraph "IngestionQuery"
        IQ_URL["url"]
        IQ_BRANCH["branch"]
        IQ_COMMIT["commit"]
        IQ_TAG["tag"]
        IQ_SUBPATH["subpath"]
        IQ_LOCAL["local_path"]
        IQ_SUBMODULES["include_submodules"]
    end
    
    subgraph "CloneConfig"
        CC_URL["url"]
        CC_BRANCH["branch"]
        CC_COMMIT["commit"]
        CC_TAG["tag"]
        CC_SUBPATH["subpath"]
        CC_LOCAL["local_path"]
        CC_BLOB["blob"]
        CC_SUBMODULES["include_submodules"]
    end
    
    IQ_URL --> CC_URL
    IQ_BRANCH --> CC_BRANCH
    IQ_COMMIT --> CC_COMMIT
    IQ_TAG --> CC_TAG
    IQ_SUBPATH --> CC_SUBPATH
    IQ_LOCAL --> CC_LOCAL
    IQ_SUBMODULES --> CC_SUBMODULES
```

**CloneConfig Extraction from IngestionQuery**

The `extract_clone_config()` method in `IngestionQuery` creates a `CloneConfig` instance from the parsed query parameters, with the `blob` field derived from the `type` field.

Sources: [src/gitingest/schemas/ingestion.py:13-49](), [src/gitingest/schemas/ingestion.py:105-132]()

## Authentication and Repository Validation

The cloning system includes robust authentication handling for private repositories and validation to ensure repositories exist before attempting to clone them.

```mermaid
graph TD
    subgraph "Authentication Flow"
        TOKEN_INPUT["GitHub Token"]
        IS_GITHUB["is_github_host()"]
        CREATE_AUTH["create_git_auth_header()"]
        GIT_CMD["Git Command with Auth"]
    end
    
    subgraph "Repository Validation"
        CHECK_EXISTS["check_repo_exists()"]
        HTTP_HEAD["HTTP HEAD Request"]
        STATUS_CHECK["Status Code Check"]
        VALIDATION_RESULT["Repository Exists"]
    end
    
    TOKEN_INPUT --> IS_GITHUB
    IS_GITHUB --> CREATE_AUTH
    CREATE_AUTH --> GIT_CMD
    
    TOKEN_INPUT --> CHECK_EXISTS
    CHECK_EXISTS --> HTTP_HEAD
    HTTP_HEAD --> STATUS_CHECK
    STATUS_CHECK --> VALIDATION_RESULT
```

**Authentication and Validation Flow**

The system uses GitHub Personal Access Tokens (PAT) for authentication when cloning private repositories. The `check_repo_exists()` function validates repository accessibility before attempting to clone.

### Repository Existence Validation

The `check_repo_exists()` function performs an HTTP HEAD request to verify repository accessibility:

- **200 OK**: Repository exists and is accessible
- **401 Unauthorized**: Authentication required
- **403 Forbidden**: Access denied
- **404 Not Found**: Repository does not exist

Sources: [src/gitingest/clone.py:56-59](), [src/gitingest/utils/git_utils.py:check_repo_exists](), [tests/test_clone.py:91-109]()

## Git Command Construction

The cloning system constructs Git commands dynamically based on the `CloneConfig` parameters. The command construction process handles various scenarios including shallow clones, branch selection, and authentication.

```mermaid
graph TD
    subgraph "Command Building"
        BASE_CMD["git clone --single-branch"]
        ADD_AUTH["Add authentication header"]
        ADD_SUBMODULES["Add --recurse-submodules"]
        ADD_PARTIAL["Add --filter=blob:none --sparse"]
        ADD_SHALLOW["Add --depth=1"]
        ADD_BRANCH["Add --branch <branch/tag>"]
        FINAL_CMD["Final git command"]
    end
    
    subgraph "Conditions"
        HAS_TOKEN["token && is_github_host()"]
        HAS_SUBMODULES["include_submodules"]
        IS_PARTIAL["subpath != '/'"]
        NO_COMMIT["!commit"]
        HAS_TAG["tag"]
        HAS_BRANCH["branch"]
    end
    
    BASE_CMD --> HAS_TOKEN
    HAS_TOKEN -->|Yes| ADD_AUTH
    HAS_TOKEN -->|No| HAS_SUBMODULES
    ADD_AUTH --> HAS_SUBMODULES
    
    HAS_SUBMODULES -->|Yes| ADD_SUBMODULES
    HAS_SUBMODULES -->|No| IS_PARTIAL
    ADD_SUBMODULES --> IS_PARTIAL
    
    IS_PARTIAL -->|Yes| ADD_PARTIAL
    IS_PARTIAL -->|No| NO_COMMIT
    ADD_PARTIAL --> NO_COMMIT
    
    NO_COMMIT -->|Yes| ADD_SHALLOW
    NO_COMMIT -->|No| HAS_TAG
    ADD_SHALLOW --> HAS_TAG
    
    HAS_TAG -->|Yes| ADD_BRANCH
    HAS_TAG -->|No| HAS_BRANCH
    HAS_BRANCH -->|Yes| ADD_BRANCH
    HAS_BRANCH -->|No| FINAL_CMD
    ADD_BRANCH --> FINAL_CMD
```

**Git Command Construction Decision Tree**

The command construction follows a specific order of operations, with each component being conditionally added based on the configuration parameters.

Sources: [src/gitingest/clone.py:61-83]()

## Branch, Tag, and Commit Handling

The cloning system supports multiple ways to specify the desired version of a repository: by branch, tag, or specific commit hash.

### Priority Order

1. **Specific Commit**: When a commit hash is provided, the system performs a full clone followed by a checkout to the specific commit
2. **Tag**: Tags take precedence over branches when both are specified
3. **Branch**: Branches are used for shallow cloning when no commit is specified

```mermaid
graph LR
    subgraph "Version Selection Logic"
        INPUT["CloneConfig"]
        CHECK_COMMIT["commit?"]
        CHECK_TAG["tag?"]
        CHECK_BRANCH["branch?"]
        
        FULL_CLONE["Full Clone"]
        CHECKOUT_COMMIT["git checkout <commit>"]
        
        SHALLOW_TAG["Shallow Clone --branch <tag>"]
        SHALLOW_BRANCH["Shallow Clone --branch <branch>"]
        SHALLOW_DEFAULT["Shallow Clone (default branch)"]
    end
    
    INPUT --> CHECK_COMMIT
    CHECK_COMMIT -->|Yes| FULL_CLONE
    FULL_CLONE --> CHECKOUT_COMMIT
    
    CHECK_COMMIT -->|No| CHECK_TAG
    CHECK_TAG -->|Yes| SHALLOW_TAG
    CHECK_TAG -->|No| CHECK_BRANCH
    CHECK_BRANCH -->|Yes| SHALLOW_BRANCH
    CHECK_BRANCH -->|No| SHALLOW_DEFAULT
```

**Version Selection Decision Flow**

### Branch Handling

The system handles branch names intelligently:
- Default branches (`main`, `master`) are not explicitly specified in the clone command
- Custom branches are specified using the `--branch` parameter
- Branch names with slashes (e.g., `feature/new-feature`) are supported

Sources: [src/gitingest/clone.py:74-82](), [src/gitingest/clone.py:94-96](), [tests/test_clone.py:263-285]()

## Partial Cloning and Sparse Checkout

The system supports partial cloning for scenarios where only a specific subdirectory or file is needed from a repository. This optimization reduces download time and storage requirements.

```mermaid
graph TD
    subgraph "Partial Clone Process"
        DETECT_PARTIAL["subpath != '/'"]
        CLONE_SPARSE["git clone --filter=blob:none --sparse"]
        SPARSE_CHECKOUT["git sparse-checkout set <subpath>"]
        BLOB_ADJUST["Adjust subpath for blob files"]
    end
    
    subgraph "Sparse Checkout Command"
        CREATE_CMD["create_git_command()"]
        RUN_SPARSE["run_command(*cmd, 'sparse-checkout', 'set', subpath)"]
    end
    
    DETECT_PARTIAL -->|Yes| CLONE_SPARSE
    CLONE_SPARSE --> SPARSE_CHECKOUT
    SPARSE_CHECKOUT --> BLOB_ADJUST
    
    SPARSE_CHECKOUT --> CREATE_CMD
    CREATE_CMD --> RUN_SPARSE
```

**Partial Clone and Sparse Checkout Process**

### Sparse Checkout Configuration

The `_checkout_partial_clone()` function configures sparse checkout after the initial clone:

1. **Subpath Processing**: The subpath is stripped of leading slashes
2. **Blob Handling**: For blob URLs, the filename is removed from the subpath
3. **Sparse Checkout**: The `git sparse-checkout set` command is executed with the processed subpath

Sources: [src/gitingest/clone.py:70-71](), [src/gitingest/clone.py:89-91](), [src/gitingest/clone.py:99-115]()

## Submodule Support

The cloning system can optionally include Git submodules when cloning repositories. This feature is controlled by the `include_submodules` parameter in the `CloneConfig`.

When enabled, the `--recurse-submodules` flag is added to the Git clone command, which:
- Clones all submodules referenced in the repository
- Recursively clones nested submodules
- Maintains the submodule structure in the local clone

```mermaid
graph LR
    subgraph "Submodule Handling"
        CONFIG["CloneConfig.include_submodules"]
        CHECK["include_submodules == True"]
        ADD_FLAG["Add --recurse-submodules"]
        CLONE_WITH_SUBS["git clone --recurse-submodules"]
    end
    
    CONFIG --> CHECK
    CHECK -->|Yes| ADD_FLAG
    ADD_FLAG --> CLONE_WITH_SUBS
    CHECK -->|No| CLONE_WITH_SUBS
```

**Submodule Inclusion Logic**

Sources: [src/gitingest/clone.py:67-68](), [tests/test_clone.py:392-413]()

## Error Handling and Timeouts

The cloning system includes comprehensive error handling and timeout management to ensure robust operation.

### Timeout Management

The `clone_repo()` function is decorated with `@async_timeout(DEFAULT_TIMEOUT)` to prevent indefinite blocking:

```python
@async_timeout(DEFAULT_TIMEOUT)
async def clone_repo(config: CloneConfig, *, token: str | None = None) -> None:
```

### Error Scenarios

| Error Type | Condition | Response |
|------------|-----------|----------|
| `ValueError` | Repository not found | "Repository not found. Make sure it is public or that you have provided a valid token." |
| `RuntimeError` | Git command failure | Propagated from `run_command()` |
| `AsyncTimeoutError` | Operation timeout | Wrapped timeout exception |

```mermaid
graph TD
    subgraph "Error Handling Flow"
        START["clone_repo() called"]
        CHECK_REPO["check_repo_exists()"]
        REPO_EXISTS["Repository exists?"]
        RAISE_VALUE_ERROR["raise ValueError"]
        
        RUN_COMMAND["run_command()"]
        COMMAND_SUCCESS["Command successful?"]
        RAISE_RUNTIME_ERROR["raise RuntimeError"]
        
        TIMEOUT_CHECK["Within timeout?"]
        RAISE_TIMEOUT_ERROR["raise AsyncTimeoutError"]
        
        SUCCESS["Clone successful"]
    end
    
    START --> CHECK_REPO
    CHECK_REPO --> REPO_EXISTS
    REPO_EXISTS -->|No| RAISE_VALUE_ERROR
    REPO_EXISTS -->|Yes| RUN_COMMAND
    RUN_COMMAND --> COMMAND_SUCCESS
    COMMAND_SUCCESS -->|No| RAISE_RUNTIME_ERROR
    COMMAND_SUCCESS -->|Yes| TIMEOUT_CHECK
    TIMEOUT_CHECK -->|No| RAISE_TIMEOUT_ERROR
    TIMEOUT_CHECK -->|Yes| SUCCESS
```

**Error Handling Decision Flow**

Sources: [src/gitingest/clone.py:24](), [src/gitingest/clone.py:56-59](), [tests/test_clone.py:137-149](), [tests/test_clone.py:213-225]()

## Directory Management

The cloning system automatically handles directory creation and management:

### Parent Directory Creation

The `ensure_directory()` function creates parent directories if they don't exist:

```python
await ensure_directory(Path(local_path).parent)
```

This ensures that the clone operation will succeed even if the target directory structure doesn't exist.

### Nested Path Support

The system supports deeply nested directory structures and will create all necessary parent directories recursively.

Sources: [src/gitingest/clone.py:53-54](), [tests/test_clone.py:289-309]()

---

# Page: Content Ingestion

# Content Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitingest/entrypoint.py](src/gitingest/entrypoint.py)
- [src/gitingest/ingestion.py](src/gitingest/ingestion.py)
- [src/gitingest/utils/ignore_patterns.py](src/gitingest/utils/ignore_patterns.py)
- [src/gitingest/utils/ingestion_utils.py](src/gitingest/utils/ingestion_utils.py)
- [tests/test_ingestion.py](tests/test_ingestion.py)

</details>



This page documents the content ingestion stage of the core processing pipeline: how a resolved local path (either cloned or already on disk) is traversed, filtered, and assembled into a structured tree of `FileSystemNode` objects. This stage is implemented primarily in `src/gitingest/ingestion.py` and partially orchestrated by `src/gitingest/entrypoint.py`.

For the preceding stage (cloning a remote repository to disk), see [Repository Cloning](#3.2). For the subsequent stage (converting the node tree into formatted text output), see [Output Formatting](#3.4). For the pattern-matching subsystem used during traversal, see [Pattern Matching and Filtering](#6.3).

---

## Role in the Pipeline

The ingestion stage sits between repository cloning and output formatting:

**Pipeline: Core Ingestion Stage**

```mermaid
flowchart LR
    EP["entrypoint.py\ningest_async"]
    GA["_apply_gitignores\n(.gitignore + .gitingestignore)"]
    IQ["ingestion.py\ningest_query"]
    FSN["FileSystemNode tree"]
    FMT["output_formatter.py\nformat_node"]

    EP --> GA
    GA --> IQ
    IQ --> FSN
    FSN --> FMT
```

Sources: [src/gitingest/entrypoint.py:130-148](), [src/gitingest/ingestion.py:21-120]()

---

## Orchestration in `entrypoint.py`

Before `ingest_query` is called, `entrypoint.py` performs two preparatory steps inside the `_clone_repo_if_remote` context manager:

1. **Gitignore loading** — `_apply_gitignores(query)` walks the cloned/local directory and loads patterns from `.gitignore` and `.gitingestignore` files, merging them into `query.ignore_patterns`.
2. **Ingestion call** — `ingest_query(query)` is called and its three-tuple return value is used directly.

### `_apply_gitignores`

[src/gitingest/entrypoint.py:262-272]()

This function iterates over the filenames `".gitignore"` and `".gitingestignore"`, calling `load_ignore_patterns(query.local_path, filename=fname)` for each. The returned pattern sets are merged into `query.ignore_patterns` via `update()`.

The `load_ignore_patterns` function (in `src/gitingest/utils/ignore_patterns.py`) performs a recursive `rglob` over the directory for the given filename, parsing each file via `_parse_ignore_file`. This handles blank lines, comments, negation prefixes (`!`), and root-relative leading slashes (`/`).

Sources: [src/gitingest/entrypoint.py:262-272](), [src/gitingest/utils/ignore_patterns.py:171-240]()

---

## `ingest_query` — Entry Point

[src/gitingest/ingestion.py:21-120]()

`ingest_query` accepts a fully-populated `IngestionQuery` and returns `tuple[str, str, str]` (summary, tree, content). It delegates formatting to `format_node` (see [Output Formatting](#3.4)).

### Dispatch: Single File vs. Directory

| Condition | Behavior |
|---|---|
| `query.type == "blob"` or `query.local_path.is_file()` | Processes a single `FileSystemNode` of type `FILE`, raises `ValueError` if the file has no content |
| Otherwise | Creates a root `FileSystemNode` of type `DIRECTORY` and calls `_process_node` recursively |

For the single-file path, a `FileSystemNode` is created directly from the resolved `path`, with `file_count=1` and size from `path.stat().st_size`. It bypasses all pattern matching and limit checks.

Sources: [src/gitingest/ingestion.py:54-120]()

---

## Recursive Directory Traversal

**Directory traversal and node building**

```mermaid
flowchart TD
    PN["_process_node(node, query, stats)"]
    LE["limit_exceeded(stats, depth)?"]
    ITER["node.path.iterdir()"]
    EX["_should_exclude?\n(ignore_patterns)"]
    IN["_should_include?\n(include_patterns)"]
    SYM["sub_path.is_symlink()\n→ _process_symlink"]
    FILE["sub_path.is_file()\n→ size > max_file_size?\n→ _process_file"]
    DIR["sub_path.is_dir()\n→ child FileSystemNode\n→ recurse _process_node"]
    SORT["node.sort_children()"]
    SKIP_LIMIT["return (stop branch)"]
    SKIP_EX["continue (skip entry)"]
    SKIP_IN["continue (skip entry)"]

    PN --> LE
    LE -->|"True"| SKIP_LIMIT
    LE -->|"False"| ITER
    ITER --> EX
    EX -->|"excluded"| SKIP_EX
    EX -->|"not excluded"| IN
    IN -->|"not included"| SKIP_IN
    IN -->|"included"| SYM
    SYM --> SORT
    IN -->|"included"| FILE
    FILE --> SORT
    IN -->|"included"| DIR
    DIR --> SORT
```

Sources: [src/gitingest/ingestion.py:123-184]()

### `_process_node`

[src/gitingest/ingestion.py:123-184]()

For each entry in `node.path.iterdir()`:

1. Calls `limit_exceeded(stats, depth=node.depth)` — returns immediately if any hard limit is hit.
2. Calls `_should_exclude(sub_path, query.local_path, query.ignore_patterns)` — skips entry if matched.
3. Calls `_should_include(sub_path, query.local_path, query.include_patterns)` — skips entry if patterns are set and the entry does not match (directories always pass this check so their children can be visited).
4. Dispatches to `_process_symlink`, `_process_file`, or recurses into `_process_node` for sub-directories.
5. Calls `node.sort_children()` at the end of iteration.

Empty child directories (those with no matching children after recursion) are **not** appended to the parent node.

---

## File and Symlink Processing

### `_process_file`

[src/gitingest/ingestion.py:216-273]()

Before creating a node:

- Checks `stats.total_files + 1 > MAX_FILES` — logs a warning and returns without adding the file.
- Checks `stats.total_size + file_size > MAX_TOTAL_SIZE_BYTES` — logs a warning and returns.

If both checks pass:
- Increments `stats.total_files` and `stats.total_size`.
- Creates a `FileSystemNode` of type `FILE` and appends it to `parent_node.children`.
- Updates `parent_node.size` and `parent_node.file_count`.

Note: there is a separate per-file size check in `_process_node` itself at [src/gitingest/ingestion.py:152-161]() — files larger than `query.max_file_size` are skipped before `_process_file` is even called.

### `_process_symlink`

[src/gitingest/ingestion.py:187-213]()

Creates a `FileSystemNode` of type `SYMLINK`. Does not read the symlink target or validate it. Increments `stats.total_files` and `parent_node.file_count`. No content is read for symlinks.

---

## `FileSystemNode` and `FileSystemStats`

These data classes are defined in `src/gitingest/schemas/` (imported as `from gitingest.schemas import FileSystemNode, FileSystemNodeType, FileSystemStats`).

### `FileSystemNode` fields

| Field | Type | Description |
|---|---|---|
| `name` | `str` | Filename or directory name |
| `type` | `FileSystemNodeType` | `FILE`, `DIRECTORY`, or `SYMLINK` |
| `path` | `Path` | Absolute path on disk |
| `path_str` | `str` | Path relative to `query.local_path`, as a string |
| `size` | `int` | Cumulative size in bytes (files: file size; directories: sum of children) |
| `file_count` | `int` | Number of files in this subtree |
| `dir_count` | `int` | Number of sub-directories in this subtree |
| `depth` | `int` | Depth from the root node (root = 0) |
| `children` | `list[FileSystemNode]` | Child nodes (populated for directories) |
| `content` | `str \| None` | File text content (populated for `FILE` nodes that are readable) |

### `FileSystemStats` fields

| Field | Type | Description |
|---|---|---|
| `total_files` | `int` | Running count of all files added so far |
| `total_size` | `int` | Running total size in bytes of all files added so far |

`FileSystemStats` is instantiated fresh in `ingest_query` for each call and passed through the entire recursive traversal.

Sources: [src/gitingest/ingestion.py:98-120]()

---

## Hard Limits

Limits are defined in `src/gitingest/config.py` and checked by `limit_exceeded`.

### `limit_exceeded`

[src/gitingest/ingestion.py:276-325]()

```mermaid
flowchart TD
    L1["depth > MAX_DIRECTORY_DEPTH?"]
    L2["stats.total_files >= MAX_FILES?"]
    L3["stats.total_size >= MAX_TOTAL_SIZE_BYTES?"]
    RET_T["return True (stop this branch)"]
    RET_F["return False (continue)"]

    L1 -->|"Yes"| RET_T
    L1 -->|"No"| L2
    L2 -->|"Yes"| RET_T
    L2 -->|"No"| L3
    L3 -->|"Yes"| RET_T
    L3 -->|"No"| RET_F
```

| Limit constant | Applies to | Enforced by |
|---|---|---|
| `MAX_DIRECTORY_DEPTH` | Nesting depth of directories | `limit_exceeded`, called at the top of `_process_node` |
| `MAX_FILES` | Total number of files in the result | `limit_exceeded` + early check in `_process_file` |
| `MAX_TOTAL_SIZE_BYTES` | Total byte size of all files | `limit_exceeded` + early check in `_process_file` |
| `MAX_FILE_SIZE` (per-file) | Individual file size, from `query.max_file_size` | Inline check in `_process_node` before `_process_file` |

When `limit_exceeded` returns `True`, the current `_process_node` call returns immediately without processing any more entries in that directory. Children already appended to the parent from prior iterations are retained.

Sources: [src/gitingest/ingestion.py:276-325](), [src/gitingest/ingestion.py:139-161]()

---

## Pattern Filtering

Pattern matching uses `pathspec` with `gitwildmatch` syntax, which matches the semantics of `.gitignore`.

### `_should_exclude` and `_should_include`

Both functions are in `src/gitingest/utils/ingestion_utils.py`.

[src/gitingest/utils/ingestion_utils.py:13-66]()

| Function | Source of patterns | Default behavior when pattern set is empty |
|---|---|---|
| `_should_exclude` | `query.ignore_patterns` | Not called (guarded by `if query.ignore_patterns`) |
| `_should_include` | `query.include_patterns` | Not called (guarded by `if query.include_patterns`) |

Both compute a relative path via `_relative_or_none(path, base_path)`. If `path` is outside `base_path`, `_should_exclude` returns `True` (exclude it) and `_should_include` returns `False` (don't include it).

`_should_include` has a special rule for directories: it always returns `True` regardless of patterns, so that traversal can descend into directories whose children might match.

### Pattern sources merged into `query.ignore_patterns`

```mermaid
flowchart TD
    DEF["DEFAULT_IGNORE_PATTERNS\n(ignore_patterns.py)"]
    CLI["User exclude_patterns\n(CLI / API argument)"]
    GI[".gitignore files\n(all found under local_path)"]
    GII[".gitingestignore files\n(all found under local_path)"]
    PROC["process_patterns\n(pattern_utils.py)"]
    APPLY["_apply_gitignores\n(entrypoint.py)"]
    QIP["query.ignore_patterns\n(IngestionQuery field)"]

    DEF --> PROC
    CLI --> PROC
    PROC --> QIP
    GI --> APPLY
    GII --> APPLY
    APPLY --> QIP
```

Sources: [src/gitingest/entrypoint.py:109-112](), [src/gitingest/entrypoint.py:262-272](), [src/gitingest/utils/ignore_patterns.py:7-168]()

### `DEFAULT_IGNORE_PATTERNS`

[src/gitingest/utils/ignore_patterns.py:7-168]()

A hardcoded `set[str]` in `src/gitingest/utils/ignore_patterns.py` that covers common build artifacts, dependency directories, IDE files, binary formats, and version control metadata. Notable entries include:

- Language-specific: `__pycache__`, `node_modules`, `*.class`, `*.pyc`, `Cargo.lock`, etc.
- Build outputs: `build/`, `dist/`, `target/`, `obj/`, `bin/`
- VCS metadata: `.git`, `.svn`, `.hg`, `.gitignore`, `.gitattributes`
- Binary/media: `*.png`, `*.jpg`, `*.pdf`, `*.mp4`, `*.exe`, `*.dll`
- Tool caches: `.mypy_cache`, `.ruff_cache`, `.pytest_cache`, `.venv`
- Output file: `digest.txt`

---

## Complete Call Graph

**ingestion.py call graph**

```mermaid
flowchart TD
    IA["ingest_async\n(entrypoint.py)"]
    AG["_apply_gitignores\n(entrypoint.py)"]
    IQ["ingest_query\n(ingestion.py)"]
    PN["_process_node\n(ingestion.py)"]
    PF["_process_file\n(ingestion.py)"]
    PS["_process_symlink\n(ingestion.py)"]
    LE["limit_exceeded\n(ingestion.py)"]
    SE["_should_exclude\n(ingestion_utils.py)"]
    SI["_should_include\n(ingestion_utils.py)"]
    FN["format_node\n(output_formatter.py)"]
    LIP["load_ignore_patterns\n(ignore_patterns.py)"]

    IA --> AG
    AG --> LIP
    IA --> IQ
    IQ --> PN
    PN --> LE
    PN --> SE
    PN --> SI
    PN --> PF
    PN --> PS
    PN --> PN
    IQ --> FN
```

Sources: [src/gitingest/entrypoint.py:130-148](), [src/gitingest/ingestion.py:21-184]()

---

## Output

After traversal completes, `ingest_query` passes the populated root `FileSystemNode` to `format_node(root_node, query=query)`, which produces the `(summary, tree, content)` tuple. See [Output Formatting](#3.4) for how that conversion works.

The temporary clone directory (when ingesting a remote URL) is deleted by `_clone_repo_if_remote` via `shutil.rmtree` after `ingest_query` returns, using `_handle_remove_readonly` as an error handler for read-only files on Windows.

Sources: [src/gitingest/ingestion.py:120](), [src/gitingest/entrypoint.py:275-330]()

---

# Page: Output Formatting

# Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/gitingest/ingestion.py](src/gitingest/ingestion.py)
- [src/gitingest/utils/ingestion_utils.py](src/gitingest/utils/ingestion_utils.py)
- [tests/test_ingestion.py](tests/test_ingestion.py)

</details>



## Purpose and Scope

This page documents `src/gitingest/output_formatter.py` and its role in converting a traversed `FileSystemNode` tree into the three output strings returned by the ingestion pipeline: `summary`, `tree`, and `content`. This is the final stage in the core processing pipeline.

For context on how the `FileSystemNode` tree is built through directory traversal, see the Content Ingestion page ([3.3](#3.3)). For how these three strings are then returned to callers via `ingest()` / `ingest_async()`, see the Python Package API page ([2.4](#2.4)).

---

## Position in the Pipeline

The formatter is invoked at the very end of `ingest_query` in `src/gitingest/ingestion.py`. All pattern filtering, file reading, and size enforcement has already been completed before `format_node` is called.

**Pipeline: traversal output → formatter → final tuple**

```mermaid
flowchart LR
    A["ingest_query()\nsrc/gitingest/ingestion.py"] --> B["FileSystemNode\n(root or single file)"]
    B --> C["format_node(node, query)\nsrc/gitingest/output_formatter.py"]
    C --> D["summary: str"]
    C --> E["tree: str"]
    C --> F["content: str"]
    D & E & F --> G["tuple[str, str, str]"]
```

Sources: [src/gitingest/ingestion.py:94-94](), [src/gitingest/ingestion.py:120-120]()

---

## Entry Point: `format_node`

`format_node` is the single exported function from `src/gitingest/output_formatter.py`. It is imported and called by `ingest_query`:

```python
from gitingest.output_formatter import format_node
```

It accepts a `FileSystemNode` (which may represent either a single file or a full directory tree) and an `IngestionQuery`, and returns a three-element tuple:

| Return position | Variable name | Contents |
|---|---|---|
| 0 | `summary` | Repository metadata, statistics, token estimate |
| 1 | `tree` | ASCII directory/file tree |
| 2 | `content` | Concatenated file contents with path headers |

The two call sites in `ingestion.py` are:

- **Single-file path** — [src/gitingest/ingestion.py:94-94](): called after constructing a single `FileSystemNode` for a blob.
- **Directory path** — [src/gitingest/ingestion.py:120-120](): called after `_process_node` has populated a full `FileSystemNode` tree.

Sources: [src/gitingest/ingestion.py:9-9](), [src/gitingest/ingestion.py:94-94](), [src/gitingest/ingestion.py:120-120]()

---

## The Three Output Strings

### Summary String

The summary is a short human-readable block containing repository metadata and aggregate statistics. Based on the assertions in the test suite, it always includes at least:

- `Repository: <user>/<repo>` — derived from `IngestionQuery.slug`
- `Files analyzed: <n>` — total number of files included in the ingest

Additional statistics documented in the project include:

| Statistic | Source |
|---|---|
| Repository identifier | `IngestionQuery.slug` |
| File count | `FileSystemNode.file_count` |
| Total size (bytes/KB/MB) | `FileSystemNode.size` |
| Estimated token count | Computed via `tiktoken` (see below) |

Sources: [tests/test_ingestion.py:33-36](), [tests/test_ingestion.py:220-223](), [README.md:46-50]()

### Tree String

The tree string is an ASCII representation of the directory hierarchy, rendered from the `FileSystemNode` tree. Directory names appear with a trailing `/`. Only nodes that survived pattern filtering (include/exclude) appear.

Example structure for a typical repository:

```
test_repo/
├── file1.txt
├── file2.py
├── dir1/
│   └── file_dir1.txt
└── src/
    ├── subfile1.txt
    ├── subfile2.py
    └── subdir/
        ├── file_subdir.py
        └── file_subdir.txt
```

The tests verify presence and absence of specific directory entries in this string directly:

```python
assert "test_repo/" in structure
assert "src/" in structure
assert "dir1/" not in structure  # when excluded
```

Sources: [tests/test_ingestion.py:229-234](), [src/gitingest/ingestion.py:96-120]()

### Content String

The content string is a concatenated dump of every included file's text content. Each file is preceded by a header line containing its relative path (relative to `IngestionQuery.local_path`). The test suite checks for these path strings directly in the content output:

```python
assert "src/subfile1.txt" in content
assert "src/subfile2.py" in content
assert "dir1/file_dir1.txt" in content
```

Binary files or files exceeding `max_file_size` are excluded from traversal before the formatter is called, so the formatter only receives readable text content.

Sources: [tests/test_ingestion.py:39-46](), [src/gitingest/ingestion.py:151-162]()

---

## tiktoken Integration

Token count estimation is performed using the [`tiktoken`](https://github.com/openai/tiktoken) library (minimum version `0.7.0`, which introduced `o200k_base` encoding support).

```
tiktoken>=0.7.0  # Support for o200k_base encoding
```

The token count is computed over the output content and reported in the summary string. The `o200k_base` encoding is the tokenizer used by OpenAI's `o200k`-family models, making the estimate directly useful for LLM context-window planning.

| Detail | Value |
|---|---|
| Library | `tiktoken` |
| Minimum version | `0.7.0` |
| Encoding | `o200k_base` |
| Reported in | Summary string |

Sources: [requirements.txt:13-13](), [README.md:47-50]()

---

## Data Flow Diagram

The following diagram maps the data structures to the formatting functions, showing what inputs each formatter consumes.

```mermaid
flowchart TD
    IQ["IngestionQuery\n- slug\n- local_path\n- subpath\n- max_file_size"] --> FN["format_node()\nsrc/gitingest/output_formatter.py"]
    FSN["FileSystemNode\n- name\n- type\n- size\n- file_count\n- dir_count\n- children: list[FileSystemNode]\n- content: str"] --> FN

    FN --> FS["format_summary()\n→ summary: str"]
    FN --> FT["format_tree()\n→ tree: str"]
    FN --> FC["format_content()\n→ content: str"]

    FS --> TK["tiktoken.get_encoding('o200k_base')\ntoken count estimation"]
    TK --> FS

    FS --> OUT["tuple[str, str, str]\n(summary, tree, content)"]
    FT --> OUT
    FC --> OUT
```

Sources: [src/gitingest/ingestion.py:9-9](), [src/gitingest/ingestion.py:94-120](), [requirements.txt:13-13]()

---

## Relationship to `FileSystemNode` and `FileSystemStats`

The formatter consumes `FileSystemNode` objects after the traversal is complete. It does **not** interact with `FileSystemStats` directly — that object is only used during traversal to enforce size and file-count limits. By the time `format_node` is called, all the relevant counts and sizes are already stored on the `FileSystemNode` itself (`file_count`, `dir_count`, `size`).

| Object | Used during traversal | Used during formatting |
|---|---|---|
| `FileSystemStats` | ✅ (enforces limits) | ❌ |
| `FileSystemNode` | ✅ (tree is built) | ✅ (tree is rendered) |
| `IngestionQuery` | ✅ (pattern matching) | ✅ (slug, path info) |

Sources: [src/gitingest/ingestion.py:105-120](), [src/gitingest/ingestion.py:9-11]()

---

## Single-File vs. Directory Formatting

`format_node` handles both cases. The branching logic in `ingest_query` determines which kind of `FileSystemNode` is passed in:

```mermaid
flowchart TD
    IQ2["ingest_query(query)"] --> B2{"query.type == 'blob'\nor local_path.is_file()?"}
    B2 -->|"Yes"| SF["Build single FileSystemNode\n(type=FILE)\nCall format_node(file_node, query)"]
    B2 -->|"No"| DIR["Build root FileSystemNode\n(type=DIRECTORY)\nRun _process_node() recursively\nCall format_node(root_node, query)"]
    SF --> OUT2["tuple[str, str, str]"]
    DIR --> OUT2
```

For a single file, the tree string contains only the one file entry; the content string contains only that file's content.

Sources: [src/gitingest/ingestion.py:62-94](), [src/gitingest/ingestion.py:96-120]()

---

# Page: Web Application Architecture

# Web Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/main.py](src/server/main.py)
- [src/server/models.py](src/server/models.py)
- [src/server/query_processor.py](src/server/query_processor.py)
- [src/server/server_config.py](src/server/server_config.py)
- [src/server/server_utils.py](src/server/server_utils.py)

</details>



This document covers the architecture and components of the FastAPI-based web application that provides the browser-accessible interface for gitingest. The web application serves as one of the four main user interfaces in the gitingest system, offering form-based repository ingestion and results display.

For information about the core processing pipeline that the web application uses, see [Core Processing Pipeline](#3). For details about the CLI interface, see [Command Line Interface](#2.1). For browser extension integration, see [Browser Extensions](#2.3).

## System Overview

The web application follows a modern client-server architecture with a FastAPI backend serving both API endpoints and rendered HTML templates. The system processes user input through a multi-stage pipeline and returns formatted results optimized for LLM consumption.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client_Layer" ["Client Layer"]
        Browser["Browser"]
        Templates["Jinja2_Templates"]
        JavaScript["JavaScript_Utils"]
        CSS["Static_Assets"]
    end
    
    subgraph "Server_Layer" ["Server Layer"]
        FastAPI["FastAPI_App"]
        Routers["API_Routers"]
        Middleware["Middleware_Stack"]
        StaticFiles["StaticFiles_Mount"]
    end
    
    subgraph "Processing_Layer" ["Processing Layer"]
        QueryProcessor["query_processor.py"]
        EntryPoint["entrypoint.py"]
        CoreEngine["Core_Processing_Engine"]
    end
    
    subgraph "External_Services" ["External Services"]
        GitHub["GitHub_API"]
        GitRepos["Git_Repositories"]
    end
    
    Browser --> Templates
    Templates --> JavaScript
    JavaScript --> FastAPI
    FastAPI --> Routers
    Routers --> QueryProcessor
    QueryProcessor --> EntryPoint
    EntryPoint --> CoreEngine
    CoreEngine --> GitHub
    CoreEngine --> GitRepos
    FastAPI --> Middleware
    FastAPI --> StaticFiles
    StaticFiles --> CSS
    
    Templates --> Browser
    JavaScript --> Browser
    Routers --> Templates
```

**Sources:** [src/server/main.py:1-165](), [src/server/query_processor.py:1-205](), [src/static/js/utils.js:1-382]()

## Backend Server Architecture

The FastAPI application serves as the core web server, handling both API requests and template rendering. The server is configured with middleware for security, rate limiting, and static file serving.

### FastAPI Application Structure

```mermaid
graph TB
    subgraph "Application_Setup" ["Application Setup"]
        app["FastAPI(lifespan=lifespan)"]
        limiter["limiter_state"]
        middleware["TrustedHostMiddleware"]
        exception_handler["RateLimitExceeded_handler"]
    end
    
    subgraph "Router_System" ["Router System"]
        index_router["index_router"]
        ingest_router["ingest_router"] 
        dynamic_router["dynamic_router"]
    end
    
    subgraph "Static_System" ["Static System"]
        static_mount["StaticFiles(/static)"]
        static_dir["src/static/"]
        robots_txt["/robots.txt"]
        llms_txt["/llms.txt"]
    end
    
    subgraph "Health_System" ["Health System"]
        health_check["/health"]
        head_root["/"]
        openapi["/api"]
        swagger_ui["/docs"]
    end
    
    app --> limiter
    app --> middleware
    app --> exception_handler
    app --> index_router
    app --> ingest_router
    app --> dynamic_router
    app --> static_mount
    static_mount --> static_dir
    app --> robots_txt
    app --> llms_txt
    app --> health_check
    app --> head_root
    app --> openapi
    app --> swagger_ui
```

**Sources:** [src/server/main.py:22-46](), [src/server/main.py:162-164]()

### Core Endpoints

| Endpoint | Method | Purpose | Handler |
|----------|---------|---------|---------|
| `/` | GET | Main form page | `index_router` |
| `/api/ingest` | POST | Process repository requests | `ingest_router` |
| `/api/download/file/{ingest_id}` | GET | Download full digest | `dynamic_router` |
| `/health` | GET | Health check | `health_check()` |
| `/docs` | GET | API documentation | `custom_swagger_ui()` |
| `/api` | GET | OpenAPI schema | `openapi_json_get()` |

**Sources:** [src/server/main.py:48-158]()

## Frontend Components

The frontend consists of Jinja2 templates, JavaScript utilities, and static assets that provide an interactive user interface for repository ingestion.

### Template Architecture

```mermaid
graph TB
    subgraph "Template_Hierarchy" ["Template Hierarchy"]
        base_jinja["base.jinja"]
        navbar["navbar.jinja"]
        footer["footer.jinja"]
        git_form["git_form.jinja"]
        result["result.jinja"]
        components["tailwind_components.html"]
    end
    
    subgraph "JavaScript_Layer" ["JavaScript Layer"]
        utils_js["utils.js"]
        index_js["index.js"]
        posthog_js["posthog.js"]
    end
    
    subgraph "Static_Assets" ["Static Assets"]
        favicons["favicons/"]
        og_image["og-image.png"]
        robots["robots.txt"]
        llms["llms.txt"]
    end
    
    base_jinja --> navbar
    base_jinja --> footer
    base_jinja --> components
    base_jinja --> utils_js
    base_jinja --> index_js
    base_jinja --> posthog_js
    git_form --> base_jinja
    result --> base_jinja
    base_jinja --> favicons
    base_jinja --> og_image
```

**Sources:** [src/server/templates/base.jinja:1-71]()

### JavaScript Functionality

The client-side JavaScript provides interactive features for form submission, result display, and file selection.

```mermaid
graph TB
    subgraph "Form_Handling" ["Form Handling"]
        handleSubmit["handleSubmit()"]
        collectFormData["collectFormData()"]
        setButtonLoadingState["setButtonLoadingState()"]
    end
    
    subgraph "Result_Management" ["Result Management"]
        showLoading["showLoading()"]
        showResults["showResults()"]
        showError["showError()"]
        handleSuccessfulResponse["handleSuccessfulResponse()"]
    end
    
    subgraph "File_Operations" ["File Operations"]
        toggleFile["toggleFile()"]
        getFileName["getFileName()"]
        copyText["copyText()"]
        copyFullDigest["copyFullDigest()"]
        downloadFullDigest["downloadFullDigest()"]
    end
    
    subgraph "UI_Components" ["UI Components"]
        initializeSlider["initializeSlider()"]
        logSliderToSize["logSliderToSize()"]
        formatSize["formatSize()"]
        setupGlobalEnterHandler["setupGlobalEnterHandler()"]
    end
    
    handleSubmit --> collectFormData
    handleSubmit --> setButtonLoadingState
    handleSubmit --> showLoading
    handleSubmit --> handleSuccessfulResponse
    handleSuccessfulResponse --> showResults
    toggleFile --> getFileName
    copyText --> copyFullDigest
    downloadFullDigest --> copyFullDigest
    initializeSlider --> logSliderToSize
    initializeSlider --> formatSize
```

**Sources:** [src/static/js/utils.js:124-382]()

## Request Processing Flow

The web application processes repository ingestion requests through a structured pipeline that validates input, processes the repository, and returns formatted results.

### API Request Flow

```mermaid
sequenceDiagram
    participant Browser
    participant FastAPI
    participant QueryProcessor
    participant ParseQuery
    participant CloneRepo
    participant IngestQuery
    participant Response
    
    Browser->>FastAPI: POST /api/ingest
    FastAPI->>QueryProcessor: process_query()
    QueryProcessor->>ParseQuery: parse_query()
    ParseQuery->>QueryProcessor: IngestionQuery
    QueryProcessor->>CloneRepo: clone_repo()
    CloneRepo->>QueryProcessor: local_path
    QueryProcessor->>IngestQuery: ingest_query()
    IngestQuery->>QueryProcessor: summary, tree, content
    QueryProcessor->>Response: IngestSuccessResponse
    Response->>FastAPI: JSON response
    FastAPI->>Browser: JSON with results
```

**Sources:** [src/server/query_processor.py:17-132]()

### Query Processing Parameters

The `process_query()` function accepts several parameters that control repository processing:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `input_text` | `str` | Repository URL or path | Required |
| `slider_position` | `int` | Max file size slider position | Required |
| `pattern_type` | `str` | Include or exclude patterns | `"exclude"` |
| `pattern` | `str` | Pattern string | `""` |
| `token` | `str \| None` | GitHub PAT for private repos | `None` |

**Sources:** [src/server/query_processor.py:17-52]()

## Response Models

The web application uses structured response models to ensure consistent API responses and proper error handling.

### Response Structure

```mermaid
graph TB
    subgraph "Response_Types" ["Response Types"]
        IngestResponse["IngestResponse"]
        IngestSuccessResponse["IngestSuccessResponse"]
        IngestErrorResponse["IngestErrorResponse"]
    end
    
    subgraph "Success_Fields" ["Success Response Fields"]
        repo_url["repo_url"]
        short_repo_url["short_repo_url"]
        summary["summary"]
        ingest_id["ingest_id"]
        tree["tree"]
        content["content"]
        default_max_file_size["default_max_file_size"]
        pattern_type_field["pattern_type"]
        pattern_field["pattern"]
    end
    
    subgraph "Error_Fields" ["Error Response Fields"]
        error["error"]
    end
    
    IngestResponse --> IngestSuccessResponse
    IngestResponse --> IngestErrorResponse
    IngestSuccessResponse --> repo_url
    IngestSuccessResponse --> short_repo_url
    IngestSuccessResponse --> summary
    IngestSuccessResponse --> ingest_id
    IngestSuccessResponse --> tree
    IngestSuccessResponse --> content
    IngestSuccessResponse --> default_max_file_size
    IngestSuccessResponse --> pattern_type_field
    IngestSuccessResponse --> pattern_field
    IngestErrorResponse --> error
```

**Sources:** [src/server/models.py](), [src/server/query_processor.py:121-131]()

## Static File Management

The web application serves static assets including CSS, JavaScript, images, and configuration files through FastAPI's static file mounting system.

### Static File Structure

```mermaid
graph TB
    subgraph "Static_Mount" ["Static File Mount"]
        static_files["StaticFiles(/static)"]
        static_dir["src/static/"]
    end
    
    subgraph "Asset_Categories" ["Asset Categories"]
        js_files["js/utils.js, index.js"]
        favicons["favicons/favicon.ico"]
        images["og-image.png"]
        config_files["robots.txt, llms.txt"]
    end
    
    subgraph "Content_Types" ["Content Types"]
        javascript["application/javascript"]
        png_images["image/png"]
        text_plain["text/plain"]
    end
    
    static_files --> static_dir
    static_dir --> js_files
    static_dir --> favicons
    static_dir --> images
    static_dir --> config_files
    js_files --> javascript
    favicons --> png_images
    images --> png_images
    config_files --> text_plain
```

**Sources:** [src/server/main.py:31-32](), [src/server/main.py:76-105]()

## Error Handling and Logging

The web application implements comprehensive error handling with structured logging and user-friendly error messages.

### Error Processing Flow

```mermaid
graph TB
    subgraph "Error_Detection" ["Error Detection"]
        parse_error["Parse Error"]
        clone_error["Clone Error"]
        ingest_error["Ingest Error"]
        validation_error["Validation Error"]
    end
    
    subgraph "Error_Handling" ["Error Handling"]
        catch_exception["catch Exception"]
        print_error["_print_error()"]
        return_error["IngestErrorResponse"]
    end
    
    subgraph "Logging_System" ["Logging System"]
        colored_output["Colors.RED, Colors.BROWN"]
        query_details["_print_query()"]
        error_message["str(exc)"]
    end
    
    parse_error --> catch_exception
    clone_error --> catch_exception
    ingest_error --> catch_exception
    validation_error --> catch_exception
    catch_exception --> print_error
    print_error --> colored_output
    print_error --> query_details
    catch_exception --> return_error
    return_error --> error_message
```

**Sources:** [src/server/query_processor.py:95-102](), [src/server/query_processor.py:162-182]()

## Security and Rate Limiting

The web application implements several security measures including trusted host middleware, rate limiting, and input validation.

### Security Architecture

```mermaid
graph TB
    subgraph "Security_Layers" ["Security Layers"]
        TrustedHostMiddleware["TrustedHostMiddleware"]
        RateLimiter["slowapi.limiter"]
        InputValidation["validate_github_token()"]
        CORS["Cross-Origin Handling"]
    end
    
    subgraph "Configuration" ["Configuration"]
        allowed_hosts["ALLOWED_HOSTS env var"]
        default_hosts["gitingest.com, localhost"]
        rate_limits["Request Rate Limits"]
        token_validation["GitHub PAT Validation"]
    end
    
    subgraph "Request_Processing" ["Request Processing"]
        host_check["Host Header Check"]
        rate_check["Rate Limit Check"]
        token_check["Token Validation"]
        input_sanitization["Input Sanitization"]
    end
    
    TrustedHostMiddleware --> allowed_hosts
    TrustedHostMiddleware --> default_hosts
    RateLimiter --> rate_limits
    InputValidation --> token_validation
    allowed_hosts --> host_check
    rate_limits --> rate_check
    token_validation --> token_check
    host_check --> input_sanitization
    rate_check --> input_sanitization
    token_check --> input_sanitization
```

**Sources:** [src/server/main.py:35-45](), [src/server/main.py:24-27](), [src/server/query_processor.py:63-64]()

---

# Page: Backend Server

# Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/main.py](src/server/main.py)
- [src/server/routers/dynamic.py](src/server/routers/dynamic.py)
- [src/server/routers/index.py](src/server/routers/index.py)
- [src/server/server_config.py](src/server/server_config.py)
- [src/server/server_utils.py](src/server/server_utils.py)
- [src/server/templates/components/footer.jinja](src/server/templates/components/footer.jinja)

</details>



This page covers the FastAPI application initialization, middleware stack, Sentry error tracking, Prometheus metrics, static file serving, router registration, and server-level configuration housed in `src/server/main.py` and `src/server/server_config.py`.

For the API endpoint logic (request handling, rate limiting, S3 caching), see [API Processing](#4.3) and [S3 Storage and Caching](#4.4). For frontend templates and JavaScript, see [Frontend Components](#4.2).

---

## Application Initialization

The entry point for the web server is `src/server/main.py`. It is loaded when the package is run with `python -m server`. Initialization happens in this order at module load time:

1. Environment variables are loaded from `.env` via `load_dotenv()`.
2. Sentry SDK is conditionally initialized.
3. The `FastAPI` app instance is created.
4. The rate-limit exception handler is registered.
5. The Prometheus metrics server thread is conditionally started.
6. Static files are mounted.
7. `TrustedHostMiddleware` is added.
8. The three routers (`index`, `ingest`, `dynamic`) are included.

**Startup Sequence Diagram**

```mermaid
flowchart TD
    A["python -m server"] --> B["load_dotenv()"]
    B --> C{"GITINGEST_SENTRY_ENABLED\nset?"}
    C -->|"yes, and DSN present"| D["sentry_sdk.init(...)"]
    C -->|"no"| E["skip Sentry"]
    D --> F["FastAPI(docs_url=None, redoc_url=None)"]
    E --> F
    F --> G["app.state.limiter = limiter"]
    G --> H["add_exception_handler(RateLimitExceeded, ...)"]
    H --> I{"GITINGEST_METRICS_ENABLED\nset?"}
    I -->|"yes"| J["threading.Thread(target=start_metrics_server).start()"]
    I -->|"no"| K["skip metrics"]
    J --> L["app.mount('/static', StaticFiles(...))"]
    K --> L
    L --> M["add_middleware(TrustedHostMiddleware, ...)"]
    M --> N["app.include_router(index)\napp.include_router(ingest)\napp.include_router(dynamic)"]
```

Sources: [src/server/main.py:1-214]()

---

## FastAPI App Object

The app is created at [src/server/main.py:59]() with Swagger UI and ReDoc disabled (`docs_url=None`, `redoc_url=None`). A custom Swagger UI is served at `/docs` via the `custom_swagger_ui` endpoint using a Jinja2 template (`swagger_ui.jinja`) instead.

```
app = FastAPI(docs_url=None, redoc_url=None)
```

The `limiter` object (from `server_utils.py`) is attached to `app.state.limiter` so `slowapi` can discover it.

Sources: [src/server/main.py:58-63](), [src/server/server_utils.py:14-15]()

---

## Middleware

### TrustedHostMiddleware

`TrustedHostMiddleware` from Starlette enforces that all incoming HTTP requests carry a `Host` header matching an allowlist. Requests with unrecognized hosts receive a `400` response before reaching any route handler.

The allowlist is configured via the `ALLOWED_HOSTS` environment variable:

| Configuration | Value |
|---|---|
| `ALLOWED_HOSTS` env set | Comma-separated list, split and used directly |
| `ALLOWED_HOSTS` env not set | `["gitingest.com", "*.gitingest.com", "localhost", "127.0.0.1"]` |

The middleware is added at [src/server/main.py:92]():

```python
app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)
```

Sources: [src/server/main.py:82-92]()

### Rate Limiting

Rate limiting is handled by `slowapi`. The `Limiter` is initialized in `src/server/server_utils.py` using `get_remote_address` as the key function, meaning limits are applied per client IP address.

The custom `rate_limit_exception_handler` function delegates to `slowapi`'s built-in `_rate_limit_exceeded_handler` for `RateLimitExceeded` exceptions and re-raises all other exceptions. It is registered at [src/server/main.py:63]().

Individual route rate limits (e.g., 10 requests/minute) are declared on the router handlers—see [API Processing](#4.3) for details.

Sources: [src/server/server_utils.py:14-43](), [src/server/main.py:60-63]()

---

## Sentry Integration

Sentry is initialized conditionally. The presence of the `GITINGEST_SENTRY_ENABLED` environment variable (any value) enables the check; if `GITINGEST_SENTRY_DSN` is also set, `sentry_sdk.init()` is called.

| Environment Variable | Default | Purpose |
|---|---|---|
| `GITINGEST_SENTRY_ENABLED` | _(not set)_ | Must be set (any value) to enable Sentry |
| `GITINGEST_SENTRY_DSN` | _(not set)_ | Sentry DSN; initialization is skipped if absent |
| `GITINGEST_SENTRY_TRACES_SAMPLE_RATE` | `1.0` | Fraction of transactions captured for tracing |
| `GITINGEST_SENTRY_PROFILE_SESSION_SAMPLE_RATE` | `1.0` | Fraction of sessions profiled |
| `GITINGEST_SENTRY_PROFILE_LIFECYCLE` | `"trace"` | Profiler lifecycle mode; `"manual"` or `"trace"` |
| `GITINGEST_SENTRY_SEND_DEFAULT_PII` | `"true"` | Whether to include PII (IP, headers) in events |
| `GITINGEST_SENTRY_ENVIRONMENT` | `""` | Sentry environment tag |

If `GITINGEST_SENTRY_PROFILE_LIFECYCLE` is set to anything other than `"manual"` or `"trace"`, it falls back to `"trace"`.

Sources: [src/server/main.py:31-56]()

---

## Prometheus Metrics Server

A separate HTTP server exposing Prometheus metrics runs in a background daemon thread. It is started only when `GITINGEST_METRICS_ENABLED` is set.

| Environment Variable | Default | Purpose |
|---|---|---|
| `GITINGEST_METRICS_ENABLED` | _(not set)_ | Must be set to start the metrics thread |
| `GITINGEST_METRICS_HOST` | `"127.0.0.1"` | Bind address for the metrics server |
| `GITINGEST_METRICS_PORT` | `9090` | Port for the metrics server |

The thread target is `start_metrics_server` from `server.metrics_server`. The thread is marked `daemon=True`, so it terminates when the main process exits.

```mermaid
graph LR
    MainProcess["main.py\n(uvicorn worker)"] -->|"daemon thread"| MetricsThread["start_metrics_server\n(metrics_server.py)"]
    MetricsThread -->|"HTTP :9090"| Prometheus["Prometheus\nscraper"]
```

Sources: [src/server/main.py:65-74]()

---

## Static File Serving

Static assets (CSS, JavaScript, images, `robots.txt`, `llms.txt`) are served from the `src/static/` directory, mounted at the `/static` URL prefix:

```
static_dir = Path(__file__).parent.parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")
```

[src/server/main.py:77-79]()

Two additional static-like files have dedicated route handlers:

| Route | Handler | File |
|---|---|---|
| `GET /robots.txt` | `robots()` | `static/robots.txt` |
| `GET /llms.txt` | `llm_txt()` | `static/llms.txt` |

Sources: [src/server/main.py:77-152]()

---

## Built-in Endpoints

These endpoints are defined directly on the `app` object in `main.py`, separate from the routers:

| Method | Path | Handler | Description |
|---|---|---|---|
| `GET` | `/health` | `health_check()` | Returns `{"status": "healthy"}` |
| `HEAD` | `/` | `head_root()` | Empty `HTMLResponse` for uptime checks |
| `GET` | `/robots.txt` | `robots()` | Serves `static/robots.txt` |
| `GET` | `/llms.txt` | `llm_txt()` | Serves `static/llms.txt` |
| `GET` | `/docs` | `custom_swagger_ui()` | Renders `swagger_ui.jinja` template |
| `GET` | `/api` | `openapi_json_get()` | Returns OpenAPI schema JSON |
| `POST/PUT/DELETE/...` | `/api` | `openapi_json()` | Returns OpenAPI schema JSON |

Sources: [src/server/main.py:95-213]()

---

## Router Registration

Three routers are included at [src/server/main.py:211-213]():

**Router Registration and Module Mapping**

```mermaid
graph TD
    App["app\n(FastAPI)"] --> IndexRouter["app.include_router(index)\nrouters/index.py\nGET /"]
    App --> IngestRouter["app.include_router(ingest)\nrouters/ingest.py\nPOST /api/ingest\nGET /api/{user}/{repository}"]
    App --> DynamicRouter["app.include_router(dynamic)\nrouters/dynamic.py\nGET /{full_path:path}"]
```

| Router module | Prefix | Key routes |
|---|---|---|
| `routers/index.py` | _(none)_ | `GET /` — home page |
| `routers/ingest.py` | _(none)_ | `POST /api/ingest`, `GET /api/{user}/{repository}` |
| `routers/dynamic.py` | _(none)_ | `GET /{full_path:path}` — catch-all |

The `dynamic` router uses a catch-all path (`/{full_path:path}`) and must be registered last; otherwise it would intercept routes that belong to other routers.

Sources: [src/server/main.py:210-213](), [src/server/routers/index.py:1-37](), [src/server/routers/dynamic.py:1-39]()

---

## Server Configuration (`server_config.py`)

`src/server/server_config.py` provides shared constants and utilities consumed by routers and `main.py`.

### Jinja2 Template Engine

```python
templates_dir = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=templates_dir)
```

[src/server/server_config.py:54-56]()

The `templates` object is imported by all three routers and by `main.py`. Template responses are constructed by calling `templates.TemplateResponse("template_name.jinja", context)`.

### Display Constants

| Constant | Value | Purpose |
|---|---|---|
| `MAX_DISPLAY_SIZE` | `300_000` | Maximum bytes rendered in the browser |
| `DEFAULT_FILE_SIZE_KB` | `5 * 1024` (5 MB) | Default slider value for max file size |
| `MAX_FILE_SIZE_KB` | `100 * 1024` (100 MB) | Maximum slider value for max file size |

### Example Repositories

`EXAMPLE_REPOS` is a list of dicts with `"name"` and `"url"` keys, passed to the home page template as the `examples` context variable. The current entries are: Gitingest, FastAPI, Flask, Excalidraw, and ApiAnalytics.

Sources: [src/server/server_config.py:1-56]()

### Version Information

`get_version_info()` returns a dict with `"version"` and `"version_link"` keys. These are read from environment variables at module load time:

| Environment Variable | Default | Purpose |
|---|---|---|
| `APP_REPOSITORY` | `"https://github.com/coderamp-labs/gitingest"` | Base repository URL |
| `APP_VERSION` | `"unknown"` | Version string (set by CI) |
| `APP_VERSION_URL` | `"https://github.com/coderamp-labs/gitingest"` | Link for the version badge |

If `APP_VERSION_URL` equals `APP_REPOSITORY` or is empty, `version_link` falls back to `{APP_REPOSITORY}/tree/main`. These values are injected into every page's template context and displayed in the footer.

Sources: [src/server/server_config.py:26-51](), [src/server/templates/components/footer.jinja:17-23]()

---

## Module Dependency Map

```mermaid
graph TD
    main["main.py\n(app)"] --> server_utils["server_utils.py\nlimiter\nrate_limit_exception_handler"]
    main --> server_config["server_config.py\ntemplates\nget_version_info"]
    main --> metrics_server["metrics_server.py\nstart_metrics_server"]
    main --> routers_index["routers/index.py\nrouter (index)"]
    main --> routers_ingest["routers/ingest.py\nrouter (ingest)"]
    main --> routers_dynamic["routers/dynamic.py\nrouter (dynamic)"]
    routers_index --> server_config
    routers_dynamic --> server_config
    routers_ingest --> query_processor["query_processor.py\nprocess_query"]
    routers_ingest --> models["models.py\nIngestRequest\nIngestSuccessResponse"]
    server_utils --> slowapi["slowapi\nLimiter\nget_remote_address"]
    main --> sentry_sdk["sentry_sdk\nsentry_sdk.init()"]
```

Sources: [src/server/main.py:1-30](), [src/server/server_config.py:1-10](), [src/server/server_utils.py:1-15]()

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/server/templates/components/git_form.jinja](src/server/templates/components/git_form.jinja)
- [src/server/templates/components/result.jinja](src/server/templates/components/result.jinja)
- [src/static/js/git.js](src/static/js/git.js)
- [src/static/js/git_form.js](src/static/js/git_form.js)
- [src/static/js/navbar.js](src/static/js/navbar.js)
- [src/static/js/utils.js](src/static/js/utils.js)

</details>



This page documents the Jinja2 template components and JavaScript modules that make up the gitingest web UI. It covers the form template, the results display template, and the four JavaScript files that drive their behaviour.

For the FastAPI app that serves these templates and the Jinja2 setup, see [Backend Server](#4.1). For the `/api/ingest` endpoint that the form posts to, see [API Processing](#4.3).

---

## Overview

The frontend is a server-rendered HTML application. Templates are Jinja2 fragments included into full-page layouts. JavaScript is progressively loaded: the page renders synchronously, and JS adds interactivity (form submission via `fetch`, file-tree toggling, copy/download actions).

**Template diagram: Component and Script Relationship**

```mermaid
graph TD
    subgraph "Templates (src/server/templates/components/)"
        GF["git_form.jinja\n(form#ingestForm)"]
        RS["result.jinja\n(div#results-section)"]
    end

    subgraph "JavaScript (src/static/js/)"
        UTILS["utils.js\nhandleSubmit, toggleFile,\ncopyText, copyFullDigest,\ndownloadFullDigest, initializeSlider"]
        GITFORMJS["git_form.js\nchangePattern, toggleAccessSettings"]
        NAVBARJS["navbar.js\nfetchGitHubStars"]
        GITJS["git.js\nauto-submit on pre-filled URL"]
    end

    GF -->|"onsubmit=handleSubmit"| UTILS
    GF -->|"onchange=changePattern\nonchange=toggleAccessSettings"| GITFORMJS
    RS -->|"onclick=copyText\nonclick=copyFullDigest\nonclick=downloadFullDigest\nonclick=toggleFile"| UTILS
    GITJS -->|"calls handleSubmit"| UTILS
    GF -->|"defers git.js, git_form.js"| GITJS
    GF -->|"defers git.js, git_form.js"| GITFORMJS
```

Sources: [src/server/templates/components/git_form.jinja:178-179](), [src/static/js/utils.js:407-411](), [src/static/js/git_form.js:42-43]()

---

## Template Components

### `git_form.jinja`

[src/server/templates/components/git_form.jinja:1-180]()

This template renders the ingestion control panel. It contains the `<form id="ingestForm">` element which is the only form on the page.

**Form fields:**

| Field | Element | Name attribute | Notes |
|---|---|---|---|
| Repository URL | `<input type="text">` | `input_text` | Required; pre-filled by Jinja `repo_url` variable |
| Pattern type | `<select id="pattern_type">` | `pattern_type` | Values: `exclude` / `include`; triggers `changePattern()` |
| Pattern string | `<input type="text" id="pattern">` | `pattern` | Comma-separated globs, e.g. `*.md, src/` |
| File size slider | `<input type="range" id="file_size">` | _(none)_ | Range 1–500; drives `logSliderToSize()` |
| File size (hidden) | `<input type="hidden" id="max_file_size_kb">` | `max_file_size` | Actual KB value written by `initializeSlider()` |
| Private repo toggle | `<input type="checkbox" id="showAccessSettings">` | _(none)_ | Triggers `toggleAccessSettings()` |
| PAT token | `<input type="password" id="token">` | `token` | Hidden by default; shown when checkbox checked |

The form is submitted via `onsubmit="handleSubmit(event, true)"` [src/server/templates/components/git_form.jinja:7](), which intercepts the default browser action and replaces it with a `fetch` POST to `/api/ingest`.

The template also renders example repository buttons [src/server/templates/components/git_form.jinja:162-175]() when the Jinja `show_examples` variable is truthy. Each button calls `submitExample(url)`, which is defined in `git.js`.

The template closes by loading two scripts with `defer` [src/server/templates/components/git_form.jinja:178-179]():
- `/static/js/git.js`
- `/static/js/git_form.js`

`utils.js` and `navbar.js` are loaded by the outer page layout, not by this component.

---

### `result.jinja`

[src/server/templates/components/result.jinja:1-107]()

This template renders the three result panels (all hidden by default via `style="display:none"`). JavaScript in `utils.js` populates and reveals them after a successful API call.

**DOM element inventory:**

| Element ID | Type | Purpose |
|---|---|---|
| `results-error` | `<div>` | Displays error messages (HTML injected by `showError()`) |
| `results-loading` | `<div>` | Spinning loader shown while the API request is in-flight |
| `results-section` | `<div>` | Outer container for all three result panels |
| `result-summary` | `<textarea readonly>` | Summary text (file count, size, token count) |
| `directory-structure-container` | `<div>` | Scrollable container for the tree |
| `directory-structure-content` | `<input type="hidden">` | Stores raw tree string for `copyText('directory-structure')` |
| `directory-structure-pre` | `<pre>` | Parent element; `handleSuccessfulResponse()` fills this with clickable `<pre>` children |
| `result-content` | `<textarea readonly class="result-text">` | Full concatenated file content |

The Copy and Download action buttons are wired to functions in `utils.js` using `onclick` attributes:
- `copyText('directory-structure')` — copies `directory-structure-content` hidden input
- `copyText('result-text')` — copies the `result-content` textarea
- `copyFullDigest()` — concatenates tree + file content and copies all
- `downloadFullDigest()` — triggers a file download using `window.currentDigestUrl`

Sources: [src/server/templates/components/result.jinja:1-107](), [src/static/js/utils.js:58-102](), [src/static/js/utils.js:277-342]()

---

## JavaScript Modules

### `utils.js`

[src/static/js/utils.js:1-412]()

The main module. All exported functions are explicitly attached to `window` at the bottom [src/static/js/utils.js:407-411]() so that Jinja `onclick` attributes can reach them.

**Form submission flow diagram: `handleSubmit`**

```mermaid
sequenceDiagram
    participant "User" as User
    participant "handleSubmit()" as HS
    participant "collectFormData()" as CFD
    participant "setButtonLoadingState()" as SBL
    participant "fetch /api/ingest" as API
    participant "handleSuccessfulResponse()" as HSR
    participant "showError()" as SE

    User->>HS: "submit event (onsubmit or Enter key)"
    HS->>HS: "logSliderToSize() → update max_file_size_kb"
    HS->>HS: "showLoading()"
    HS->>CFD: "collectFormData(form)"
    CFD-->>HS: "json_data {input_text, token, max_file_size, pattern_type, pattern}"
    HS->>SBL: "setButtonLoadingState(btn, true)"
    HS->>API: "POST /api/ingest (JSON)"
    API-->>HS: "response"
    HS->>SBL: "setButtonLoadingState(btn, false)"
    alt "response.ok and no data.error"
        HS->>HSR: "handleSuccessfulResponse(data)"
        HSR->>HSR: "populate result-summary, directory-structure-*, result-content"
        HSR->>HSR: "build clickable <pre> tree lines"
        HSR->>HSR: "scrollIntoView results-section"
    else "error"
        HS->>SE: "showError(msg)"
    end
```

Sources: [src/static/js/utils.js:203-275]()

#### Key Functions

**`collectFormData(form)`** [src/static/js/utils.js:125-140]()

Reads `input_text`, `token`, `max_file_size_kb`, `pattern_type`, and `pattern` from the form DOM and returns a plain object. This object is serialized to JSON for the API call.

**`handleSuccessfulResponse(data)`** [src/static/js/utils.js:171-201]()

Populates the result panel after a successful API response:
1. Sets `result-summary`, `directory-structure-content`, and `result-content` from `data.summary`, `data.tree`, and `data.content`.
2. Splits `data.tree` on newlines and creates one `<pre name="tree-line">` per line inside `directory-structure-pre`. Each line gets an `onclick` handler pointing to `toggleFile(this)`.
3. Stores `data.digest_url` on `window.currentDigestUrl` for use by `downloadFullDigest()`.

**`toggleFile(element)`** [src/static/js/utils.js:30-55]()

Called when a user clicks a line in the directory tree. Uses `getFileName(element)` [src/static/js/utils.js:1-28]() to reconstruct the relative path from the tree indentation (4 spaces per level). Toggles `line-through` and `text-gray-500` CSS classes on the element, and adds or removes the path from the `pattern` input field.

**`copyText(className)`** [src/static/js/utils.js:58-102]()

Accepts either `'directory-structure'` or a CSS class name:
- For `'directory-structure'`, reads from `#directory-structure-content` (the hidden input), not the visible DOM.
- For other values, reads the `.value` of the first matching element.

Provides 1-second visual feedback on the button.

**`copyFullDigest()`** [src/static/js/utils.js:277-299]()

Concatenates `directory-structure-content.value` with `result-text.value` separated by `\n\nFiles Content:\n\n` and writes the combined string to the clipboard.

**`downloadFullDigest()`** [src/static/js/utils.js:301-342]()

Creates a temporary `<a>` element pointing at `window.currentDigestUrl` and triggers a click to download `digest.txt`.

**`initializeSlider()`** [src/static/js/utils.js:355-375]()

Wires the `file_size` range input to `logSliderToSize()`. On each `input` event, converts the linear slider position (1–500) to a file size in KB using a power-law curve and updates both `#size_value` (display) and `#max_file_size_kb` (hidden form field).

**`logSliderToSize(position)`** [src/static/js/utils.js:345-352]()

Maps slider position to KB using:

```
value = exp(log(102400) × (position / 500)^1.5)
```

This gives a range of roughly 1 KB at position 1 to 100 MB at position 500, with a non-linear distribution that favours the lower end.

**State visibility helpers** [src/static/js/utils.js:105-122]()

Three simple functions toggle which `<div>` is visible:

| Function | Shows | Hides |
|---|---|---|
| `showLoading()` | `results-loading` | `results-section`, `results-error` |
| `showResults()` | `results-section` | `results-loading`, `results-error` |
| `showError(msg)` | `results-error` (with injected HTML) | `results-loading`, `results-section` |

---

### `git_form.js`

[src/static/js/git_form.js:1-44]()

Handles two form state transitions that are independent of the main submission flow.

**`changePattern()`** [src/static/js/git_form.js:2-21]()

Called by `onchange` on the `pattern_type` `<select>`. When the user switches between Exclude and Include modes, all `<pre name="tree-line">` elements (except the first two: the header and repository name) have their `line-through` and `text-gray-500` classes removed. The `#pattern` input is also cleared. This ensures the visual state of the tree and the pattern field stay consistent after a mode change.

**`toggleAccessSettings()`** [src/static/js/git_form.js:24-31]()

Called by `onchange` on `#showAccessSettings`. Toggles the `hidden` class on `#accessSettingsContainer` (the PAT token field group). Also adjusts the `lg:mt-0` class on `#exampleRepositories` to avoid a layout gap when the PAT section is shown. Called once on `DOMContentLoaded` to apply the initial state.

---

### `navbar.js`

[src/static/js/navbar.js:1-27]()

Fetches the current GitHub star count for the repository and displays it in the navbar.

**`fetchGitHubStars()`** [src/static/js/navbar.js:8-23]()

Makes a `GET` request to the GitHub API (`/repos/coderamp-labs/gitingest`). On success, writes `formatStarCount(data.stargazers_count)` to `#github-stars`. On failure, hides the star counter element entirely rather than showing a stale or zero count.

**`formatStarCount(count)`** [src/static/js/navbar.js:2-6]()

Formats counts ≥ 1000 as `"X.Xk"`, otherwise returns the number as a plain string.

---

### `git.js`

[src/static/js/git.js:1-33]()

Handles automatic form submission when the page loads with a pre-filled URL — for example, when the user navigates to a URL like `https://gitingest.com/github.com/user/repo` (served by the dynamic router).

On `DOMContentLoaded`, if `#input_text` has a non-empty value, the script waits for `#github-stars` to be populated (via `waitForStars()`) before calling `handleSubmit()`. This prevents a race condition where the star counter fetch and form submission overlap.

`waitForStars()` [src/static/js/git.js:1-12]() polls every 10 ms using `setTimeout` until `#github-stars` has non-zero text content.

---

## DOM Element to Function Mapping

The table below summarises which JavaScript functions read or write each major DOM element.

| DOM ID / Selector | Reads | Writes |
|---|---|---|
| `#input_text` | `collectFormData`, `git.js DOMContentLoaded` | Jinja template |
| `#pattern_type` | `collectFormData` | `changePattern` (cleared indirectly) |
| `#pattern` | `toggleFile`, `collectFormData` | `toggleFile`, `changePattern` |
| `#file_size` | `initializeSlider`, `handleSubmit` | `initializeSlider` (style) |
| `#max_file_size_kb` | `collectFormData`, `handleSubmit` | `initializeSlider` |
| `#token` | `collectFormData` | Jinja template |
| `#showAccessSettings` | `toggleAccessSettings` | — |
| `#accessSettingsContainer` | — | `toggleAccessSettings` |
| `#results-loading` | — | `showLoading`, `showResults`, `showError` |
| `#results-section` | — | `showLoading`, `showResults`, `showError` |
| `#results-error` | — | `showLoading`, `showResults`, `showError` |
| `#result-summary` | — | `handleSuccessfulResponse` |
| `#directory-structure-content` | `copyText`, `copyFullDigest` | `handleSuccessfulResponse` |
| `#directory-structure-pre` | `changePattern`, `toggleFile` | `handleSuccessfulResponse` |
| `#result-content` (.result-text) | `copyFullDigest` | `handleSuccessfulResponse` |
| `#github-stars` | `waitForStars` | `fetchGitHubStars` |
| `window.currentDigestUrl` | `downloadFullDigest` | `handleSuccessfulResponse` |

Sources: [src/static/js/utils.js:1-412](), [src/static/js/git_form.js:1-44](), [src/static/js/navbar.js:1-27](), [src/static/js/git.js:1-33](), [src/server/templates/components/result.jinja:1-107](), [src/server/templates/components/git_form.jinja:1-180]()

---

# Page: API Processing

# API Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitingest/schemas/ingestion.py](src/gitingest/schemas/ingestion.py)
- [src/server/models.py](src/server/models.py)
- [src/server/query_processor.py](src/server/query_processor.py)
- [src/server/routers/ingest.py](src/server/routers/ingest.py)
- [src/server/routers_utils.py](src/server/routers_utils.py)

</details>



This document covers how API requests are processed and responses are generated in the gitingest web application. It focuses on the server-side processing pipeline that transforms user input into formatted repository content, as well as the client-server interaction patterns.

For information about the FastAPI server configuration and middleware, see [Backend Server](#4.1). For details about the frontend components that consume these APIs, see [Frontend Components](#4.2).

## API Endpoint Structure

The gitingest web application exposes several API endpoints through the FastAPI framework. The primary endpoint for repository processing is `/api/ingest`, which handles POST requests containing repository information and processing parameters.

```mermaid
graph TB
    subgraph "FastAPI Application"
        APP["FastAPI app"]
        MAIN["server.main:app"]
        LIMITER["limiter"]
        MIDDLEWARE["TrustedHostMiddleware"]
    end
    
    subgraph "API Endpoints"
        HEALTH["/health"]
        INGEST["/api/ingest"]
        DOWNLOAD["/api/download/file/{ingest_id}"]
        OPENAPI["/api"]
    end
    
    subgraph "Static Resources"
        STATIC["/static"]
        ROBOTS["/robots.txt"]
        LLMS["/llms.txt"]
    end
    
    APP --> HEALTH
    APP --> INGEST
    APP --> DOWNLOAD
    APP --> OPENAPI
    APP --> STATIC
    APP --> ROBOTS
    APP --> LLMS
    
    MAIN --> APP
    LIMITER --> APP
    MIDDLEWARE --> APP
```

**API Endpoints and Code Mapping**

| Endpoint | HTTP Method | Handler | Purpose |
|----------|-------------|---------|---------|
| `/health` | GET | `health_check()` | Server health monitoring |
| `/api/ingest` | POST | `ingest.router` | Repository processing |
| `/api/download/file/{ingest_id}` | GET | `dynamic.router` | File download |
| `/api` | GET | `openapi_json_get()` | OpenAPI schema |
| `/static` | GET | `StaticFiles` | Static asset serving |

Sources: [src/server/main.py:48-165]()

## Request Processing Flow

The core API processing flow follows a pipeline architecture where each stage transforms the input data progressively until a final response is generated.

```mermaid
graph LR
    subgraph "Frontend Request"
        FORM["collectFormData()"]
        FETCH["fetch('/api/ingest')"]
        JSON["JSON.stringify()"]
    end
    
    subgraph "FastAPI Processing"
        ROUTER["ingest.router"]
        LIMITER_CHECK["limiter.limit()"]
        PROCESS["process_query()"]
    end
    
    subgraph "Query Processing Pipeline"
        PARSE["parse_query()"]
        CLONE["clone_repo()"]
        INGEST["ingest_query()"]
        FORMAT["response formatting"]
    end
    
    subgraph "Response Generation"
        SUCCESS["IngestSuccessResponse"]
        ERROR["IngestErrorResponse"]
        RESPONSE["JSONResponse"]
    end
    
    FORM --> FETCH
    FETCH --> JSON
    JSON --> ROUTER
    ROUTER --> LIMITER_CHECK
    LIMITER_CHECK --> PROCESS
    PROCESS --> PARSE
    PARSE --> CLONE
    CLONE --> INGEST
    INGEST --> FORMAT
    FORMAT --> SUCCESS
    FORMAT --> ERROR
    SUCCESS --> RESPONSE
    ERROR --> RESPONSE
```

**Processing Parameters**

The `process_query()` function accepts the following parameters from the frontend:

| Parameter | Type | Description | Frontend Source |
|-----------|------|-------------|----------------|
| `input_text` | `str` | Repository URL or path | `form.querySelector('[name="input_text"]')` |
| `slider_position` | `int` | File size limit position | `document.getElementById('file_size')` |
| `pattern_type` | `str` | Include/exclude pattern type | `document.getElementById('pattern_type')` |
| `pattern` | `str` | File pattern string | `document.getElementById('pattern')` |
| `token` | `str \| None` | GitHub authentication token | `form.querySelector('[name="token"]')` |

Sources: [src/server/query_processor.py:17-132](), [src/static/js/utils.js:125-140]()

## Core Processing Logic

The `process_query()` function in `query_processor.py` orchestrates the entire processing pipeline. It transforms user input into structured data, performs repository operations, and formats the output.

```mermaid
graph TB
    subgraph "Input Validation"
        INPUT["input_text"]
        PATTERN_CHECK["pattern_type validation"]
        TOKEN_VALIDATE["validate_github_token()"]
        SIZE_CALC["log_slider_to_size()"]
    end
    
    subgraph "Query Creation"
        PARSE_QUERY["parse_query()"]
        QUERY_OBJ["IngestionQuery"]
        ENSURE_URL["query.ensure_url()"]
        CLONE_CONFIG["query.extract_clone_config()"]
    end
    
    subgraph "Repository Operations"
        CLONE_REPO["clone_repo()"]
        INGEST_QUERY["ingest_query()"]
        FILE_WRITE["local_txt_file.write()"]
    end
    
    subgraph "Response Formatting"
        CONTENT_CROP["MAX_DISPLAY_SIZE check"]
        SUCCESS_RESP["IngestSuccessResponse"]
        ERROR_RESP["IngestErrorResponse"]
    end
    
    INPUT --> PATTERN_CHECK
    PATTERN_CHECK --> TOKEN_VALIDATE
    TOKEN_VALIDATE --> SIZE_CALC
    SIZE_CALC --> PARSE_QUERY
    PARSE_QUERY --> QUERY_OBJ
    QUERY_OBJ --> ENSURE_URL
    ENSURE_URL --> CLONE_CONFIG
    CLONE_CONFIG --> CLONE_REPO
    CLONE_REPO --> INGEST_QUERY
    INGEST_QUERY --> FILE_WRITE
    FILE_WRITE --> CONTENT_CROP
    CONTENT_CROP --> SUCCESS_RESP
    CONTENT_CROP --> ERROR_RESP
```

**Processing Steps**

1. **Input Validation**: Validates `pattern_type` and GitHub token if provided
2. **Query Parsing**: Creates `IngestionQuery` object with processed parameters
3. **Repository Cloning**: Clones the repository using `clone_repo()`
4. **Content Ingestion**: Extracts repository content using `ingest_query()`
5. **File Generation**: Writes combined content to local `.txt` file
6. **Response Formatting**: Crops content if exceeding `MAX_DISPLAY_SIZE`

Sources: [src/server/query_processor.py:53-132]()

## Response Generation

The API generates two types of responses based on processing outcome: success responses containing repository data, and error responses with diagnostic information.

**Success Response Structure**

```mermaid
graph TB
    subgraph "IngestSuccessResponse"
        REPO_URL["repo_url"]
        SHORT_URL["short_repo_url"]
        SUMMARY["summary"]
        INGEST_ID["ingest_id"]
        TREE["tree"]
        CONTENT["content"]
        FILE_SIZE["default_max_file_size"]
        PATTERN_TYPE["pattern_type"]
        PATTERN["pattern"]
    end
    
    subgraph "Data Sources"
        INPUT_TEXT["input_text"]
        USER_REPO["query.user_name/query.repo_name"]
        INGEST_RESULT["ingest_query() returns"]
        QUERY_ID["query.id"]
        SLIDER_POS["slider_position"]
    end
    
    INPUT_TEXT --> REPO_URL
    USER_REPO --> SHORT_URL
    INGEST_RESULT --> SUMMARY
    INGEST_RESULT --> TREE
    INGEST_RESULT --> CONTENT
    QUERY_ID --> INGEST_ID
    SLIDER_POS --> FILE_SIZE
```

**Error Response Structure**

Error responses are generated when exceptions occur during processing. The system includes comprehensive error handling and logging.

| Error Type | Trigger | Response |
|------------|---------|----------|
| `ValueError` | Invalid `pattern_type` | `IngestErrorResponse(error=str(exc))` |
| `Exception` | General processing error | `IngestErrorResponse(error=str(exc))` |
| Token validation | Invalid GitHub token | Exception from `validate_github_token()` |

Sources: [src/server/query_processor.py:95-102](), [src/server/models.py]()

## Frontend Integration

The frontend JavaScript handles API communication through dedicated functions that manage request lifecycle, loading states, and response processing.

```mermaid
graph TB
    subgraph "Form Handling"
        HANDLE_SUBMIT["handleSubmit()"]
        COLLECT_DATA["collectFormData()"]
        BUTTON_STATE["setButtonLoadingState()"]
    end
    
    subgraph "API Communication"
        FETCH_API["fetch('/api/ingest')"]
        JSON_BODY["JSON.stringify(json_data)"]
        RESPONSE["response.json()"]
    end
    
    subgraph "Response Processing"
        SUCCESS_HANDLER["handleSuccessfulResponse()"]
        ERROR_HANDLER["showError()"]
        LOADING_STATES["showLoading/showResults()"]
    end
    
    subgraph "UI Updates"
        RESULT_DISPLAY["document.getElementById('result-*')"]
        TREE_RENDER["directory structure rendering"]
        COPY_FUNCTIONS["copyText()/copyFullDigest()"]
    end
    
    HANDLE_SUBMIT --> COLLECT_DATA
    COLLECT_DATA --> BUTTON_STATE
    BUTTON_STATE --> FETCH_API
    FETCH_API --> JSON_BODY
    JSON_BODY --> RESPONSE
    RESPONSE --> SUCCESS_HANDLER
    RESPONSE --> ERROR_HANDLER
    SUCCESS_HANDLER --> LOADING_STATES
    ERROR_HANDLER --> LOADING_STATES
    LOADING_STATES --> RESULT_DISPLAY
    RESULT_DISPLAY --> TREE_RENDER
    TREE_RENDER --> COPY_FUNCTIONS
```

**Key Frontend Functions**

| Function | Purpose | API Integration |
|----------|---------|----------------|
| `handleSubmit()` | Form submission handler | Calls `/api/ingest` endpoint |
| `collectFormData()` | Gathers form input data | Prepares request payload |
| `handleSuccessfulResponse()` | Processes successful API response | Updates UI with response data |
| `showError()` | Displays error messages | Shows API error responses |
| `setButtonLoadingState()` | Manages button loading states | Visual feedback during API calls |

Sources: [src/static/js/utils.js:203-247](), [src/static/js/utils.js:125-140](), [src/static/js/utils.js:171-201]()

## Error Handling and Logging

The system implements comprehensive error handling with structured logging for debugging and monitoring purposes.

**Error Flow**

```mermaid
graph TB
    subgraph "Error Detection"
        EXCEPTION["Exception thrown"]
        QUERY_CHECK["query and query.url check"]
        PRINT_ERROR["_print_error()"]
        PRINT_WARN["WARN log message"]
    end
    
    subgraph "Error Response"
        ERROR_RESP["IngestErrorResponse"]
        ERROR_STR["error=str(exc)"]
        FRONTEND_ERROR["data.error check"]
        SHOW_ERROR["showError()"]
    end
    
    subgraph "Logging Components"
        COLORS["Colors.BROWN/RED/END"]
        PRINT_QUERY["_print_query()"]
        URL_LOG["url logging"]
        PARAMS_LOG["parameters logging"]
    end
    
    EXCEPTION --> QUERY_CHECK
    QUERY_CHECK --> PRINT_ERROR
    QUERY_CHECK --> PRINT_WARN
    PRINT_ERROR --> ERROR_RESP
    PRINT_WARN --> ERROR_RESP
    ERROR_RESP --> ERROR_STR
    ERROR_STR --> FRONTEND_ERROR
    FRONTEND_ERROR --> SHOW_ERROR
    
    PRINT_ERROR --> COLORS
    COLORS --> PRINT_QUERY
    PRINT_QUERY --> URL_LOG
    URL_LOG --> PARAMS_LOG
```

**Success Logging**

Successful requests are logged with detailed information including estimated tokens and processing parameters through the `_print_success()` function.

Sources: [src/server/query_processor.py:162-204](), [src/static/js/utils.js:234-246]()

---

# Page: S3 Storage and Caching

# S3 Storage and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.docker/minio/setup.sh](.docker/minio/setup.sh)
- [.env.example](.env.example)
- [compose.yml](compose.yml)
- [src/server/models.py](src/server/models.py)
- [src/server/query_processor.py](src/server/query_processor.py)
- [src/server/s3_utils.py](src/server/s3_utils.py)
- [tests/server/test_flow_integration.py](tests/server/test_flow_integration.py)

</details>



This page documents the S3 storage and caching layer used by the gitingest web server. It covers the `s3_utils.py` module, the `S3Metadata` model, the cache-hit short-circuit in `query_processor.py`, environment variable configuration, and the local MinIO development setup.

For the broader server request lifecycle that calls into this layer, see the Web Application Architecture overview ([4]()). For the API endpoints that trigger ingestion and may return cached results, see API Processing ([4.3]()). For Docker deployment details including the MinIO service definition, see Docker Deployment ([5.4]()).

---

## Overview

When S3 is enabled, the server caches ingestion results as plain-text digest files (`.txt`) and accompanying metadata files (`.json`) in an S3-compatible bucket. On subsequent requests for the same repository at the same commit, the server detects the existing object and returns the cached result without re-cloning or re-ingesting.

The caching system is entirely optional. When `S3_ENABLED` is not set to `"true"`, the server falls back to writing the digest to a local temporary file and serving it via a local download endpoint.

**Request flow with caching:**

```mermaid
flowchart TD
    A["process_query()"] --> B["is_s3_enabled()?"]
    B -->|"No"| C["Clone + Ingest\n(normal path)"]
    B -->|"Yes"| D["resolve_commit()\nvia git ls-remote"]
    D --> E["generate_s3_file_path()"]
    E --> F["check_s3_object_exists()"]
    F -->|"Cache miss"| C
    F -->|"Cache hit"| G["get_metadata_from_s3()"]
    G -->|"Metadata found"| H["IngestSuccessResponse\n(from cache)"]
    G -->|"Metadata not found"| I["IngestSuccessResponse\n(placeholder text)"]
    C --> J["ingest_query()"]
    J --> K["upload_to_s3()\nupload_metadata_to_s3()"]
    K --> L["IngestSuccessResponse\n(freshly computed)"]
```

Sources: [src/server/query_processor.py:46-136](), [src/server/s3_utils.py:34-36]()

---

## Environment Variables

All S3 configuration is injected through environment variables. No configuration file or code change is required to enable or disable the feature.

| Variable | Required | Default | Description |
|---|---|---|---|
| `S3_ENABLED` | No | `"false"` | Set to `"true"` to activate S3 storage |
| `S3_ENDPOINT` | No | — | Custom endpoint URL (e.g., MinIO at `http://minio:9000`) |
| `S3_ACCESS_KEY` | No | — | S3 access key ID |
| `S3_SECRET_KEY` | No | — | S3 secret access key |
| `S3_BUCKET_NAME` | No | `"gitingest-bucket"` | Bucket where digests are stored |
| `S3_REGION` | No | `"us-east-1"` | AWS region (also accepts `AWS_REGION`) |
| `S3_ALIAS_HOST` | No | — | Public CDN or proxy host for generated download URLs |
| `S3_DIRECTORY_PREFIX` | No | — | Optional path prefix prepended to all S3 keys |

These are read by the helper functions `is_s3_enabled`, `get_s3_config`, `get_s3_bucket_name`, `get_s3_alias_host`, and `generate_s3_file_path` in [src/server/s3_utils.py:34-58]().

`get_s3_config` assembles a `dict` of keyword arguments passed directly to `boto3.client("s3", **config)`. Keys with `None` values are stripped before passing [src/server/s3_utils.py:39-47]().

Sources: [src/server/s3_utils.py:34-58](), [.env.example:42-58](), [compose.yml:27-35]()

---

## Data Model: `S3Metadata`

```mermaid
classDiagram
    class S3Metadata {
        +summary: str
        +tree: str
        +content: str
        +model_dump_json(indent) str
        +model_validate_json(data) S3Metadata
    }
```

`S3Metadata` is a Pydantic `BaseModel` defined in [src/server/models.py:119-135](). It carries the three human-readable outputs of an ingestion:

- `summary` — token/size statistics string
- `tree` — rendered directory tree
- `content` — concatenated file contents

It is serialised to JSON and stored alongside the `.txt` digest in S3, allowing subsequent cache hits to reconstruct a full `IngestSuccessResponse` without re-running the pipeline.

Sources: [src/server/models.py:119-135]()

---

## S3 File Path Generation

The function `generate_s3_file_path` in [src/server/s3_utils.py:60-130]() constructs a deterministic S3 key from all parameters that affect the output of an ingestion.

**Key structure:**

```
[<S3_DIRECTORY_PREFIX>/]ingest/<hostname>/<user>/<repo>/<commit>/<patterns_hash>/<user>-<repo>-<subpath_hash>.txt
```

| Path segment | Source |
|---|---|
| `S3_DIRECTORY_PREFIX` | Environment variable (optional) |
| `ingest/` | Hardcoded prefix |
| `<hostname>` | Parsed from `source` URL via `urlparse` |
| `<user>/<repo>` | `user_name`, `repo_name` fields of `IngestionQuery` |
| `<commit>` | Full commit SHA |
| `<patterns_hash>` | SHA-256 (first 16 chars) of sorted include + ignore patterns |
| `<user>-<repo>-<subpath_hash>.txt` | Filename; subpath hashed with SHA-256 (first 16 chars) |

This scheme ensures that two requests differing only in branch (which resolves to the same commit) share a cache entry, while requests with different patterns or subpaths get distinct keys.

**Metadata file path:** the `.txt` extension is replaced with `.json` wherever the metadata key is needed.

Sources: [src/server/s3_utils.py:60-130]()

---

## Core S3 Operations

The module exposes five primary functions consumed by `query_processor.py`:

```mermaid
flowchart LR
    subgraph "s3_utils.py"
        css["check_s3_object_exists(s3_file_path)"]
        gms["get_metadata_from_s3(s3_file_path)"]
        uts["upload_to_s3(content, s3_file_path, ingest_id)"]
        umts["upload_metadata_to_s3(metadata, s3_file_path, ingest_id)"]
        gsfp["generate_s3_file_path(...)"]
    end

    subgraph "query_processor.py"
        cc["_check_s3_cache()"]
        sd["_store_digest_content()"]
    end

    cc --> gsfp
    cc --> css
    cc --> gms
    sd --> gsfp
    sd --> uts
    sd --> umts
```

Sources: [src/server/query_processor.py:16-24](), [src/server/s3_utils.py:149-484]()

### `check_s3_object_exists`

[src/server/s3_utils.py:415-483]()

Issues a `head_object` call (no download) against the configured bucket. Returns `True` on success, `False` on 404, and `False` (with a warning log) on any other exception. Increments one of three Prometheus counters on every call (see [Prometheus Metrics](#prometheus-metrics) below).

### `get_metadata_from_s3`

[src/server/s3_utils.py:345-386]()

Downloads the `.json` sidecar file and deserialises it with `S3Metadata.model_validate_json`. Returns `None` on 404 or any exception. Never raises; failures are logged as warnings.

### `upload_to_s3`

[src/server/s3_utils.py:149-243]()

Uploads the digest text to S3 with `ContentType: text/plain`. The `ingest_id` (a UUID from `IngestionQuery`) is stored as an S3 object tag (`ingest_id=<uuid>`). Returns the public URL, built from `S3_ALIAS_HOST` if set, falling back to the configured endpoint, or to the standard AWS virtual-hosted URL.

Raises `S3UploadError` (a custom exception subclassing `Exception`) on `ClientError` [src/server/s3_utils.py:30-32]().

### `upload_metadata_to_s3`

[src/server/s3_utils.py:246-342]()

Same behaviour as `upload_to_s3` but for the `.json` metadata object. Content type is `application/json`. Also raises `S3UploadError` on failure.

### `create_s3_client`

[src/server/s3_utils.py:133-146]()

Creates a new `boto3.client("s3")` on every call using credentials from `get_s3_config`. No client is cached at module level; a new one is created per operation.

---

## Cache-Hit Short-Circuit in `process_query`

The cache check is performed in `_check_s3_cache` [src/server/query_processor.py:46-136]() and called near the top of `process_query` [src/server/query_processor.py:282-291]().

**Sequence when S3 is enabled:**

```mermaid
sequenceDiagram
    participant "process_query()" as PQ
    participant "_check_s3_cache()" as CSC
    participant "resolve_commit()" as RC
    participant "generate_s3_file_path()" as GSFP
    participant "check_s3_object_exists()" as COE
    participant "get_metadata_from_s3()" as GMS
    participant "S3 / MinIO" as S3

    PQ->>CSC: query, token, pattern params
    CSC->>RC: clone_config, token
    RC-->>CSC: commit SHA (via git ls-remote)
    CSC->>GSFP: url, user, repo, commit, subpath, patterns
    GSFP-->>CSC: s3_file_path
    CSC->>COE: s3_file_path
    COE->>S3: head_object
    S3-->>COE: 200 OK (hit) or 404 (miss)
    alt "Cache hit"
        COE-->>CSC: True
        CSC->>GMS: s3_file_path
        GMS->>S3: get_object (.json)
        S3-->>GMS: S3Metadata JSON
        GMS-->>CSC: S3Metadata
        CSC-->>PQ: IngestSuccessResponse (cached)
        PQ-->>Caller: return early
    else "Cache miss"
        COE-->>CSC: False
        CSC-->>PQ: None
        PQ->>PQ: clone + ingest + store
    end
```

If `_check_s3_cache` raises any exception (e.g., network error, invalid URL), it logs a warning and returns `None`, so `process_query` falls through to the normal clone path.

When `_check_s3_cache` returns `None`, `process_query` completes the full ingestion and then calls `_store_digest_content` [src/server/query_processor.py:139-197](), which uploads both the digest and metadata to S3.

Sources: [src/server/query_processor.py:46-136](), [src/server/query_processor.py:139-197](), [src/server/query_processor.py:229-342]()

---

## URL Generation

After upload, the public download URL is built by `_build_s3_url` [src/server/s3_utils.py:389-402]() and embedded in `IngestSuccessResponse.digest_url`. The priority order:

1. `S3_ALIAS_HOST` + `/` + key — for CDN or reverse-proxy setups
2. `S3_ENDPOINT` + `/` + bucket + `/` + key — for custom endpoints (MinIO)
3. `https://<bucket>.s3.<region>.amazonaws.com/<key>` — standard AWS URL

The same logic is duplicated inside `upload_to_s3` and `upload_metadata_to_s3` for their return values.

`_generate_digest_url` in `query_processor.py` [src/server/query_processor.py:200-226]() reads `query.s3_url` (set after upload) when S3 is enabled, or returns `/api/download/file/<query.id>` for local storage.

Sources: [src/server/s3_utils.py:389-402](), [src/server/query_processor.py:200-226]()

---

## Prometheus Metrics

Three counters are registered at module load in [src/server/s3_utils.py:25-27]():

| Counter name | Incremented when |
|---|---|
| `gitingest_s3_ingest_lookup` | `check_s3_object_exists` is called |
| `gitingest_s3_ingest_hit` | Object found in S3 |
| `gitingest_s3_ingest_miss` | Object not found (404 or exception) |

These are visible on the Prometheus metrics endpoint (`:9090`) alongside the `ingest_counter` defined in `routers/ingest.py`.

Sources: [src/server/s3_utils.py:25-27](), [src/server/s3_utils.py:439-482]()

---

## Exception Handling

| Exception | Location | When raised |
|---|---|---|
| `S3UploadError` | [src/server/s3_utils.py:30-32]() | `boto3` `ClientError` during `put_object` in `upload_to_s3` or `upload_metadata_to_s3` |
| `ValueError` | [src/server/s3_utils.py:107-111]() | `generate_s3_file_path` called with an unparseable URL |
| `ValueError` | [src/server/s3_utils.py:177-180]() | `upload_to_s3` / `upload_metadata_to_s3` called when S3 is disabled |

`_check_s3_cache` wraps its entire body in a broad `except Exception` and logs a warning instead of propagating, so S3 failures during cache lookup degrade gracefully to full re-ingestion [src/server/query_processor.py:131-135]().

Metadata upload failures in `_store_digest_content` are also caught and logged as warnings without failing the request [src/server/query_processor.py:184-189]().

Sources: [src/server/s3_utils.py:30-32](), [src/server/query_processor.py:131-135](), [src/server/query_processor.py:184-189]()

---

## Local Development with MinIO

The `compose.yml` file defines a MinIO service as a local drop-in replacement for S3 [compose.yml:75-112](). The `minio-setup` service runs `.docker/minio/setup.sh` [.docker/minio/setup.sh:1-33]() to:

1. Create the bucket (name from `S3_BUCKET_NAME`, default `gitingest-bucket`)
2. Set the bucket policy to allow anonymous downloads (`mc anonymous set download`)
3. Create a service account with the credentials from `S3_ACCESS_KEY` / `S3_SECRET_KEY`
4. Attach a full-access policy to that user

The `app-dev` service in `compose.yml` sets `S3_ENABLED: "true"` and points at `http://minio:9000`, with `S3_ALIAS_HOST` set to `http://127.0.0.1:9000/gitingest-bucket` so that generated URLs are reachable from the host browser [compose.yml:27-35]().

```mermaid
graph TD
    appdev["app-dev service\n(gitingest application)"]
    minio["minio service\n(MinIO :9000 API, :9001 Console)"]
    setup["minio-setup service\n(minio/mc + setup.sh)"]
    browser["Host Browser"]

    setup -->|"creates bucket + user"| minio
    appdev -->|"depends_on: minio-setup"| setup
    appdev -->|"S3 API calls\nhttp://minio:9000"| minio
    browser -->|"download digest URL\nhttp://127.0.0.1:9000/gitingest-bucket/..."| minio
```

Sources: [compose.yml:27-112](), [.docker/minio/setup.sh:1-33]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [pyproject.toml](pyproject.toml)
- [release-please-config.json](release-please-config.json)

</details>



This page covers the development workflow, testing infrastructure, and deployment strategies for the gitingest system. It documents the project configuration, code quality tools, CI/CD pipelines, and deployment options available to developers and maintainers.

For information about the core processing pipeline, see [Core Processing Pipeline](#3). For web application deployment specifics, see [Web Application Architecture](#4).

## Development Environment Setup

The gitingest project follows standard Python packaging conventions with modern tooling for code quality and testing. The development environment is configured through `pyproject.toml` and includes comprehensive dependency management for both runtime and development needs.

### Development Workflow

```mermaid
graph TD
    DEV["Developer"] --> CLONE["git clone"]
    CLONE --> VENV["python -m venv .venv"]
    VENV --> ACTIVATE["source .venv/bin/activate"]
    ACTIVATE --> INSTALL["pip install -e .[dev]"]
    INSTALL --> PRECOMMIT["pre-commit install"]
    PRECOMMIT --> CODE["Write Code"]
    CODE --> COMMIT["git commit"]
    COMMIT --> HOOKS["pre-commit hooks"]
    HOOKS --> PASS{"Hooks Pass?"}
    PASS -->|No| FIX["Fix Issues"]
    FIX --> COMMIT
    PASS -->|Yes| PUSH["git push"]
    PUSH --> CI["GitHub Actions CI"]
    CI --> MATRIX["Matrix Testing"]
    MATRIX --> DEPLOY["Deployment"]
```

**Development Environment Configuration**

Sources: [pyproject.toml:38-45](), [pyproject.toml:118-125]()

## Project Configuration

The project uses `pyproject.toml` as the single source of truth for configuration, dependencies, and build settings. This includes runtime dependencies, development tooling, and package metadata.

### Dependencies and Build System

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Runtime Dependencies | Core application requirements | [pyproject.toml:7-19]() |
| Development Dependencies | Testing and code quality tools | [pyproject.toml:38-45]() |
| Build System | Package building and distribution | [pyproject.toml:54-60]() |
| Entry Points | CLI command registration | [pyproject.toml:47-48]() |

**Key Runtime Dependencies:**
- `click>=8.0.0` - CLI framework
- `fastapi[standard]>=0.109.1` - Web framework
- `httpx` - HTTP client
- `pathspec>=0.12.1` - Pattern matching
- `pydantic` - Data validation
- `tiktoken>=0.7.0` - Token counting

**Development Dependencies:**
- `pytest` - Testing framework
- `pytest-asyncio` - Async testing support
- `pytest-mock` - Mocking utilities
- `pre-commit` - Git hooks

Sources: [pyproject.toml:1-60](), [requirements.txt:1-11]()

## Code Quality and Testing

The project implements comprehensive code quality enforcement through multiple tools configured in `pyproject.toml`. These tools run both locally via pre-commit hooks and in CI/CD pipelines.

### Code Quality Tools Configuration

```mermaid
graph LR
    COMMIT["git commit"] --> PRECOMMIT["pre-commit"]
    PRECOMMIT --> RUFF["ruff check"]
    PRECOMMIT --> PYLINT["pylint"]
    PRECOMMIT --> ISORT["isort"]
    PRECOMMIT --> BLACK["black"]
    PRECOMMIT --> PYTEST["pytest"]
    
    RUFF --> RUFFCONFIG["[tool.ruff]"]
    PYLINT --> PYLINTCONFIG["[tool.pylint]"]
    ISORT --> ISORTCONFIG["[tool.isort]"]
    PYTEST --> PYTESTCONFIG["[tool.pytest.ini_options]"]
    
    RUFFCONFIG --> PASS{"All Pass?"}
    PYLINTCONFIG --> PASS
    ISORTCONFIG --> PASS
    PYTESTCONFIG --> PASS
    
    PASS -->|No| FAIL["Commit Blocked"]
    PASS -->|Yes| SUCCESS["Commit Allowed"]
```

**Linting Configuration:**
- **Ruff**: Line length 119, comprehensive rule set with specific ignores
- **Pylint**: Max line length 119, disabled rules for common patterns
- **isort**: Black-compatible profile with type ordering

**Testing Configuration:**
- **pytest**: Source path `src/`, test path `tests/`
- **Async support**: Auto mode with function-level scope
- **Coverage**: Integrated with pytest execution

Sources: [pyproject.toml:62-125]()

### Test Infrastructure

The testing framework uses `pytest` with async support and mock utilities. Tests are organized in the `tests/` directory with automatic discovery.

**Test Configuration:**
```toml
[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests/"]
asyncio_mode = "auto"
```

Sources: [pyproject.toml:118-125]()

## CI/CD Pipeline

The CI/CD pipeline is implemented using GitHub Actions with two main workflows: continuous integration testing and security scanning.

### Continuous Integration Workflow

```mermaid
graph TB
    TRIGGER["Push/PR to main"] --> MATRIX["Matrix Strategy"]
    MATRIX --> OS1["ubuntu-latest"]
    MATRIX --> OS2["macos-latest"]
    MATRIX --> OS3["windows-latest"]
    
    OS1 --> PY1["Python 3.8-3.13"]
    OS2 --> PY2["Python 3.8-3.13"]
    OS3 --> PY3["Python 3.8-3.13"]
    
    PY1 --> CHECKOUT1["actions/checkout@v4"]
    PY2 --> CHECKOUT2["actions/checkout@v4"]
    PY3 --> CHECKOUT3["actions/checkout@v4"]
    
    CHECKOUT1 --> SETUP1["actions/setup-python@v5"]
    CHECKOUT2 --> SETUP2["actions/setup-python@v5"]
    CHECKOUT3 --> SETUP3["actions/setup-python@v5"]
    
    SETUP1 --> CACHE1["actions/cache@v4"]
    SETUP2 --> CACHE2["actions/cache@v4"]
    SETUP3 --> CACHE3["actions/cache@v4"]
    
    CACHE1 --> INSTALL1["pip install .[dev]"]
    CACHE2 --> INSTALL2["pip install .[dev]"]
    CACHE3 --> INSTALL3["pip install .[dev]"]
    
    INSTALL1 --> TEST1["pytest"]
    INSTALL2 --> TEST2["pytest"]
    INSTALL3 --> TEST3["pytest"]
    
    TEST1 --> PRECOMMIT["pre-commit/action@v3.0.1"]
    TEST2 --> SUCCESS2["Success"]
    TEST3 --> SUCCESS3["Success"]
    
    PRECOMMIT --> SUCCESS1["Success"]
```

**CI Matrix Configuration:**
- **Operating Systems**: Ubuntu, macOS, Windows
- **Python Versions**: 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- **Caching**: pip cache based on `pyproject.toml` hash
- **Pre-commit**: Runs only on Python 3.13 + Ubuntu

Sources: [.github/workflows/ci.yml:1-51]()

### Security Scanning

The project implements OSSF Scorecard for security assessment with automated SARIF uploads.

**Security Workflow:**
- **Trigger**: Weekly schedule, push to main, branch protection changes
- **Scorecard**: `ossf/scorecard-action@05b42c624433fc40578a4040d5cf5e36ddca8cde`
- **Upload**: GitHub CodeQL SARIF integration
- **Permissions**: Minimal required permissions with write access for security events

Sources: [.github/workflows/scorecard.yml:1-40]()

## Deployment Strategies

The gitingest system supports multiple deployment strategies to accommodate different use cases and environments.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Development"
        DEV["Developer Machine"]
        LOCALTEST["Local Testing"]
        VSCODE["VS Code Debug"]
    end
    
    subgraph "CI/CD"
        GITHUB["GitHub Actions"]
        MATRIX["Matrix Testing"]
        SECURITY["Security Scan"]
        BUILD["Build Artifacts"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI Package"]
        DOCKER["Docker Hub"]
        EXTENSIONS["Browser Extensions"]
        SELFHOST["Self-hosted"]
    end
    
    subgraph "Deployment Targets"
        CLI["Command Line"]
        WEB["Web Service"]
        BROWSER["Browser Extension"]
        PACKAGE["Python Package"]
    end
    
    DEV --> GITHUB
    LOCALTEST --> GITHUB
    VSCODE --> GITHUB
    
    GITHUB --> MATRIX
    MATRIX --> SECURITY
    SECURITY --> BUILD
    
    BUILD --> PYPI
    BUILD --> DOCKER
    BUILD --> EXTENSIONS
    BUILD --> SELFHOST
    
    PYPI --> CLI
    PYPI --> PACKAGE
    DOCKER --> WEB
    EXTENSIONS --> BROWSER
    SELFHOST --> WEB
```

**Package Distribution:**
- **PyPI**: `pip install gitingest` for CLI and Python API
- **Docker**: Containerized web service deployment
- **Browser Extensions**: Chrome Web Store, Firefox Add-ons, Edge Add-ons
- **Self-hosted**: Direct deployment from source

**Entry Points:**
- CLI: `gitingest` command via `gitingest.__main__:main`
- Web: FastAPI server with uvicorn
- Extensions: URL rewriting to web service
- Python API: `from gitingest import ingest`

Sources: [pyproject.toml:47-48](), [pyproject.toml:50-52]()

### Dependency Management

The project uses Dependabot for automated dependency updates with grouped development dependencies.

**Dependabot Configuration:**
```yaml
package-ecosystem: "pip"
schedule: { interval: "weekly" }
groups:
  dev-py:
    dependency-type: "development"
    update-types: ["minor", "patch"]
```

**GitHub Actions Updates:**
- Weekly scanning for action version updates
- Security-focused dependency monitoring
- Automated PR creation for updates

Sources: [.github/dependabot.yml:1-18]()

### Build and Release Process

The build system uses setuptools with automatic package discovery and inclusion of static assets.

**Build Configuration:**
```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[tool.setuptools]
packages = {find = {where = ["src"]}}
include-package-data = true
```

**Release Artifacts:**
- Python wheel distribution
- Source distribution (sdist)
- Docker images
- Browser extension packages

Sources: [pyproject.toml:54-60]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [release-please-config.json](release-please-config.json)

</details>



This page covers the project configuration in `pyproject.toml`: package metadata, runtime and optional dependencies, the CLI entry point declaration, linter and test tool settings, and the release-please versioning setup.

For pre-commit hooks and the test quality pipeline, see page 5.2. For CI/CD workflows and Docker deployment, see pages 5.3 and 5.4.

## Package Metadata

`pyproject.toml` is the single source of truth for package identity. Key fields:

| Field | Value |
|-------|-------|
| `name` | `gitingest` |
| `version` | `0.3.1` (managed by release-please) |
| `requires-python` | `>= 3.8` |
| `license` | MIT (`LICENSE` file) |
| `description` | `CLI tool to analyze and create text dumps of codebases for LLMs` |

The `classifiers` list declares compatibility with Python 3.8–3.13.

Sources: [pyproject.toml:1-36]()

## Dependencies

Dependencies are split into a mandatory core set and two named optional extras.

**Dependency groups in `pyproject.toml`:**

```mermaid
graph TD
    subgraph "pyproject.toml [project]"
        CORE["dependencies\n(always installed)"]
        DEV["optional-dependencies.dev\npip install gitingest[dev]"]
        SERVER["optional-dependencies.server\npip install gitingest[server]"]
    end

    subgraph "Core"
        C1["click>=8.0.0"]
        C2["gitpython>=3.1.0"]
        C3["httpx"]
        C4["loguru>=0.7.0"]
        C5["pathspec>=0.12.1"]
        C6["pydantic"]
        C7["python-dotenv"]
        C8["starlette>=0.40.0"]
        C9["tiktoken>=0.7.0"]
        C10["strenum (python<3.11)"]
        C11["typing_extensions>=4.0.0 (python<3.10)"]
    end

    subgraph "dev extra"
        D1["eval-type-backport"]
        D2["pre-commit"]
        D3["pytest"]
        D4["pytest-asyncio"]
        D5["pytest-mock"]
    end

    subgraph "server extra"
        S1["boto3>=1.28.0"]
        S2["fastapi[standard]>=0.109.1"]
        S3["prometheus-client"]
        S4["sentry-sdk[fastapi]"]
        S5["slowapi"]
        S6["uvicorn>=0.11.7"]
    end

    CORE --> C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9 & C10 & C11
    DEV --> D1 & D2 & D3 & D4 & D5
    SERVER --> S1 & S2 & S3 & S4 & S5 & S6
```

Sources: [pyproject.toml:7-54]()

### Core Runtime Dependencies

| Package | Constraint | Role |
|---------|-----------|------|
| `click` | `>=8.0.0` | CLI argument parsing (`src/gitingest/__main__.py`) |
| `gitpython` | `>=3.1.0` | Git operations in `clone.py` and `git_utils.py` |
| `httpx` | — | HTTP requests (repo existence checks) |
| `loguru` | `>=0.7.0` | Structured logging throughout the package |
| `pathspec` | `>=0.12.1` | `.gitignore`-style pattern matching |
| `pydantic` | — | Schema validation (`IngestionQuery`, `CloneConfig`) |
| `python-dotenv` | — | `.env` file loading |
| `starlette` | `>=0.40.0` | ASGI base; minimum pinned for [GHSA-f96h-pmfr-66vw](https://osv.dev/vulnerability/GHSA-f96h-pmfr-66vw) |
| `tiktoken` | `>=0.7.0` | Token estimation using `o200k_base` encoding |
| `strenum` | conditional `python<3.11` | `StrEnum` backport |
| `typing_extensions` | `>=4.0.0`, `python<3.10` | Backport of newer typing constructs |

Sources: [pyproject.toml:7-19]()

### `server` Optional Extra

The `server` extra adds the web server stack. It is not installed by default and is only needed when running `python -m server`.

| Package | Constraint | Role |
|---------|-----------|------|
| `boto3` | `>=1.28.0` | S3/MinIO client (`s3_utils.py`) |
| `fastapi[standard]` | `>=0.109.1` | HTTP framework; minimum pinned for [PYSEC-2024-38](https://osv.dev/vulnerability/PYSEC-2024-38) |
| `prometheus-client` | — | Metrics endpoint (`:9090`) |
| `sentry-sdk[fastapi]` | — | Error tracking integration |
| `slowapi` | — | Rate limiting (10 req/min) |
| `uvicorn` | `>=0.11.7` | ASGI server; minimum pinned for [PYSEC-2020-150](https://osv.dev/vulnerability/PYSEC-2020-150) |

Sources: [pyproject.toml:47-54]()

### `dev` Optional Extra

| Package | Role |
|---------|------|
| `eval-type-backport` | Evaluates stringified type annotations on older Python |
| `pre-commit` | Manages git hook pipeline |
| `pytest` | Test runner |
| `pytest-asyncio` | `async def` test support |
| `pytest-mock` | `mocker` fixture |

Sources: [pyproject.toml:39-45]()

## CLI Entry Point

The `[project.scripts]` table registers the `gitingest` command:

```
gitingest = "gitingest.__main__:main"
```

When installed, this makes the `gitingest` shell command available, which calls the `main` function in `src/gitingest/__main__.py`. See page 2.1 for full CLI documentation.

Sources: [pyproject.toml:56-57]()

## Build System

```mermaid
graph LR
    subgraph "pyproject.toml [build-system]"
        REQ1["setuptools>=61.0"]
        REQ2["wheel"]
        BACKEND["setuptools.build_meta"]
    end

    subgraph "[tool.setuptools]"
        FIND["packages = find where src/"]
        INC["include-package-data = true"]
    end

    REQ1 & REQ2 --> BACKEND
    BACKEND --> FIND --> INC
```

Packages are auto-discovered under `src/` via `packages = {find = {where = ["src"]}}`. Setting `include-package-data = true` ensures non-Python assets (templates, static files) bundled inside the packages are included in distributions.

Sources: [pyproject.toml:63-69]()

## Tool Configurations

The project includes extensive tool configurations for code quality, formatting, and linting within `pyproject.toml`.

### Linting Configuration

```mermaid
graph TB
    subgraph "Code Quality Tools"
        RUFF["ruff"]
        PYLINT["pylint"]
        ISORT["isort"]
        PYCLN["pycln"]
    end
    
    subgraph "Ruff Configuration"
        RUFF_SELECT["select = ['ALL']"]
        RUFF_IGNORE["ignore = ['D107', 'FIX002', 'TD002']"]
        RUFF_LENGTH["line-length = 119"]
        RUFF_FIX["fix = true"]
    end
    
    subgraph "Pylint Configuration"
        PYLINT_LENGTH["max-line-length = 119"]
        PYLINT_DISABLE["disable = ['too-many-arguments']"]
    end
    
    subgraph "Import Sorting"
        ISORT_PROFILE["profile = 'black'"]
        ISORT_TYPE["order_by_type = true"]
        ISORT_CASE["case-sensitive = true"]
    end
    
    RUFF --> RUFF_SELECT
    RUFF --> RUFF_IGNORE
    RUFF --> RUFF_LENGTH
    RUFF --> RUFF_FIX
    
    PYLINT --> PYLINT_LENGTH
    PYLINT --> PYLINT_DISABLE
    
    ISORT --> ISORT_PROFILE
    ISORT --> ISORT_TYPE
    ISORT --> ISORT_CASE
```

The configuration emphasizes comprehensive linting with Ruff selecting all rules while ignoring specific patterns like missing docstrings for `__init__` methods and TODO-related rules.

**Sources:** [pyproject.toml:62-115]()

### Testing Configuration

The pytest configuration enables automatic test discovery and async support:

```python
[tool.pytest.ini_options]
pythonpath = ["src"]
testpaths = ["tests/"]
python_files = "test_*.py"
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
```

**Sources:** [pyproject.toml:118-125]()

## Pre-commit Hooks

The pre-commit configuration defines a comprehensive pipeline of code quality checks that run automatically before each commit.

### Hook Pipeline

```mermaid
graph TD
    subgraph "File Validation"
        LARGE_FILES["check-added-large-files"]
        CASE_CONFLICT["check-case-conflict"]
        BOM["fix-byte-order-marker"]
        LINE_ENDING["mixed-line-ending"]
        SYMLINKS["destroyed-symlinks"]
    end
    
    subgraph "Python Quality"
        AST["check-ast"]
        DOCSTRING["check-docstring-first"]
        PYUPGRADE["pyupgrade"]
        ABSOLUFY["absolufy-imports"]
        ISORT_HOOK["isort"]
        RUFF_CHECK["ruff-check"]
        RUFF_FORMAT["ruff-format"]
    end
    
    subgraph "Documentation"
        PYDOCLINT["pydoclint"]
        MARKDOWN["markdownlint"]
        DJLINT["djlint-reformat-jinja"]
    end
    
    subgraph "Linting"
        PYLINT_SRC["pylint for source"]
        PYLINT_TESTS["pylint for tests"]
        ESLINT["eslint"]
    end
    
    subgraph "Meta Checks"
        HOOKS_APPLY["check-hooks-apply"]
        USELESS_EXCLUDES["check-useless-excludes"]
    end
    
    LARGE_FILES --> AST
    CASE_CONFLICT --> AST
    BOM --> AST
    LINE_ENDING --> AST
    SYMLINKS --> AST
    
    AST --> DOCSTRING
    DOCSTRING --> PYUPGRADE
    PYUPGRADE --> ABSOLUFY
    ABSOLUFY --> ISORT_HOOK
    ISORT_HOOK --> RUFF_CHECK
    RUFF_CHECK --> RUFF_FORMAT
    
    RUFF_FORMAT --> PYDOCLINT
    PYDOCLINT --> MARKDOWN
    MARKDOWN --> DJLINT
    
    DJLINT --> PYLINT_SRC
    PYLINT_SRC --> PYLINT_TESTS
    PYLINT_TESTS --> ESLINT
    
    ESLINT --> HOOKS_APPLY
    HOOKS_APPLY --> USELESS_EXCLUDES
```

The pipeline includes file validation, Python code quality checks, documentation linting, and meta-validation of the pre-commit configuration itself.

**Sources:** [.pre-commit-config.yaml:1-155]()

### Hook Categories

| Category | Tools | Purpose |
|----------|--------|---------|
| File Validation | `check-added-large-files`, `check-case-conflict` | Prevent problematic files |
| Python Quality | `pyupgrade`, `absolufy-imports`, `ruff` | Code modernization and formatting |
| Documentation | `pydoclint`, `markdownlint`, `djlint` | Documentation quality |
| Linting | `pylint`, `eslint` | Advanced code analysis |
| Meta | `check-hooks-apply`, `check-useless-excludes` | Pre-commit validation |

**Sources:** [.pre-commit-config.yaml:2-154]()

## Default Ignore Patterns

The project includes comprehensive default ignore patterns for various programming languages and development environments through the `DEFAULT_IGNORE_PATTERNS` set.

### Pattern Categories

```mermaid
graph TB
    subgraph "DEFAULT_IGNORE_PATTERNS"
        PYTHON["Python Patterns"]
        JAVASCRIPT["JavaScript/Node Patterns"]
        JAVA["Java Patterns"]
        BINARY["Binary Patterns"]
        VCS["Version Control Patterns"]
        IDE["IDE Patterns"]
        BUILD["Build Artifacts"]
    end
    
    subgraph "Python Examples"
        PY_CACHE["__pycache__"]
        PY_PYTEST[".pytest_cache"]
        PY_MYPY[".mypy_cache"]
        PY_RUFF[".ruff_cache"]
    end
    
    subgraph "JavaScript Examples"
        JS_MODULES["node_modules"]
        JS_BOWER["bower_components"]
        JS_LOCK["package-lock.json"]
        JS_YARN["yarn.lock"]
    end
    
    subgraph "Build Examples"
        BUILD_DIR["build/"]
        DIST_DIR["dist/"]
        TARGET_DIR["target/"]
        EGG_INFO["*.egg-info"]
    end
    
    PYTHON --> PY_CACHE
    PYTHON --> PY_PYTEST
    PYTHON --> PY_MYPY
    PYTHON --> PY_RUFF
    
    JAVASCRIPT --> JS_MODULES
    JAVASCRIPT --> JS_BOWER
    JAVASCRIPT --> JS_LOCK
    JAVASCRIPT --> JS_YARN
    
    BUILD --> BUILD_DIR
    BUILD --> DIST_DIR
    BUILD --> TARGET_DIR
    BUILD --> EGG_INFO
```

The patterns cover multiple programming languages and development environments, providing sensible defaults for repository analysis.

**Sources:** [src/gitingest/utils/ignore_patterns.py:7-168]()

### Pattern Loading System

The `load_ignore_patterns` function implements a hierarchical pattern loading system that walks directory trees and aggregates patterns from multiple ignore files:

```python
def load_ignore_patterns(root: Path, filename: str) -> set[str]
def _parse_ignore_file(ignore_file: Path, root: Path) -> set[str]
```

This system supports Git-style ignore syntax including negation patterns (`!pattern`) and root-relative paths (`/pattern`).

**Sources:** [src/gitingest/utils/ignore_patterns.py:171-241]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/pr-title-check.yml](.github/workflows/pr-title-check.yml)
- [.github/workflows/publish_to_pypi.yml](.github/workflows/publish_to_pypi.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This page covers the local code quality enforcement tools (pre-commit hooks) and the automated test and validation workflows that run on every push and pull request. For information about the broader CI/CD pipeline including Docker builds, releases, and deployment, see [CI/CD Pipeline](#5.3). For project-level configuration such as `pyproject.toml` dependencies and pytest settings, see [Project Configuration](#5.1).

---

## Overview

Quality enforcement in this project operates at two levels:

- **Local (pre-commit):** A set of hooks that run automatically before each `git commit`, preventing malformed or non-conformant code from entering the repository.
- **Remote (GitHub Actions):** Workflows that run the test suite across multiple OS and Python version combinations, validate PR titles, and scan for vulnerable dependencies.

```mermaid
graph TD
    DEV["Developer workstation"]
    COMMIT["git commit"]
    PRECOMMIT[".pre-commit-config.yaml\nhooks run locally"]
    PUSH["git push / pull_request"]

    subgraph "GitHub Actions"
        CI[".github/workflows/ci.yml\npytest matrix + pre-commit"]
        PRTITLE[".github/workflows/pr-title-check.yml\nconventional commit validation"]
        DEPREVIEW[".github/workflows/dependency-review.yml\nvulnerability scan"]
    end

    DEV --> COMMIT
    COMMIT --> PRECOMMIT
    PRECOMMIT -->|"pass"| PUSH
    PUSH --> CI
    PUSH --> PRTITLE
    PUSH --> DEPREVIEW
```

Sources: [.pre-commit-config.yaml:1-174](), [.github/workflows/ci.yml:1-69](), [.github/workflows/pr-title-check.yml:1-21](), [.github/workflows/dependency-review.yml:1-28]()

---

## Pre-commit Hooks

The file [.pre-commit-config.yaml:1-174]() configures the hooks. They are grouped below by the tool that provides them.

### Hook Groups

```mermaid
graph LR
    subgraph "pre-commit-hooks (generic)"
        H1["check-added-large-files\n--maxkb=10000"]
        H2["check-case-conflict"]
        H3["fix-byte-order-marker"]
        H4["mixed-line-ending"]
        H5["destroyed-symlinks"]
        H6["check-ast"]
        H7["end-of-file-fixer"]
        H8["trailing-whitespace"]
        H9["check-docstring-first"]
        H10["requirements-txt-fixer"]
    end

    subgraph "Python formatting / upgrade"
        P1["absolufy-imports\nrelative → absolute"]
        P2["pyupgrade\n--py3-plus --py36-plus"]
        P3["isort\nalphabetical import sort"]
    end

    subgraph "Python linting"
        L1["ruff-check + ruff-format\nastral-sh/ruff-pre-commit"]
        L2["pydoclint\n--style=numpy (src/ only)"]
        L3["pylint (source)\nfiles: ^src/"]
        L4["pylint (tests)\nfiles: ^tests/\n--rcfile=tests/.pylintrc"]
    end

    subgraph "Type annotation enforcement"
        T1["python-check-blanket-noqa"]
        T2["python-check-blanket-type-ignore"]
        T3["python-use-type-annotations"]
    end

    subgraph "Frontend / markup"
        F1["eslint\n*.js files\n--max-warnings=0 --fix"]
        F2["djlint-reformat-jinja\nJinja2 templates"]
        F3["markdownlint\n--disable=line-length\n--ignore=CHANGELOG.md"]
    end

    subgraph "Security"
        S1["gitleaks\nsecret scanning"]
    end

    subgraph "Meta"
        M1["check-hooks-apply"]
        M2["check-useless-excludes"]
    end
```

Sources: [.pre-commit-config.yaml:1-174]()

### Hook Details

| Hook | Tool / Repo | Scope | Key Arguments |
|---|---|---|---|
| `check-added-large-files` | `pre-commit/pre-commit-hooks` | All files | `--maxkb=10000` |
| `check-case-conflict` | `pre-commit/pre-commit-hooks` | All files | — |
| `fix-byte-order-marker` | `pre-commit/pre-commit-hooks` | All files | — |
| `mixed-line-ending` | `pre-commit/pre-commit-hooks` | All files | — |
| `check-ast` | `pre-commit/pre-commit-hooks` | `.py` | — |
| `end-of-file-fixer` | `pre-commit/pre-commit-hooks` | All files | — |
| `trailing-whitespace` | `pre-commit/pre-commit-hooks` | All files | Excludes `CHANGELOG.md` |
| `absolufy-imports` | `MarcoGorelli/absolufy-imports` | `.py` | — |
| `pyupgrade` | `asottile/pyupgrade` | `.py` | `--py3-plus --py36-plus` |
| `python-check-blanket-noqa` | `pre-commit/pygrep-hooks` | `.py` | — |
| `python-use-type-annotations` | `pre-commit/pygrep-hooks` | `.py` | — |
| `isort` | `PyCQA/isort` | `.py` | — |
| `eslint` | `pre-commit/mirrors-eslint` | `*.js` | `--max-warnings=0 --fix` |
| `djlint-reformat-jinja` | `djlint/djLint` | Jinja templates | — |
| `markdownlint` | `igorshubovych/markdownlint-cli` | `*.md` | `--disable=line-length`, ignores `CHANGELOG.md` |
| `ruff-check` | `astral-sh/ruff-pre-commit` | `.py` | — |
| `ruff-format` | `astral-sh/ruff-pre-commit` | `.py` | — |
| `pydoclint` | `jsh9/pydoclint` | `^src/` | `--style=numpy` |
| `pylint` (source) | `pycqa/pylint` | `^src/` | default `.pylintrc` |
| `pylint` (tests) | `pycqa/pylint` | `^tests/` | `--rcfile=tests/.pylintrc` |
| `gitleaks` | `gitleaks/gitleaks` | All files | secret scanning |
| `check-hooks-apply` | `meta` | — | internal consistency |
| `check-useless-excludes` | `meta` | — | internal consistency |

Sources: [.pre-commit-config.yaml:1-174]()

### Pylint Split Configuration

Pylint is configured as two separate hook entries to allow different rules for source and test code:

- **Source hook** ([.pre-commit-config.yaml:109-136]()): targets `^src/`, uses the default `pylintrc`.
- **Tests hook** ([.pre-commit-config.yaml:138-164]()): targets `^tests/`, uses `--rcfile=tests/.pylintrc`, which can relax rules appropriate only for test files (e.g., allowing magic values or missing docstrings).

Both hooks declare the same `additional_dependencies` list so that pylint can import all project packages during static analysis without requiring a full install into the pre-commit virtual environment.

---

## CI Test Suite

The CI workflow is defined in [.github/workflows/ci.yml:1-69]() and triggers on pushes to `main` and on pull requests targeting `main`.

### Test Matrix

```mermaid
graph TD
    subgraph "ci.yml - test job"
        M["strategy.matrix"]
        OS1["ubuntu-latest"]
        OS2["macos-latest"]
        OS3["windows-latest"]
        PY1["python-version: 3.8"]
        PY2["python-version: 3.13"]

        M --> OS1
        M --> OS2
        M --> OS3
        M --> PY1
        M --> PY2

        COV["coverage: true\n(ubuntu-latest + 3.13 only)"]
        OS1 --> COV
        PY2 --> COV
    end

    subgraph "Steps (each matrix cell)"
        HARDEN["step-security/harden-runner\negress-policy: audit"]
        CHECKOUT["actions/checkout"]
        PYSETUP["actions/setup-python\n+ pip cache"]
        INSTALL["pip install '.[dev,server]'"]
        CACHECACHE["actions/cache\n.pytest_cache"]
        PYTEST["pytest"]
        PRECOMMIT["pre-commit/action\n(ubuntu + 3.13 only)"]
    end

    HARDEN --> CHECKOUT --> PYSETUP --> INSTALL --> CACHECACHE --> PYTEST --> PRECOMMIT
```

Sources: [.github/workflows/ci.yml:17-69]()

### Matrix Dimensions

| Dimension | Values |
|---|---|
| `os` | `ubuntu-latest`, `macos-latest`, `windows-latest` |
| `python-version` | `3.8`, `3.13` |
| Total cells | 6 (3 OS × 2 Python versions) |
| Coverage cell | `ubuntu-latest` + `3.13` only |

The `fail-fast: false` flag ([.github/workflows/ci.yml:20]()) means all matrix cells run to completion even if one fails, providing a full picture of cross-platform compatibility.

### Install Command

[.github/workflows/ci.yml:44-46]()

```
python -m pip install ".[dev,server]"
```

Both the `dev` and `server` extras are installed so that test dependencies (e.g., `pytest-asyncio`, `pytest-mock`) and server dependencies (e.g., `fastapi`, `slowapi`, `boto3`) are all available.

### Pytest Cache

The `.pytest_cache` directory is persisted between runs using `actions/cache` ([.github/workflows/ci.yml:48-54]()), keyed on the runner OS, Python version, and the hash of `pytest.ini`. This reduces re-computation of cached test results.

### Pre-commit in CI

The `pre-commit/action` step ([.github/workflows/ci.yml:67-68]()) runs all hooks but only on the `ubuntu-latest` + Python `3.13` matrix cell. This avoids redundant execution across every cell while still ensuring hooks pass in CI.

---

## PR Title Validation

[.github/workflows/pr-title-check.yml:1-21]() enforces that every pull request title conforms to the Conventional Commits specification. This is a prerequisite for the automated changelog and versioning system (see [CI/CD Pipeline](#5.3)).

The workflow uses `ytanikin/pr-conventional-commits` and validates that the PR title begins with one of the following type prefixes:

| Allowed Type | Typical Use |
|---|---|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation change |
| `test` | Test addition or modification |
| `ci` | CI/CD configuration change |
| `refactor` | Code restructuring without behaviour change |
| `perf` | Performance improvement |
| `chore` | Maintenance tasks |
| `revert` | Reverting a previous commit |

The `add_label: 'false'` setting ([.github/workflows/pr-title-check.yml:20]()) means the workflow only validates; it does not automatically apply GitHub labels.

Sources: [.github/workflows/pr-title-check.yml:1-21]()

---

## Dependency Review

[.github/workflows/dependency-review.yml:1-28]() runs on every pull request. It uses `actions/dependency-review-action` to scan any changes to dependency manifest files (e.g., `pyproject.toml`) for packages with known CVEs.

If a PR introduces or upgrades a package that has a known vulnerability, the workflow step fails and can block the PR from merging (when configured as a required status check).

Sources: [.github/workflows/dependency-review.yml:1-28]()

---

## Summary: Tool-to-File Mapping

```mermaid
graph LR
    subgraph "Local enforcement"
        PRE[".pre-commit-config.yaml"]
        PRE --> RUFF["ruff-check / ruff-format\n(Python style)"]
        PRE --> PYLINT["pylint\n(src/ and tests/)"]
        PRE --> PYDOC["pydoclint\n--style=numpy"]
        PRE --> ISORT["isort\n(import order)"]
        PRE --> PYUP["pyupgrade\n--py36-plus"]
        PRE --> ESLINT["eslint\n(*.js)"]
        PRE --> DJL["djlint-reformat-jinja\n(templates)"]
        PRE --> MDL["markdownlint\n(*.md)"]
        PRE --> GL["gitleaks\n(secrets)"]
    end

    subgraph "Remote enforcement"
        CI[".github/workflows/ci.yml"]
        PRT[".github/workflows/pr-title-check.yml"]
        DR[".github/workflows/dependency-review.yml"]

        CI --> PYTEST["pytest\n(3 OS × 2 Python versions)"]
        CI --> PCHOOK["pre-commit/action\n(ubuntu + 3.13)"]
        PRT --> CC["ytanikin/pr-conventional-commits\nfeat|fix|docs|test|ci|..."]
        DR --> DRA["actions/dependency-review-action\nCVE scanning"]
    end
```

Sources: [.pre-commit-config.yaml:1-174](), [.github/workflows/ci.yml:1-69](), [.github/workflows/pr-title-check.yml:1-21](), [.github/workflows/dependency-review.yml:1-28]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/deploy-pr.yml](.github/workflows/deploy-pr.yml)
- [.github/workflows/docker-build.ecr.yml](.github/workflows/docker-build.ecr.yml)
- [.github/workflows/docker-build.ghcr.yml](.github/workflows/docker-build.ghcr.yml)
- [.github/workflows/publish_to_pypi.yml](.github/workflows/publish_to_pypi.yml)
- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)

</details>



## Purpose and Scope

This document covers the automated continuous integration and deployment (CI/CD) pipeline for the gitingest project. The pipeline encompasses automated testing, security scanning, building artifacts, and publishing releases through GitHub Actions workflows.

For information about the testing framework and code quality tools that integrate with this pipeline, see [Code Quality and Testing](#5.2). For Docker deployment configuration details, see [Docker Deployment](#5.4).

## Pipeline Architecture Overview

The gitingest CI/CD pipeline consists of multiple GitHub Actions workflows that handle different aspects of the software delivery process:

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request"]
        RELEASE["Release Created"]
        SCHEDULE["Scheduled (Weekly)"]
        MANUAL["Manual Dispatch"]
    end
    
    subgraph "CI/CD Workflows"
        CI["ci.yml<br/>Main CI Pipeline"]
        SCORECARD["scorecard.yml<br/>Security Analysis"]
        DOCKER["docker_image.yml<br/>Docker Build"]
        PYPI["publish_to_pypi.yml<br/>PyPI Publishing"]
        DEPENDABOT["dependabot.yml<br/>Dependency Updates"]
    end
    
    subgraph "Environments"
        MATRIX["Matrix Testing<br/>OS × Python versions"]
        UBUNTU["ubuntu-latest"]
        MACOS["macos-latest"]  
        WINDOWS["windows-latest"]
        PYPI_ENV["PyPI Environment"]
    end
    
    subgraph "Artifacts"
        COVERAGE["Test Coverage"]
        SARIF["Security Results"]
        DOCKER_IMG["Docker Image"]
        WHEEL["Python Wheel"]
        DIST["Distribution Files"]
    end
    
    PUSH --> CI
    PR --> CI
    PR --> DOCKER
    PUSH --> SCORECARD
    SCHEDULE --> SCORECARD
    RELEASE --> PYPI
    MANUAL --> PYPI
    MANUAL --> DOCKER
    
    CI --> MATRIX
    MATRIX --> UBUNTU
    MATRIX --> MACOS
    MATRIX --> WINDOWS
    
    SCORECARD --> SARIF
    DOCKER --> DOCKER_IMG
    PYPI --> PYPI_ENV
    PYPI --> WHEEL
    PYPI --> DIST
    
    CI --> COVERAGE
```

**Sources:** [.github/workflows/ci.yml:1-51](), [.github/workflows/scorecard.yml:1-40](), [.github/workflows/docker_image.yml:1-25](), [.github/workflows/publish_to_pypi.yml:1-54](), [.github/dependabot.yml:1-18]()

## Main CI Workflow

The primary CI workflow (`ci.yml`) runs comprehensive tests across multiple operating systems and Python versions:

### Matrix Testing Configuration

The CI pipeline uses a matrix strategy to test compatibility across environments:

| Component | Values |
|-----------|---------|
| **Operating Systems** | `ubuntu-latest`, `macos-latest`, `windows-latest` |
| **Python Versions** | `3.8`, `3.9`, `3.10`, `3.11`, `3.12`, `3.13` |
| **Trigger Events** | Push to `main`, Pull requests to `main` |

### CI Workflow Steps

```mermaid
graph LR
    subgraph "ci.yml Workflow"
        CHECKOUT["actions/checkout@v4"]
        PYTHON["actions/setup-python@v5"]
        PIP_CACHE["pip-cache<br/>actions/cache@v4"]
        DEPS["Install Dependencies<br/>pip install .[dev]"]
        TEST["Run Tests<br/>pytest"]
        PRECOMMIT["pre-commit/action@v3.0.1<br/>(Python 3.13 + ubuntu only)"]
    end
    
    CHECKOUT --> PYTHON
    PYTHON --> PIP_CACHE
    PIP_CACHE --> DEPS
    DEPS --> TEST
    TEST --> PRECOMMIT
```

The workflow includes pip caching optimization using a cache key based on `pyproject.toml` hash [.github/workflows/ci.yml:34-38]().

**Sources:** [.github/workflows/ci.yml:12-51]()

## Security Scanning Pipeline

The OSSF Scorecard workflow provides automated security analysis:

### Scorecard Workflow Configuration

```mermaid
graph TB
    subgraph "scorecard.yml Triggers"
        BRANCH_PROTECTION["branch_protection_rule"]
        CRON["schedule: '33 11 * * 2'<br/>(Weekly Tuesday)"]
        MAIN_PUSH["push: branches: [main]"]
    end
    
    subgraph "Security Analysis Job"
        CHECKOUT_SEC["actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11"]
        SCORECARD_RUN["ossf/scorecard-action@05b42c624433fc40578a4040d5cf5e36ddca8cde"]
        SARIF_UPLOAD["github/codeql-action/upload-sarif@v3"]
    end
    
    subgraph "Permissions"
        READ_ALL["permissions: read-all"]
        SECURITY_WRITE["security-events: write"]
        ID_TOKEN["id-token: write"]
    end
    
    BRANCH_PROTECTION --> CHECKOUT_SEC
    CRON --> CHECKOUT_SEC
    MAIN_PUSH --> CHECKOUT_SEC
    
    CHECKOUT_SEC --> SCORECARD_RUN
    SCORECARD_RUN --> SARIF_UPLOAD
    
    READ_ALL --> CHECKOUT_SEC
    SECURITY_WRITE --> SARIF_UPLOAD
    ID_TOKEN --> SCORECARD_RUN
```

The workflow generates SARIF results and publishes a public security badge [.github/workflows/scorecard.yml:32-34]().

**Sources:** [.github/workflows/scorecard.yml:1-40]()

## Docker Build Pipeline

The Docker image workflow builds container images for deployment testing:

### Docker Workflow Process

```mermaid
graph LR
    subgraph "docker_image.yml"
        TRIGGER_DOCKER["Pull Request<br/>workflow_dispatch"]
        CHECKOUT_DOCKER["actions/checkout@v4"]
        BUILDX["docker/setup-buildx-action@v3"]
        BUILD["docker/build-push-action@v6<br/>push: false<br/>tags: github.sha"]
    end
    
    TRIGGER_DOCKER --> CHECKOUT_DOCKER
    CHECKOUT_DOCKER --> BUILDX
    BUILDX --> BUILD
```

The workflow builds but does not push images, using the Git SHA as the tag [.github/workflows/docker_image.yml:18-24]().

**Sources:** [.github/workflows/docker_image.yml:1-25]()

## PyPI Publishing Pipeline

The PyPI publishing workflow handles package distribution:

### Publishing Workflow Architecture

```mermaid
graph TB
    subgraph "publish_to_pypi.yml"
        RELEASE_TRIGGER["Release Created<br/>workflow_dispatch"]
        
        subgraph "release-build Job"
            CHECKOUT_PUB["actions/checkout@v4"]
            PYTHON_SETUP["actions/setup-python@v5<br/>python-version: 3.13"]
            BUILD_PKG["Build Package<br/>pip install build twine<br/>twine check dist/*"]
            UPLOAD_DIST["actions/upload-artifact@v4<br/>name: dist"]
        end
        
        subgraph "pypi-publish Job"
            DOWNLOAD_DIST["actions/download-artifact@v4<br/>name: dist"]
            PYPI_PUBLISH["pypa/gh-action-pypi-publish@release/v1"]
        end
    end
    
    subgraph "Environment"
        PYPI_ENV_CONFIG["environment: pypi"]
        OIDC_TOKEN["id-token: write<br/>Trusted Publishing"]
    end
    
    RELEASE_TRIGGER --> CHECKOUT_PUB
    CHECKOUT_PUB --> PYTHON_SETUP
    PYTHON_SETUP --> BUILD_PKG
    BUILD_PKG --> UPLOAD_DIST
    UPLOAD_DIST --> DOWNLOAD_DIST
    DOWNLOAD_DIST --> PYPI_PUBLISH
    
    PYPI_ENV_CONFIG --> PYPI_PUBLISH
    OIDC_TOKEN --> PYPI_PUBLISH
```

The workflow uses trusted publishing with OIDC tokens for secure PyPI deployment [.github/workflows/publish_to_pypi.yml:42-43]().

**Sources:** [.github/workflows/publish_to_pypi.yml:1-54]()

## Dependency Management

Dependabot automatically manages dependency updates:

### Dependabot Configuration

```mermaid
graph TB
    subgraph "dependabot.yml Configuration"
        PIP_ECOSYSTEM["package-ecosystem: pip<br/>directory: /<br/>schedule: weekly"]
        ACTIONS_ECOSYSTEM["package-ecosystem: github-actions<br/>directory: /<br/>schedule: weekly"]
        
        subgraph "Dependency Groups"
            DEV_PY["dev-py group<br/>dependency-type: development<br/>update-types: [minor, patch]"]
        end
        
        subgraph "Labels"
            PIP_LABELS["[dependencies, pip]"]
            ACTIONS_LABELS["[dependencies, gh-actions]"]
        end
    end
    
    PIP_ECOSYSTEM --> DEV_PY
    PIP_ECOSYSTEM --> PIP_LABELS
    ACTIONS_ECOSYSTEM --> ACTIONS_LABELS
```

Dependabot groups development dependencies for cleaner pull requests [.github/dependabot.yml:8-11]().

**Sources:** [.github/dependabot.yml:1-18]()

## Testing Integration

The CI pipeline integrates with the project's testing framework:

### Test Execution Flow

```mermaid
graph LR
    subgraph "Test Pipeline Integration"
        CLI_TEST["test_cli.py<br/>test_cli_writes_file()<br/>test_cli_with_stdout_output()"]
        PYTEST["pytest command<br/>from ci.yml"]
        COVERAGE["Test Coverage<br/>Reporting"]
        PRECOMMIT["Pre-commit Hooks<br/>Code Quality"]
    end
    
    subgraph "Test Utilities"
        CLICK_RUNNER["CliRunner<br/>_invoke_isolated_cli_runner()"]
        MAIN_IMPORT["from gitingest.__main__ import main"]
        CONFIG_IMPORT["from gitingest.config import MAX_FILE_SIZE, OUTPUT_FILE_NAME"]
    end
    
    PYTEST --> CLI_TEST
    CLI_TEST --> CLICK_RUNNER
    CLICK_RUNNER --> MAIN_IMPORT
    CLI_TEST --> CONFIG_IMPORT
    PYTEST --> COVERAGE
    PYTEST --> PRECOMMIT
```

The test suite includes CLI integration tests that verify file output and stdout behavior [tests/test_cli.py:37-59]().

**Sources:** [tests/test_cli.py:1-100](), [.github/workflows/ci.yml:44-50]()

## Pipeline Optimization Features

The CI/CD pipeline includes several optimization features:

### Caching Strategy

| Cache Type | Key | Purpose |
|------------|-----|---------|
| **Pip Cache** | `${{ runner.os }}-pip-${{ hashFiles('pyproject.toml') }}` | Speed up dependency installation |
| **Restore Keys** | `${{ runner.os }}-pip-` | Fallback cache for partial hits |

### Concurrency Control

The scorecard workflow uses concurrency groups to prevent overlapping runs:
- Group: `scorecard-${{ github.ref }}`
- Cancel in progress: `true`

### Environment Isolation

Each workflow job runs in isolated environments with specific permissions:
- **CI Jobs**: `contents: read`
- **Scorecard**: `security-events: write`, `id-token: write`
- **PyPI Publishing**: `id-token: write` for trusted publishing

**Sources:** [.github/workflows/ci.yml:28-38](), [.github/workflows/scorecard.yml:11-13](), [.github/workflows/publish_to_pypi.yml:42-43]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.docker/minio/setup.sh](.docker/minio/setup.sh)
- [.env.example](.env.example)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [compose.yml](compose.yml)
- [src/server/s3_utils.py](src/server/s3_utils.py)
- [tests/server/test_flow_integration.py](tests/server/test_flow_integration.py)

</details>



This page covers the `Dockerfile` and `compose.yml` used to build and run the gitingest web server as a container. It documents the multi-stage build, the Docker Compose service topology, environment variable configuration, and the MinIO local S3 setup script used in development. For information about how Docker images are built and pushed in CI/CD pipelines, see [5.3](#5.3). For the S3 caching layer that the server uses at runtime, see [4.4](#4.4).

---

## Dockerfile

The `Dockerfile` uses a two-stage build to produce a small runtime image.

**Stage overview — Docker build stages**

```mermaid
flowchart TD
    B["python-builder stage\n(python:3.13.5-slim)"]
    R["runtime stage\n(python:3.13.5-slim)"]

    B -->|"COPY --from=python-builder\nsite-packages/"| R

    subgraph "python-builder"
        B1["apt-get: gcc, python3-dev"]
        B2["COPY pyproject.toml + src/"]
        B3["pip install .[server,mcp]"]
        B1 --> B2 --> B3
    end

    subgraph "runtime"
        R1["apt-get: git, curl"]
        R2["groupadd / useradd appuser (UID/GID 1000)"]
        R3["COPY src/ ./"]
        R4["USER appuser"]
        R5["EXPOSE 8000, 9090"]
        R6["CMD: python -m server"]
        R1 --> R2 --> R3 --> R4 --> R5 --> R6
    end
```

Sources: [Dockerfile:1-53]()

### Stage 1: `python-builder`

[Dockerfile:1-16]()

- Base image: `python:3.13.5-slim` (pinned by digest `sha256:4c2cf9…`)
- Installs build-time-only system packages: `gcc`, `python3-dev`
- Copies `pyproject.toml` and `src/` into `/build`
- Runs `pip install .[server,mcp]` to install all Python dependencies including optional server and MCP extras into the system site-packages

The build-time packages (`gcc`, `python3-dev`) are not present in the final image.

### Stage 2: Runtime

[Dockerfile:18-53]()

- Same base image (identical digest, not rebuilt)
- Installs only runtime system packages: `git` and `curl`
- Accepts four build arguments:

| Build Arg | Default | Purpose |
|---|---|---|
| `UID` | `1000` | UID for the `appuser` account |
| `GID` | `1000` | GID for the `appuser` account |
| `APP_REPOSITORY` | `https://github.com/coderamp-labs/gitingest` | Embedded in environment |
| `APP_VERSION` | `unknown` | Embedded in environment |
| `APP_VERSION_URL` | `https://github.com/coderamp-labs/gitingest` | Embedded in environment |

- Sets `PYTHONUNBUFFERED=1` and `PYTHONDONTWRITEBYTECODE=1` as environment variables
- Creates a non-root user: `groupadd -g $GID appuser` then `useradd -m -u $UID -g $GID appuser`
- Copies the compiled site-packages from the builder stage via `COPY --from=python-builder`
- Copies application source from `src/` into `/app`
- Switches to `USER appuser` before defining the entrypoint
- Exposes ports:
  - **8000** — HTTP application server
  - **9090** — Prometheus metrics server
- Default command: `python -m server`

Sources: [Dockerfile:19-53]()

---

## compose.yml Services

The `compose.yml` defines four services grouped into two Compose profiles: `prod` and `dev`.

**Service topology**

```mermaid
graph TD
    subgraph "profile: prod"
        app["app service\nghcr.io/coderamp-labs/gitingest:latest"]
    end

    subgraph "profile: dev"
        appdev["app-dev service\nbuild: Dockerfile\nvolume: ./src:/app:ro"]
        minio["minio service\nminio/minio:latest\nports: 9000, 9001"]
        miniosetup["minio-setup service\nminio/mc\nentrypoint: .docker/minio/setup.sh"]
    end

    miniosetup -->|"depends_on: service_healthy"| minio
    appdev -->|"depends_on: service_completed_successfully"| miniosetup
```

Sources: [compose.yml:44-115]()

### YAML Anchors

The file uses three YAML anchors to share configuration without repetition:

| Anchor | Name | Used by |
|---|---|---|
| `&base-environment` | `x-base-environment` | both `app` and `app-dev` |
| `&prod-environment` | `x-prod-environment` | `app` only |
| `&dev-environment` | `x-dev-environment` | `app-dev` only |
| `&app-base` | `x-app-base` | merged into both `app` and `app-dev` |
| `&minio-environment` | inline on `minio` | also merged into `minio-setup` |

[compose.yml:1-43]()

The `x-app-base` anchor sets the shared properties for both app services:

```
ports:
  - "${APP_WEB_BIND:-8000}:8000"
  - "${GITINGEST_METRICS_HOST:-127.0.0.1}:${GITINGEST_METRICS_PORT:-9090}:9090"
user: "1000:1000"
command: ["python", "-m", "server"]
```

Sources: [compose.yml:37-43]()

### `app` — Production Service

[compose.yml:46-53]()

- Profile: `prod`
- Uses the pre-built image from GHCR: `ghcr.io/coderamp-labs/gitingest:latest`
- Merges `*base-environment` and `*prod-environment`
- `restart: unless-stopped`
- No source volume mount — runs from the image as-is
- Does **not** start MinIO; S3 must be configured externally via environment variables

### `app-dev` — Development Service

[compose.yml:56-72]()

- Profile: `dev`
- Builds from local `Dockerfile`
- Merges `*base-environment` and `*dev-environment`
- Mounts `./src` into `/app` as read-only: `./src:/app:ro` (enables live editing)
- Depends on `minio-setup` completing successfully before starting
- `S3_ENABLED: "true"` and `S3_ENDPOINT: http://minio:9000` are set automatically

### `minio` — Local S3 Service

[compose.yml:75-94]()

- Profile: `dev`
- Image: `minio/minio:latest`
- Ports: `9000` (S3 API), `9001` (web console)
- Persistent data via named volume `minio-data`
- Health check polls `http://localhost:9000/minio/health/live`
- Credentials: `MINIO_ROOT_USER` / `MINIO_ROOT_PASSWORD` (default: `minioadmin`/`minioadmin`)

### `minio-setup` — Bucket Initializer

[compose.yml:97-113]()

- Profile: `dev`
- Image: `minio/mc` (MinIO client)
- Runs once after `minio` becomes healthy, then exits
- Mounts `.docker/minio/setup.sh` and executes it
- `app-dev` has a `depends_on` condition `service_completed_successfully` on this service

---

## Environment Variable Reference

All variables are documented in `.env.example`. The table below covers those relevant to the Docker deployment:

### Application Variables (both profiles)

| Variable | Default | Purpose |
|---|---|---|
| `ALLOWED_HOSTS` | `gitingest.com,*.gitingest.com,localhost,127.0.0.1` | `TrustedHostMiddleware` allowlist |
| `PYTHONUNBUFFERED` | `1` | No Python output buffering |
| `PYTHONDONTWRITEBYTECODE` | `1` | No `.pyc` files |
| `APP_VERSION` | `unknown` | Displayed in UI via `server_config.py` |
| `APP_REPOSITORY` | GitHub URL | Displayed in UI |
| `APP_VERSION_URL` | GitHub URL | Displayed in UI |

### Metrics Variables

| Variable | Default | Purpose |
|---|---|---|
| `GITINGEST_METRICS_ENABLED` | `true` | Enable Prometheus metrics thread |
| `GITINGEST_METRICS_HOST` | `0.0.0.0` (compose) / `127.0.0.1` (env example) | Metrics bind address |
| `GITINGEST_METRICS_PORT` | `9090` | Metrics server port |

### Sentry Variables

| Variable | Default | Purpose |
|---|---|---|
| `GITINGEST_SENTRY_ENABLED` | `false` | Enable Sentry SDK |
| `GITINGEST_SENTRY_DSN` | _(empty)_ | Sentry DSN |
| `GITINGEST_SENTRY_ENVIRONMENT` | `production` (prod) / `development` (dev) | Sentry environment tag |
| `GITINGEST_SENTRY_TRACES_SAMPLE_RATE` | `1.0` | Trace sampling rate |
| `GITINGEST_SENTRY_PROFILE_SESSION_SAMPLE_RATE` | `1.0` | Profile session sampling rate |
| `GITINGEST_SENTRY_PROFILE_LIFECYCLE` | `trace` | Profile lifecycle mode |
| `GITINGEST_SENTRY_SEND_DEFAULT_PII` | `true` | Send PII to Sentry |

### S3 / MinIO Variables

| Variable | Dev default | Production |
|---|---|---|
| `S3_ENABLED` | `true` | Set explicitly |
| `S3_ENDPOINT` | `http://minio:9000` | Real S3/MinIO endpoint |
| `S3_ACCESS_KEY` | `gitingest` | Real credentials |
| `S3_SECRET_KEY` | `gitingest123` | Real credentials |
| `S3_BUCKET_NAME` | `gitingest-bucket` | Real bucket name |
| `S3_REGION` | `us-east-1` | Real region |
| `S3_DIRECTORY_PREFIX` | `dev` | Optional path prefix |
| `S3_ALIAS_HOST` | `http://127.0.0.1:9000/gitingest-bucket` | CDN/public URL prefix |

These variables are read by `is_s3_enabled()`, `get_s3_config()`, `get_s3_bucket_name()`, and related functions in `src/server/s3_utils.py`.

### Development-Only Variables

| Variable | Default | Purpose |
|---|---|---|
| `DEBUG` | `true` | Application debug mode |
| `LOG_LEVEL` | `DEBUG` | Logging verbosity |
| `RELOAD` | `true` | Uvicorn `--reload` flag |
| `MINIO_ROOT_USER` | `minioadmin` | MinIO admin account |
| `MINIO_ROOT_PASSWORD` | `minioadmin` | MinIO admin password |

Sources: [compose.yml:1-35](), [.env.example:1-58]()

---

## MinIO Bucket Setup Script

The `minio-setup` service runs [.docker/minio/setup.sh:1-33]() exactly once at startup.

**Setup script logic — `.docker/minio/setup.sh`**

```mermaid
flowchart TD
    A["mc alias set myminio\nhttp://minio:9000"]
    B["Normalise bucket name\n(lowercase, _ → -)"]
    C["mc rm -r --force myminio/BUCKET\n(idempotent cleanup)"]
    D["mc mb myminio/BUCKET"]
    E["mc anonymous set download myminio/BUCKET\n(public read)"]
    F["mc admin user add myminio\nS3_ACCESS_KEY S3_SECRET_KEY"]
    G["Create IAM policy JSON\n(s3:* on bucket)"]
    H["mc admin policy create myminio\ngitingest-policy /tmp/policy.json"]
    I["mc admin policy attach myminio\ngitingest-policy --user S3_ACCESS_KEY"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
```

The script:
1. Registers the local MinIO server as an alias `myminio` using the root admin credentials
2. Normalises the bucket name (converts uppercase to lowercase, underscores to hyphens)
3. Removes and recreates the bucket to ensure a clean state
4. Sets anonymous download policy so stored digests are publicly readable without signed URLs
5. Creates a dedicated application user with the credentials supplied in `S3_ACCESS_KEY` / `S3_SECRET_KEY`
6. Attaches an IAM policy granting `s3:*` on that bucket to the application user

Sources: [.docker/minio/setup.sh:1-33](), [compose.yml:97-113]()

---

## Production vs Development Comparison

```mermaid
graph LR
    subgraph "Production (profile: prod)"
        PA["app service\nimage: ghcr.io/...:latest"]
        PE["env: *base + *prod\nSentry env = production\nS3 via external env vars"]
        PP["ports: 8000, 9090\nrestart: unless-stopped"]
        PA --- PE
        PA --- PP
    end

    subgraph "Development (profile: dev)"
        DA["app-dev service\nbuild: Dockerfile"]
        DE["env: *base + *dev\nDEBUG=true, RELOAD=true\nS3_ENABLED=true → minio:9000"]
        DV["volume: ./src:/app:ro\n(live code reload)"]
        DM["minio service\nports: 9000, 9001"]
        DS["minio-setup\n(runs once, exits)"]
        DA --- DE
        DA --- DV
        DA -->|"depends_on"| DS
        DS -->|"depends_on: healthy"| DM
    end
```

| Aspect | `app` (prod) | `app-dev` (dev) |
|---|---|---|
| Image source | GHCR pull | Local `docker build` |
| Source code | Baked into image | Mounted from `./src` |
| S3 | Configured via external env | MinIO at `http://minio:9000` |
| Sentry environment | `production` | `development` |
| Hot reload | No | `RELOAD=true` |
| Extra services | None | `minio`, `minio-setup` |
| Restart policy | `unless-stopped` | Not set |

Sources: [compose.yml:44-115](), [Dockerfile:1-53]()

---

## Quick Start

To start the development stack:

```
docker compose --profile dev up
```

To start the production stack (requires providing S3 and any other credentials via environment or `.env`):

```
docker compose --profile prod up
```

The MinIO web console is accessible at `http://localhost:9001` when running the `dev` profile (default credentials: `minioadmin` / `minioadmin`).

Sources: [compose.yml:44-115](), [.env.example:1-58]()

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitingest/clone.py](src/gitingest/clone.py)
- [src/gitingest/ingestion.py](src/gitingest/ingestion.py)
- [src/gitingest/utils/git_utils.py](src/gitingest/utils/git_utils.py)
- [src/gitingest/utils/ingestion_utils.py](src/gitingest/utils/ingestion_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_clone.py](tests/test_clone.py)
- [tests/test_git_utils.py](tests/test_git_utils.py)
- [tests/test_ingestion.py](tests/test_ingestion.py)

</details>



This page introduces the lower-level utility subsystems that underpin the core gitingest pipeline. Each subsystem has its own dedicated sub-page with full API details.

| Sub-page | Module(s) | Responsibility |
|---|---|---|
| [Git Operations](#6.1) | `utils/git_utils.py` | Git install check, repo existence, ref resolution, auth, sparse clone |
| [File System Processing](#6.2) | `ingestion.py` | Recursive directory walk, node construction, limit enforcement |
| [Pattern Matching and Filtering](#6.3) | `utils/ingestion_utils.py`, `utils/ignore_patterns.py` | Include/exclude pattern evaluation using `pathspec` |

For the pipeline that calls these subsystems, see [Core Processing Pipeline](#3). For the server components that sit above the pipeline, see [Web Application Architecture](#4).

## Overview

The diagram below maps the three supporting subsystems to their concrete modules and the core-pipeline callers that depend on them.

**Supporting Systems — Module Map**

```mermaid
graph TB
    subgraph "Core Pipeline (callers)"
        CLONE["clone.py"]
        ENTRY["entrypoint.py"]
        INGEST["ingestion.py"]
    end

    subgraph "6.1 Git Operations"
        GIT_UTILS["utils/git_utils.py"]
        ENSURE["ensure_git_installed()"]
        CHECK["check_repo_exists()"]
        RESOLVE["resolve_commit()"]
        REF["_resolve_ref_to_sha()"]
        AUTH_CTX["git_auth_context()"]
        CREATE_AUTH["create_git_auth_header()"]
        AUTH_URL["create_authenticated_url()"]
        VALIDATE["validate_github_token()"]
        FETCH_REFS["fetch_remote_branches_or_tags()"]
        PARTIAL["checkout_partial_clone()"]
        CREATE_REPO["create_git_repo()"]
    end

    subgraph "6.2 File System Processing"
        PROC_NODE["_process_node()"]
        PROC_FILE["_process_file()"]
        PROC_SYMLINK["_process_symlink()"]
        LIMIT["limit_exceeded()"]
        FS_NODE["FileSystemNode"]
        FS_STATS["FileSystemStats"]
    end

    subgraph "6.3 Pattern Matching"
        ING_UTILS["utils/ingestion_utils.py"]
        SHOULD_INC["_should_include()"]
        SHOULD_EXC["_should_exclude()"]
        REL_OR_NONE["_relative_or_none()"]
        IGN_PAT["utils/ignore_patterns.py"]
        LOAD_IGN["load_ignore_patterns()"]
        DEFAULT_IGN["DEFAULT_IGNORE_PATTERNS"]
    end

    CLONE --> GIT_UTILS
    ENTRY --> GIT_UTILS
    INGEST --> PROC_NODE
    INGEST --> PROC_FILE
    INGEST --> PROC_SYMLINK
    INGEST --> LIMIT
    INGEST --> SHOULD_INC
    INGEST --> SHOULD_EXC

    GIT_UTILS --> ENSURE
    GIT_UTILS --> CHECK
    GIT_UTILS --> RESOLVE
    GIT_UTILS --> REF
    GIT_UTILS --> AUTH_CTX
    GIT_UTILS --> CREATE_AUTH
    GIT_UTILS --> AUTH_URL
    GIT_UTILS --> VALIDATE
    GIT_UTILS --> FETCH_REFS
    GIT_UTILS --> PARTIAL
    GIT_UTILS --> CREATE_REPO

    ING_UTILS --> SHOULD_INC
    ING_UTILS --> SHOULD_EXC
    ING_UTILS --> REL_OR_NONE
    IGN_PAT --> LOAD_IGN
    IGN_PAT --> DEFAULT_IGN
```

Sources: [src/gitingest/utils/git_utils.py:1-532](), [src/gitingest/ingestion.py:1-326](), [src/gitingest/utils/ingestion_utils.py:1-89]()

## Git Operations

Implemented in `src/gitingest/utils/git_utils.py` and consumed by `clone.py`. Covers Git availability checking, remote repository probing, ref resolution, sparse checkout, and GitHub authentication.

| Function | Purpose | Token Required |
|---|---|---|
| `ensure_git_installed()` | Verify Git is on `PATH`; warn on Windows long-path setting | No |
| `check_repo_exists()` | Probe HEAD via `ls-remote`; returns `bool` | Optional |
| `resolve_commit()` | Map branch / tag / HEAD to a commit SHA | Optional |
| `_resolve_ref_to_sha()` | Run `git ls-remote` for one pattern | Optional |
| `fetch_remote_branches_or_tags()` | List all branches or tags from a remote | Optional |
| `checkout_partial_clone()` | Call `git sparse-checkout set <subpath>` | Optional |
| `create_git_repo()` | Create a `git.Repo` object and apply auth config | Optional |
| `create_git_auth_header()` | Build a `http.<host>.extraheader` git-config value | Yes |
| `create_authenticated_url()` | Embed token in the URL netloc | Yes |
| `git_auth_context()` | Context manager yielding `(git.Git, auth_url)` | Optional |
| `validate_github_token()` | Regex-check against `_GITHUB_PAT_PATTERN` | — |
| `is_github_host()` | Return `True` if hostname starts with `github.` | No |
| `run_command()` | Async subprocess wrapper (used for non-git commands) | No |

The `_GITHUB_PAT_PATTERN` constant at [src/gitingest/utils/git_utils.py:29]() covers classic tokens (`ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_` — 36 alphanumerics) and fine-grained tokens (`github_pat_` — 22 + `_` + 59 alphanumerics).

For full API details see [Git Operations](#6.1).

Sources: [src/gitingest/utils/git_utils.py:29-532](), [src/gitingest/clone.py:1-177](), [tests/test_git_utils.py:1-278]()

## File System Processing

Implemented in `src/gitingest/ingestion.py`. The traversal starts at `ingest_query()`, which builds a `FileSystemNode` tree by recursively calling `_process_node()`.

**Directory Traversal Call Graph**

```mermaid
flowchart TD
    IQ["ingest_query()"]
    PN["_process_node()"]
    PF["_process_file()"]
    PS["_process_symlink()"]
    LE["limit_exceeded()"]
    SHI["_should_include()"]
    SHE["_should_exclude()"]
    FN["FileSystemNode"]
    FS["FileSystemStats"]
    FMT["format_node()"]

    IQ --> PN
    PN --> LE
    PN --> SHE
    PN --> SHI
    PN --> PF
    PN --> PS
    PN -->|"subdirectory"| PN
    PF --> FN
    PS --> FN
    PN --> FN
    PF --> FS
    PS --> FS
    IQ --> FMT
```

Key types used during traversal:

| Type | Location | Role |
|---|---|---|
| `FileSystemNode` | `schemas/ingestion.py` | One node per file, directory, or symlink |
| `FileSystemNodeType` | `schemas/ingestion.py` | Enum: `FILE`, `DIRECTORY`, `SYMLINK` |
| `FileSystemStats` | `schemas/ingestion.py` | Mutable counters: `total_files`, `total_size` |

Traversal stops early when `limit_exceeded()` returns `True`. The three enforced limits come from `config.py`:

| Constant | Meaning |
|---|---|
| `MAX_DIRECTORY_DEPTH` | Maximum depth of recursive descent |
| `MAX_FILES` | Maximum number of files across the whole tree |
| `MAX_TOTAL_SIZE_BYTES` | Maximum cumulative byte count |

For full implementation details see [File System Processing](#6.2).

Sources: [src/gitingest/ingestion.py:1-326]()

## Pattern Matching and Filtering

Implemented across two modules:

- `src/gitingest/utils/ingestion_utils.py` — per-path evaluation functions used during traversal
- `src/gitingest/utils/ignore_patterns.py` — default patterns and `.gitignore`/`.gitingestignore` file loading

**Pattern Evaluation Flow**

```mermaid
flowchart LR
    subgraph "ingestion_utils.py"
        SHE["_should_exclude(path, base_path, ignore_patterns)"]
        SHI["_should_include(path, base_path, include_patterns)"]
        RON["_relative_or_none(path, base)"]
        PS["PathSpec.from_lines('gitwildmatch', patterns)"]
    end

    subgraph "ignore_patterns.py"
        DEFAULT["DEFAULT_IGNORE_PATTERNS"]
        LOAD["load_ignore_patterns(query)"]
        PARSE["_parse_ignore_file(file)"]
    end

    subgraph "ingestion.py (_process_node)"
        CHECK_EXC["_should_exclude?"]
        CHECK_INC["_should_include?"]
        SKIP["skip entry"]
        KEEP["process entry"]
    end

    DEFAULT --> LOAD
    LOAD --> PARSE
    LOAD -->|"merged set"| CHECK_EXC

    CHECK_EXC -->|"True"| SKIP
    CHECK_EXC -->|"False"| CHECK_INC
    CHECK_INC -->|"False"| SKIP
    CHECK_INC -->|"True"| KEEP

    SHE --> RON
    SHE --> PS
    SHI --> RON
    SHI --> PS
```

Both `_should_exclude()` and `_should_include()` delegate to `_relative_or_none()` to compute a repo-relative path, then match it against a `pathspec.PathSpec` built with `gitwildmatch` semantics (the same glob dialect as `.gitignore`).

Directories are always passed through `_should_include()` as `True` so that child entries can still be evaluated — only files are ultimately filtered out.

For full implementation details see [Pattern Matching and Filtering](#6.3).

Sources: [src/gitingest/utils/ingestion_utils.py:1-89](), [src/gitingest/ingestion.py:123-184]()

## Authentication

GitHub token authentication is part of the Git Operations subsystem in `utils/git_utils.py`. The relevant entry point for callers is `validate_github_token()`, which applies `_GITHUB_PAT_PATTERN` via `re.fullmatch`. Invalid tokens raise `InvalidGitHubTokenError` (from `utils/exceptions.py`).

**Token Formats Accepted by `_GITHUB_PAT_PATTERN`**

| Prefix | Length after prefix | Type |
|---|---|---|
| `ghp_` | 36 alphanumeric | Classic personal |
| `gho_` | 36 alphanumeric | Classic OAuth app |
| `ghu_` | 36 alphanumeric | Classic user-to-server |
| `ghs_` | 36 alphanumeric | Classic server-to-server |
| `ghr_` | 36 alphanumeric | Classic refresh |
| `github_pat_` | 22 alphanum + `_` + 59 alphanum | Fine-grained |

Once a token is validated, `create_git_auth_header()` encodes `x-oauth-basic:<token>` as Base64 and returns a string of the form `http.https://<hostname>/.extraheader=Authorization: Basic <b64>`. This value is applied to a `git.Repo` config via `create_git_repo()`, scoped to the individual repository object so that no global Git config is modified.

The `git_auth_context()` context manager wraps `create_authenticated_url()` and a bare `git.Git()` instance, providing both an authenticated URL and a command runner for one-off operations such as `ls-remote`.

Sources: [src/gitingest/utils/git_utils.py:29-396](), [tests/test_git_utils.py:23-56]()

## Integration Points

The supporting systems integrate with the core processing pipeline at several key points:

1. **Query Processing**: Git utilities validate repository URLs and check accessibility during query parsing
2. **Repository Cloning**: Authentication headers and Git commands are generated for secure repository access
3. **Content Ingestion**: File system utilities handle text encoding detection during file processing
4. **Data Flow**: Schemas ensure consistent data structures across all processing stages

These integration points ensure that supporting systems provide seamless functionality to the core processing pipeline while maintaining modularity and testability.

Sources: [src/gitingest/utils/git_utils.py:1-324](), [src/gitingest/utils/file_utils.py:1-78](), [src/gitingest/schemas/__init__.py:1-7]()

---

# Page: Git Operations

# Git Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitingest/clone.py](src/gitingest/clone.py)
- [src/gitingest/utils/git_utils.py](src/gitingest/utils/git_utils.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_clone.py](tests/test_clone.py)
- [tests/test_git_utils.py](tests/test_git_utils.py)

</details>



This document covers the Git utilities system that handles repository interaction, authentication, and validation within gitingest. The system provides low-level Git operations including repository cloning, authentication with GitHub tokens, command execution, and repository validation.

For information about the higher-level repository cloning process, see [Repository Cloning](#3.2). For details about query parsing and URL handling, see [Query Parsing and Validation](#3.1).

## Authentication System

The Git operations system provides comprehensive authentication support for GitHub repositories, including both public GitHub and GitHub Enterprise instances. The authentication mechanism uses GitHub Personal Access Tokens (PATs) with Base64-encoded Basic authentication headers.

```mermaid
graph TD
    subgraph "Token Validation"
        INPUT_TOKEN["User Token Input"]
        VALIDATE["validate_github_token()"]
        PATTERN_CHECK["_GITHUB_PAT_PATTERN"]
        VALID_TOKEN["Valid PAT Token"]
        INVALID_TOKEN["InvalidGitHubTokenError"]
    end
    
    subgraph "Authentication Header Creation"
        URL_INPUT["Repository URL"]
        IS_GITHUB["is_github_host()"]
        PARSE_URL["_parse_github_url()"]
        CREATE_AUTH["create_git_auth_header()"]
        BASE64_ENCODE["Base64 Encoding"]
        AUTH_HEADER["Git Auth Header"]
    end
    
    subgraph "Command Integration"
        GIT_CMD["Git Command"]
        ADD_AUTH["Add -c flag"]
        FINAL_CMD["Authenticated Git Command"]
    end
    
    INPUT_TOKEN --> VALIDATE
    VALIDATE --> PATTERN_CHECK
    PATTERN_CHECK --> VALID_TOKEN
    PATTERN_CHECK --> INVALID_TOKEN
    
    URL_INPUT --> IS_GITHUB
    IS_GITHUB --> PARSE_URL
    VALID_TOKEN --> CREATE_AUTH
    PARSE_URL --> CREATE_AUTH
    CREATE_AUTH --> BASE64_ENCODE
    BASE64_ENCODE --> AUTH_HEADER
    
    GIT_CMD --> ADD_AUTH
    AUTH_HEADER --> ADD_AUTH
    ADD_AUTH --> FINAL_CMD
```

**Authentication Flow**

The authentication system supports two types of GitHub PATs:
- **Classic tokens**: Format `ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_` followed by 36 alphanumeric characters
- **Fine-grained tokens**: Format `github_pat_` followed by 22 alphanumeric characters, underscore, and 59 alphanumeric characters

The `validate_github_token()` function uses a regex pattern to validate token formats, while `create_git_auth_header()` generates the appropriate authentication header for Git operations.

**Sources:** [src/gitingest/utils/git_utils.py:19-23](), [src/gitingest/utils/git_utils.py:308-323](), [src/gitingest/utils/git_utils.py:277-305](), [tests/test_git_utils.py:23-55]()

## Repository Detection and Validation

The system provides utilities to detect GitHub hosts and validate repository accessibility before attempting clone operations.

```mermaid
graph TB
    subgraph "Host Detection"
        URL_INPUT["Repository URL"]
        PARSE_HOST["urlparse()"]
        CHECK_GITHUB["hostname.startswith('github.')"]
        IS_GITHUB_HOST["is_github_host() result"]
    end
    
    subgraph "Repository Validation"
        REPO_URL["Repository URL"]
        HAS_TOKEN{"Token provided?"}
        GITHUB_HOST{"GitHub host?"}
        API_CHECK["GitHub API HEAD request"]
        DIRECT_CHECK["Direct repository HEAD request"]
        REPO_EXISTS["check_repo_exists() result"]
    end
    
    subgraph "GitHub URL Parsing"
        GITHUB_URL["GitHub URL"]
        PARSE_GITHUB["_parse_github_url()"]
        EXTRACT_PARTS["Extract hostname, owner, repo"]
        VALIDATE_FORMAT["Validate URL format"]
        PARSED_RESULT["(hostname, owner, repo)"]
    end
    
    URL_INPUT --> PARSE_HOST
    PARSE_HOST --> CHECK_GITHUB
    CHECK_GITHUB --> IS_GITHUB_HOST
    
    REPO_URL --> HAS_TOKEN
    HAS_TOKEN --> GITHUB_HOST
    GITHUB_HOST --> API_CHECK
    GITHUB_HOST --> DIRECT_CHECK
    API_CHECK --> REPO_EXISTS
    DIRECT_CHECK --> REPO_EXISTS
    
    GITHUB_URL --> PARSE_GITHUB
    PARSE_GITHUB --> EXTRACT_PARTS
    PARSE_GITHUB --> VALIDATE_FORMAT
    EXTRACT_PARTS --> PARSED_RESULT
```

**Repository Detection Process**

The `is_github_host()` function identifies GitHub and GitHub Enterprise instances by checking if the hostname starts with "github.". The `check_repo_exists()` function validates repository accessibility using different approaches:

- **GitHub repositories with token**: Uses GitHub API endpoints (`api.github.com` for public GitHub, `{host}/api/v3` for Enterprise)
- **Other repositories**: Direct HEAD requests to the repository URL

The `_parse_github_url()` function extracts repository components and validates URL format, ensuring proper owner/repo structure.

**Sources:** [src/gitingest/utils/git_utils.py:25-40](), [src/gitingest/utils/git_utils.py:108-151](), [src/gitingest/utils/git_utils.py:154-189](), [tests/test_git_utils.py:150-177]()

## Git Command Execution

The system provides asynchronous Git command execution with error handling and platform-specific considerations.

```mermaid
graph TD
    subgraph "Command Preparation"
        BASE_CMD["Base Git Command"]
        LOCAL_PATH["Local Path"]
        REPO_URL["Repository URL"]
        TOKEN["Optional Token"]
        CREATE_CMD["create_git_command()"]
        PREPARED_CMD["Prepared Git Command"]
    end
    
    subgraph "Command Execution"
        GIT_CHECK["ensure_git_installed()"]
        WINDOWS_CHECK["Windows longpaths check"]
        EXECUTE["run_command()"]
        SUBPROCESS["asyncio.create_subprocess_exec()"]
        STDOUT_STDERR["(stdout, stderr)"]
        ERROR_CHECK["returncode != 0?"]
        RUNTIME_ERROR["RuntimeError"]
    end
    
    subgraph "Authentication Integration"
        AUTH_NEEDED{"GitHub + Token?"}
        AUTH_HEADER["create_git_auth_header()"]
        ADD_CONFIG["Add -c flag"]
        FINAL_CMD["Authenticated Command"]
    end
    
    BASE_CMD --> CREATE_CMD
    LOCAL_PATH --> CREATE_CMD
    REPO_URL --> CREATE_CMD
    TOKEN --> CREATE_CMD
    CREATE_CMD --> PREPARED_CMD
    
    PREPARED_CMD --> GIT_CHECK
    GIT_CHECK --> WINDOWS_CHECK
    GIT_CHECK --> EXECUTE
    EXECUTE --> SUBPROCESS
    SUBPROCESS --> STDOUT_STDERR
    STDOUT_STDERR --> ERROR_CHECK
    ERROR_CHECK --> RUNTIME_ERROR
    
    TOKEN --> AUTH_NEEDED
    AUTH_NEEDED --> AUTH_HEADER
    AUTH_HEADER --> ADD_CONFIG
    ADD_CONFIG --> FINAL_CMD
```

**Command Execution Features**

The `run_command()` function provides asynchronous Git command execution with proper error handling. The `ensure_git_installed()` function verifies Git availability and includes Windows-specific checks for long path support.

The `create_git_command()` function builds Git commands with authentication when needed, automatically adding the `-c` flag with authentication headers for GitHub repositories.

**Sources:** [src/gitingest/utils/git_utils.py:43-73](), [src/gitingest/utils/git_utils.py:76-105](), [src/gitingest/utils/git_utils.py:251-274](), [tests/test_git_utils.py:87-102]()

## Repository Cloning

The cloning system handles complex repository cloning scenarios including partial clones, submodules, and specific branch/tag/commit checkout.

```mermaid
graph TD
    subgraph "Clone Configuration"
        INGESTION_QUERY["IngestionQuery"]
        EXTRACT_CONFIG["extract_clone_config()"]
        CLONE_CONFIG["CloneConfig"]
        CONFIG_FIELDS["url, local_path, branch, tag, commit, subpath, blob, include_submodules"]
    end
    
    subgraph "Clone Process"
        CLONE_START["clone_repo()"]
        ENSURE_DIR["ensure_directory()"]
        CHECK_EXISTS["check_repo_exists()"]
        BUILD_CLONE_CMD["Build clone command"]
        EXECUTE_CLONE["Execute git clone"]
        PARTIAL_CLONE{"Partial clone?"}
        CHECKOUT_PARTIAL["_checkout_partial_clone()"]
        COMMIT_CHECKOUT{"Commit specified?"}
        CHECKOUT_COMMIT["git checkout commit"]
    end
    
    subgraph "Clone Command Options"
        BASE_OPTIONS["--single-branch"]
        SUBMODULES{"include_submodules?"}
        RECURSE_SUB["--recurse-submodules"]
        PARTIAL{"subpath != '/'?"}
        FILTER_SPARSE["--filter=blob:none --sparse"]
        SHALLOW{"!commit?"}
        DEPTH_1["--depth=1"]
        BRANCH_TAG{"tag || branch?"}
        BRANCH_OPT["--branch"]
    end
    
    INGESTION_QUERY --> EXTRACT_CONFIG
    EXTRACT_CONFIG --> CLONE_CONFIG
    CLONE_CONFIG --> CONFIG_FIELDS
    
    CLONE_CONFIG --> CLONE_START
    CLONE_START --> ENSURE_DIR
    ENSURE_DIR --> CHECK_EXISTS
    CHECK_EXISTS --> BUILD_CLONE_CMD
    BUILD_CLONE_CMD --> EXECUTE_CLONE
    EXECUTE_CLONE --> PARTIAL_CLONE
    PARTIAL_CLONE --> CHECKOUT_PARTIAL
    EXECUTE_CLONE --> COMMIT_CHECKOUT
    COMMIT_CHECKOUT --> CHECKOUT_COMMIT
    
    BUILD_CLONE_CMD --> BASE_OPTIONS
    BASE_OPTIONS --> SUBMODULES
    SUBMODULES --> RECURSE_SUB
    BASE_OPTIONS --> PARTIAL
    PARTIAL --> FILTER_SPARSE
    BASE_OPTIONS --> SHALLOW
    SHALLOW --> DEPTH_1
    SHALLOW --> BRANCH_TAG
    BRANCH_TAG --> BRANCH_OPT
```

**Clone Configuration and Process**

The `CloneConfig` dataclass encapsulates all clone parameters, extracted from `IngestionQuery` objects. The `clone_repo()` function orchestrates the entire cloning process with support for:

- **Partial clones**: Using `--filter=blob:none --sparse` for subpath-specific clones
- **Submodules**: Optional `--recurse-submodules` support
- **Shallow clones**: `--depth=1` for faster clones unless specific commit required
- **Branch/tag selection**: Preferring tags over branches when both specified
- **Sparse checkout**: Configuring specific subpaths via `git sparse-checkout set`

**Sources:** [src/gitingest/clone.py:24-97](), [src/gitingest/clone.py:99-115](), [src/gitingest/schemas/ingestion.py:13-49](), [src/gitingest/schemas/ingestion.py:105-132]()

## Remote Reference Fetching

The system provides capabilities to fetch remote branches and tags from Git repositories without cloning.

```mermaid
graph LR
    subgraph "Reference Fetching"
        FETCH_START["fetch_remote_branches_or_tags()"]
        REF_TYPE["ref_type: 'branches' | 'tags'"]
        BUILD_LS_CMD["Build ls-remote command"]
        AUTH_CHECK{"GitHub + Token?"}
        ADD_AUTH["Add authentication"]
        EXECUTE_LS["Execute git ls-remote"]
        PARSE_OUTPUT["Parse stdout"]
        EXTRACT_REFS["Extract ref names"]
        REFS_LIST["List of branch/tag names"]
    end
    
    subgraph "Command Options"
        LS_REMOTE["git ls-remote"]
        HEADS_TAGS["--heads | --tags"]
        REFS_FILTER["--refs (tags only)"]
        TARGET_URL["repository URL"]
    end
    
    FETCH_START --> REF_TYPE
    REF_TYPE --> BUILD_LS_CMD
    BUILD_LS_CMD --> AUTH_CHECK
    AUTH_CHECK --> ADD_AUTH
    BUILD_LS_CMD --> EXECUTE_LS
    EXECUTE_LS --> PARSE_OUTPUT
    PARSE_OUTPUT --> EXTRACT_REFS
    EXTRACT_REFS --> REFS_LIST
    
    BUILD_LS_CMD --> LS_REMOTE
    LS_REMOTE --> HEADS_TAGS
    LS_REMOTE --> REFS_FILTER
    LS_REMOTE --> TARGET_URL
```

**Remote Reference Operations**

The `fetch_remote_branches_or_tags()` function retrieves available branches or tags from remote repositories using `git ls-remote`. The function:

- Uses `--heads` for branches and `--tags` for tags
- Applies `--refs` filter for tags to exclude peeled tag objects
- Parses output to extract reference names after `refs/heads/` or `refs/tags/`
- Supports authentication for private GitHub repositories

**Sources:** [src/gitingest/utils/git_utils.py:192-248]()

## Configuration Integration

The Git operations system integrates with the broader gitingest configuration through schema objects and query processing.

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `CloneConfig` | Clone operation parameters | `url`, `local_path`, `branch`, `tag`, `commit`, `subpath`, `blob`, `include_submodules` |
| `IngestionQuery` | High-level query representation | `url`, `local_path`, `branch`, `tag`, `commit`, `subpath`, `include_submodules` |
| Authentication | GitHub token handling | Token validation, auth header generation |
| Command execution | Git command orchestration | Async execution, error handling, platform support |

**Configuration Flow**

The `IngestionQuery.extract_clone_config()` method transforms high-level query parameters into `CloneConfig` objects suitable for the cloning system. The `blob` field is derived from the query type, indicating whether the operation targets a specific file.

**Sources:** [src/gitingest/schemas/ingestion.py:105-132](), [src/gitingest/schemas/ingestion.py:134-145]()

---

# Page: File System Processing

# File System Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitingest/ingestion.py](src/gitingest/ingestion.py)
- [src/gitingest/utils/ingestion_utils.py](src/gitingest/utils/ingestion_utils.py)
- [tests/test_ingestion.py](tests/test_ingestion.py)

</details>



This document covers the file system processing subsystem within gitingest, which handles the traversal, filtering, and content extraction of files and directories. This system is responsible for converting a repository's file structure into structured data that can be formatted for LLM consumption.

For information about repository cloning and Git operations, see [Git Operations](#6.1). For pattern matching and filtering rules, see [Pattern Matching and Filtering](#6.3).

## Core Data Structures

The file system processing system uses several key data structures to represent the file hierarchy and track processing statistics.

### FileSystemNode

`FileSystemNode` represents individual files, directories, and symlinks in the repository structure. Each node holds metadata about its type, size, path, and child relationships. It is defined in `gitingest.schemas` and imported in `ingestion.py`.

**FileSystemNode and FileSystemNodeType relationship**

```mermaid
graph TD
    FSNode["FileSystemNode"] --> |"type field"| FSType["FileSystemNodeType"]
    FSNode --> |"children: list"| Children["list[FileSystemNode]"]
    FSNode --> |"scalar fields"| Metadata["name, size, path_str, depth, file_count, dir_count"]
    FSNode --> |"path: Path"| PathRef["pathlib.Path"]

    FSType --> FILE["FILE"]
    FSType --> DIRECTORY["DIRECTORY"]
    FSType --> SYMLINK["SYMLINK"]

    Children --> |"recursive"| FSNode
```

Sources: [src/gitingest/ingestion.py:10](), [src/gitingest/ingestion.py:71-103]()

### FileSystemStats

`FileSystemStats` tracks global statistics across the entire traversal, allowing `limit_exceeded` to enforce hard caps independently of the node tree.

| Field | Purpose | Compared Against |
|-------|---------|-----------------|
| `total_files` | Count of files added so far | `MAX_FILES` |
| `total_size` | Cumulative byte count of files added | `MAX_TOTAL_SIZE_BYTES` |

Sources: [src/gitingest/ingestion.py:10](), [src/gitingest/ingestion.py:105-107]()

## File System Traversal Process

The traversal process follows a recursive depth-first approach, processing each node according to its type and applying filters at each level.

### Main Ingestion Flow

```mermaid
flowchart TD
    Start["`ingest_query(query)`"] --> PathCheck["`path.exists()`"]
    PathCheck --> |"False"| Error["`ValueError: cannot be found`"]
    PathCheck --> |"True"| TypeCheck["`query.type == 'blob' or path.is_file()`"]
    
    TypeCheck --> |"True"| SingleFile["`Process single file`"]
    TypeCheck --> |"False"| MultiFile["`Process directory tree`"]
    
    SingleFile --> CreateFileNode["`FileSystemNode(type=FILE)`"]
    CreateFileNode --> ValidateContent["`file_node.content exists`"]
    ValidateContent --> |"False"| ContentError["`ValueError: no content`"]
    ValidateContent --> |"True"| FormatSingle["`format_node(file_node)`"]
    
    MultiFile --> CreateRootNode["`FileSystemNode(type=DIRECTORY)`"]
    CreateRootNode --> InitStats["`FileSystemStats()`"]
    InitStats --> ProcessNode["`_process_node(root_node)`"]
    ProcessNode --> FormatTree["`format_node(root_node)`"]
    
    FormatSingle --> Return["`Return (summary, structure, content)`"]
    FormatTree --> Return
```

**Main Ingestion Process**
Sources: [src/gitingest/ingestion.py:21-120]()

### Node Processing Algorithm

`_process_node` implements the core recursive traversal logic. It iterates directory entries, applies pattern filters, dispatches by entry type, and rolls up size and count metrics into the parent node.

**`_process_node` control flow**

```mermaid
flowchart TD
    ProcessNode["_process_node(node, query, stats)"] --> LimitCheck["limit_exceeded(stats, depth)"]
    LimitCheck --> |"True"| Return["return"]
    LimitCheck --> |"False"| IterateChildren["for sub_path in node.path.iterdir()"]

    IterateChildren --> IgnoreCheck["query.ignore_patterns and _should_exclude(sub_path)"]
    IgnoreCheck --> |"True"| Continue["continue"]
    IgnoreCheck --> |"False"| IncludeCheck["query.include_patterns and not _should_include(sub_path)"]

    IncludeCheck --> |"True"| Continue
    IncludeCheck --> |"False"| TypeCheck["Check path type"]

    TypeCheck --> |"is_symlink()"| ProcessSymlink["_process_symlink()"]
    TypeCheck --> |"is_file()"| SizeCheck["sub_path.stat().st_size > query.max_file_size"]
    TypeCheck --> |"is_dir()"| ProcessDirectory["Recurse _process_node(child_directory_node)"]
    TypeCheck --> |"else"| Warning["logger.warning: Unknown file type, skipping"]

    SizeCheck --> |"True"| Skip["logger.debug: Skipping file, continue"]
    SizeCheck --> |"False"| ProcessFile["_process_file()"]

    ProcessSymlink --> UpdateParent["Append child, update parent counts"]
    ProcessFile --> UpdateParent
    ProcessDirectory --> CheckEmpty["child_directory_node.children empty?"]

    CheckEmpty --> |"yes"| Continue
    CheckEmpty --> |"no"| UpdateParent

    UpdateParent --> SortChildren["node.sort_children()"]
    SortChildren --> Return
```

Sources: [src/gitingest/ingestion.py:123-184]()

## File Type Processing

The system handles different file system entity types with specialized processing functions.

### File Processing

`_process_file` enforces both the per-file size cap (`query.max_file_size`, checked in `_process_node` before calling this function) and the global limits tracked by `FileSystemStats`.

**`_process_file` decision flow**

```mermaid
flowchart TD
    ProcessFile["_process_file(path, parent_node, stats, local_path)"] --> FileLimit["stats.total_files + 1 > MAX_FILES"]
    FileLimit --> |"True"| WarnFiles["logger.warning: Maximum file limit reached, return"]
    FileLimit --> |"False"| GetSize["file_size = path.stat().st_size"]

    GetSize --> SizeLimit["stats.total_size + file_size > MAX_TOTAL_SIZE_BYTES"]
    SizeLimit --> |"True"| WarnSize["logger.warning: would exceed total size limit, return"]
    SizeLimit --> |"False"| UpdateStats["stats.total_files += 1\nstats.total_size += file_size"]

    UpdateStats --> CreateNode["FileSystemNode(type=FILE, size=file_size)"]
    CreateNode --> AppendChild["parent_node.children.append(child)"]
    AppendChild --> UpdateParent["parent_node.size += file_size\nparent_node.file_count += 1"]

    WarnFiles --> Return["return"]
    WarnSize --> Return
    UpdateParent --> Return
```

Sources: [src/gitingest/ingestion.py:216-273]()

### Symlink Processing

`_process_symlink` creates a `FileSystemNode` with `FileSystemNodeType.SYMLINK`, increments `stats.total_files` by one, and appends the node to the parent. No file content is read from symlinks.

Sources: [src/gitingest/ingestion.py:187-213]()

## Pattern Matching Integration

The file system processing integrates with pattern matching utilities to filter files and directories during traversal.

### Pattern Evaluation Flow

```mermaid
flowchart TD
    PathCheck["`Check path in _process_node`"] --> HasIgnore["`query.ignore_patterns exists`"]
    HasIgnore --> |"True"| ShouldExclude["`_should_exclude(sub_path, query.local_path, query.ignore_patterns)`"]
    HasIgnore --> |"False"| HasInclude["`query.include_patterns exists`"]
    
    ShouldExclude --> |"True"| Continue["`continue (skip path)`"]
    ShouldExclude --> |"False"| HasInclude
    
    HasInclude --> |"True"| ShouldInclude["`_should_include(sub_path, query.local_path, query.include_patterns)`"]
    HasInclude --> |"False"| ProcessPath["`Process path normally`"]
    
    ShouldInclude --> |"False"| Continue
    ShouldInclude --> |"True"| ProcessPath
```

**Pattern Matching Integration**
Sources: [src/gitingest/ingestion.py:143-161](), [src/gitingest/utils/ingestion_utils.py:13-66]()

### Pattern Matching Utilities

The pattern matching system uses `PathSpec` with `gitwildmatch` patterns:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `_should_include` | Check if path matches include patterns | `True` if matches any include pattern |
| `_should_exclude` | Check if path matches ignore patterns | `True` if matches any ignore pattern |
| `_relative_or_none` | Convert to relative path or None | `Path` relative to base or `None` |

Sources: [src/gitingest/utils/ingestion_utils.py:13-88]()

## File Content Extraction

File content is extracted using encoding detection utilities to handle various text encodings.

### Encoding Detection Process

```mermaid
flowchart TD
    ReadFile["`FileSystemNode content access`"] --> GetPreferred["`_get_preferred_encodings()`"]
    GetPreferred --> ReadChunk["`_read_chunk(path)`"]
    ReadChunk --> |"None"| Failed["`Content extraction failed`"]
    ReadChunk --> |"bytes"| TryEncodings["`Try each encoding in order`"]
    
    TryEncodings --> TestDecode["`_decodes(chunk, encoding)`"]
    TestDecode --> |"True"| Success["`Use encoding for full file`"]
    TestDecode --> |"False"| NextEncoding["`Try next encoding`"]
    
    NextEncoding --> TryEncodings
    Success --> ReturnContent["`Return decoded content`"]
    Failed --> ReturnContent
```

**Encoding Detection Flow**
Sources: [src/gitingest/utils/file_utils.py:20-78]()

### Platform-Specific Encoding Preferences

The system uses platform-specific encoding preferences:

| Platform | Primary Encodings |
|----------|------------------|
| All | `locale.getpreferredencoding()`, `utf-8`, `utf-16`, `utf-16le`, `utf-8-sig`, `latin` |
| Windows | Additional: `cp1252`, `iso-8859-1` |

Sources: [src/gitingest/utils/file_utils.py:20-33]()

## Safety Limits and Controls

The system implements several safety mechanisms to prevent resource exhaustion.

### Limit Enforcement

`limit_exceeded` is called at the start of every `_process_node` invocation. If any limit is breached the function returns `True` and traversal of that subtree stops immediately.

**`limit_exceeded` decision tree**

```mermaid
flowchart TD
    LimitCheck["limit_exceeded(stats, depth)"] --> DepthCheck["depth > MAX_DIRECTORY_DEPTH"]
    DepthCheck --> |"True"| DepthWarn["logger.warning: Maximum directory depth limit reached\nreturn True"]
    DepthCheck --> |"False"| FileCheck["stats.total_files >= MAX_FILES"]

    FileCheck --> |"True"| FileWarn["logger.warning: Maximum file limit reached\nreturn True"]
    FileCheck --> |"False"| SizeCheck["stats.total_size >= MAX_TOTAL_SIZE_BYTES"]

    SizeCheck --> |"True"| SizeWarn["logger.warning: Maximum total size limit reached\nreturn True"]
    SizeCheck --> |"False"| NoLimit["return False"]
```

Sources: [src/gitingest/ingestion.py:276-325]()

### Configuration Constants

The limits are imported from the configuration module:

| Constant | Purpose | Source |
|----------|---------|---------|
| `MAX_DIRECTORY_DEPTH` | Maximum traversal depth | `gitingest.config` |
| `MAX_FILES` | Maximum number of files to process | `gitingest.config` |
| `MAX_TOTAL_SIZE_BYTES` | Maximum cumulative file size | `gitingest.config` |

Sources: [src/gitingest/ingestion.py:8](), [src/gitingest/config.py]()

## Integration with Output Formatting

The processed file system structure is passed to the output formatting system for LLM-optimized presentation.

```mermaid
flowchart LR
    FSNode["`FileSystemNode tree`"] --> FormatNode["`format_node(node, query)`"]
    FormatNode --> Summary["`Summary string`"]
    FormatNode --> Structure["`Directory structure`"]
    FormatNode --> Content["`File contents`"]
    
    Summary --> Output["`(summary, structure, content)`"]
    Structure --> Output
    Content --> Output
```

**Output Integration**
Sources: [src/gitingest/ingestion.py:68](), [src/gitingest/ingestion.py:81]()

---

# Page: Pattern Matching and Filtering

# Pattern Matching and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gitingest/entrypoint.py](src/gitingest/entrypoint.py)
- [src/gitingest/ingestion.py](src/gitingest/ingestion.py)
- [src/gitingest/utils/ignore_patterns.py](src/gitingest/utils/ignore_patterns.py)
- [src/gitingest/utils/ingestion_utils.py](src/gitingest/utils/ingestion_utils.py)
- [tests/test_ingestion.py](tests/test_ingestion.py)

</details>



## Purpose and Scope

This page documents the pattern matching and filtering subsystem used during directory traversal in gitingest. It covers how ignore and include patterns are loaded, parsed, merged, and applied to determine which files are included in the ingestion output.

This page is specifically about the **filtering logic** applied during traversal. For how traversal itself works (depth limits, size limits, node construction), see [File System Processing](#6.2). For how user-supplied patterns reach this subsystem from the CLI or Python API, see [Command Line Interface](#2.1) and [Python Package API](#2.4).

---

## How Filtering Fits Into the Pipeline

Filtering operates at two points in the ingestion pipeline:

1. **Before traversal** — `_apply_gitignores` in `entrypoint.py` reads `.gitignore` and `.gitingestignore` from the repository and merges the resulting patterns into `query.ignore_patterns`. User-supplied exclude and include patterns are merged via `process_patterns` at the same stage.
2. **During traversal** — `_process_node` in `ingestion.py` calls `_should_exclude` and `_should_include` for every filesystem entry before deciding whether to recurse or include it.

**Data flow diagram: Pattern Matching and Filtering**

```mermaid
flowchart TD
    A["User input\n(exclude_patterns, include_patterns)"] --> B["process_patterns()\nutils/pattern_utils.py"]
    C["DEFAULT_IGNORE_PATTERNS\nutils/ignore_patterns.py"] --> B
    B --> D["query.ignore_patterns\nquery.include_patterns"]
    E[".gitignore\n.gitingestignore\nin repo"] --> F["load_ignore_patterns()\n_parse_ignore_file()"]
    F --> D
    D --> G["_process_node()\ningestion.py"]
    G --> H{"_should_exclude()\ningestion_utils.py"}
    G --> I{"_should_include()\ningestion_utils.py"}
    H -->|"True"| J["Skip entry"]
    I -->|"False"| J
    H -->|"False"| K["Continue processing"]
    I -->|"True"| K
```

Sources: [src/gitingest/entrypoint.py:109-138](), [src/gitingest/ingestion.py:142-147]()

---

## Default Ignore Patterns

`DEFAULT_IGNORE_PATTERNS` is a `set[str]` defined in [src/gitingest/utils/ignore_patterns.py:7-168](). It contains patterns for common files and directories that are almost never useful in an ingestion output. These are applied unconditionally unless the user explicitly overrides them.

The patterns are grouped by category:

| Category | Example Patterns |
|---|---|
| Python | `*.pyc`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, `poetry.lock` |
| JavaScript/Node | `node_modules`, `package-lock.json`, `yarn.lock`, `.npm`, `bun.lock` |
| Java | `*.class`, `*.jar`, `*.war`, `.gradle/`, `build/` |
| C/C++ | `*.o`, `*.obj`, `*.dll`, `*.exe`, `*.lib`, `*.out` |
| Swift/Xcode | `*.xcodeproj/`, `*.xcworkspace/`, `xcuserdata/` |
| Ruby | `*.gem`, `.bundle/`, `Gemfile.lock` |
| Rust | `Cargo.lock`, `**/*.rs.bk`, `target/` |
| .NET/C# | `obj/`, `*.suo`, `*.nupkg` |
| Version control | `.git`, `.svn`, `.hg`, `.gitignore`, `.gitmodules` |
| Images/media | `*.svg`, `*.png`, `*.jpg`, `*.gif`, `*.pdf`, `*.mp4` |
| Virtual environments | `venv`, `.venv`, `env`, `.env` |
| IDEs/editors | `.idea`, `.vscode`, `*.sublime-*` |
| Temp/cache | `*.log`, `*.bak`, `*.swp`, `.DS_Store`, `Thumbs.db` |
| Build artifacts | `dist`, `*.egg-info`, `*.whl`, `*.so` |
| Database | `*.db`, `*.sqlite`, `*.sqlite3` |
| Minified/maps | `*.min.js`, `*.min.css`, `*.map` |
| Terraform | `*.tfstate*` |
| Misc | `vendor/`, `digest.txt` |

`DEFAULT_IGNORE_PATTERNS` uses glob/wildmatch syntax matching `.gitignore` conventions. Patterns with a trailing `/` match only directories; patterns with a leading `**` match at any depth.

Sources: [src/gitingest/utils/ignore_patterns.py:7-168]()

---

## Loading Patterns from Ignore Files

### `load_ignore_patterns`

[src/gitingest/utils/ignore_patterns.py:171-197]()

```
load_ignore_patterns(root: Path, filename: str) -> set[str]
```

Recursively walks `root` using `root.rglob(filename)`, locates every file matching `filename`, and delegates each one to `_parse_ignore_file`. Returns the union of all collected patterns as a `set[str]`.

It is called twice in `_apply_gitignores` — once for `.gitignore` and once for `.gitingestignore`:

```python
# entrypoint.py _apply_gitignores
for fname in (".gitignore", ".gitingestignore"):
    query.ignore_patterns.update(load_ignore_patterns(query.local_path, filename=fname))
```

Sources: [src/gitingest/utils/ignore_patterns.py:171-197](), [src/gitingest/entrypoint.py:262-272]()

---

### `_parse_ignore_file`

[src/gitingest/utils/ignore_patterns.py:200-240]()

```
_parse_ignore_file(ignore_file: Path, root: Path) -> set[str]
```

Parses a single ignore file and returns the set of patterns it defines. The parsing rules are:

| Rule | Behavior |
|---|---|
| Blank lines | Skipped |
| Lines starting with `#` | Skipped (comments) |
| Lines starting with `!` | Negation: the `!` prefix is preserved in the returned pattern string |
| Lines starting with `/` | Leading `/` is stripped; pattern is treated as relative to the ignore file's directory |
| All other lines | Taken as-is, resolved relative to the ignore file's directory |

The pattern is prepended with its directory path relative to `root` so that patterns from nested ignore files match the correct subtree. For example, a pattern `*.log` in a file at `src/.gitignore` becomes `src/*.log` in the returned set.

**Diagram: `_parse_ignore_file` line-by-line rules**

```mermaid
flowchart TD
    R["Read line from ignore file"] --> S{"Empty or\nstarts with #?"}
    S -->|"Yes"| SKIP["Skip line"]
    S -->|"No"| N{"Starts with !?"}
    N -->|"Yes"| NEG["Strip !, set negated=True"]
    N -->|"No"| SL{"Starts with /?"}
    NEG --> SL
    SL -->|"Yes"| STRIP["Strip leading /"]
    SL -->|"No"| BODY["pattern_body = (base_dir / line).as_posix()"]
    STRIP --> BODY
    BODY --> NCHECK{"negated?"}
    NCHECK -->|"Yes"| ADD_NEG["Add '!' + pattern_body to set"]
    NCHECK -->|"No"| ADD_POS["Add pattern_body to set"]
```

Sources: [src/gitingest/utils/ignore_patterns.py:200-240]()

---

## Applying Patterns During Traversal

Both `_should_exclude` and `_should_include` live in [src/gitingest/utils/ingestion_utils.py](). They use `pathspec.PathSpec` with the `gitwildmatch` format, which implements the same glob semantics as `.gitignore`.

### `_should_exclude`

[src/gitingest/utils/ingestion_utils.py:43-66]()

```
_should_exclude(path: Path, base_path: Path, ignore_patterns: set[str]) -> bool
```

- Computes the path relative to `base_path` via `_relative_or_none`.
- If the path is outside `base_path`, returns `True` (treat as already excluded).
- Builds a `PathSpec` from `ignore_patterns` using `gitwildmatch`.
- Returns `True` if the relative path matches any pattern in the spec.

Called in `_process_node` for every filesystem entry. If it returns `True`, the entry is skipped unconditionally:

```python
if query.ignore_patterns and _should_exclude(sub_path, query.local_path, query.ignore_patterns):
    continue
```

Sources: [src/gitingest/utils/ingestion_utils.py:43-66](), [src/gitingest/ingestion.py:143-144]()

---

### `_should_include`

[src/gitingest/utils/ingestion_utils.py:13-40]()

```
_should_include(path: Path, base_path: Path, include_patterns: set[str]) -> bool
```

- Computes the path relative to `base_path` via `_relative_or_none`.
- If the path is outside `base_path`, returns `False`.
- **Directories always return `True`** — this is critical. Directories are never excluded by the include filter, so their children can still be evaluated. Filtering of directories only happens via `_should_exclude`.
- For files, builds a `PathSpec` and checks if the relative path matches any pattern.

Called in `_process_node` only when `query.include_patterns` is non-empty. If it returns `False` for a file, that file is skipped:

```python
if query.include_patterns and not _should_include(sub_path, query.local_path, query.include_patterns):
    continue
```

Sources: [src/gitingest/utils/ingestion_utils.py:13-40](), [src/gitingest/ingestion.py:146-147]()

---

### `_relative_or_none`

[src/gitingest/utils/ingestion_utils.py:69-88]()

A small helper used by both functions. It calls `path.relative_to(base)` and returns `None` on `ValueError` (i.e., when `path` is not under `base`). Both `_should_exclude` and `_should_include` treat a `None` result as a signal to bail out safely.

Sources: [src/gitingest/utils/ingestion_utils.py:69-88]()

---

## Pattern Merging: `process_patterns`

`process_patterns` is imported from `gitingest.utils.pattern_utils` and called in `entrypoint.py`:

```python
query.ignore_patterns, query.include_patterns = process_patterns(
    exclude_patterns=exclude_patterns,
    include_patterns=include_patterns,
)
```

It is responsible for normalizing user-supplied patterns (which may be a single string or a `set[str]`) and merging them with `DEFAULT_IGNORE_PATTERNS`. The return value is a `(ignore_patterns, include_patterns)` tuple that is stored on the `IngestionQuery` object before traversal begins.

Sources: [src/gitingest/entrypoint.py:109-112]()

---

## `_apply_gitignores` in `entrypoint.py`

[src/gitingest/entrypoint.py:262-272]()

After cloning or resolving the local path, `ingest_async` calls `_apply_gitignores(query)` unless the caller passed `include_gitignored=True`. This function extends `query.ignore_patterns` in-place by reading `.gitignore` and `.gitingestignore` from the repository root and all subdirectories.

```python
def _apply_gitignores(query: IngestionQuery) -> None:
    for fname in (".gitignore", ".gitingestignore"):
        query.ignore_patterns.update(load_ignore_patterns(query.local_path, filename=fname))
```

The `include_gitignored` flag (available in both `ingest` and `ingest_async`) bypasses this step entirely. When `True`, only `DEFAULT_IGNORE_PATTERNS` and user-supplied patterns apply.

Sources: [src/gitingest/entrypoint.py:136-138](), [src/gitingest/entrypoint.py:262-272]()

---

## End-to-End Pattern Lifecycle

**Diagram: Pattern sources, merge points, and application in code**

```mermaid
flowchart LR
    subgraph "User Input"
        UI_EX["exclude_patterns\n(str or set[str])"]
        UI_IN["include_patterns\n(str or set[str])"]
    end

    subgraph "utils/ignore_patterns.py"
        DIP["DEFAULT_IGNORE_PATTERNS\nset[str]"]
        LIP["load_ignore_patterns()"]
        PIF["_parse_ignore_file()"]
    end

    subgraph "utils/pattern_utils.py"
        PP["process_patterns()"]
    end

    subgraph "entrypoint.py"
        AG["_apply_gitignores()"]
        IQ_IGN["query.ignore_patterns"]
        IQ_INC["query.include_patterns"]
    end

    subgraph "ingestion.py"
        PN["_process_node()"]
    end

    subgraph "utils/ingestion_utils.py"
        SE["_should_exclude()"]
        SI["_should_include()"]
        RN["_relative_or_none()"]
    end

    subgraph "pathspec (third-party)"
        PS["PathSpec.from_lines\n('gitwildmatch', patterns)"]
    end

    DIP --> PP
    UI_EX --> PP
    UI_IN --> PP
    PP --> IQ_IGN
    PP --> IQ_INC

    AG --> LIP
    LIP --> PIF
    PIF -->|"parsed patterns"| IQ_IGN

    IQ_IGN --> PN
    IQ_INC --> PN

    PN --> SE
    PN --> SI
    SE --> RN
    SI --> RN
    SE --> PS
    SI --> PS
    PS -->|"match_file()"| PN
```

Sources: [src/gitingest/entrypoint.py:109-138](), [src/gitingest/utils/ignore_patterns.py:171-240](), [src/gitingest/utils/ingestion_utils.py:1-88](), [src/gitingest/ingestion.py:142-147]()

---

## Interaction Between Include and Exclude

The two filters are **independent** and applied in sequence for every filesystem entry. The logic in `_process_node` is:

1. If `ignore_patterns` is non-empty and `_should_exclude` returns `True` → skip.
2. If `include_patterns` is non-empty and `_should_include` returns `False` → skip.
3. Otherwise → process the entry.

A key design choice: `_should_include` **always returns `True` for directories**. This means include patterns never prune entire directories during traversal; they only filter files. This allows a pattern like `*.py` to correctly collect Python files from every subdirectory without having to explicitly allow each directory.

| Entry type | `_should_exclude` result | `_should_include` result | Action |
|---|---|---|---|
| File | `True` | any | Skip |
| File | `False` | `False` | Skip |
| File | `False` | `True` | Process |
| Directory | `True` | any | Skip |
| Directory | `False` | any | Recurse (always `True` from `_should_include`) |

Sources: [src/gitingest/utils/ingestion_utils.py:36-37](), [src/gitingest/ingestion.py:142-147]()

---

## Pattern Syntax Reference

All patterns use the `gitwildmatch` dialect (the same as `.gitignore`), interpreted by the `pathspec` library. The following syntax is supported:

| Syntax | Meaning |
|---|---|
| `*.py` | Match any `.py` file in any directory |
| `src/*.py` | Match `.py` files directly under `src/` |
| `src/**/*.py` | Match `.py` files at any depth under `src/` |
| `**/node_modules` | Match `node_modules` at any depth |
| `build/` | Match only directories named `build` |
| `/README.md` | Match only at the repository root (leading `/` stripped during parse) |
| `!pattern` | Negate a pattern (re-include a previously excluded path) |

Negation patterns (`!`) are preserved through `_parse_ignore_file` and stored in the pattern set with the `!` prefix intact. `pathspec.PathSpec` interprets them correctly.

Sources: [src/gitingest/utils/ignore_patterns.py:228-238](), [src/gitingest/utils/ingestion_utils.py:38-40](), [src/gitingest/utils/ingestion_utils.py:64-66]()