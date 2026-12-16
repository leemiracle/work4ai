<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_engine.py](tests/test_engine.py)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/email_orchestrator.py](user_scanner/core/email_orchestrator.py)
- [user_scanner/core/helpers.py](user_scanner/core/helpers.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This document details the internal architecture of user-scanner, covering the orchestration pattern, engine API, module loading system, and concurrency model. This page provides an overview of how the core components interact to execute scans across 100+ platforms.

For CLI usage patterns, see [Command Line Interface](#2). For detailed module development, see [Module Development Guide](#8). For library usage examples, see [Library Mode](#7).

## Purpose and Scope

The core architecture implements a layered design that separates concerns between user interaction (CLI/library), scan orchestration, module execution, and result aggregation. This document focuses on the internal mechanics: how modules are discovered, how requests are orchestrated, how concurrency is managed, and how results flow through the system.

---

## Architectural Layers

The system follows a four-layer architecture with clear boundaries between components.

**Diagram: Core Architecture Layers**

```mermaid
graph TB
    subgraph "Layer 1: Entry Points"
        CLI["CLI<br/>__main__.py:main()"]
        LIB["Library API<br/>engine.check()<br/>engine.check_category()<br/>engine.check_all()"]
    end
    
    subgraph "Layer 2: Orchestration"
        USER_ORCH["Username Orchestrator<br/>orchestrator.py<br/>run_user_full()<br/>run_user_category()<br/>run_user_module()"]
        EMAIL_ORCH["Email Orchestrator<br/>email_orchestrator.py<br/>run_email_full_batch()<br/>run_email_category_batch()<br/>run_email_module_batch()"]
    end
    
    subgraph "Layer 3: Module Discovery & Execution"
        HELPERS["Module Loader<br/>helpers.py<br/>load_categories()<br/>load_modules()<br/>find_module()"]
        ENGINE["Engine<br/>engine.check()<br/>Detects email vs username<br/>Enriches metadata"]
    end
    
    subgraph "Layer 4: Platform Modules"
        MODULES["100+ Platform Modules<br/>validate_<platform>(target)<br/>Returns Result object"]
    end
    
    subgraph "Cross-Cutting"
        RESULT["Result Object<br/>result.py:Result<br/>Status enum<br/>to_json()/to_csv()"]
        PROXY["ProxyManager<br/>helpers.py:ProxyManager<br/>get_proxy()"]
    end
    
    CLI --> USER_ORCH
    CLI --> EMAIL_ORCH
    LIB --> ENGINE
    
    USER_ORCH --> HELPERS
    EMAIL_ORCH --> HELPERS
    USER_ORCH --> ENGINE
    EMAIL_ORCH --> ENGINE
    
    HELPERS --> MODULES
    ENGINE --> MODULES
    
    MODULES --> RESULT
    USER_ORCH --> RESULT
    EMAIL_ORCH --> RESULT
    ENGINE --> RESULT
    
    USER_ORCH -.uses.-> PROXY
    EMAIL_ORCH -.uses.-> PROXY
```

**Sources:** [user_scanner/__main__.py:1-331](), [user_scanner/core/orchestrator.py:1-140](), [user_scanner/core/email_orchestrator.py:1-79](), [user_scanner/core/helpers.py:1-202]()

| Layer | Components | Responsibilities |
|-------|------------|-----------------|
| **Entry Points** | `__main__.py`, engine API | Parse CLI arguments, handle bulk files, route to orchestrators |
| **Orchestration** | `orchestrator.py`, `email_orchestrator.py` | Coordinate module execution, manage concurrency, print results |
| **Discovery & Execution** | `helpers.py`, engine API | Load modules dynamically, detect email vs username, enrich metadata |
| **Platform Modules** | 100+ `validate_*` functions | Execute platform-specific validation logic |
| **Cross-Cutting** | `Result`, `ProxyManager` | Standardize outputs, manage proxy rotation |

---

## Core Components

### Entry Point Duality

The system supports two entry modes that converge on the same orchestration layer:

1. **CLI Mode** ([__main__.py:46-327]()): Parses arguments, handles file I/O, manages output formatting
2. **Library Mode** (via `engine` API): Provides `async` functions for programmatic usage

Both modes ultimately invoke the same orchestrators and module execution logic, ensuring consistent behavior.

### Orchestrator Pattern

The system implements separate orchestrators for username and email scanning due to different concurrency requirements:

- **Username Orchestrator** ([orchestrator.py:11-69]()): Uses `ThreadPoolExecutor` with 10 workers for synchronous module functions
- **Email Orchestrator** ([email_orchestrator.py:15-78]()): Uses `asyncio.gather` with `Semaphore(15)` for async module functions

Both orchestrators follow the same pattern:
1. Load modules from filesystem
2. Execute validation functions with concurrency control
3. Enrich results with metadata (site_name, category, is_email)
4. Print and return results

### Module Loading System

The module loading system ([helpers.py:20-70]()) implements dynamic discovery without requiring module registration:

**Diagram: Module Loading Flow**

```mermaid
graph LR
    START["load_categories(is_email)"]
    SCAN_ROOT["Scan user_scan/<br/>or email_scan/"]
    FIND_CATS["Find category folders<br/>(dev, social, creator, etc)"]
    LOAD_MODS["load_modules(category_path)"]
    GLOB_PY["Glob *.py files"]
    IMPORT["importlib.util.spec_from_file_location()<br/>module_from_spec()<br/>exec_module()"]
    RETURN["Return List[ModuleType]"]
    
    START --> SCAN_ROOT
    SCAN_ROOT --> FIND_CATS
    FIND_CATS --> LOAD_MODS
    LOAD_MODS --> GLOB_PY
    GLOB_PY --> IMPORT
    IMPORT --> RETURN
```

**Sources:** [user_scanner/core/helpers.py:20-70]()

The system auto-detects whether a module is for email or username scanning by inspecting its file path:
- `email_scan/` → `is_email=True` → Returns "Registered" or "Not Registered"
- `user_scan/` → `is_email=False` → Returns "Available" or "Taken"

### Result Model

The `Result` class ([result.py:54-178]()) serves as the universal contract between all layers:

```python
class Result:
    status: Status  # AVAILABLE, TAKEN, or ERROR
    reason: str | Exception | None
    username: str | None  # Actually holds email or username
    site_name: str | None
    category: str | None
    url: str
    is_email: bool
```

The `Status` enum provides context-aware labels:
- For emails: `TAKEN` → "Registered", `AVAILABLE` → "Not Registered"
- For usernames: `TAKEN` → "Taken", `AVAILABLE` → "Available"

**Sources:** [user_scanner/core/result.py:38-178]()

---

## Data Flow Architecture

This diagram traces a single scan request through all architectural layers, showing function calls and data transformations.

**Diagram: Request Flow from CLI to Module**

```mermaid
sequenceDiagram
    participant CLI as "__main__.main()"
    participant ORCH as "orchestrator.run_user_full()"
    participant HELPER as "helpers.load_categories()"
    participant ENGINE as "engine.check()"
    participant MODULE as "validate_github()"
    participant RESULT as "Result object"
    
    CLI->>CLI: Parse args: -u john_doe
    CLI->>ORCH: run_user_full("john_doe")
    ORCH->>HELPER: load_categories(is_email=False)
    HELPER-->>ORCH: {"dev": Path(...), "social": Path(...)}
    
    loop For each category
        ORCH->>HELPER: load_modules(category_path)
        HELPER-->>ORCH: [github_module, gitlab_module, ...]
        
        loop For each module (ThreadPoolExecutor)
            ORCH->>ENGINE: check(module, "john_doe")
            ENGINE->>ENGINE: find_category(module) → "Dev"
            ENGINE->>ENGINE: get_site_name(module) → "Github"
            ENGINE->>MODULE: validate_github("john_doe")
            MODULE-->>ENGINE: Result.available()
            ENGINE->>RESULT: update(category="Dev", site_name="Github")
            RESULT-->>ORCH: Enriched Result
            ORCH->>RESULT: show()
        end
    end
    
    ORCH-->>CLI: List[Result]
    CLI->>CLI: formatter.into_json(results)
```

**Sources:** [user_scanner/__main__.py:254-291](), [user_scanner/core/orchestrator.py:44-69](), [user_scanner/core/helpers.py:20-70](), [tests/test_engine.py:52-74]()

### Key Data Transformations

1. **CLI Input** → **Target List**: Single value, file lines, or permutations ([__main__.py:183-252]())
2. **Category Name** → **Module Objects**: Dynamic import via `importlib.util` ([helpers.py:20-32]())
3. **Module + Target** → **Result**: Execution of `validate_*` function ([orchestrator.py:11-30]())
4. **Raw Result** → **Enriched Result**: Addition of metadata (site_name, category, is_email)
5. **Result List** → **JSON/CSV**: Formatting via `formatter.into_json()` or `formatter.into_csv()` ([__main__.py:294-325]())

---

## Concurrency Model

The system implements different concurrency strategies optimized for each scan type.

**Diagram: Concurrency Architecture**

```mermaid
graph TB
    subgraph "Username Scanning (Synchronous)"
        USER_ENTRY["run_user_category()"]
        THREAD_POOL["ThreadPoolExecutor<br/>max_workers=10"]
        WORKER["_worker_single(module, username)"]
        SYNC_MODULE["validate_<platform>(username)<br/>Synchronous function"]
    end
    
    subgraph "Email Scanning (Asynchronous)"
        EMAIL_ENTRY["run_email_category_batch()"]
        ASYNCIO["asyncio.run(_run_batch())"]
        SEMAPHORE["asyncio.Semaphore(15)<br/>MAX_CONCURRENT_REQUESTS"]
        ASYNC_WORKER["_async_worker(module, email, sem)"]
        ASYNC_MODULE["validate_<platform>(email)<br/>Async function"]
    end
    
    subgraph "Bulk Targets"
        SEQUENTIAL["Sequential loop<br/>for target in targets"]
        DELAY["Optional delay<br/>time.sleep(args.delay)"]
    end
    
    USER_ENTRY --> THREAD_POOL
    THREAD_POOL --> WORKER
    WORKER --> SYNC_MODULE
    
    EMAIL_ENTRY --> ASYNCIO
    ASYNCIO --> SEMAPHORE
    SEMAPHORE --> ASYNC_WORKER
    ASYNC_WORKER --> ASYNC_MODULE
    
    SEQUENTIAL --> USER_ENTRY
    SEQUENTIAL --> EMAIL_ENTRY
    DELAY -.between targets.-> SEQUENTIAL
```

**Sources:** [user_scanner/core/orchestrator.py:44-69](), [user_scanner/core/email_orchestrator.py:11-78]()

### Concurrency Parameters

| Component | Concurrency Control | Value | Location |
|-----------|-------------------|-------|----------|
| Username scanning | `ThreadPoolExecutor.max_workers` | 10 | [orchestrator.py:51]() |
| Email scanning | `asyncio.Semaphore` | 15 | [email_orchestrator.py:12]() |
| Target processing | Sequential loop | 1 (with optional delay) | [__main__.py:256-263]() |
| Proxy validation | `ThreadPoolExecutor.max_workers` | 50 | [helpers.py:116]() |

### Rationale

- **Username scans** use threads because most modules perform synchronous HTTP requests
- **Email scans** use asyncio because modules are async (multi-step CSRF flows)
- **Target-level sequencing** prevents overwhelming servers with bulk operations
- **Semaphore limits** prevent rate limiting while maximizing throughput

---

## Module Plugin Architecture

The system uses a convention-based plugin architecture requiring no central registration.

**Diagram: Module Contract and Discovery**

```mermaid
graph TB
    subgraph "File System Convention"
        ROOT["user_scanner/"]
        EMAIL_ROOT["email_scan/"]
        USER_ROOT["user_scan/"]
        CATEGORY["<category>/<br/>(dev, social, creator, etc)"]
        MODULE_FILE["<platform>.py"]
    end
    
    subgraph "Module Contract"
        FUNC_NAME["Function name:<br/>validate_<platform>(target)"]
        RETURN["Returns:<br/>Result object"]
        OPTIONAL["Optional:<br/>SITE_NAME = 'DisplayName'"]
    end
    
    subgraph "Runtime Discovery"
        LOAD_CAT["load_categories(is_email)<br/>Scans email_scan/ or user_scan/"]
        LOAD_MOD["load_modules(category_path)<br/>Globs *.py files"]
        IMPORT["importlib.util.spec_from_file_location()<br/>Dynamic import"]
        INTROSPECT["dir(module)<br/>Find validate_* function"]
    end
    
    ROOT --> EMAIL_ROOT
    ROOT --> USER_ROOT
    EMAIL_ROOT --> CATEGORY
    USER_ROOT --> CATEGORY
    CATEGORY --> MODULE_FILE
    
    MODULE_FILE -.implements.-> FUNC_NAME
    FUNC_NAME --> RETURN
    MODULE_FILE -.optionally defines.-> OPTIONAL
    
    LOAD_CAT --> LOAD_MOD
    LOAD_MOD --> IMPORT
    IMPORT --> INTROSPECT
```

**Sources:** [user_scanner/core/helpers.py:20-70](), [user_scanner/core/orchestrator.py:11-29]()

### Module Discovery Algorithm

1. **Category Discovery** ([helpers.py:35-46]()): 
   - Scan `user_scan/` or `email_scan/` based on `is_email` flag
   - Return `Dict[str, Path]` mapping category names to directory paths
   - Skip `cli/`, `utils/`, `core/`, and `__pycache__/`

2. **Module Loading** ([helpers.py:20-32]()):
   - Glob `*.py` files in category directory
   - Use `importlib.util.spec_from_file_location()` for dynamic import
   - Execute module and return `List[ModuleType]`

3. **Function Discovery** ([orchestrator.py:12-13]()):
   - Use `dir(module)` to list attributes
   - Find function starting with `validate_` and callable
   - Invoke with target string, expect `Result` object

### Metadata Extraction

- **Site Name** ([helpers.py:13-17]()): Use `SITE_NAME` attribute if present, else capitalize module name
- **Category** ([helpers.py:60-70]()): Extract parent directory name from module `__file__` path
- **Is Email** ([test_engine.py:100-123]()): Check if path contains `email_scan/` or `user_scan/`

---

## Error Handling and Resilience

The system implements defensive error handling at every layer to ensure partial failures don't halt execution.

### Error Capture Levels

1. **Module Execution** ([orchestrator.py:24-29]()): Catch all exceptions during `validate_*` function, return `Result.error(e)`
2. **HTTP Requests** ([orchestrator.py:100-113]()): `generic_validate()` wraps requests in try/except, returns `Result.error(e)`
3. **Proxy Loading** ([helpers.py:135-153]()): Raise descriptive errors for missing files or invalid formats
4. **Bulk Processing** ([__main__.py:184-232]()): Skip invalid email formats, continue with valid entries

### Result Status States

The `Status` enum ([result.py:38-51]()) provides three states with context-aware labels:

```python
class Status(Enum):
    TAKEN = 0      # Username taken or email registered
    AVAILABLE = 1  # Username available or email not registered  
    ERROR = 2      # Rate limit, timeout, network error, etc.
```

Errors include human-readable reasons:
- `"Connection closed by remote server"` (WinError 10054)
- `"Could not resolve hostname"` (WinError 11001)
- `"[429] Rate limit exceeded"`
- Exception type and message for unexpected errors

**Sources:** [user_scanner/core/result.py:29-51]()

---

## Proxy Integration

The `ProxyManager` ([helpers.py:126-174]()) provides thread-safe proxy rotation used by both orchestrators.

**Diagram: Proxy Management Flow**

```mermaid
graph LR
    CLI["CLI: --proxy-file proxies.txt<br/>--validate-proxies"]
    VALIDATE["validate_proxies()<br/>ThreadPoolExecutor(50)<br/>Test against google.com"]
    SAVE["Write to<br/>validated_proxies.txt"]
    INIT["set_proxy_manager(file)<br/>Initialize global _proxy_manager"]
    MANAGER["ProxyManager<br/>Load proxies<br/>Round-robin rotation"]
    REQUEST["Module makes request<br/>get_proxy() → next proxy"]
    ROTATE["current_index++<br/>Thread-safe rotation"]
    
    CLI --> VALIDATE
    VALIDATE --> SAVE
    SAVE --> INIT
    CLI --> INIT
    INIT --> MANAGER
    REQUEST --> MANAGER
    MANAGER --> ROTATE
    ROTATE -.next request.-> REQUEST
```

**Sources:** [user_scanner/__main__.py:140-178](), [user_scanner/core/helpers.py:102-201]()

### Key Features

- **Validation** ([helpers.py:102-123]()): Tests each proxy against `https://www.google.com` with 50 concurrent workers
- **Thread Safety** ([helpers.py:132]()): Uses `threading.Lock()` for index access
- **Round-Robin** ([helpers.py:155-163]()): Sequential rotation with modulo wrap-around
- **Global Singleton** ([helpers.py:177-193]()): `_proxy_manager` accessed via `get_proxy()`

---

## Module Execution Patterns

The system supports two validation patterns used by modules.

### Pattern 1: Status Validate

Simple pattern for platforms where HTTP status codes indicate availability:

```python
def validate_platform(username: str) -> Result:
    url = f"https://platform.com/users/{username}"
    return status_validate(
        url,
        available=[404],  # 404 = username available
        taken=[200],      # 200 = username taken
    )
```

Implementation in [orchestrator.py:116-139]()

### Pattern 2: Generic Validate

Custom pattern for complex response processing:

```python
def validate_platform(username: str) -> Result:
    url = f"https://api.platform.com/check?user={username}"
    
    def processor(response: httpx.Response) -> Result:
        data = response.json()
        if data.get("exists"):
            return Result.taken()
        return Result.available()
    
    return generic_validate(url, processor)
```

Implementation in [orchestrator.py:100-113]()

Both patterns:
- Handle exceptions automatically
- Support proxy rotation via `get_proxy()`
- Accept `show_url` parameter for verbose output
- Return standardized `Result` objects

**Sources:** [user_scanner/core/orchestrator.py:100-139]()

---

## Summary

The core architecture achieves several design goals:

1. **Separation of Concerns**: CLI, orchestration, discovery, and execution are isolated layers
2. **Plugin Simplicity**: New platforms require only a single `.py` file in the correct directory
3. **Dual-Mode Operation**: Same codebase serves email OSINT and username scanning
4. **Flexible Concurrency**: Thread pools for sync modules, asyncio for async modules
5. **Universal Contract**: `Result` object standardizes all outputs
6. **Resilient Execution**: Errors are captured and reported without halting scans

The orchestrator pattern, dynamic module loading, and result enrichment pipeline enable horizontal scaling to 100+ platforms while maintaining code simplicity.

For implementation details, see [Engine and Orchestrator](#3.1), [Module Discovery and Loading](#3.2), and [Result Model and Status System](#3.3).

**Sources:** [user_scanner/__main__.py:1-331](), [user_scanner/core/orchestrator.py:1-140](), [user_scanner/core/email_orchestrator.py:1-79](), [user_scanner/core/result.py:1-178](), [user_scanner/core/helpers.py:1-202](), [tests/test_engine.py:1-312]()

---

