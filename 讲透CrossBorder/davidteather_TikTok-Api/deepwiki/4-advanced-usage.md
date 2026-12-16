<!-- source: DeepWiki mcp.deepwiki.com · repo davidteather/TikTok-Api · page 4 Advanced Usage · fetched 2026-11-17 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



This document covers advanced configuration options and usage patterns for power users of the TikTokApi library. Topics include authentication management, proxy configuration, asynchronous programming patterns, and custom session initialization.

For basic usage patterns and entity-specific operations, see [API Endpoints](#3). For development and testing information, see [Development & Contribution](#5).

---

## Overview

The `TikTokApi` class provides extensive configuration options through the `create_sessions()` method. These options enable fine-grained control over browser automation, authentication, proxy usage, and session lifecycle management. Advanced users can customize nearly every aspect of session creation to meet specific requirements such as captcha solving, custom authentication flows, or specialized proxy rotation strategies.

**Core Advanced Features:**

| Feature | Purpose | Primary Configuration Point |
|---------|---------|----------------------------|
| msToken Authentication | Maintain authenticated sessions for higher rate limits | `ms_tokens` parameter in `create_sessions()` |
| Proxy Management | Distribute requests across IP addresses to avoid detection | `proxy_provider` and `proxy_algorithm` parameters |
| Custom Session Factories | Inject custom behavior during session creation | `page_factory` and `browser_context_factory` parameters |
| Session Recovery | Automatically recover from session failures | `enable_session_recovery` parameter |
| Resource Monitoring | Track session health and resource usage | `health_check()` and `get_resource_stats()` methods |

Sources: [TikTokApi/tiktok.py:429-503]()

---

## msToken Authentication

The `msToken` is a critical authentication cookie required by TikTok's API for most data retrieval operations. While sessions can attempt to generate their own `msToken`, providing pre-obtained tokens significantly improves reliability and reduces the risk of bot detection.

### What is msToken?

The `msToken` is a browser-generated authentication token stored in cookies when visiting TikTok.com. It serves as proof of a legitimate browser session and is required as a query parameter in most API requests. Without a valid `msToken`, TikTok will return empty responses or error status codes.

### Obtaining msToken from Browser

To extract `msToken` from your browser:

1. Open TikTok.com in your browser
2. Open Developer Tools (F12)
3. Navigate to Application/Storage → Cookies → `https://www.tiktok.com`
4. Locate the `msToken` cookie and copy its value

The `msToken` value is typically a long alphanumeric string (e.g., `"AB12CD34EF56GH78IJ90..."`)

### Providing msToken to Sessions

The `create_sessions()` method accepts an `ms_tokens` parameter that takes a list of token strings. Tokens are randomly distributed across sessions during creation:

```python
ms_tokens = [
    "token1_from_browser_1",
    "token2_from_browser_2",
    "token3_from_browser_3"
]

await api.create_sessions(
    num_sessions=5,
    ms_tokens=ms_tokens
)
```

When multiple tokens are provided, the library uses `random_choice()` to assign one token per session, enabling token rotation across the session pool.

### msToken Injection Flow

```mermaid
flowchart TD
    START["create_sessions() called"]
    CHECK_TOKENS{"ms_tokens provided?"}
    COOKIE_INJECT["Add msToken to cookies<br/>[tiktok.py:329-333]"]
    CREATE_SESSION["Create browser context<br/>[tiktok.py:341]"]
    ADD_COOKIES["context.add_cookies()<br/>[tiktok.py:348]"]
    NAVIGATE["Navigate to TikTok.com<br/>[tiktok.py:355]"]
    WAIT_TOKEN["Sleep for token generation<br/>[tiktok.py:401-402]"]
    READ_COOKIES["Read msToken from cookies<br/>[tiktok.py:404-406]"]
    STORE_SESSION["Store in session.ms_token<br/>[tiktok.py:406]"]
    TOKEN_FAIL["Log warning about missing token<br/>[tiktok.py:408-410]"]
    USE_IN_REQUEST["Add msToken to request params<br/>[tiktok.py:850-863]"]
    
    START --> CHECK_TOKENS
    CHECK_TOKENS -->|"Yes"| COOKIE_INJECT
    COOKIE_INJECT --> CREATE_SESSION
    CREATE_SESSION --> ADD_COOKIES
    ADD_COOKIES --> NAVIGATE
    
    CHECK_TOKENS -->|"No"| CREATE_SESSION
    NAVIGATE --> WAIT_TOKEN
    WAIT_TOKEN --> READ_COOKIES
    READ_COOKIES --> STORE_SESSION
    STORE_SESSION -->|"msToken found"| USE_IN_REQUEST
    STORE_SESSION -->|"msToken is None"| TOKEN_FAIL
    TOKEN_FAIL --> USE_IN_REQUEST
```

**msToken Lifecycle During Requests**

Sources: [TikTokApi/tiktok.py:329-333](), [TikTokApi/tiktok.py:400-411](), [TikTokApi/tiktok.py:850-863]()

### Token Validation and Refresh

The library does not automatically refresh expired `msToken` values. Sessions with invalid tokens will eventually fail and trigger the session recovery mechanism. Best practices:

- Provide fresh tokens obtained within the last 24 hours
- Monitor for `EmptyResponseException` errors indicating token expiration
- Use the `enable_session_recovery` parameter to allow automatic session replacement
- Provide more tokens than sessions (`len(ms_tokens) >= num_sessions`)

**Session Parameter Storage:**

When a session is created, the `msToken` is stored in the `TikTokPlaywrightSession` dataclass:

- `session.ms_token` (line 53): String value of the token
- `session.params` (line 51): Dictionary containing query parameters where msToken is merged during requests

Sources: [TikTokApi/tiktok.py:44-56](), [TikTokApi/tiktok.py:850-863]()

---

## Proxy Configuration

TikTok actively detects and blocks automated scraping attempts. Proxy rotation is essential for distributed scraping and avoiding IP-based rate limits. The library supports two proxy configuration approaches: the legacy `proxies` list and the modern `proxy_provider` system.

### ProxyProvider Architecture

The `proxy_provider` parameter accepts instances from the `proxyproviders` library, which provides intelligent proxy management with multiple selection algorithms. This is the recommended approach for production use.

```mermaid
flowchart TB
    API["TikTokApi instance"]
    CREATE["create_sessions()<br/>[tiktok.py:429]"]
    PROVIDER["ProxyProvider instance<br/>(from proxyproviders library)"]
    ALGORITHM["Algorithm instance<br/>RoundRobin/Random/First"]
    
    STORE_PROVIDER["Store provider<br/>self._proxy_provider<br/>[tiktok.py:505]"]
    STORE_ALGO["Store algorithm<br/>self._proxy_algorithm<br/>[tiktok.py:506]"]
    
    SESSION_CREATE["__create_session()<br/>[tiktok.py:312]"]
    GET_PROXY["provider.get_proxy(algorithm)<br/>[tiktok.py:335]"]
    FORMAT_PROXY["proxy.format(ProxyFormat.PLAYWRIGHT)<br/>[tiktok.py:336]"]
    BROWSER_CONTEXT["browser.new_context(proxy=proxy)<br/>[tiktok.py:341]"]
    
    API --> CREATE
    CREATE --> PROVIDER
    CREATE --> ALGORITHM
    PROVIDER --> STORE_PROVIDER
    ALGORITHM --> STORE_ALGO
    
    STORE_PROVIDER --> SESSION_CREATE
    STORE_ALGO --> SESSION_CREATE
    
    SESSION_CREATE --> GET_PROXY
    GET_PROXY --> FORMAT_PROXY
    FORMAT_PROXY --> BROWSER_CONTEXT
```

**Proxy Selection During Session Creation**

Sources: [TikTokApi/tiktok.py:334-336](), [TikTokApi/tiktok.py:505-506]()

### ProxyProvider Usage Example

The `proxyproviders` library supports multiple proxy sources and rotation strategies. Each session creation calls `get_proxy()` with the specified algorithm:

```python
from proxyproviders import ProxyProvider
from proxyproviders.algorithms import RoundRobin, Random

# Load proxies from file
provider = ProxyProvider.from_file("proxies.txt")

# Use RoundRobin algorithm for sequential selection
await api.create_sessions(
    num_sessions=10,
    proxy_provider=provider,
    proxy_algorithm=RoundRobin()
)
```

**Available Algorithms:**

| Algorithm | Behavior | Use Case |
|-----------|----------|----------|
| `RoundRobin` | Sequential rotation through proxy list | Even distribution across all proxies |
| `Random` | Random selection on each call | Unpredictable pattern to avoid detection |
| `First` | Always use first proxy | Single proxy testing |
| Custom | User-defined selection logic | Advanced rotation strategies |

The `ProxyFormat.PLAYWRIGHT` constant ensures proxies are formatted as Playwright-compatible `ProxySettings` dictionaries with keys: `server`, `username`, `password`, `bypass`.

Sources: [TikTokApi/tiktok.py:22-24](), [setup.py:25]()

### Legacy Proxies Parameter (Deprecated)

The `proxies` parameter accepts a list of proxy dictionaries and randomly assigns one proxy per session. This approach is maintained for backwards compatibility but lacks intelligent rotation:

```python
proxies = [
    {"server": "http://proxy1.example.com:8080"},
    {"server": "http://proxy2.example.com:8080", "username": "user", "password": "pass"},
]

await api.create_sessions(num_sessions=5, proxies=proxies)
```

**Important Limitations:**
- Cannot use both `proxies` and `proxy_provider` simultaneously (raises `ValueError` at line 509-512)
- No per-request proxy rotation; each session maintains the same proxy
- Random assignment via `random_choice()` provides no control over distribution

Sources: [TikTokApi/tiktok.py:434-437](), [TikTokApi/tiktok.py:508-512](), [TikTokApi/tiktok.py:524]()

### Proxy Storage in Sessions

Proxy configuration is stored in the `TikTokPlaywrightSession.proxy` field (line 50). This allows inspection of which proxy each session is using, though the library does not currently expose a method to change a session's proxy after creation.

Sources: [TikTokApi/tiktok.py:44-56]()

---

## Asynchronous Programming Patterns

The TikTokApi library is built entirely on Python's `asyncio` framework. All I/O operations are asynchronous, requiring proper `async`/`await` syntax and event loop management.

### Context Manager Pattern

The recommended usage pattern utilizes Python's async context manager protocol for automatic resource cleanup:

```mermaid
flowchart TD
    ENTER["async with TikTokApi() as api:<br/>[tiktok.py:1015]"]
    CREATE["await api.create_sessions()"]
    OPERATIONS["API operations<br/>(make requests, iterate videos)"]
    EXIT["Context manager exit<br/>__aexit__()<br/>[tiktok.py:1018]"]
    CLEANUP["await api.close_sessions()<br/>[tiktok.py:1020]"]
    STOP_PW["await api.stop_playwright()<br/>[tiktok.py:1023]"]
    MARK["Set _cleanup_called = True<br/>[tiktok.py:649]"]
    
    ENTER --> CREATE
    CREATE --> OPERATIONS
    OPERATIONS --> EXIT
    EXIT --> CLEANUP
    CLEANUP --> STOP_PW
    STOP_PW --> MARK
```

**Context Manager Lifecycle**

The `__aenter__()` method (line 1015) returns the API instance, while `__aexit__()` (line 1018) ensures all browser resources are properly closed even if exceptions occur. The `_cleanup_called` flag (line 649) tracks whether cleanup has occurred, preventing resource leaks.

Sources: [TikTokApi/tiktok.py:1015-1024](), [TikTokApi/tiktok.py:612-650]()

### AsyncIterator Pattern for Pagination

Entity classes expose async generators for paginated data retrieval. These methods yield individual items while automatically handling cursor-based pagination:

```python
async with TikTokApi() as api:
    await api.create_sessions(num_sessions=1, ms_tokens=[token])
    
    user = api.user(username="therock")
    
    # AsyncIterator pattern - yields Video objects
    async for video in user.videos(count=100):
        print(video.id)
        # Process video asynchronously
```

**Generator Implementation Pattern:**

Entity methods like `user.videos()`, `hashtag.videos()`, and `trending.videos()` follow this pattern:

1. Make initial request with `count` parameter
2. Parse response for `itemList` array
3. Yield individual items as entity objects
4. Check `hasMore` flag and `cursor` value
5. Make follow-up requests until `count` is reached or no more data

The generators delegate to `parent.make_request()`, which handles session management, signing, and retries.

Sources: Documented in [User API](#3.1), [Video API](#3.2), [Hashtag API](#3.3)

### Concurrent Request Handling

Multiple sessions enable concurrent request execution. The library does not provide built-in concurrency helpers, but users can leverage `asyncio.gather()` for parallel operations:

```python
async with TikTokApi() as api:
    await api.create_sessions(num_sessions=5)
    
    users = ["user1", "user2", "user3"]
    
    # Concurrent info fetching
    results = await asyncio.gather(
        *[api.user(username=u).info() for u in users]
    )
```

Each `make_request()` call selects a session from the pool via `_get_valid_session_index()`, which randomly chooses from available sessions. Multiple concurrent requests will naturally distribute across the session pool.

**Session Selection for Concurrent Requests:**

The `_get_valid_session_index()` method (lines 239-288) uses `random.choice()` to select from valid sessions, enabling simple load balancing across the pool without explicit concurrency management.

Sources: [TikTokApi/tiktok.py:239-288](), [TikTokApi/tiktok.py:666-686]()

### Event Loop Considerations

The library requires an active event loop. For simple scripts, use `asyncio.run()`:

```python
async def main():
    async with TikTokApi() as api:
        await api.create_sessions(num_sessions=1)
        # ... operations

if __name__ == "__main__":
    asyncio.run(main())
```

For integration with existing async applications (FastAPI, aiohttp servers), the TikTokApi can be instantiated within the application's event loop without `asyncio.run()`.

Sources: [README.md:122-131]()

---

## Custom Session Factories & Advanced Configuration

The `page_factory` and `browser_context_factory` parameters enable custom behavior injection during session initialization. These factories allow advanced use cases such as captcha solving, custom authentication flows, and specialized browser configurations.

### Page Factory Pattern

The `page_factory` parameter accepts an async callable that receives a `BrowserContext` and returns a `Page` object. This allows custom page setup before the session is initialized:

```mermaid
flowchart LR
    CREATE["__create_session()"]
    CHECK_FACTORY{"page_factory<br/>provided?"}
    CUSTOM["await page_factory(context)<br/>[tiktok.py:351]"]
    DEFAULT["context.new_page()<br/>[tiktok.py:353]"]
    STEALTH["await stealth_async(page)<br/>[tiktok.py:354]"]
    GOTO["await page.goto(url)<br/>[tiktok.py:355]"]
    REST["Continue session setup"]
    
    CREATE --> CHECK_FACTORY
    CHECK_FACTORY -->|"Yes"| CUSTOM
    CHECK_FACTORY -->|"No"| DEFAULT
    DEFAULT --> STEALTH
    STEALTH --> GOTO
    CUSTOM --> REST
    GOTO --> REST
```

**Page Factory Decision Flow**

**Example Use Case - Custom Login Flow:**

```python
async def login_page_factory(context: BrowserContext) -> Page:
    page = await context.new_page()
    await stealth_async(page)  # Apply anti-detection measures
    
    # Navigate to login page
    await page.goto("https://www.tiktok.com/login")
    
    # Perform login (example)
    await page.fill("#username", "my_username")
    await page.fill("#password", "my_password")
    await page.click("#login-button")
    await page.wait_for_load_state("networkidle")
    
    return page

await api.create_sessions(
    num_sessions=1,
    page_factory=login_page_factory
)
```

When `page_factory` is provided, the default stealth measures and navigation are skipped. The factory is responsible for returning a fully initialized page ready for TikTok interaction.

Sources: [TikTokApi/tiktok.py:322](), [TikTokApi/tiktok.py:350-355](), [TikTokApi/tiktok.py:445](), [TikTokApi/tiktok.py:478]()

### Browser Context Factory Pattern

The `browser_context_factory` parameter accepts an async callable that receives a `Playwright` instance and returns a `BrowserContext`. This enables complete control over browser and context creation:

```python
async def custom_browser_factory(playwright: Playwright) -> BrowserContext:
    # Launch Firefox instead of Chromium
    browser = await playwright.firefox.launch(
        headless=False,
        firefox_user_prefs={
            "media.navigator.enabled": False,  # Disable getUserMedia
            "permissions.default.microphone": 2,
        }
    )
    
    # Create context with custom settings
    context = await browser.new_context(
        viewport={"width": 1920, "height": 1080},
        user_agent="Custom User Agent String",
        locale="en-GB",
    )
    
    return context

await api.create_sessions(
    num_sessions=1,
    browser_context_factory=custom_browser_factory
)
```

**Important Behavior Changes:**

When `browser_context_factory` is provided:
- The `browser` parameter (chromium/firefox/webkit) is ignored
- The factory receives `self.playwright` after it's started
- The returned context is stored in `self.browser` (line 339) despite the name
- Normal proxy configuration via `proxy` parameter is bypassed

Sources: [TikTokApi/tiktok.py:323-325](), [TikTokApi/tiktok.py:338-340](), [TikTokApi/tiktok.py:446-448](), [TikTokApi/tiktok.py:479](), [TikTokApi/tiktok.py:515-516]()

### Factory Parameter Interaction

The interaction between `browser_context_factory` and `page_factory` creates four distinct initialization paths:

| browser_context_factory | page_factory | Initialization Path |
|------------------------|--------------|-------------------|
| Not provided | Not provided | Standard: launch browser → new_context → new_page → stealth → goto |
| Not provided | Provided | Standard browser/context, custom page initialization |
| Provided | Not provided | Custom browser/context, standard page initialization |
| Provided | Provided | Fully custom initialization chain |

The library applies stealth measures (`stealth_async`) only when using the default page creation path. Custom factories must apply stealth manually if desired.

Sources: [TikTokApi/tiktok.py:338-355]()

### Additional Configuration Options

**Session Creation Parameters:**

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `num_sessions` | int | Number of sessions to create | 5 |
| `headless` | bool | Run browsers in headless mode | True |
| `starting_url` | str | Initial navigation URL | `"https://www.tiktok.com"` |
| `context_options` | dict | Additional Playwright context options | `{}` |
| `override_browser_args` | list[str] | Custom browser launch arguments | None |
| `cookies` | list[dict] | Cookie dictionaries to inject | None |
| `suppress_resource_load_types` | list[str] | Resource types to block (image, stylesheet, etc.) | None |
| `browser` | str | Browser type: "chromium", "firefox", "webkit" | "chromium" |
| `executable_path` | str | Path to browser executable | None |
| `timeout` | int | Navigation timeout in milliseconds | 30000 |
| `enable_session_recovery` | bool | Enable automatic session recovery | True |
| `allow_partial_sessions` | bool | Succeed if some sessions fail | False |
| `min_sessions` | int | Minimum required sessions (with `allow_partial_sessions`) | None |

**Resource Type Suppression:**

The `suppress_resource_load_types` parameter blocks loading of specified resource types, improving performance:

```python
await api.create_sessions(
    num_sessions=1,
    suppress_resource_load_types=["image", "stylesheet", "font", "media"]
)
```

Valid types: `document`, `stylesheet`, `image`, `media`, `font`, `script`, `texttrack`, `xhr`, `fetch`, `eventsource`, `websocket`, `manifest`, `other`

This is implemented via Playwright's route interception mechanism at lines 369-377.

Sources: [TikTokApi/tiktok.py:429-503](), [TikTokApi/tiktok.py:369-377](), [TikTokApi/tiktok.py:442](), [TikTokApi/tiktok.py:475]()

### Resource Monitoring

The library provides methods for monitoring session health and resource usage:

**get_resource_stats() Method:**

Returns a dictionary of current resource statistics without performing active validation:

```python
stats = api.get_resource_stats()
# Returns:
# {
#     "total_sessions": 5,
#     "valid_sessions": 4,
#     "invalid_sessions": 1,
#     "has_browser": True,
#     "has_playwright": True,
#     "cleanup_called": False,
#     "auto_cleanup_enabled": True,
#     "recovery_enabled": True
# }
```

**health_check() Method:**

Performs active validation of all sessions and returns detailed health information:

```python
health = await api.health_check()
# Returns stats plus:
# {
#     "session_details": [
#         {"index": 0, "valid": True, "marked_valid": True},
#         {"index": 1, "valid": False, "marked_valid": False},
#         ...
#     ],
#     "healthy_sessions": 4,
#     "warning": "1 invalid sessions accumulating (auto-cleanup disabled)"  # if applicable
# }
```

The `health_check()` method actively calls `_is_session_valid()` for each session, which attempts to access `session.page.url` to verify the session is alive. This is more accurate than the `is_valid` flag, which may be stale.

Sources: [TikTokApi/tiktok.py:957-1013]()

### Session Recovery Behavior

The `enable_session_recovery` parameter (default: `True`) controls automatic recovery when sessions fail:

```mermaid
stateDiagram-v2
    [*] --> RequestStarted
    RequestStarted --> GetValidSession: _get_valid_session_index()
    
    state GetValidSession {
        [*] --> CheckProvided: Check session_index kwarg
        CheckProvided --> ValidateSpecific: Specific session requested
        CheckProvided --> FindAnyValid: No specific session
        
        ValidateSpecific --> Valid: Session valid
        ValidateSpecific --> RecoveryCheck: Session invalid
        
        FindAnyValid --> Valid: Found valid session
        FindAnyValid --> RecoveryCheck: No valid sessions
        
        state RecoveryCheck {
            [*] --> CheckEnabled: Is recovery enabled?
            CheckEnabled --> Recover: Yes and attempts remain
            CheckEnabled --> Fail: No or max attempts
            Recover --> _recover_sessions
            _recover_sessions --> [*]
        }
    }
    
    GetValidSession --> MakeRequest: Valid session obtained
    GetValidSession --> RaiseException: Recovery failed
    RaiseException --> [*]
    
    MakeRequest --> Success: Request succeeds
    MakeRequest --> PlaywrightError: Session dies
    
    PlaywrightError --> MarkInvalid: _mark_session_invalid()
    MarkInvalid --> RetryCheck: Retries remaining?
    RetryCheck --> GetValidSession: Yes
    RetryCheck --> RaiseFinal: No
    
    Success --> [*]
    RaiseFinal --> [*]
    
    note right of RecoveryCheck
        Max 3 attempts
        [tiktok.py:254-288]
    end note
    
    note right of MarkInvalid
        Auto-cleanup if enabled
        [tiktok.py:206-238]
    end note
```

**Session Recovery State Machine**

The recovery mechanism:
1. Attempts up to 3 times to find a valid session (line 254)
2. Calls `_recover_sessions()` to clean up dead sessions (line 281)
3. Does NOT automatically create new sessions (requires original parameters)
4. Users must call `create_sessions()` again if all sessions die

Sources: [TikTokApi/tiktok.py:239-288](), [TikTokApi/tiktok.py:290-311](), [TikTokApi/tiktok.py:206-238](), [TikTokApi/tiktok.py:902-921]()

### Partial Session Creation

The `allow_partial_sessions` parameter enables graceful degradation when some sessions fail to initialize:

```python
await api.create_sessions(
    num_sessions=10,
    allow_partial_sessions=True,
    min_sessions=5  # Require at least 5 successful sessions
)
```

Behavior:
- `allow_partial_sessions=False` (default): Any session creation failure raises an exception
- `allow_partial_sessions=True`: Logs warnings for failures but continues if `min_sessions` threshold is met
- `min_sessions=None`: Defaults to 1 when partial sessions are allowed

Implementation uses `asyncio.gather(..., return_exceptions=True)` to capture exceptions without halting other session creation tasks (lines 546-586).

Sources: [TikTokApi/tiktok.py:450-452](), [TikTokApi/tiktok.py:546-590]()

---

