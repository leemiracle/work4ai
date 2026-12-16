<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 5 Username Scanning System · fetched 2026-11-19 -->

# Username Scanning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



The Username Scanning System provides username availability checking across 50+ platforms. Unlike email scanning which determines if an email is registered (see [Email Scanning System](#4)), username scanning checks whether a username is **Available** (free to register) or **Taken** (already claimed) on various platforms including developer sites, social networks, gaming platforms, and creator communities.

This system shares the same orchestration and module loading infrastructure as email scanning but applies different validation logic and status semantics. For details on the underlying engine and orchestration mechanisms, see [Engine and Orchestrator](#3.1).

---

## System Architecture

The username scanning system follows a plugin architecture where each platform is implemented as a standalone module under `user_scan/` directory. The orchestrator dynamically loads these modules and executes them concurrently against a target username.

**Diagram: Username Scanning Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI: __main__.py<br/>-u flag"]
        LIB["Library: engine.check()"]
    end
    
    subgraph "Orchestration Layer"
        RUN_USER_MODULE["run_user_module()<br/>orchestrator.py:32"]
        RUN_USER_CATEGORY["run_user_category()<br/>orchestrator.py:44"]
        RUN_USER_FULL["run_user_full()<br/>orchestrator.py:61"]
        WORKER["_worker_single()<br/>orchestrator.py:11"]
    end
    
    subgraph "Module Execution"
        VALIDATE_FUNC["validate_<platform>()<br/>user_scan/*/*.py"]
        STATUS_VALIDATE["status_validate()<br/>orchestrator.py:116"]
        GENERIC_VALIDATE["generic_validate()<br/>orchestrator.py:100"]
        MAKE_REQUEST["make_request()<br/>orchestrator.py:72"]
    end
    
    subgraph "Result Generation"
        RESULT_OBJ["Result Object<br/>result.py:54"]
        STATUS_ENUM["Status.AVAILABLE<br/>Status.TAKEN<br/>Status.ERROR"]
    end
    
    CLI --> RUN_USER_MODULE
    CLI --> RUN_USER_CATEGORY
    CLI --> RUN_USER_FULL
    LIB --> RUN_USER_MODULE
    
    RUN_USER_MODULE --> WORKER
    RUN_USER_CATEGORY --> WORKER
    RUN_USER_FULL --> RUN_USER_CATEGORY
    
    WORKER --> VALIDATE_FUNC
    VALIDATE_FUNC --> STATUS_VALIDATE
    VALIDATE_FUNC --> GENERIC_VALIDATE
    STATUS_VALIDATE --> GENERIC_VALIDATE
    GENERIC_VALIDATE --> MAKE_REQUEST
    
    STATUS_VALIDATE --> RESULT_OBJ
    GENERIC_VALIDATE --> RESULT_OBJ
    RESULT_OBJ --> STATUS_ENUM
```

**Sources:** [user_scanner/core/orchestrator.py:1-140](), [user_scanner/__main__.py:46-331](), [user_scanner/core/result.py:38-52]()

---

## Module Organization and File Structure

Username scanning modules are organized under `user_scanner/user_scan/` by category. Each module file must contain a `validate_<platform>` function that accepts a username string and returns a `Result` object.

**Diagram: Module Directory Structure and Naming Convention**

```mermaid
graph TB
    subgraph "File System Layout"
        ROOT["user_scanner/user_scan/"]
        
        DEV["dev/<br/>github.py<br/>gitlab.py<br/>replit.py"]
        SOCIAL["social/<br/>twitter.py<br/>reddit.py<br/>mastodon.py<br/>discord.py"]
        CREATOR["creator/<br/>medium.py<br/>twitch.py<br/>hashnode.py"]
        GAMING["gaming/<br/>chess_com.py<br/>roblox.py<br/>battle_net.py"]
        COMMUNITY["community/<br/>stackoverflow.py<br/>lemmy.py"]
        
        ROOT --> DEV
        ROOT --> SOCIAL
        ROOT --> CREATOR
        ROOT --> GAMING
        ROOT --> COMMUNITY
    end
    
    subgraph "Module Interface Contract"
        FUNC_NAME["validate_<platform>()<br/>Required Function"]
        SIGNATURE["def validate_X(user: str) -> Result"]
        SITE_NAME_ATTR["Optional: SITE_NAME = 'Display Name'"]
    end
    
    DEV -.implements.-> FUNC_NAME
    SOCIAL -.implements.-> FUNC_NAME
    FUNC_NAME --> SIGNATURE
    FUNC_NAME --> SITE_NAME_ATTR
```

**Module Naming Rules:**
- **File name:** `<platform>.py` (lowercase, underscores for multi-word names)
- **Function name:** `validate_<platform>()` (must start with `validate_`)
- **Function signature:** Takes `username: str`, returns `Result` object
- **Optional attribute:** `SITE_NAME` for display customization

**Sources:** [README.md:186-200](), [user_scanner/core/orchestrator.py:11-29](), [user_scanner/user_scan/social/mastodon.py:5-18]()

---

## Validation Patterns

The system provides two primary validation patterns that modules can use. Most username validators use `status_validate()` for simplicity, while complex cases use `generic_validate()` with custom processing logic.

**Diagram: Validation Pattern Flow**

```mermaid
sequenceDiagram
    participant Module as validate_<platform>()
    participant StatusVal as status_validate()
    participant GenericVal as generic_validate()
    participant MakeReq as make_request()
    participant HTTP as httpx.Client
    participant Result as Result Object

    alt Simple Status Code Validation
        Module->>StatusVal: url, available=404, taken=200
        StatusVal->>GenericVal: url, inner callback
        GenericVal->>MakeReq: GET/POST request
        MakeReq->>HTTP: Execute HTTP call
        HTTP-->>MakeReq: Response (status 200/404)
        MakeReq-->>GenericVal: httpx.Response
        GenericVal->>GenericVal: Execute callback
        GenericVal->>Result: Result.available() or Result.taken()
        Result-->>Module: Result object
    end

    alt Custom Processing
        Module->>GenericVal: url, custom processor
        GenericVal->>MakeReq: GET/POST request
        MakeReq->>HTTP: Execute HTTP call
        HTTP-->>MakeReq: Response (JSON/HTML)
        MakeReq-->>GenericVal: httpx.Response
        GenericVal->>GenericVal: processor(response)
        GenericVal->>Result: Parse JSON/HTML logic
        Result-->>Module: Result object
    end
```

**Sources:** [user_scanner/core/orchestrator.py:72-140](), [user_scanner/user_scan/social/mastodon.py:5-18]()

---

## Status Validation Function

The `status_validate()` function is the most common pattern for username validators. It checks if an HTTP status code indicates availability or taken status.

**Function signature:**
```python
status_validate(url: str, available: int | List[int], taken: int | List[int], **kwargs) -> Result
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | `str` | Target URL to check (typically a profile or API endpoint) |
| `available` | `int` or `List[int]` | HTTP status code(s) indicating username is available (commonly 404) |
| `taken` | `int` or `List[int]` | HTTP status code(s) indicating username is taken (commonly 200) |
| `**kwargs` | `dict` | Additional httpx request parameters (headers, timeout, method, etc.) |

**Common usage pattern:**
```python
# Mastodon example: 404 = available, 200 = taken
url = f"https://mastodon.social/api/v1/accounts/lookup?acct={user}"
return status_validate(url, available=404, taken=200, show_url="https://mastodon.social")
```

**Sources:** [user_scanner/core/orchestrator.py:116-140](), [user_scanner/user_scan/social/mastodon.py:15-18]()

---

## Generic Validation Function

For platforms requiring custom response parsing (JSON fields, HTML content, multi-step flows), modules use `generic_validate()` with a processor callback.

**Function signature:**
```python
generic_validate(url: str, func: Callable[[httpx.Response], Result], **kwargs) -> Result
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | `str` | Target URL for the request |
| `func` | `Callable` | Processor function that receives `httpx.Response` and returns `Result` |
| `**kwargs` | `dict` | Request parameters (headers, method, data, etc.) |

**Example pattern:**
```python
def processor(response: httpx.Response) -> Result:
    data = response.json()
    if data.get("available") == True:
        return Result.available()
    elif data.get("available") == False:
        return Result.taken()
    return Result.error("Unexpected response")

return generic_validate(api_url, processor, method="POST", data=payload)
```

**Sources:** [user_scanner/core/orchestrator.py:100-114]()

---

## Input Validation

Many platforms have username constraints (length, character set, format). Modules typically validate input before making HTTP requests to avoid unnecessary network calls.

**Common validation checks:**
- **Length constraints:** `if not (3 <= len(user) <= 30):`
- **Character restrictions:** `if not re.match(r'^[a-zA-Z0-9_-]+$', user):`
- **Start/end rules:** `if not re.match(r'^[a-zA-Z0-9].*[a-zA-Z0-9]$', user):`

**Example from Mastodon module:**
```python
if not (3 <= len(user) <= 30):
    return Result.error("Length must be 3-30 characters")

if not re.match(r'^[a-zA-Z0-9_-]+$', user):
    return Result.error("Usernames can only contain letters, numbers, underscores and hyphens")
```

**Sources:** [user_scanner/user_scan/social/mastodon.py:6-13]()

---

## Result Model for Username Scanning

The `Result` class represents the outcome of a username check. The `Status` enum differentiates between email and username semantics using the `is_email` flag.

**Status Labels for Username Scanning:**

| Status Enum Value | Username Label | Meaning |
|-------------------|----------------|---------|
| `Status.AVAILABLE` | "Available" | Username is free to register |
| `Status.TAKEN` | "Taken" | Username is already claimed |
| `Status.ERROR` | "Error" | Check failed (rate limit, timeout, etc.) |

**Console Output Format:**
- **Available:** `[✔] SiteName (username): Available` (green)
- **Taken:** `[✘] SiteName (username): Taken` (red)
- **Error:** `[!] SiteName (username): Error (reason)` (yellow)

**Result object structure:**
```python
result = Result.available()  # or Result.taken() or Result.error(reason)
result.update(
    username="johndoe",
    site_name="GitHub",
    category="Dev",
    url="https://github.com",
    is_email=False  # Distinguishes from email scanning
)
```

**Sources:** [user_scanner/core/result.py:38-52](), [user_scanner/core/result.py:141-178]()

---

## Platform Categories

Username scanning modules are organized into five main categories, each targeting different platform types.

| Category | Description | Example Platforms | Module Count (approx) |
|----------|-------------|-------------------|----------------------|
| **dev** | Developer and tech platforms | GitHub, GitLab, npm, Replit, Stack Overflow | 15+ |
| **social** | Social media networks | Twitter/X, Reddit, Instagram, Discord, Mastodon | 20+ |
| **creator** | Content creation platforms | Medium, Twitch, Hashnode, Dev.to, Patreon | 10+ |
| **gaming** | Gaming and esports sites | Chess.com, Lichess, Roblox, Battle.net | 8+ |
| **community** | Forums and community sites | Stack Overflow, HackerNews, Lemmy | 5+ |

**Category selection via CLI:**
```bash
user-scanner -u johndoe -c dev        # Check only developer platforms
user-scanner -u johndoe -c social     # Check only social networks
user-scanner -u johndoe               # Check all categories (full scan)
```

**Sources:** [README.md:186-200](), [user_scanner/__main__.py:63-64](), [user_scanner/__main__.py:278-288]()

---

## Concurrency Model

Username validation uses concurrent execution to maximize throughput. The orchestrator executes multiple platform checks simultaneously using `ThreadPoolExecutor`.

**Concurrency Configuration:**
- **Module-level concurrency:** Up to 10 workers for a single category scan (see `run_user_category`)
- **Target-level processing:** Sequential (one username at a time)
- **Delay support:** Optional `-d` flag adds delays between targets

**Implementation in orchestrator:**
```python
with ThreadPoolExecutor(max_workers=10) as executor:
    exec_map = executor.map(lambda m: _worker_single(m, username), modules)
    for result in exec_map:
        results.append(result)
```

**Sources:** [user_scanner/core/orchestrator.py:44-58](), [README.md:84]()

---

## HTTP Request Handling

All username validators route through `make_request()` which provides standardized headers, timeout, and proxy support.

**Default request configuration:**
- **Timeout:** 5.0 seconds
- **User-Agent:** Modern Chrome on Linux
- **Headers:** Includes Accept, Accept-Encoding, Accept-Language
- **Proxy:** Automatic rotation if `ProxyManager` is configured
- **HTTP/2:** Optional via `http2=True` parameter

**Request function signature:**
```python
make_request(url: str, **kwargs) -> httpx.Response
```

**Common kwargs:**
- `method`: "GET" (default), "POST", "PUT", etc.
- `headers`: Custom headers dict (merged with defaults)
- `data`: POST body (form data)
- `json`: JSON payload
- `timeout`: Override default timeout
- `http2`: Enable HTTP/2 protocol

**Sources:** [user_scanner/core/orchestrator.py:72-98]()

---

## Error Handling and Rate Limiting

Username validators must handle various error conditions gracefully. The `Result.error()` constructor captures failure reasons.

**Common error scenarios:**
| Error Type | Example Reason | Handling |
|------------|----------------|----------|
| Rate limiting | `429 Too Many Requests` | Return `Result.error("Rate limited, use '-d' flag")` |
| Timeout | Connection timeout | Return `Result.error("Connection timed out")` |
| Regional block | `403 Forbidden` | Return `Result.error("Access blocked in your region")` |
| Invalid input | Username too long | Return `Result.error("Length must be 3-30 characters")` |
| Unexpected response | Unknown API format | Return `Result.error("Unexpected response, report on GitHub")` |

**Error handling pattern:**
```python
try:
    response = make_request(url)
    # Process response
except httpx.TimeoutException:
    return Result.error("Connection timed out")
except Exception as e:
    return Result.error(e)  # Exception is humanized in Result.get_reason()
```

**Sources:** [user_scanner/core/result.py:29-36](), [user_scanner/core/result.py:98-105]()

---

## CLI Integration

Username scanning is invoked via the `-u` (single username) or `-uf` (username file) flags. The CLI orchestrates module loading, execution, and result formatting.

**CLI Flow for Username Scanning:**

```mermaid
graph LR
    PARSE["argparse<br/>__main__.py:47-103"]
    LOAD["load_categories()<br/>helpers.py"]
    ORCH["run_user_full()<br/>run_user_category()<br/>run_user_module()"]
    RESULT["Result objects"]
    FORMAT["formatter.into_json()<br/>formatter.into_csv()"]
    OUTPUT["Console/File output"]
    
    PARSE -->|"-u johndoe"| LOAD
    PARSE -->|"-uf file.txt"| LOAD
    LOAD --> ORCH
    ORCH --> RESULT
    RESULT --> FORMAT
    FORMAT --> OUTPUT
```

**CLI Examples:**
```bash
# Single username, all platforms
user-scanner -u johndoe

# Single username, specific category
user-scanner -u johndoe -c dev

# Single username, single module
user-scanner -u johndoe -m github

# Bulk username file
user-scanner -uf usernames.txt

# With JSON output
user-scanner -u johndoe -f json -o results.json

# With proxy and validation
user-scanner -u johndoe -P proxies.txt --validate-proxies
```

**Sources:** [user_scanner/__main__.py:52-103](), [user_scanner/__main__.py:214-232](), [user_scanner/__main__.py:265-291]()

---

## Library Mode Usage

Username scanning can be invoked programmatically via the `engine` API. The engine auto-detects whether a module is for email or username scanning based on its file path.

**Example: Single module check**
```python
import asyncio
from user_scanner.core import engine
from user_scanner.user_scan.social import mastodon

async def main():
    # Engine detects 'user_scan' path -> returns "Available"/"Taken" status
    result = await engine.check(mastodon, "johndoe")
    print(result.to_json())

asyncio.run(main())
```

**Example output:**
```json
{
    "username": "johndoe",
    "category": "Social",
    "site_name": "Mastodon",
    "status": "Available",
    "url": "https://mastodon.social",
    "reason": ""
}
```

For full library API documentation, see [Engine API Reference](#7.1).

**Sources:** [README.md:106-142]()

---

## Bulk Scanning with Username Files

The `-uf` flag enables bulk username scanning from text files. Each line in the file is treated as a separate username to check.

**File format requirements:**
- One username per line
- Comments starting with `#` are ignored
- Blank lines are skipped
- No format validation (unlike email files)

**Example file (`usernames.txt`):**
```
johndoe
janedoe
# This is a comment
user123

testuser
```

**Execution flow:**
1. Parse file and load usernames [__main__.py:214-232]()
2. Iterate through each username sequentially
3. Apply optional delay (`-d` flag) between targets
4. Execute full/category/module scan for each username
5. Aggregate results

**CLI usage:**
```bash
# Basic bulk scan
user-scanner -uf usernames.txt

# Bulk scan with category filter
user-scanner -uf usernames.txt -c social

# Bulk scan with delay and JSON output
user-scanner -uf usernames.txt -d 2.5 -f json -o results.json
```

**Sources:** [user_scanner/__main__.py:214-232](), [user_scanner/__main__.py:256-263]()

---

## Integration with Proxy System

Username validators automatically use the `ProxyManager` if configured. Proxy rotation helps avoid rate limiting and bypass regional restrictions.

**Proxy integration flow:**
1. User provides proxy file via `-P proxies.txt`
2. Optional validation via `--validate-proxies` flag
3. `ProxyManager` initialized in global state
4. `make_request()` calls `get_proxy()` to obtain next proxy
5. Request routed through proxy

**Proxy format in file:**
```
http://proxy1.example.com:8080
http://user:pass@proxy2.example.com:3128
socks5://proxy3.example.com:1080
```

For detailed proxy configuration and validation, see [Proxy Management](#6.1).

**Sources:** [user_scanner/__main__.py:140-178](), [user_scanner/core/orchestrator.py:88-90]()

---

