<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 7 Library Mode (Programmatic Usage) · fetched 2026-11-19 -->

# Library Mode (Programmatic Usage)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FLAGS.md](docs/FLAGS.md)
- [docs/USAGE.md](docs/USAGE.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_engine.py](tests/test_engine.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This document covers using user-scanner as a Python library to programmatically perform email and username OSINT scans. Library mode enables integration of user-scanner's scanning capabilities into custom Python applications, automation scripts, and data pipelines.

For detailed API parameter specifications, see [Engine API Reference](#7.1). For comprehensive Result object usage, see [Working with Result Objects](#7.2). For CLI command-line usage, see [Command Line Interface](#2).

---

## Purpose and Scope

Library mode provides direct access to the user-scanner engine without invoking the CLI. This enables:

- **Scripted OSINT workflows**: Automate bulk scanning operations with custom logic
- **API integration**: Embed username/email checking into web services or REST APIs
- **Custom result processing**: Apply domain-specific filtering, aggregation, or analysis
- **Pipeline integration**: Incorporate scanning into data processing workflows

The library exposes the same scanning capabilities as the CLI but returns structured `Result` objects for programmatic consumption.

**Sources**: [README.md:106-141](), [docs/USAGE.md:1-237]()

---

## Architecture: Library Mode vs CLI Mode

The following diagram illustrates how library mode bypasses CLI components to access the core engine directly:

**Library Mode Entry Point Architecture**

```mermaid
graph TB
    subgraph "CLI Mode Flow"
        CLI["__main__.py<br/>CLI entry point"]
        ARGS["argparse<br/>command parsing"]
        PRINTER["cli.printer<br/>console output"]
    end
    
    subgraph "Library Mode Flow"
        IMPORT["import engine<br/>from user_scanner.core"]
        DIRECT["Direct function calls:<br/>check/check_category/check_all"]
    end
    
    subgraph "Core Engine Layer"
        ENGINE["engine.py<br/>check()<br/>check_category()<br/>check_all()"]
        HELPERS["helpers.py<br/>load_categories()<br/>load_modules()"]
    end
    
    subgraph "Module Execution"
        MODULES["Platform Modules<br/>email_scan/* and user_scan/*"]
    end
    
    subgraph "Result Generation"
        RESULT["Result objects<br/>status/site_name/category"]
        FORMAT["to_json()/to_csv()/as_dict()"]
    end
    
    CLI --> ARGS
    ARGS --> ENGINE
    ARGS --> PRINTER
    
    IMPORT --> DIRECT
    DIRECT --> ENGINE
    
    ENGINE --> HELPERS
    HELPERS --> MODULES
    MODULES --> RESULT
    
    RESULT --> FORMAT
    RESULT --> PRINTER
    
    style IMPORT fill:#e1f5ff
    style ENGINE fill:#fff4e1
    style RESULT fill:#e8f5e8
```

**Analysis**: Library mode imports `user_scanner.core.engine` directly, bypassing `__main__.py`, `argparse`, and `cli.printer`. Both modes converge on the same `engine.py` functions, ensuring identical scanning behavior. The key difference is result handling: CLI mode uses `cli.printer` for console output, while library mode returns `Result` objects for programmatic processing.

**Sources**: [README.md:106-141](), [docs/USAGE.md:7-66](), [tests/test_engine.py:1-312]()

---

## Core Components

### The Engine Module

The `user_scanner.core.engine` module provides three primary functions for scanning:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `check(module, target, is_email=True)` | Scan a single module against a target | `Result` |
| `check_category(category, target, is_email=True)` | Scan all modules in a category | `List[Result]` |
| `check_all(target, is_email=True)` | Scan all available modules | `List[Result]` |

All functions are **asynchronous** and must be awaited using `asyncio`.

**Sources**: [docs/USAGE.md:7-90](), [tests/test_engine.py:19-23]()

### Async Execution Model

All engine functions use Python's `async`/`await` syntax. Basic execution pattern:

```python
import asyncio
from user_scanner.core import engine

async def main():
    result = await engine.check(module, "target")
    # Process result...

asyncio.run(main())
```

The engine handles both synchronous and asynchronous module validators internally, automatically detecting the function type via introspection [tests/test_engine.py:52-74]().

**Sources**: [docs/USAGE.md:12-27](), [tests/test_engine.py:24-88]()

---

## Basic Usage Pattern

### Single Module Email Scan

The most basic library mode operation scans a single platform module:

```python
import asyncio
from user_scanner.core import engine
from user_scanner.email_scan.dev import github

async def main():
    result = await engine.check(github, "test@example.com")
    print(result.to_json())

asyncio.run(main())
```

The engine automatically detects `email_scan` in the module path and sets `result.is_email = True` [tests/test_engine.py:100-109]().

**Example Output**:
```json
{
    "email": "test@example.com",
    "category": "Dev",
    "site_name": "Github",
    "status": "Registered",
    "url": "https://github.com",
    "reason": ""
}
```

**Sources**: [README.md:113-141](), [docs/USAGE.md:11-39]()

### Single Module Username Scan

Username scanning follows the same pattern but imports from `user_scan`:

```python
import asyncio
from user_scanner.core import engine
from user_scanner.user_scan.social import reddit

async def main():
    result = await engine.check(reddit, "johndoe")
    print(result.to_json())

asyncio.run(main())
```

The engine detects `user_scan` in the module path and returns availability status ("Available"/"Taken") [tests/test_engine.py:113-123]().

**Sources**: [docs/USAGE.md:41-66](), [tests/test_engine.py:138-150]()

---

## Engine Function Specifications

### engine.check()

Scans a single platform module against a target email or username.

**Signature**:
```python
async def check(module, target: str, is_email: bool = True) -> Result
```

**Parameters**:
- `module`: Python module object containing `validate_<name>()` function
- `target`: Email address or username string
- `is_email`: Mode detection (default: auto-detect from module path)

**Behavior**:
1. Extracts module name from `module.__name__` (e.g., "github")
2. Locates validation function `validate_github(target)` [tests/test_engine.py:52-61]()
3. Executes function (handles both sync and async) [tests/test_engine.py:65-74]()
4. Enriches result with `site_name`, `category`, `is_email` metadata [tests/test_engine.py:126-136]()
5. Returns completed `Result` object

**Error Handling**: If validation fails, returns `Result.error()` with exception details [tests/test_engine.py:78-87]().

**Sources**: [tests/test_engine.py:52-150](), [docs/USAGE.md:12-66]()

### engine.check_category()

Scans all modules within a specific category directory.

**Signature**:
```python
async def check_category(category: str, target: str, is_email: bool = True) -> List[Result]
```

**Parameters**:
- `category`: Category name (e.g., "social", "dev", "creator")
- `target`: Email address or username string
- `is_email`: Determines scan type (True = email_scan, False = user_scan)

**Behavior**:
1. Loads category directory path via `load_categories(is_email)` [tests/test_engine.py:158-189]()
2. Performs case-insensitive category lookup [tests/test_engine.py:192-206]()
3. Loads all Python modules in directory via `load_modules()` [tests/test_engine.py:154-171]()
4. Executes `check()` on each module concurrently using `asyncio.gather()`
5. Returns list of all results (flattened)

**Error Handling**: Raises `ValueError` if category not found, with specific message indicating whether `email_scan` or `user_scan` was searched [tests/test_engine.py:220-236]().

**Sources**: [tests/test_engine.py:154-237](), [docs/USAGE.md:73-90]()

### engine.check_all()

Performs a full scan across all available categories.

**Signature**:
```python
async def check_all(target: str, is_email: bool = True) -> List[Result]
```

**Parameters**:
- `target`: Email address or username string
- `is_email`: Scan type selection

**Behavior**:
1. Loads all categories via `load_categories(is_email)` [tests/test_engine.py:259-276]()
2. Iterates through each category, calling `check_category()` [tests/test_engine.py:240-256]()
3. Aggregates and flattens nested result lists [tests/test_engine.py:280-293]()
4. Returns complete result set

**Performance**: Executes all category scans concurrently. For username scanning across 100+ modules, expect 30-60 seconds depending on network conditions and rate limiting.

**Sources**: [tests/test_engine.py:240-312](), [docs/USAGE.md:201-218]()

---

## Mode Detection: is_email Parameter

The `is_email` parameter controls two critical behaviors:

### Automatic Path Detection

When calling `engine.check()` with a module object, the engine inspects `module.__file__` to determine scan type:

**Email Detection Logic**:
```python
# If module path contains "email_scan", sets is_email=True
# Example: /path/user_scanner/email_scan/social/instagram.py -> is_email=True
```

**Username Detection Logic**:
```python
# If module path contains "user_scan", sets is_email=False  
# Example: /path/user_scanner/user_scan/dev/github.py -> is_email=False
```

This automatic detection ensures correct status labels ("Registered" vs "Available"/"Taken") without manual configuration [tests/test_engine.py:100-123]().

**Sources**: [tests/test_engine.py:100-123](), [docs/USAGE.md:9-10]()

### Category Resolution

For `check_category()` and `check_all()`, the `is_email` parameter determines which base directory to search:

| is_email | Base Directory | Categories Loaded |
|----------|---------------|-------------------|
| `True` | `user_scanner/email_scan/` | social, dev, creator, pipeline, etc. |
| `False` | `user_scanner/user_scan/` | dev, social, creator, gaming, community, etc. |

Example showing explicit category selection:

```python
# Scan username across all social platforms
results = await engine.check_category("social", "johndoe", is_email=False)

# Scan email across developer platforms  
results = await engine.check_category("dev", "test@example.com", is_email=True)
```

**Sources**: [tests/test_engine.py:174-189](), [docs/USAGE.md:74-90]()

---

## Integration Patterns

### Pattern 1: Custom Filtering Pipeline

Filter results based on status or platform category:

```python
import asyncio
from user_scanner.core import engine

async def find_available_usernames(username):
    results = await engine.check_all(username, is_email=False)
    
    # Filter only available usernames
    available = [r for r in results if r.status.value == "Available"]
    
    return available
```

**Sources**: [docs/USAGE.md:201-218]()

### Pattern 2: Batch Processing with Custom Logic

Process multiple targets with domain-specific handling:

```python
import asyncio
from user_scanner.core import engine
from user_scanner.user_scan.dev import github

async def batch_check_github(usernames):
    tasks = [engine.check(github, user) for user in usernames]
    results = await asyncio.gather(*tasks)
    
    # Custom aggregation
    taken_count = sum(1 for r in results if r.status.value == "Taken")
    return {"checked": len(results), "taken": taken_count}
```

**Sources**: [tests/test_engine.py:52-88]()

### Pattern 3: API Endpoint Integration

Expose scanning via web API (Flask/FastAPI example pattern):

```python
from fastapi import FastAPI
from user_scanner.core import engine
from user_scanner.user_scan.social import twitter

app = FastAPI()

@app.get("/check/{username}")
async def check_username(username: str):
    result = await engine.check(twitter, username)
    return result.as_dict()  # Returns dict for JSON serialization
```

**Note**: See [Working with Result Objects](#7.2) for details on `as_dict()` and other result methods.

**Sources**: [docs/USAGE.md:230]()

---

## Module Import Patterns

### Direct Module Imports

Import specific platform modules directly:

```python
from user_scanner.email_scan.social import instagram, mastodon
from user_scanner.user_scan.dev import github, gitlab
from user_scanner.user_scan.creator import medium, patreon
```

**Module Location by Category**:

| Scan Type | Category | Import Path |
|-----------|----------|-------------|
| Email | Social | `user_scanner.email_scan.social` |
| Email | Developer | `user_scanner.email_scan.dev` |
| Email | Creator | `user_scanner.email_scan.creator` |
| Email | Pipeline | `user_scanner.email_scan.pipeline` |
| Username | Developer | `user_scanner.user_scan.dev` |
| Username | Social | `user_scanner.user_scan.social` |
| Username | Creator | `user_scanner.user_scan.creator` |
| Username | Gaming | `user_scanner.user_scan.gaming` |
| Username | Community | `user_scanner.user_scan.community` |

**Sources**: [README.md:185-200](), [docs/USAGE.md:12-66]()

### Dynamic Module Loading

For runtime module discovery without hardcoded imports, use the helpers:

```python
from user_scanner.core.helpers import load_categories, load_modules

# Load all email_scan categories
categories = load_categories(is_email=True)
# Returns: {"social": "/path/to/social", "dev": "/path/to/dev", ...}

# Load all modules in a category
social_modules = load_modules(categories["social"])
# Returns: [<module instagram>, <module mastodon>, ...]
```

This pattern enables plugin-style architectures where available modules are discovered at runtime.

**Sources**: [tests/test_engine.py:154-171]()

---

## Library Mode Execution Flow

The following diagram traces a complete library mode execution from import to result:

**Programmatic Scan Execution Flow**

```mermaid
sequenceDiagram
    participant Script as "User Script"
    participant Engine as "engine.py<br/>check()"
    participant Helpers as "helpers.py<br/>find_category()"
    participant Module as "Platform Module<br/>validate_*()"
    participant Result as "Result Object"

    Script->>Engine: await check(github, "user@example.com")
    
    Note over Engine: Extract module name from __name__
    Engine->>Engine: module_name = "github"
    
    Note over Engine: Locate validation function
    Engine->>Engine: func = getattr(module, "validate_github")
    
    Note over Engine: Detect is_email from path
    Engine->>Engine: is_email = "email_scan" in __file__
    
    Note over Engine: Determine category
    Engine->>Helpers: find_category(module)
    Helpers-->>Engine: "Dev"
    
    Note over Engine: Execute validation (async or sync)
    Engine->>Module: await/call validate_github("user@example.com")
    Module-->>Engine: Result.taken()
    
    Note over Engine: Enrich result metadata
    Engine->>Result: set site_name="Github"
    Engine->>Result: set category="Dev"
    Engine->>Result: set is_email=True
    Engine->>Result: set username="user@example.com"
    
    Engine-->>Script: Return enriched Result
    
    Script->>Result: result.to_json()
    Result-->>Script: JSON string
```

**Key Steps**:
1. **Module name extraction**: Derives validator function name (e.g., `validate_github`)
2. **Function location**: Uses `getattr()` to find validation function in module [tests/test_engine.py:91-96]()
3. **Mode detection**: Inspects `__file__` path for "email_scan" or "user_scan"
4. **Category discovery**: Calls `find_category()` to determine platform category
5. **Execution**: Handles both async and sync validators transparently [tests/test_engine.py:52-74]()
6. **Metadata enrichment**: Populates `site_name`, `category`, and `is_email` fields [tests/test_engine.py:126-150]()

**Sources**: [tests/test_engine.py:52-150]()

---

## Error Handling

### Module-Level Errors

If a validation function raises an exception, `engine.check()` catches it and returns an error result:

```python
result = await engine.check(broken_module, "target")
# If validate function raises: Exception("API failed")
# result.status == Status.ERROR
# result.reason == "Exception: API failed"
```

**Sources**: [tests/test_engine.py:78-87]()

### Missing Validation Functions

If a module lacks the required `validate_<name>()` function:

```python
result = await engine.check(invalid_module, "target")
# result.status == Status.ERROR  
# result.reason == "Function validate_<name> not found in module <name>"
```

**Sources**: [tests/test_engine.py:91-96]()

### Category Not Found

For category scans, invalid category names raise `ValueError`:

```python
try:
    results = await engine.check_category("invalid", "target", is_email=True)
except ValueError as e:
    # Raises: "Category 'invalid' not found in email_scan categories"
    print(e)
```

The exception message specifies whether `email_scan` or `user_scan` was searched [tests/test_engine.py:220-236]().

**Sources**: [tests/test_engine.py:220-236]()

---

## Output Formatting

Result objects provide multiple serialization methods for integration with different systems:

| Method | Return Type | Use Case |
|--------|-------------|----------|
| `result.to_json()` | `str` | Single result as JSON string |
| `result.to_csv()` | `str` | Single result as CSV row |
| `result.as_dict()` | `dict` | Native Python dict for APIs |
| `result.show()` | `None` | Console output with colors |

For lists of results, use the `formatter` module:

```python
from user_scanner.core.formatter import into_json, into_csv

results = await engine.check_all("target")

# Serialize entire result set
json_output = into_json(results)  # JSON array
csv_output = into_csv(results)    # CSV with headers
```

For complete formatting documentation, see [Output Formatting](#6.3) and [Working with Result Objects](#7.2).

**Sources**: [docs/USAGE.md:222-236]()

---

## Comparison: Library vs CLI Mode

| Aspect | Library Mode | CLI Mode |
|--------|--------------|----------|
| Entry Point | `from user_scanner.core import engine` | `user-scanner` command |
| Result Format | `Result` objects | Console output / file export |
| Async Control | Manual `asyncio.run()` | Automatic event loop handling |
| Error Handling | Try/except in user code | Printed to stderr with color |
| Customization | Full programmatic control | Flag-based configuration |
| Output Destination | User-defined (API, DB, file) | Console, JSON file, CSV file |
| Proxy Management | Manual ProxyManager usage | Automatic via `-P` flag |
| Best For | Integration, automation, APIs | Interactive OSINT, ad-hoc queries |

Both modes use identical validation modules and produce equivalent results, differing only in invocation method and result handling.

**Sources**: [README.md:62-104](), [docs/USAGE.md:1-237]()

---

## Next Steps

- **[Engine API Reference](#7.1)**: Detailed parameter specifications, return types, and advanced usage patterns
- **[Working with Result Objects](#7.2)**: Comprehensive guide to Result fields, status values, and serialization methods
- **[Module Development Guide](#8)**: Creating custom platform modules for library integration

**Sources**: [docs/USAGE.md:1-237](), [tests/test_engine.py:1-312]()

---

