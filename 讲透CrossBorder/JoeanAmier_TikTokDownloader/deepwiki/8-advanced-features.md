<!-- source: DeepWiki mcp.deepwiki.com · repo JoeanAmier/TikTokDownloader · page 8 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/custom/__init__.py](src/custom/__init__.py)
- [src/custom/function.py](src/custom/function.py)
- [src/custom/internal.py](src/custom/internal.py)
- [src/custom/static.py](src/custom/static.py)

</details>



## Purpose and Scope

This document provides technical documentation for the advanced capabilities of DouK-Downloader that extend beyond basic data acquisition and downloading. These features enable fine-grained control over system behavior, including proxy configuration, internationalization support, request throttling, error handling strategies, and extensive configuration options.

For information about:
- Basic configuration management, see [Configuration System](#2.2)
- Authentication mechanisms, see [Authentication and Token Management](#3)
- Download management, see [Content Downloading](#6)
- Data persistence strategies, see [Data Management](#7)

---

## System Overview

The advanced features system is built around three primary modules located in `src/custom/`:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `function.py` | Runtime behavior customization | Request throttling, error handling, custom filtering |
| `static.py` | User-configurable constants | Thread limits, server settings, color schemes |
| `internal.py` | System-level constants | Headers, version info, file signatures |

These modules provide hooks for customizing system behavior without modifying core application logic, enabling users to adapt the system to specific use cases and operational constraints.

**Sources:** [src/custom/function.py:1-68](), [src/custom/static.py:1-58](), [src/custom/internal.py:1-116]()

---

## Advanced Features Architecture

The following diagram illustrates how advanced features integrate with the core system components:

```mermaid
graph TB
    subgraph "Core Application Layer"
        MAIN["TikTokDownloader<br/>Main Orchestrator"]
        PARAM["Parameter<br/>Runtime Configuration"]
        DOWNLOADER["Downloader<br/>File Download Manager"]
        API["API/APITikTok<br/>Request Handlers"]
    end
    
    subgraph "Advanced Features - src/custom/"
        FUNCTION["function.py<br/>Runtime Behavior"]
        STATIC["static.py<br/>User Constants"]
        INTERNAL["internal.py<br/>System Constants"]
    end
    
    subgraph "Function Hooks"
        WAIT["wait()<br/>Request Throttling"]
        SUSPEND["suspend()<br/>Batch Pause"]
        FILTER["condition_filter()<br/>Custom Rules"]
        FAILURE["failure_handling()<br/>Error Strategy"]
        VALIDATE["is_valid_token()<br/>Token Validation"]
    end
    
    subgraph "Static Configuration"
        WORKERS["MAX_WORKERS<br/>Thread Pool Size"]
        SERVER["SERVER_HOST/PORT<br/>API Server Config"]
        COOKIE["COOKIE_UPDATE_INTERVAL<br/>Refresh Timer"]
        COLORS["MASTER/PROMPT/ERROR<br/>UI Color Scheme"]
        SIGNATURES["FILE_SIGNATURES<br/>Type Detection"]
    end
    
    subgraph "Internal Constants"
        HEADERS["PARAMS_HEADERS<br/>DATA_HEADERS<br/>DOWNLOAD_HEADERS"]
        VERSION["VERSION_MAJOR<br/>VERSION_MINOR<br/>VERSION_BETA"]
        INDICES["VIDEO_INDEX<br/>IMAGE_INDEX<br/>MUSIC_INDEX"]
        PATHS["PROJECT_ROOT<br/>REPOSITORY<br/>DOCUMENTATION_URL"]
    end
    
    MAIN --> PARAM
    MAIN --> API
    MAIN --> DOWNLOADER
    
    API --> WAIT
    API --> FILTER
    API --> FAILURE
    
    DOWNLOADER --> WORKERS
    DOWNLOADER --> SIGNATURES
    
    PARAM --> SERVER
    PARAM --> COOKIE
    PARAM --> VALIDATE
    
    API --> HEADERS
    MAIN --> VERSION
    MAIN --> PATHS
    
    WAIT --> FUNCTION
    SUSPEND --> FUNCTION
    FILTER --> FUNCTION
    FAILURE --> FUNCTION
    VALIDATE --> FUNCTION
    
    WORKERS --> STATIC
    SERVER --> STATIC
    COOKIE --> STATIC
    COLORS --> STATIC
    SIGNATURES --> STATIC
    
    HEADERS --> INTERNAL
    VERSION --> INTERNAL
    INDICES --> INTERNAL
    PATHS --> INTERNAL
```

**Sources:** [src/custom/__init__.py:1-73](), [src/custom/function.py:1-68](), [src/custom/static.py:1-58](), [src/custom/internal.py:1-116]()

---

## Request Throttling and Rate Limiting

### Wait Function

The `wait()` function implements request throttling to avoid overwhelming platform APIs and triggering rate limits. Located at [src/custom/function.py:10-19](), it provides three configurable strategies:

```python
async def wait() -> None:
    # Strategy 1: Random delay (default, currently active)
    await sleep(randint(5, 20) * 0.1)  # 0.5-2.0 seconds
    
    # Strategy 2: Fixed delay (commented out)
    # await sleep(1)
    
    # Strategy 3: No delay (commented out)
    # pass
```

This function is called between API requests during data acquisition operations. Users can modify the delay strategy by commenting/uncommenting the appropriate line to match their operational requirements.

**Integration Points:**
- Called by `API` and `APITikTok` classes after each request
- Does not affect file download operations (handled separately by `Downloader`)
- Only throttles metadata acquisition requests

### Suspend Function

The `suspend()` function [src/custom/function.py:42-62]() implements batch processing pause logic for large-scale data collection operations:

```python
async def suspend(count: int, console: "ColorfulConsole") -> None:
    batches = 10  # Process 10 accounts/mixes before pausing
    if not count % batches:
        rest_time = 60 * 5  # Pause for 5 minutes
        console.print(
            _("Program has processed {batches} items, pausing for {rest_time} seconds...").format(
                batches=batches, rest_time=rest_time
            ),
        )
        await sleep(rest_time)
```

**Parameters:**
- `count`: Current number of processed accounts or mixes
- `console`: ColorfulConsole instance for user notification

**Use Cases:**
- Batch downloading account works (mode: account posts/likes/favorites)
- Batch downloading mix collections
- Preventing IP/account restrictions during intensive operations

**Configuration:**
- `batches`: Number of items to process before pausing (default: 10)
- `rest_time`: Pause duration in seconds (default: 300 = 5 minutes)

**Sources:** [src/custom/function.py:10-62](), [README.md:209-210]()

---

## Custom Work Filtering

### Condition Filter Function

The `condition_filter()` function [src/custom/function.py:32-39]() enables custom filtering rules for downloaded works based on metadata criteria:

```python
def condition_filter(data: dict) -> bool:
    """
    Custom work filtering rules
    Return False to exclude, True to include
    """
    # Example: Filter low-resolution videos
    # if data["ratio"] in ("720p", "540p"):
    #     return False
    return True
```

**Available Metadata Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `ratio` | str | Video resolution (e.g., "1080p", "720p", "540p") |
| `type` | str | Content type ("video", "image", "live") |
| `create_time` | int | Publication timestamp |
| `digg_count` | int | Like count |
| `comment_count` | int | Comment count |
| `share_count` | int | Share count |
| `collect_count` | int | Collection count |
| `duration` | int | Video duration in milliseconds |

**Example Use Cases:**

```python
# Filter by engagement metrics
def condition_filter(data: dict) -> bool:
    return data["digg_count"] >= 1000 and data["comment_count"] >= 50

# Filter by content type
def condition_filter(data: dict) -> bool:
    return data["type"] == "video"  # Exclude images

# Filter by video duration
def condition_filter(data: dict) -> bool:
    return data.get("duration", 0) >= 60000  # At least 60 seconds
```

**Integration:** This filter is applied after date filtering but before download queue insertion, enabling fine-grained content selection without downloading unwanted files.

**Sources:** [src/custom/function.py:32-39](), [README.md:69]()

---

## Error Handling Strategies

### Failure Handling Function

The `failure_handling()` function [src/custom/function.py:22-29]() determines system behavior when data acquisition fails during batch operations:

```python
def failure_handling() -> bool:
    """Batch download mode failure strategy"""
    # Strategy 1: Always continue (default)
    return True
    
    # Strategy 2: Prompt user
    # return bool(input(_("Continue processing? (Enter to stop): ")))
    
    # Strategy 3: Stop immediately
    # return False
```

**Return Values:**
- `True`: Continue processing remaining accounts/mixes
- `False`: Stop batch operation immediately

**Applicable Modes:**
- Batch download account works (posts, likes, favorites, collections)
- Batch download mix/collection works

**Failure Scenarios:**
- Network timeout or connection errors
- Authentication failures (expired Cookie)
- Rate limiting or account restrictions
- Invalid account IDs or mix IDs
- API response parsing errors

**Configuration Strategy Selection:**

| Strategy | Use Case | Risk Level |
|----------|----------|------------|
| Always continue | Unattended operations, large batch jobs | Low - may accumulate errors |
| Prompt user | Interactive sessions, testing | Medium - requires user presence |
| Stop immediately | Critical operations, data validation | High - may leave incomplete results |

**Sources:** [src/custom/function.py:22-29](), [README.md:209]()

---

## Token Validation

The `is_valid_token()` function [src/custom/function.py:65-67]() provides authentication validation for Web API and Web UI modes:

```python
def is_valid_token(token: str) -> bool:
    """Web API/UI token validation"""
    return True  # Default: accept all tokens
```

**Integration Points:**
- Web API Server (`APIServer` class) - validates `token` header on each request
- Web UI mode - validates session tokens (when enabled)

**Custom Implementation Examples:**

```python
# Static token validation
def is_valid_token(token: str) -> bool:
    VALID_TOKENS = {"secret_token_123", "api_key_456"}
    return token in VALID_TOKENS

# Token expiration validation
from time import time
def is_valid_token(token: str) -> bool:
    try:
        _, timestamp = token.split("_")
        return (time() - int(timestamp)) < 86400  # 24 hour expiry
    except:
        return False

# External validation
import requests
def is_valid_token(token: str) -> bool:
    response = requests.post("https://auth.example.com/validate", json={"token": token})
    return response.status_code == 200
```

**Security Considerations:**
- Default implementation accepts all tokens (insecure for production)
- Should be customized when deploying to public servers
- Tokens are transmitted in request headers (use HTTPS in production)

**Sources:** [src/custom/function.py:65-68](), [README.md:66]()

---

## Static Configuration Constants

### Thread Pool Configuration

[src/custom/static.py:1-2]()

```python
MAX_WORKERS = 4  # Concurrent download tasks
```

Controls the maximum number of simultaneous file downloads. Does not affect live stream downloads (single-threaded). Optimal values depend on:
- Available network bandwidth
- System memory and CPU capacity
- Platform rate limits

Typical ranges: 2-8 workers for consumer connections, 8-16 for high-bandwidth servers.

### Text Replacement Rules

[src/custom/static.py:4-7]()

```python
TEXT_REPLACEMENT = {
    " ": " ",  # Replace full-width space with half-width
}
```

Defines character replacement rules for file names and metadata. Applied to:
- Account nicknames
- Work titles and descriptions
- Custom marks
- File/folder names

Common additions:
```python
TEXT_REPLACEMENT = {
    " ": " ",
    "/": "-",    # Replace path separators
    "\\": "-",
    ":": "：",   # Replace colon with full-width variant
    "*": "＊",
    "?": "？",
    "<": "＜",
    ">": "＞",
    "|": "｜",
    '"': "'",
}
```

### Server Configuration

[src/custom/static.py:9-13]()

```python
SERVER_HOST = "0.0.0.0"  # Listen on all interfaces
SERVER_PORT = 5555       # Default port
```

**SERVER_HOST options:**
- `"127.0.0.1"`: Local access only (secure default)
- `"0.0.0.0"`: All network interfaces (LAN/WAN access)
- Specific IP: Bind to single interface

**SERVER_PORT:** Any available port (1024-65535 recommended for non-root)

Affects Web API mode and Web UI mode (when enabled).

### Cookie Refresh Interval

[src/custom/static.py:15-16]()

```python
COOKIE_UPDATE_INTERVAL = 15 * 60  # 15 minutes
```

Controls automatic Cookie refresh frequency for maintaining authentication tokens (`msToken`, `tt_wid`). Background thread regenerates tokens at this interval to prevent expiration during long-running operations.

### Color Scheme Configuration

[src/custom/static.py:18-26]()

```python
MASTER = "b #fff200"          # Yellow - main prompts
PROMPT = "b turquoise2"       # Cyan - user input prompts
GENERAL = "b bright_white"    # White - general text
PROGRESS = "b bright_magenta" # Magenta - progress indicators
ERROR = "b bright_red"        # Red - error messages
WARNING = "b bright_yellow"   # Yellow - warnings
INFO = "b bright_green"       # Green - success messages
DEBUG = "b dark_orange"       # Orange - debug output
```

Color format: `"[style] color"` where:
- `b` = bold
- Color can be: standard name, Hex (`#RRGGBB`), RGB (`rgb(r,g,b)`)

### File Signature Detection

[src/custom/static.py:28-57]()

File integrity verification uses binary signature matching:

```python
FILE_SIGNATURES: tuple[tuple[int, bytes, str], ...] = (
    # (offset, signature_bytes, extension)
    (0, b"\xff\xd8\xff", "jpg"),
    (0, b"\x89\x50\x4e\x47\x0d\x0a\x1a\x0a", "png"),
    (4, b"\x66\x74\x79\x70\x61\x76\x69\x66", "avif"),
    (8, b"\x57\x45\x42\x50", "webp"),
    (4, b"\x66\x74\x79\x70\x4d\x53\x4e\x56", "mp4"),
    # ... additional signatures
)
```

**Signature Structure:**
- **Offset:** Byte position in file where signature appears
- **Signature:** Hex byte sequence (magic number)
- **Extension:** File extension corresponding to signature

**Usage:** The `Downloader` class validates downloaded files by:
1. Reading first `FILE_SIGNATURES_LENGTH` bytes
2. Matching against known signatures at specified offsets
3. Retrying download if signature doesn't match expected type
4. Preventing partial/corrupted file persistence

**Sources:** [src/custom/static.py:1-58]()

---

## Internal System Constants

### Version Information

[src/custom/internal.py:5-16]()

```python
VERSION_MAJOR = 5
VERSION_MINOR = 8
VERSION_BETA = True
__VERSION__ = "5.8.beta"
PROJECT_NAME = "DouK-Downloader V5.8 Beta"

REPOSITORY = "https://github.com/JoeanAmier/TikTokDownloader"
LICENCE = "GNU General Public License v3.0"
DOCUMENTATION_URL = "https://github.com/JoeanAmier/TikTokDownloader/wiki/Documentation"
RELEASES = "https://github.com/JoeanAmier/TikTokDownloader/releases/latest"
```

Used for:
- Update checking against latest release
- User agent string generation
- Logging and diagnostics
- Disclaimer display

### HTTP Headers Configuration

The system defines multiple header templates for different request types:

**Parameter Request Headers** [src/custom/internal.py:54-63]()
```python
PARAMS_HEADERS = {
    "Accept": "*/*",
    "Accept-Encoding": "*/*",
    "Content-Type": "text/plain;charset=UTF-8",
    "Referer": "https://www.douyin.com/?recommend=1",
    "User-Agent": USERAGENT,
}
PARAMS_HEADERS_TIKTOK = PARAMS_HEADERS | {"Referer": REFERER_TIKTOK}
```
Used for: Signature generation requests (ABogus, XBogus)

**Data Request Headers** [src/custom/internal.py:64-72]()
```python
DATA_HEADERS = {
    "Accept": "*/*",
    "Accept-Encoding": "*/*",
    "Referer": REFERER,
    "User-Agent": USERAGENT,
}
DATA_HEADERS_TIKTOK = DATA_HEADERS | {"Referer": REFERER_TIKTOK}
```
Used for: API data requests (account info, work details, etc.)

**Download Headers** [src/custom/internal.py:73-81]()
```python
DOWNLOAD_HEADERS = {
    "Accept": "*/*",
    "Range": "bytes=0-",
    "Referer": REFERER,
    "User-Agent": USERAGENT,
}
DOWNLOAD_HEADERS_TIKTOK = DOWNLOAD_HEADERS | {"Referer": REFERER_TIKTOK}
```
Used for: File downloads (videos, images, music)

**Header Design Pattern:**
- Base headers for Douyin platform
- Extended headers for TikTok (different Referer)
- Separate templates for different operation types
- `Range` header enables resume capability

### Response Data Indices

[src/custom/internal.py:91-113]()

```python
VIDEO_INDEX: int = -1              # Last element (Douyin)
VIDEO_TIKTOK_INDEX: int = 0        # First element (TikTok)
IMAGE_INDEX: int = -1              # Last image URL
DYNAMIC_COVER_INDEX: int = -1      # Animated cover
STATIC_COVER_INDEX: int = -1       # Static cover
MUSIC_INDEX: int = -1              # Audio URL
LIVE_COVER_INDEX: int = -1         # Live stream thumbnail
```

These constants define array indices for extracting URLs from API responses. Platform differences:
- **Douyin:** Typically uses last element (`-1`) for highest quality
- **TikTok:** Uses first element (`0`) for original quality

Applied by `Extractor` class during data normalization to handle platform-specific response structures.

### Network Configuration

[src/custom/internal.py:41-42]()

```python
RETRY = 5       # Maximum retry attempts for failed requests
TIMEOUT = 10    # Request timeout in seconds
```

Global defaults for HTTP operations. Applied to:
- API data requests
- File downloads
- Signature generation requests

**Sources:** [src/custom/internal.py:1-116]()

---

## Configuration Hierarchy Diagram

```mermaid
graph TB
    subgraph "Configuration Sources"
        SETTINGS["settings.json<br/>User Settings"]
        FUNCTION["function.py<br/>Behavior Hooks"]
        STATIC["static.py<br/>User Constants"]
        INTERNAL["internal.py<br/>System Constants"]
    end
    
    subgraph "Runtime Behaviors"
        WAIT_IMPL["wait()<br/>Request Delays"]
        SUSPEND_IMPL["suspend()<br/>Batch Pausing"]
        FILTER_IMPL["condition_filter()<br/>Content Filtering"]
        FAILURE_IMPL["failure_handling()<br/>Error Strategy"]
        TOKEN_IMPL["is_valid_token()<br/>Auth Validation"]
    end
    
    subgraph "User Constants"
        MAX_WORKERS_VAL["MAX_WORKERS=4<br/>Thread Pool"]
        SERVER_CFG["SERVER_HOST=0.0.0.0<br/>SERVER_PORT=5555"]
        COOKIE_INT["COOKIE_UPDATE_INTERVAL<br/>15 minutes"]
        COLORS_CFG["UI Color Scheme<br/>MASTER/PROMPT/ERROR"]
        SIGS["FILE_SIGNATURES<br/>Type Detection"]
        TEXT_REPL["TEXT_REPLACEMENT<br/>Character Rules"]
    end
    
    subgraph "System Constants"
        VERSION_INFO["VERSION_MAJOR=5<br/>VERSION_MINOR=8"]
        HEADERS_CFG["PARAMS_HEADERS<br/>DATA_HEADERS<br/>DOWNLOAD_HEADERS"]
        RETRY_CFG["RETRY=5<br/>TIMEOUT=10"]
        INDICES_CFG["VIDEO_INDEX=-1<br/>IMAGE_INDEX=-1"]
        PATHS_CFG["PROJECT_ROOT<br/>REPOSITORY<br/>RELEASES"]
    end
    
    subgraph "Application Components"
        PARAM_CLASS["Parameter<br/>Runtime Config"]
        API_CLASS["API/APITikTok<br/>Request Manager"]
        DOWNLOADER_CLASS["Downloader<br/>File Manager"]
        CONSOLE_CLASS["ColorfulConsole<br/>UI Manager"]
        SERVER_CLASS["APIServer<br/>Web API"]
    end
    
    FUNCTION --> WAIT_IMPL
    FUNCTION --> SUSPEND_IMPL
    FUNCTION --> FILTER_IMPL
    FUNCTION --> FAILURE_IMPL
    FUNCTION --> TOKEN_IMPL
    
    STATIC --> MAX_WORKERS_VAL
    STATIC --> SERVER_CFG
    STATIC --> COOKIE_INT
    STATIC --> COLORS_CFG
    STATIC --> SIGS
    STATIC --> TEXT_REPL
    
    INTERNAL --> VERSION_INFO
    INTERNAL --> HEADERS_CFG
    INTERNAL --> RETRY_CFG
    INTERNAL --> INDICES_CFG
    INTERNAL --> PATHS_CFG
    
    WAIT_IMPL --> API_CLASS
    SUSPEND_IMPL --> API_CLASS
    FILTER_IMPL --> API_CLASS
    FAILURE_IMPL --> API_CLASS
    TOKEN_IMPL --> SERVER_CLASS
    
    MAX_WORKERS_VAL --> DOWNLOADER_CLASS
    SERVER_CFG --> SERVER_CLASS
    COOKIE_INT --> PARAM_CLASS
    COLORS_CFG --> CONSOLE_CLASS
    SIGS --> DOWNLOADER_CLASS
    TEXT_REPL --> PARAM_CLASS
    
    VERSION_INFO --> PARAM_CLASS
    HEADERS_CFG --> API_CLASS
    RETRY_CFG --> API_CLASS
    INDICES_CFG --> API_CLASS
    PATHS_CFG --> PARAM_CLASS
    
    SETTINGS --> PARAM_CLASS
```

**Sources:** [src/custom/__init__.py:1-73](), [src/custom/function.py:1-68](), [src/custom/static.py:1-58](), [src/custom/internal.py:1-116]()

---

## Integration with Core Components

### API Request Integration

The `API` and `APITikTok` classes integrate advanced features at multiple points:

1. **Pre-request:** Call `wait()` for throttling [src/custom/function.py:10-19]()
2. **Request execution:** Use headers from `PARAMS_HEADERS`, `DATA_HEADERS` [src/custom/internal.py:54-72]()
3. **Response parsing:** Apply indices from `VIDEO_INDEX`, `IMAGE_INDEX`, etc. [src/custom/internal.py:91-113]()
4. **Post-processing:** Apply `condition_filter()` to results [src/custom/function.py:32-39]()
5. **Error handling:** Call `failure_handling()` on failures [src/custom/function.py:22-29]()
6. **Batch operations:** Call `suspend()` periodically [src/custom/function.py:42-62]()

### Downloader Integration

The `Downloader` class uses:

1. **Thread pool sizing:** `MAX_WORKERS` constant [src/custom/static.py:2]()
2. **Request headers:** `DOWNLOAD_HEADERS` / `DOWNLOAD_HEADERS_TIKTOK` [src/custom/internal.py:73-81]()
3. **Retry logic:** `RETRY` constant [src/custom/internal.py:41]()
4. **File validation:** `FILE_SIGNATURES` tuple [src/custom/static.py:29-54]()
5. **Name sanitization:** `TEXT_REPLACEMENT` dict [src/custom/static.py:5-7]()

### Parameter Integration

The `Parameter` class uses:

1. **Cookie refresh:** `COOKIE_UPDATE_INTERVAL` for background thread [src/custom/static.py:16]()
2. **Version info:** `VERSION_MAJOR`, `VERSION_MINOR` for update checking [src/custom/internal.py:5-7]()
3. **Project paths:** `PROJECT_ROOT`, `REPOSITORY`, `RELEASES` [src/custom/internal.py:3-16]()

### API Server Integration

The `APIServer` class (Web API mode) uses:

1. **Server binding:** `SERVER_HOST`, `SERVER_PORT` [src/custom/static.py:10-13]()
2. **Token validation:** `is_valid_token()` for authentication [src/custom/function.py:65-67]()

---

## Customization Workflow

### Step 1: Identify Customization Point

Determine which behavior to modify:

| Requirement | Customization Point | File |
|-------------|---------------------|------|
| Change request delay | Modify `wait()` function | `function.py` |
| Adjust thread count | Change `MAX_WORKERS` | `static.py` |
| Filter by engagement | Implement `condition_filter()` | `function.py` |
| Custom error handling | Modify `failure_handling()` | `function.py` |
| Server configuration | Change `SERVER_HOST`/`PORT` | `static.py` |
| API authentication | Implement `is_valid_token()` | `function.py` |

### Step 2: Edit Configuration File

Locate the relevant file in `src/custom/`:
- `function.py` - Runtime behavior hooks
- `static.py` - User-configurable constants
- `internal.py` - System constants (modify with caution)

### Step 3: Test Changes

After modification:
1. Restart the application (configuration is loaded at startup)
2. Test affected functionality
3. Monitor console output for errors
4. Verify behavior matches expectations

### Step 4: Document Custom Configuration

For team deployments, document:
- Modified files and specific changes
- Rationale for customization
- Expected behavior differences
- Any dependencies or side effects

---

## Advanced Configuration Examples

### Example 1: High-Throughput Configuration

For servers with high bandwidth and no rate limit concerns:

```python
# static.py
MAX_WORKERS = 16  # Increase concurrent downloads

# function.py
async def wait() -> None:
    pass  # Disable request throttling

async def suspend(count: int, console: "ColorfulConsole") -> None:
    pass  # Disable batch pausing
```

### Example 2: Conservative Configuration

For avoiding detection/rate limits:

```python
# static.py
MAX_WORKERS = 2  # Reduce concurrent connections

# function.py
async def wait() -> None:
    await sleep(randint(20, 40) * 0.1)  # 2-4 second delays

async def suspend(count: int, console: "ColorfulConsole") -> None:
    batches = 5
    if not count % batches:
        rest_time = 60 * 10  # 10 minute pause every 5 items
        # ... rest of implementation
```

### Example 3: Quality-Focused Configuration

For downloading only high-quality content:

```python
# function.py
def condition_filter(data: dict) -> bool:
    # Minimum engagement thresholds
    if data["digg_count"] < 10000:
        return False
    if data["comment_count"] < 100:
        return False
    
    # Video quality requirements
    if data.get("ratio") in ("720p", "540p", "360p"):
        return False
    
    # Duration requirements (videos only)
    if data["type"] == "video" and data.get("duration", 0) < 30000:
        return False  # Skip videos under 30 seconds
    
    return True
```

### Example 4: Production API Server

For secure public deployment:

```python
# static.py
SERVER_HOST = "0.0.0.0"  # Listen on all interfaces
SERVER_PORT = 8080       # Standard HTTP alternate port

# function.py
import hmac
import hashlib
from time import time

SECRET_KEY = "your-secret-key-here"

def is_valid_token(token: str) -> bool:
    try:
        # Expected format: timestamp.signature
        timestamp_str, signature = token.split(".")
        timestamp = int(timestamp_str)
        
        # Check expiration (24 hours)
        if (time() - timestamp) > 86400:
            return False
        
        # Verify HMAC signature
        expected = hmac.new(
            SECRET_KEY.encode(),
            timestamp_str.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected)
    except:
        return False
```

**Sources:** [src/custom/function.py:1-68](), [src/custom/static.py:1-58]()

---

## Summary

The advanced features system provides extensive customization capabilities through three primary modules:

1. **function.py** - Runtime behavior hooks for request throttling, error handling, and custom filtering
2. **static.py** - User-configurable constants for threads, server, UI, and file operations
3. **internal.py** - System-level constants for headers, versions, indices, and network settings

These modules enable users to adapt DouK-Downloader to diverse operational requirements without modifying core application code, supporting use cases from conservative personal use to high-throughput server deployments.

For detailed information about specific subsystems:
- Proxy configuration: see [Proxy Configuration](#8.1)
- Internationalization: see [Internationalization](#8.2)
- Rate limiting details: see [Rate Limiting and Retry](#8.3)
- Error handling patterns: see [Error Handling](#8.4)
- Complete constants reference: see [Constants and Configuration](#8.5)

---

