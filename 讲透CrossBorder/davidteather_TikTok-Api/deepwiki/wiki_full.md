# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sphinx/conf.py](.sphinx/conf.py)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

TikTokApi is an unofficial Python wrapper for retrieving data from TikTok.com using browser automation. This library enables programmatic access to publicly available TikTok content including videos, user profiles, hashtags, sounds, and trending content. The system is designed exclusively for **data retrieval** and does not support authenticated user actions such as posting content, liking videos, or following accounts.

This page provides a technical overview of the TikTokApi system architecture, core components, and fundamental concepts. For installation instructions and quick-start examples, see [Installation & Quick Start](#1.1). For detailed architectural explanations, see [System Architecture & Design Philosophy](#1.2).

**Sources:** [README.md:1-8](), [TikTokApi/tiktok.py:58-66]()

---

## Core Capabilities

TikTokApi provides access to the following TikTok data endpoints through a unified Python API:

| Entity Type | Primary Class | Key Methods | Description |
|------------|---------------|-------------|-------------|
| **Videos** | `Video` | `info()`, `bytes()`, `comments()`, `related_videos()` | Retrieve video metadata, download video content, fetch comments |
| **Users** | `User` | `info()`, `videos()`, `liked()`, `playlists()` | Access user profiles and their associated content |
| **Hashtags** | `Hashtag` | `info()`, `videos()` | Fetch hashtag metadata and videos tagged with the hashtag |
| **Sounds** | `Sound` | `info()`, `videos()` | Access sound/music metadata and videos using the sound |
| **Trending** | `Trending` | `videos()` | Retrieve currently trending videos |
| **Search** | `Search` | Search methods for users, videos, and other content types | Execute search queries |
| **Comments** | `Comment` | Methods for retrieving comments | Access comment data |
| **Playlists** | `Playlist` | `info()`, `videos()` | Fetch playlist metadata and contents |

All data retrieval methods return either individual result dictionaries (via `info()` methods) or async generators that yield entity objects (via `videos()`, `comments()`, etc. methods). The raw TikTok API response is accessible via the `.as_dict` property on all entity objects.

**Sources:** [TikTokApi/tiktok.py:68-75](), [README.md:3-7]()

---

## System Architecture Overview

TikTokApi implements a **hub-and-spoke architecture** where the `TikTokApi` class acts as the central orchestrator for all operations. This design is necessary because TikTok implements sophisticated anti-bot measures that require browser-based execution of JavaScript for request signing and authentication.

```mermaid
graph TB
    subgraph "Client Application"
        APP["User Python Code"]
    end
    
    subgraph "TikTokApi Core System"
        API["TikTokApi<br/>Central Orchestrator"]
        
        subgraph "Session Pool"
            S1["TikTokPlaywrightSession 1"]
            S2["TikTokPlaywrightSession 2"]
            SN["TikTokPlaywrightSession N"]
        end
        
        subgraph "Entity Classes"
            VIDEO["Video"]
            USER["User"]
            HASHTAG["Hashtag"]
            SOUND["Sound"]
            TRENDING["Trending"]
            SEARCH["Search"]
            COMMENT["Comment"]
            PLAYLIST["Playlist"]
        end
    end
    
    subgraph "Browser Automation Layer"
        PW["Playwright Library"]
        BROWSER["Browser Instances<br/>Chromium/Firefox/WebKit"]
    end
    
    subgraph "External Services"
        TIKTOK["TikTok.com API"]
        PROXY["Proxy Provider<br/>Optional"]
    end
    
    APP -->|"creates & configures"| API
    API -->|"manages pool of"| S1
    API -->|"manages pool of"| S2
    API -->|"manages pool of"| SN
    
    API -->|"factory methods create"| VIDEO
    API -->|"factory methods create"| USER
    API -->|"factory methods create"| HASHTAG
    API -->|"factory methods create"| SOUND
    API -->|"factory methods create"| TRENDING
    API -->|"factory methods create"| SEARCH
    API -->|"factory methods create"| COMMENT
    API -->|"factory methods create"| PLAYLIST
    
    VIDEO -.->|"delegates to parent.make_request"| API
    USER -.->|"delegates to parent.make_request"| API
    HASHTAG -.->|"delegates to parent.make_request"| API
    SOUND -.->|"delegates to parent.make_request"| API
    
    S1 -->|"controls"| PW
    S2 -->|"controls"| PW
    SN -->|"controls"| PW
    
    PW -->|"launches & controls"| BROWSER
    BROWSER -->|"HTTP requests via fetch"| TIKTOK
    BROWSER -->|"optional routing"| PROXY
    PROXY -->|"forwards to"| TIKTOK
```

**Key Architectural Principles:**

1. **Centralized Request Handling**: All HTTP requests flow through `TikTokApi.make_request()` ([TikTokApi/tiktok.py:810-921]()). Entity classes never make direct HTTP requests.

2. **Parent Reference Pattern**: All entity classes maintain a `parent` class variable pointing to the `TikTokApi` instance ([TikTokApi/tiktok.py:97-104]()), enabling delegation back to the core.

3. **Session Pool Management**: The `TikTokApi` instance manages a pool of `TikTokPlaywrightSession` objects ([TikTokApi/tiktok.py:44-56]()), each representing an isolated browser context with its own cookies, authentication tokens, and proxy configuration.

4. **Browser-Based Request Execution**: Requests are executed via `page.evaluate()` with JavaScript `fetch()` calls ([TikTokApi/tiktok.py:652-664]()) rather than standard HTTP libraries, ensuring browser-like behavior.

**Sources:** [TikTokApi/tiktok.py:58-108](), [TikTokApi/tiktok.py:44-56](), [README.md:1-8]()

---

## Request Execution Pipeline

Every data retrieval operation follows this execution flow:

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Entity as "Entity Object<br/>(e.g., User)"
    participant API as "TikTokApi.make_request"
    participant Session as "Session Manager"
    participant Page as "Playwright Page"
    participant TikTok as "TikTok.com"
    
    App->>+Entity: user.videos(count=30)
    Entity->>+API: parent.make_request(url, params)
    
    API->>+Session: _get_valid_session_index()
    Session->>Session: Check session health
    alt Session Invalid
        Session->>Session: _recover_sessions()
        Session->>Page: Create new session
    end
    Session-->>-API: Valid session
    
    API->>API: Merge session.params with request params
    API->>API: Add msToken to params
    
    API->>+Page: generate_x_bogus(url)
    Page->>Page: Wait for window.byted_acrawler
    Page->>Page: Execute frontierSign(url)
    Page-->>-API: X-Bogus signature
    
    API->>API: Append X-Bogus to URL
    
    API->>+Page: run_fetch_script(signed_url, headers)
    Page->>+TikTok: JavaScript fetch() request
    TikTok-->>-Page: JSON response
    Page-->>-API: Response data
    
    API->>API: Parse JSON, extract itemList
    API->>Entity: Create Video objects from items
    Entity-->>-App: Yield Video objects
```

**Critical Security Headers:**

- **msToken**: Authentication token extracted from browser cookies ([TikTokApi/tiktok.py:851-863]()). Required for most API requests.
- **X-Bogus**: Anti-bot signature generated by executing TikTok's JavaScript function `window.byted_acrawler.frontierSign()` ([TikTokApi/tiktok.py:738-785]()).

**Sources:** [TikTokApi/tiktok.py:810-921](), [TikTokApi/tiktok.py:738-785](), [TikTokApi/tiktok.py:710-737]()

---

## Key Components

### TikTokApi Main Class

File: [TikTokApi/tiktok.py:58-954]()

The `TikTokApi` class is the primary interface for all library operations. Key responsibilities:

- **Session Lifecycle Management**: `create_sessions()` ([TikTokApi/tiktok.py:429-610]()), `close_sessions()` ([TikTokApi/tiktok.py:612-650]())
- **Request Execution**: `make_request()` ([TikTokApi/tiktok.py:810-921]()), `sign_url()` ([TikTokApi/tiktok.py:787-808]())
- **X-Bogus Generation**: `generate_x_bogus()` ([TikTokApi/tiktok.py:738-785]())
- **Session Recovery**: `_recover_sessions()` ([TikTokApi/tiktok.py:290-310]()), `_get_valid_session_index()` ([TikTokApi/tiktok.py:239-288]())
- **Entity Factory Methods**: Class attributes `user`, `video`, `hashtag`, `sound`, `trending`, `search`, `comment`, `playlist` ([TikTokApi/tiktok.py:68-75]())

### TikTokPlaywrightSession

File: [TikTokApi/tiktok.py:44-56]()

A dataclass representing a single browser session. Key attributes:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `context` | `BrowserContext` | Playwright browser context (isolated session) |
| `page` | `Page` | Playwright page object for executing JavaScript |
| `proxy` | `str` | Proxy configuration for this session |
| `params` | `dict` | Default query parameters (device_id, browser_language, etc.) |
| `headers` | `dict` | Default HTTP headers |
| `ms_token` | `str` | Authentication token from cookies |
| `is_valid` | `bool` | Session health status |

### Entity Classes

All entity classes follow a consistent pattern:

1. **Initialization**: Can be created from various identifiers (username, ID, URL) or raw data dictionaries
2. **Parent Reference**: Maintain `parent: ClassVar[TikTokApi]` for delegation ([TikTokApi/tiktok.py:97-104]())
3. **Data Access**: Provide `info()` methods for metadata and async generator methods for collections
4. **Composition**: Related entities are accessible as properties (e.g., `Video.author` returns a `User` object)

For detailed documentation on each entity class, see [API Endpoints](#3).

**Sources:** [TikTokApi/tiktok.py:58-108](), [TikTokApi/tiktok.py:44-56](), [TikTokApi/tiktok.py:29-36]()

---

## Dependencies and Requirements

### Core Dependencies

From [setup.py:21-26]():

| Package | Version | Purpose |
|---------|---------|---------|
| **playwright** | >=1.36.0, <2.0 | Browser automation for JavaScript execution and anti-bot evasion |
| **httpx** | >=0.27.0, <1.0 | Async HTTP client (used by supporting libraries) |
| **requests** | >=2.31.0, <3.0 | Sync HTTP client (used by supporting libraries) |
| **proxyproviders** | >=0.2.1, <0.3.0 | Proxy rotation and management |

### Python Version

- **Minimum**: Python 3.9 ([setup.py:38]())
- **Tested**: Python 3.9, 3.10, 3.11, 3.12, 3.13 ([setup.py:32-36]())

### Browser Installation

After installing the package, Playwright browsers must be installed:

```bash
pip install TikTokApi
python -m playwright install
```

This downloads Chromium, Firefox, and WebKit binaries required for browser automation.

**Sources:** [setup.py:21-39](), [README.md:79-82]()

---

## Why Browser Automation?

TikTok implements multiple anti-bot measures that prevent traditional HTTP clients from accessing their API:

1. **JavaScript-Based Request Signing**: The `X-Bogus` parameter must be generated by executing TikTok's client-side JavaScript function `window.byted_acrawler.frontierSign()` ([TikTokApi/tiktok.py:777-779]()). This function is obfuscated and cannot be easily reverse-engineered.

2. **Browser Fingerprinting**: TikTok validates browser characteristics including user agent, screen resolution, timezone, language, and navigator properties ([TikTokApi/tiktok.py:138-181]()).

3. **Cookie-Based Authentication**: The `msToken` cookie is generated through browser interactions and cannot be obtained via standard HTTP requests ([TikTokApi/tiktok.py:400-410]()).

4. **Behavioral Analysis**: TikTok monitors mouse movements, scroll events, and page interactions ([TikTokApi/tiktok.py:382-388]()).

Browser automation with Playwright circumvents these measures by executing requests in a real browser environment that passes all fingerprinting checks. The stealth plugin ([TikTokApi/tiktok.py:354]()) further reduces detection by masking automation signatures.

For more details on the browser automation approach, see [Browser Automation with Playwright](#2.3).

**Sources:** [TikTokApi/tiktok.py:738-785](), [TikTokApi/tiktok.py:138-181](), [TikTokApi/tiktok.py:382-388](), [README.md:102-103]()

---

## Basic Usage Pattern

The recommended usage pattern employs Python's async context manager for automatic resource cleanup:

```python
from TikTokApi import TikTokApi
import asyncio

async def example():
    async with TikTokApi() as api:
        # Create browser sessions
        await api.create_sessions(
            num_sessions=1,
            ms_tokens=["your_ms_token_here"],
            headless=True
        )
        
        # Use entity factory methods
        user = api.user(username="tiktok")
        
        # Iterate over results
        async for video in user.videos(count=30):
            print(video.id)
            print(video.as_dict)  # Raw TikTok API response

asyncio.run(example())
```

**Key Steps:**

1. **Create TikTokApi instance**: Initializes the orchestrator ([TikTokApi/tiktok.py:77-108]())
2. **Create sessions**: Launches Playwright browsers and establishes authenticated sessions ([TikTokApi/tiktok.py:429-610]())
3. **Use entity factory methods**: Create entity objects via `api.user()`, `api.video()`, etc. ([TikTokApi/tiktok.py:68-75]())
4. **Retrieve data**: Call async generator methods or `info()` methods on entities
5. **Cleanup**: Context manager automatically calls `close_sessions()` ([TikTokApi/tiktok.py:612-650]())

For complete examples, see [Installation & Quick Start](#1.1).

**Sources:** [README.md:115-131](), [TikTokApi/tiktok.py:77-108](), [TikTokApi/tiktok.py:429-610]()

---

## Design Philosophy

TikTokApi is designed around three core principles:

### 1. Reliability Through Session Management

The library maintains a pool of browser sessions with automatic health monitoring ([TikTokApi/tiktok.py:239-288]()) and recovery mechanisms ([TikTokApi/tiktok.py:290-310]()). When sessions fail due to network issues or TikTok blocking, the system automatically:

- Marks sessions as invalid ([TikTokApi/tiktok.py:206-237]())
- Retries requests with alternative sessions ([TikTokApi/tiktok.py:869-920]())
- Optionally removes dead sessions from the pool ([TikTokApi/tiktok.py:228-237]())

### 2. Separation of Concerns

Entity classes focus on data access patterns and business logic, while the `TikTokApi` core handles all technical concerns:

- Request signing and authentication
- Session management and recovery
- Proxy configuration and rotation
- Error handling and retries

This separation is enforced through the parent reference pattern where entity methods always delegate to `parent.make_request()`.

### 3. Extensibility Through Factories

Custom session initialization is supported via factory functions:

- **page_factory**: Custom page creation logic ([TikTokApi/tiktok.py:350-355]())
- **browser_context_factory**: Custom browser context creation ([TikTokApi/tiktok.py:338-341]())

This enables advanced use cases like captcha solving, custom authentication flows, and specialized browser configurations. For details, see [Custom Session Factories & Advanced Configuration](#4.4).

**Sources:** [TikTokApi/tiktok.py:239-310](), [TikTokApi/tiktok.py:350-355](), [TikTokApi/tiktok.py:810-921]()

---

## Version and Licensing

- **Current Version**: 7.2.1 ([setup.py:11](), [CITATION.cff:8]())
- **License**: MIT ([setup.py:12]())
- **Repository**: https://github.com/davidteather/tiktok-api ([setup.py:16]())
- **Documentation**: https://davidteather.github.io/TikTok-Api/ (generated via Sphinx, [.sphinx/conf.py:1-46]())
- **DOI**: 10.5281/zenodo.188710490 ([README.md:5]())

**Sources:** [setup.py:8-16](), [CITATION.cff:1-10](), [.sphinx/conf.py:16-19]()

---

# Page: Installation & Quick Start

# Installation & Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package-test.yml](.github/workflows/package-test.yml)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the installation process for the TikTokApi library and provides quick-start examples to verify your setup. It includes standard pip-based installation, Docker deployment, dependency management, and solutions to common installation issues. For detailed information about system architecture and design philosophy, see [System Architecture & Design Philosophy](#1.2). For advanced authentication setup, see [Authentication with msToken](#4.1).

---

## Prerequisites

| Requirement | Version/Details |
|-------------|-----------------|
| Python | 3.9 or higher |
| Operating System | macOS, Linux, Windows (with WSL recommended) |
| Browser Support | Chromium, Firefox, or WebKit (installed via Playwright) |
| Network | Internet connection for TikTok.com access |

**Sources:** [README.md:75](), [.github/workflows/package-test.yml:20]()

---

## Installation Flow

### Installation Pipeline

```mermaid
graph TB
    START["User System"]
    
    PY_CHECK{"Python 3.9+<br/>installed?"}
    PIP_INSTALL["pip install TikTokApi"]
    
    subgraph "Dependency Installation"
        REQUESTS["requests>=2.31.0"]
        PLAYWRIGHT_PKG["playwright>=1.36.0"]
        HTTPX["httpx>=0.27.0"]
        PROXYPROVIDERS["proxyproviders>=0.2.1"]
    end
    
    PLAYWRIGHT_BROWSERS["python -m playwright install"]
    
    subgraph "Browser Downloads"
        CHROMIUM["Chromium Browser"]
        FIREFOX["Firefox Browser"]
        WEBKIT["WebKit Browser"]
    end
    
    VERIFY["Verification:<br/>Import TikTokApi<br/>Create sessions"]
    SUCCESS["Ready to Use"]
    
    START --> PY_CHECK
    PY_CHECK -->|Yes| PIP_INSTALL
    PY_CHECK -->|No| INSTALL_PY["Install Python 3.9+"]
    INSTALL_PY --> PIP_INSTALL
    
    PIP_INSTALL --> REQUESTS
    PIP_INSTALL --> PLAYWRIGHT_PKG
    PIP_INSTALL --> HTTPX
    PIP_INSTALL --> PROXYPROVIDERS
    
    REQUESTS --> PLAYWRIGHT_BROWSERS
    PLAYWRIGHT_PKG --> PLAYWRIGHT_BROWSERS
    HTTPX --> PLAYWRIGHT_BROWSERS
    PROXYPROVIDERS --> PLAYWRIGHT_BROWSERS
    
    PLAYWRIGHT_BROWSERS --> CHROMIUM
    PLAYWRIGHT_BROWSERS --> FIREFOX
    PLAYWRIGHT_BROWSERS --> WEBKIT
    
    CHROMIUM --> VERIFY
    FIREFOX --> VERIFY
    WEBKIT --> VERIFY
    
    VERIFY --> SUCCESS
```

**Sources:** [README.md:79-82](), [requirements.txt:1-4](), [.github/workflows/package-test.yml:28-34]()

---

## Standard Installation

### Step 1: Install the TikTokApi Package

```bash
pip install TikTokApi
```

This command installs the TikTokApi package along with its core dependencies from PyPI. The package manager automatically resolves and installs the following dependencies:

| Dependency | Version Range | Purpose |
|------------|---------------|---------|
| `requests` | >=2.31.0, <3.0 | HTTP library for synchronous requests |
| `playwright` | >=1.36.0, <2.0 | Browser automation framework |
| `httpx` | >=0.27.0, <1.0 | Async HTTP client |
| `proxyproviders` | >=0.2.1, <0.3.0 | Proxy management and rotation |

**Sources:** [requirements.txt:1-4]()

### Step 2: Install Playwright Browsers

```bash
python -m playwright install
```

This command downloads and installs the browser binaries required for Playwright automation. The TikTokApi library requires browser automation to:
- Execute JavaScript for X-Bogus header generation
- Maintain authentication state via `msToken` cookies
- Simulate genuine browser behavior to avoid bot detection

The `playwright install` command downloads Chromium, Firefox, and WebKit browsers to your system. For TikTok scraping, Chromium is the default and recommended browser.

**Sources:** [README.md:79-82](), [.github/workflows/package-test.yml:34]()

---

## Docker Installation

### Docker Setup Process

For containerized deployment, the TikTokApi library provides Docker support using Microsoft's official Playwright Docker image as the base.

```mermaid
graph LR
    PULL["docker pull<br/>mcr.microsoft.com/playwright:focal"]
    BUILD["docker build . -t tiktokapi:latest"]
    RUN["docker run -v TikTokApi<br/>--rm tiktokapi:latest<br/>python3 your_script.py"]
    
    PULL --> BUILD
    BUILD --> RUN
```

### Docker Commands

```bash
# Pull the base Playwright image
docker pull mcr.microsoft.com/playwright:focal

# Build the TikTokApi container
docker build . -t tiktokapi:latest

# Run your script in the container
docker run -v TikTokApi --rm tiktokapi:latest python3 your_script.py
```

**Note:** The script `your_script.py` must be located in the repository root directory for this command to work. The Docker setup automatically installs TikTokApi via pip and includes all necessary browser binaries.

**Sources:** [README.md:88-96]()

---

## Quick Start Example: Trending Videos

### Complete Code Example

```python
from TikTokApi import TikTokApi
import asyncio
import os

ms_token = os.environ.get("ms_token", None)

async def trending_videos():
    async with TikTokApi() as api:
        await api.create_sessions(
            ms_tokens=[ms_token], 
            num_sessions=1, 
            sleep_after=3, 
            browser=os.getenv("TIKTOK_BROWSER", "chromium")
        )
        async for video in api.trending.videos(count=30):
            print(video)
            print(video.as_dict)

if __name__ == "__main__":
    asyncio.run(trending_videos())
```

**Sources:** [README.md:115-131]()

### Code Walkthrough

```mermaid
sequenceDiagram
    participant Script as "User Script"
    participant TikTokApi as "TikTokApi()"
    participant SessionMgr as "Session Manager"
    participant Playwright as "Playwright Browser"
    participant TikTok as "TikTok.com"
    participant Trending as "api.trending"
    
    Script->>TikTokApi: "async with TikTokApi() as api"
    TikTokApi->>TikTokApi: "__aenter__()"
    
    Script->>TikTokApi: "await api.create_sessions()"
    TikTokApi->>SessionMgr: "Initialize session pool"
    SessionMgr->>Playwright: "Launch chromium browser"
    Playwright->>Playwright: "Apply stealth measures"
    Playwright->>TikTok: "Navigate to TikTok.com"
    TikTok-->>Playwright: "Set msToken cookie"
    Playwright-->>SessionMgr: "Session ready"
    SessionMgr-->>TikTokApi: "Sessions created"
    
    Script->>Trending: "async for video in api.trending.videos(count=30)"
    Trending->>TikTokApi: "make_request(trending_endpoint)"
    TikTokApi->>Playwright: "Generate X-Bogus header"
    Playwright-->>TikTokApi: "Signed URL"
    TikTokApi->>TikTok: "Fetch request via browser"
    TikTok-->>TikTokApi: "JSON response with video list"
    TikTokApi->>TikTokApi: "Parse itemList"
    TikTokApi->>Trending: "Video objects"
    Trending-->>Script: "yield Video(data)"
    
    Script->>Script: "print(video.as_dict)"
    
    Script->>TikTokApi: "__aexit__()"
    TikTokApi->>SessionMgr: "close_sessions()"
    SessionMgr->>Playwright: "Close browsers"
```

**Sources:** [README.md:115-131]()

### Component Breakdown

| Line | Component | Purpose |
|------|-----------|---------|
| `from TikTokApi import TikTokApi` | Import statement | Main class import - see [TikTokApi Main Class](#2.1) |
| `async with TikTokApi() as api:` | Context manager | Initializes TikTokApi and ensures proper cleanup on exit |
| `await api.create_sessions()` | Session creation | Creates Playwright browser sessions - see [Session Management](#2.2) |
| `ms_tokens=[ms_token]` | Authentication | Provides msToken cookie for TikTok authentication - see [Authentication with msToken](#4.1) |
| `num_sessions=1` | Pool size | Number of concurrent browser sessions to create |
| `sleep_after=3` | Rate limiting | Seconds to wait after session creation to avoid detection |
| `browser="chromium"` | Browser selection | Browser engine to use (chromium, firefox, or webkit) |
| `api.trending.videos(count=30)` | Data retrieval | AsyncIterator that yields Video objects - see [Trending API](#3.5) |
| `video.as_dict` | Data access | Raw dictionary data from TikTok's API response |

**Sources:** [README.md:115-131]()

---

## Running Examples from Repository

If you've cloned the repository, you can run the example scripts directly using Python's module execution syntax:

```bash
python -m examples.trending_example
```

This approach ensures proper module path resolution from the repository root directory.

**Sources:** [README.md:133-137]()

---

## Installation Verification

### Verification Script

```python
import asyncio
from TikTokApi import TikTokApi

async def verify_installation():
    async with TikTokApi() as api:
        try:
            await api.create_sessions(num_sessions=1, sleep_after=1)
            print("✓ TikTokApi installed correctly")
            print("✓ Playwright browsers available")
            print("✓ Sessions created successfully")
            return True
        except Exception as e:
            print(f"✗ Installation verification failed: {e}")
            return False

if __name__ == "__main__":
    asyncio.run(verify_installation())
```

### Expected Output

Successful installation produces output similar to:
```
✓ TikTokApi installed correctly
✓ Playwright browsers available
✓ Sessions created successfully
```

**Sources:** [README.md:122-131]()

---

## Common Installation Issues

### Issue: Browser Has No Attribute

**Symptom:** Error message indicating that Playwright browser objects are missing expected attributes.

**Cause:** Playwright browsers not installed or installation incomplete.

**Solution:**
```bash
python -m playwright install
```

If the error persists, follow the [playwright-python quickstart guide](https://github.com/microsoft/playwright-python) to diagnose browser installation issues.

**Sources:** [README.md:105]()

### Issue: EmptyResponseException

**Symptom:** `EmptyResponseException` raised when making requests to TikTok.

**Cause:** TikTok's anti-bot systems are blocking your requests. This can occur when:
- No `ms_token` is provided (see [Authentication with msToken](#4.1))
- Requests originate from a flagged IP address
- Insufficient session setup delay

**Solutions:**

1. **Provide an ms_token:**
   ```python
   ms_token = "your_ms_token_from_cookies"
   await api.create_sessions(ms_tokens=[ms_token])
   ```

2. **Use proxy servers** - see [Proxy Configuration](#4.2) for details. Residential proxies typically have higher success rates than datacenter IPs.

3. **Increase sleep_after delay:**
   ```python
   await api.create_sessions(sleep_after=5)  # Wait longer after session creation
   ```

**Sources:** [README.md:102-103]()

### Issue: API Methods Returning Coroutine

**Symptom:** Instead of actual data, methods return `<coroutine object ...>`.

**Cause:** Async methods called without `await` keyword.

**Solution:** All TikTokApi methods are asynchronous and must be awaited:

```python
# Incorrect
videos = api.trending.videos(count=30)

# Correct
async for video in api.trending.videos(count=30):
    print(video)
```

For more details on asynchronous programming patterns, see [Asynchronous Programming Patterns](#4.3).

**Sources:** [README.md:107]()

### Issue: Module Import Errors

**Symptom:** `ModuleNotFoundError` when importing TikTokApi or its dependencies.

**Cause:** Package not installed or Python environment issues.

**Solution:**

1. Verify Python version:
   ```bash
   python --version  # Should be 3.9 or higher
   ```

2. Reinstall package:
   ```bash
   pip uninstall TikTokApi
   pip install TikTokApi
   ```

3. Check dependency installation:
   ```bash
   pip list | grep -E "(TikTokApi|playwright|httpx|requests|proxyproviders)"
   ```

**Sources:** [README.md:75](), [requirements.txt:1-4]()

---

## Dependency Architecture

### Package Dependency Graph

```mermaid
graph TB
    TIKTOKAPI["TikTokApi Package"]
    
    subgraph "HTTP Communication"
        REQUESTS["requests>=2.31.0<br/>Synchronous HTTP"]
        HTTPX["httpx>=0.27.0<br/>Async HTTP Client"]
    end
    
    subgraph "Browser Automation"
        PLAYWRIGHT["playwright>=1.36.0"]
        BROWSERS["Browser Binaries:<br/>Chromium, Firefox, WebKit"]
    end
    
    subgraph "Network Management"
        PROXYPROVIDERS["proxyproviders>=0.2.1<br/>Proxy rotation logic"]
    end
    
    TIKTOKAPI --> REQUESTS
    TIKTOKAPI --> HTTPX
    TIKTOKAPI --> PLAYWRIGHT
    TIKTOKAPI --> PROXYPROVIDERS
    
    PLAYWRIGHT --> BROWSERS
    PROXYPROVIDERS -.->|"Used by"| PLAYWRIGHT
```

**Sources:** [requirements.txt:1-4]()

### Dependency Roles

| Package | Role in TikTokApi | Used By |
|---------|-------------------|---------|
| `playwright` | Browser automation framework for JavaScript execution and cookie management | Session creation, X-Bogus generation, fetch requests |
| `httpx` | Async HTTP client for non-browser requests | Future enhancement for direct API calls |
| `requests` | Synchronous HTTP fallback | Legacy compatibility, simple requests |
| `proxyproviders` | Proxy provider abstraction layer | Session configuration for avoiding IP bans |

**Sources:** [requirements.txt:1-4]()

---

## CI/CD Test Environment

The TikTokApi library is continuously tested across multiple configurations to ensure installation reliability:

### Test Matrix

| Operating System | Python Versions | Browser |
|------------------|-----------------|---------|
| macOS-latest | 3.9, 3.11 | Chromium (via Playwright) |

### CI Installation Steps

The GitHub Actions workflow follows this installation sequence:

```mermaid
graph TB
    CHECKOUT["Checkout Repository"]
    SETUP_PYTHON["Setup Python<br/>versions: 3.9, 3.11"]
    INSTALL_DEPS["pip install --upgrade pip<br/>pip install -r requirements.txt"]
    INSTALL_TEST["pip install pytest<br/>pip install pytest-asyncio"]
    INSTALL_BROWSERS["python -m playwright install"]
    RUN_TESTS["pytest tests"]
    
    CHECKOUT --> SETUP_PYTHON
    SETUP_PYTHON --> INSTALL_DEPS
    INSTALL_DEPS --> INSTALL_TEST
    INSTALL_TEST --> INSTALL_BROWSERS
    INSTALL_BROWSERS --> RUN_TESTS
```

This CI process validates that the installation procedure works correctly on fresh systems. Users encountering installation issues can replicate these exact steps to troubleshoot.

**Sources:** [.github/workflows/package-test.yml:21-39]()

---

## Next Steps

After successful installation:

1. **Obtain msToken** - See [Authentication with msToken](#4.1) for instructions on extracting your `ms_token` from browser cookies
2. **Configure proxies (optional)** - See [Proxy Configuration](#4.2) for avoiding IP-based rate limiting
3. **Explore API entities** - Review [API Endpoints](#3) documentation to understand available data retrieval methods
4. **Study async patterns** - Read [Asynchronous Programming Patterns](#4.3) to effectively use AsyncIterator-based pagination

**Sources:** [README.md:109-141]()

---

# Page: System Architecture & Design Philosophy

# System Architecture & Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TikTokApi/__init__.py](TikTokApi/__init__.py)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains the high-level architecture of TikTok-Api, including the rationale for browser automation, the hub-and-spoke entity pattern, and core design principles. For installation instructions and basic usage, see [Installation & Quick Start](#1.1). For detailed implementation of specific components, refer to [Core Components](#2).

## Why Browser Automation?

TikTok-Api uses Playwright for browser automation rather than traditional HTTP libraries. This architectural decision addresses TikTok's sophisticated anti-bot detection measures:

| Challenge | Solution |
|-----------|----------|
| **X-Bogus Security Headers** | JavaScript execution via `window.byted_acrawler.frontierSign()` generates cryptographic signatures required for valid requests |
| **msToken Authentication** | Browser cookies automatically capture session tokens that cannot be generated externally |
| **Bot Detection Fingerprinting** | Real browser instances provide genuine user agent, navigator properties, and behavioral patterns |
| **Dynamic JavaScript Requirements** | Page content and API endpoints require JavaScript execution to initialize tracking scripts |

The library cannot use standard HTTP libraries (e.g., `requests`, `httpx` alone) because TikTok validates browser-specific JavaScript execution and behavioral signatures. The `window.byted_acrawler` object, which generates X-Bogus signatures, only exists in actual browser contexts after TikTok's tracking scripts initialize.

**Sources:** [TikTokApi/tiktok.py:738-809](), [README.md:7]()

## Core Architectural Patterns

### Hub-and-Spoke Entity Pattern

```mermaid
graph TB
    API["TikTokApi<br/>(Hub/Parent)"]
    
    USER["User"]
    VIDEO["Video"]
    HASHTAG["Hashtag"]
    SOUND["Sound"]
    TRENDING["Trending"]
    SEARCH["Search"]
    COMMENT["Comment"]
    PLAYLIST["Playlist"]
    
    API -->|"parent reference<br/>ClassVar"| USER
    API -->|"parent reference<br/>ClassVar"| VIDEO
    API -->|"parent reference<br/>ClassVar"| HASHTAG
    API -->|"parent reference<br/>ClassVar"| SOUND
    API -->|"parent reference<br/>ClassVar"| TRENDING
    API -->|"parent reference<br/>ClassVar"| SEARCH
    API -->|"parent reference<br/>ClassVar"| COMMENT
    API -->|"parent reference<br/>ClassVar"| PLAYLIST
    
    USER -.->|"delegates to<br/>make_request()"| API
    VIDEO -.->|"delegates to<br/>make_request()"| API
    HASHTAG -.->|"delegates to<br/>make_request()"| API
    SOUND -.->|"delegates to<br/>make_request()"| API
    TRENDING -.->|"delegates to<br/>make_request()"| API
    SEARCH -.->|"delegates to<br/>make_request()"| API
    COMMENT -.->|"delegates to<br/>make_request()"| API
    PLAYLIST -.->|"delegates to<br/>make_request()"| API
```

**Entity Factory Pattern**

All API entity classes are instantiated through factory methods on the `TikTokApi` class. During initialization, each entity class receives a reference to its parent `TikTokApi` instance:

```python
# From TikTokApi.__init__()
User.parent = self      # Line 97
Video.parent = self     # Line 98
Sound.parent = self     # Line 99
# ... etc
```

Entity classes define class attributes that reference their constructors ([TikTokApi/tiktok.py:68-75]()):

```python
user = User
video = Video
sound = Sound
# ...
```

This enables the factory pattern where users call `api.user(username='example')` rather than directly instantiating `User(parent=api, username='example')`. All entity methods that require API calls delegate back to `parent.make_request()`, ensuring centralized:

- Session management and selection
- Authentication (msToken injection)
- Security header generation (X-Bogus signing)
- Error handling and retry logic
- Resource lifecycle management

**Sources:** [TikTokApi/tiktok.py:68-105](), [TikTokApi/tiktok.py:810-921]()

### Session Pool Architecture

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: "TikTokApi() instantiated"
    
    Uninitialized --> Creating: "create_sessions() called"
    
    state Creating {
        [*] --> LaunchPlaywright: "async_playwright().start()"
        LaunchPlaywright --> LaunchBrowser: "browser.launch()"
        LaunchBrowser --> ConcurrentCreation: "asyncio.gather()"
        
        state ConcurrentCreation {
            [*] --> NewContext: "browser.new_context(proxy)"
            NewContext --> NewPage: "context.new_page()"
            NewPage --> Stealth: "stealth_async(page)"
            Stealth --> Navigate: "page.goto(url)"
            Navigate --> SimulateUser: "mouse.move() events"
            SimulateUser --> ExtractToken: "get msToken from cookies"
            ExtractToken --> SetParams: "__set_session_params()"
            SetParams --> [*]
        }
    }
    
    Creating --> Active: "sessions list populated"
    
    state Active {
        [*] --> Idle: "is_valid = True"
        Idle --> Selected: "_get_valid_session_index()"
        Selected --> InUse: "make_request() executing"
        InUse --> Idle: "request complete"
        
        InUse --> Failed: "PlaywrightError"
        Idle --> Failed: "validation check fails"
    }
    
    state Failed {
        [*] --> MarkInvalid: "is_valid = False"
        MarkInvalid --> Cleanup: "close page/context"
        Cleanup --> CheckAutoCleanup{auto_cleanup_dead_sessions?}
        CheckAutoCleanup --> RemoveFromPool: "True"
        CheckAutoCleanup --> KeepMarked: "False"
    }
    
    Failed --> Recovery: "_recover_sessions()"
    Recovery --> Creating: "if recovery enabled"
    
    Active --> Closing: "close_sessions() called"
    Closing --> [*]
```

**Session Lifecycle Management**

The `TikTokApi` class maintains a pool of `TikTokPlaywrightSession` objects ([TikTokApi/tiktok.py:44-56]()):

```python
@dataclasses.dataclass
class TikTokPlaywrightSession:
    context: Any           # Playwright BrowserContext
    page: Any              # Playwright Page
    proxy: str = None
    params: dict = None    # Browser fingerprint params
    headers: dict = None   # Request headers
    ms_token: str = None   # Authentication token
    base_url: str = "https://www.tiktok.com"
    is_valid: bool = True
```

Sessions progress through distinct lifecycle states:

1. **Creation** ([TikTokApi/tiktok.py:312-428]()): Concurrent session initialization via `asyncio.gather()`, applying stealth measures, simulating user behavior, and extracting authentication tokens
2. **Active/Idle** ([TikTokApi/tiktok.py:239-288]()): Available sessions selected randomly or by index for request execution
3. **Failed** ([TikTokApi/tiktok.py:206-237]()): Sessions marked invalid on errors, with automatic cleanup if `_auto_cleanup_dead_sessions` is enabled
4. **Recovery** ([TikTokApi/tiktok.py:290-310]()): Dead sessions removed from pool; users must call `create_sessions()` again for replacement

**Sources:** [TikTokApi/tiktok.py:44-56](), [TikTokApi/tiktok.py:183-310](), [TikTokApi/tiktok.py:312-428](), [TikTokApi/tiktok.py:429-610]()

### Request Execution Pipeline

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Entity as "API Entity<br/>(e.g., User, Video)"
    participant API as "TikTokApi.make_request()"
    participant Session as "_get_valid_session_index()"
    participant Sign as "sign_url() / generate_x_bogus()"
    participant Fetch as "run_fetch_script()"
    participant Page as "Playwright Page"
    participant TikTok as "TikTok.com"
    
    User->>Entity: "user.videos(count=30)"
    Entity->>API: "parent.make_request(url, params)"
    
    API->>Session: "Get valid session"
    Session-->>API: "(index, TikTokPlaywrightSession)"
    
    API->>API: "Merge session.params with params"
    API->>API: "Inject msToken into params"
    API->>API: "urlencode(params)"
    
    API->>Sign: "sign_url(encoded_url)"
    Sign->>Page: "wait_for_function('window.byted_acrawler')"
    Sign->>Page: "evaluate('window.byted_acrawler.frontierSign(url)')"
    Page-->>Sign: "{'X-Bogus': 'crypto_signature'}"
    Sign->>Sign: "Append X-Bogus to URL"
    Sign-->>API: "signed_url"
    
    API->>Fetch: "run_fetch_script(signed_url, headers)"
    Fetch->>Page: "evaluate(fetch_script)"
    Page->>TikTok: "JavaScript fetch() request"
    TikTok-->>Page: "JSON response"
    Page-->>Fetch: "response text"
    Fetch-->>API: "response text"
    
    API->>API: "json.loads(response)"
    API->>API: "Parse data['itemList']"
    
    loop "For each item in itemList"
        API->>API: "parent.video(data=item)"
        API-->>Entity: "Video object"
        Entity-->>User: "yield Video"
    end
    
    alt "hasMore && cursor"
        Entity->>API: "make_request(cursor=next_cursor)"
    end
```

**Critical Request Pipeline Steps**

1. **Session Selection** ([TikTokApi/tiktok.py:239-288]()): `_get_valid_session_index()` retrieves a healthy session, with automatic recovery on failure
2. **Parameter Merging** ([TikTokApi/tiktok.py:842-863]()): Session fingerprint params, headers, and msToken injected into request
3. **URL Signing** ([TikTokApi/tiktok.py:787-808]()): `sign_url()` calls `generate_x_bogus()` to execute browser JavaScript for cryptographic signature
4. **Fetch Execution** ([TikTokApi/tiktok.py:710-736]()): JavaScript `fetch()` function executed inside browser context to avoid CORS and certificate pinning
5. **Error Handling** ([TikTokApi/tiktok.py:869-920]()): Retry logic with exponential backoff, session invalidation on `PlaywrightError`, automatic session recovery

**Sources:** [TikTokApi/tiktok.py:810-921](), [TikTokApi/tiktok.py:738-785](), [TikTokApi/tiktok.py:710-736]()

## Technology Stack

```mermaid
graph TB
    subgraph "Core Dependencies"
        PLAYWRIGHT["playwright>=1.36.0<br/>Browser automation"]
        HTTPX["httpx>=0.27.0<br/>Async HTTP client"]
        REQUESTS["requests>=2.31.0<br/>Sync HTTP fallback"]
        PROXYPROVIDERS["proxyproviders>=0.2.1<br/>Proxy rotation"]
    end
    
    subgraph "Standard Library"
        ASYNCIO["asyncio<br/>Async/await runtime"]
        DATACLASSES["dataclasses<br/>Session objects"]
        JSON["json<br/>Response parsing"]
        URLLIB["urllib.parse<br/>URL encoding"]
    end
    
    subgraph "Browser Engines"
        CHROMIUM["Chromium<br/>(default)"]
        FIREFOX["Firefox"]
        WEBKIT["WebKit"]
    end
    
    PLAYWRIGHT --> CHROMIUM
    PLAYWRIGHT --> FIREFOX
    PLAYWRIGHT --> WEBKIT
    
    PROXYPROVIDERS -.->|"Optional"| PLAYWRIGHT
```

**Dependency Rationale**

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `playwright` | `>=1.36.0,<2.0` | Browser automation for JavaScript execution, cookie management, and stealth measures |
| `httpx` | `>=0.27.0,<1.0` | Async HTTP client (though primary requests go through Playwright) |
| `requests` | `>=2.31.0,<3.0` | Synchronous HTTP fallback for non-browser operations |
| `proxyproviders` | `>=0.2.1,<0.3.0` | Smart proxy rotation with algorithms (RoundRobin, Random, First) |

The library requires Python 3.9+ ([setup.py:38]()) to leverage modern async/await syntax and type hints.

**Sources:** [setup.py:21-26](), [setup.py:38](), [TikTokApi/tiktok.py:11-24]()

## Design Principles

### 1. Async-First Architecture

All I/O operations use `async/await` to enable concurrent request handling:

- `create_sessions()` uses `asyncio.gather()` for parallel session creation ([TikTokApi/tiktok.py:544-610]())
- Entity methods return `AsyncIterator` for pagination ([page #3](#3))
- Context manager protocol (`async with TikTokApi()`) ensures proper cleanup ([TikTokApi/tiktok.py:1015-1023]())

### 2. Centralized Resource Management

The `TikTokApi` class owns all browser resources:

- Single `Playwright` instance ([TikTokApi/tiktok.py:107]())
- Single `Browser` instance ([TikTokApi/tiktok.py:106]())
- Session pool stored in `self.sessions` list ([TikTokApi/tiktok.py:85]())
- Cleanup tracking via `_cleanup_called` flag ([TikTokApi/tiktok.py:88]())

### 3. Fail-Safe with Automatic Recovery

```mermaid
graph LR
    Request["Request Execution"]
    ValidateSession["Validate Session"]
    Execute["Execute Request"]
    Success["Return Data"]
    Error["PlaywrightError"]
    MarkInvalid["Mark Session Invalid"]
    GetNewSession["Get Valid Session"]
    Retry["Retry Request"]
    FinalError["Raise Exception"]
    
    Request --> ValidateSession
    ValidateSession -->|"Valid"| Execute
    ValidateSession -->|"Invalid"| GetNewSession
    Execute --> Success
    Execute --> Error
    Error --> MarkInvalid
    MarkInvalid --> GetNewSession
    GetNewSession -->|"Retry < 3"| Retry
    GetNewSession -->|"Retry >= 3"| FinalError
    Retry --> Execute
```

Session validation occurs at multiple checkpoints:

- Before request execution ([TikTokApi/tiktok.py:239-288]())
- On `PlaywrightError` during operations ([TikTokApi/tiktok.py:902-920]())
- Explicit health checks via `health_check()` method ([TikTokApi/tiktok.py:980-1013]())

Invalid sessions trigger automatic cleanup when `_auto_cleanup_dead_sessions = True` ([TikTokApi/tiktok.py:89](), [TikTokApi/tiktok.py:228-237]()).

### 4. Browser Fingerprint Authenticity

Each session generates realistic browser fingerprints ([TikTokApi/tiktok.py:138-181]()):

- User agent from actual browser
- Navigator language, platform, timezone
- Randomized device ID, screen dimensions, history length
- Parameters match TikTok's expected format (`aid=1988`, `app_name=tiktok_web`, etc.)

### 5. Stealth and Anti-Detection

Sessions apply multiple anti-detection measures:

- `stealth_async()` patches browser automation indicators ([TikTokApi/tiktok.py:354]())
- Mouse movement simulation ([TikTokApi/tiktok.py:383-388]())
- Network idle waiting to allow tracking scripts to initialize ([TikTokApi/tiktok.py:387]())
- Optional resource suppression to reduce load footprint ([TikTokApi/tiktok.py:369-377]())

**Sources:** [TikTokApi/tiktok.py:85-105](), [TikTokApi/tiktok.py:138-181](), [TikTokApi/tiktok.py:239-310](), [TikTokApi/tiktok.py:369-388]()

## System Layers

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        APP["User Application Code"]
    end
    
    subgraph "Layer 2: API Entities"
        USER_ENT["User"]
        VIDEO_ENT["Video"]
        HASHTAG_ENT["Hashtag"]
        SOUND_ENT["Sound"]
        TRENDING_ENT["Trending"]
        SEARCH_ENT["Search"]
        COMMENT_ENT["Comment"]
        PLAYLIST_ENT["Playlist"]
    end
    
    subgraph "Layer 3: Core Orchestration"
        TIKTOKAPI["TikTokApi"]
    end
    
    subgraph "Layer 4: Browser Automation"
        SESSION_MGR["Session Management"]
        PLAYWRIGHT_LIB["Playwright"]
        SIGNING["X-Bogus Signing"]
        FETCH["Fetch Execution"]
    end
    
    subgraph "Layer 5: Browser Instances"
        BROWSER["Browser Process"]
        CONTEXTS["BrowserContext Pool"]
        PAGES["Page Instances"]
    end
    
    subgraph "Layer 6: External Services"
        PROXY["Proxy Providers"]
        TIKTOK["TikTok.com"]
    end
    
    APP --> USER_ENT
    APP --> VIDEO_ENT
    APP --> HASHTAG_ENT
    APP --> SOUND_ENT
    APP --> TRENDING_ENT
    APP --> SEARCH_ENT
    
    USER_ENT --> TIKTOKAPI
    VIDEO_ENT --> TIKTOKAPI
    HASHTAG_ENT --> TIKTOKAPI
    SOUND_ENT --> TIKTOKAPI
    TRENDING_ENT --> TIKTOKAPI
    SEARCH_ENT --> TIKTOKAPI
    COMMENT_ENT --> TIKTOKAPI
    PLAYLIST_ENT --> TIKTOKAPI
    
    TIKTOKAPI --> SESSION_MGR
    TIKTOKAPI --> SIGNING
    TIKTOKAPI --> FETCH
    
    SESSION_MGR --> PLAYWRIGHT_LIB
    SIGNING --> PLAYWRIGHT_LIB
    FETCH --> PLAYWRIGHT_LIB
    
    PLAYWRIGHT_LIB --> BROWSER
    BROWSER --> CONTEXTS
    CONTEXTS --> PAGES
    
    PAGES --> PROXY
    PAGES --> TIKTOK
    PROXY --> TIKTOK
```

**Layer Responsibilities**

| Layer | Components | Responsibilities |
|-------|------------|------------------|
| **1. User Interface** | User application code | Imports `TikTokApi`, calls entity methods, processes results |
| **2. API Entities** | `User`, `Video`, `Hashtag`, `Sound`, etc. | High-level interfaces, data parsing, pagination logic, object composition |
| **3. Core Orchestration** | `TikTokApi` class | Session selection, parameter merging, authentication, retry logic, error handling |
| **4. Browser Automation** | Session management, signing, fetch | Playwright interaction, JavaScript execution, security header generation |
| **5. Browser Instances** | Browser, contexts, pages | Actual browser processes managed by Playwright |
| **6. External Services** | Proxies, TikTok.com | Network traffic routing and API responses |

**Sources:** [TikTokApi/tiktok.py:58-105](), [TikTokApi/tiktok.py:429-610](), [TikTokApi/tiktok.py:810-921]()

## Configuration and Extensibility

The architecture supports extensive customization:

**Session Configuration** ([TikTokApi/tiktok.py:429-503]()):

| Parameter | Purpose |
|-----------|---------|
| `num_sessions` | Pool size for concurrent requests |
| `ms_tokens` | Pre-extracted authentication tokens |
| `proxy_provider` | Smart proxy rotation via `proxyproviders` library |
| `browser` | Engine selection: `chromium` (default), `firefox`, `webkit` |
| `headless` | Visibility mode for debugging |
| `context_options` | Playwright context settings (viewport, locale, etc.) |
| `suppress_resource_load_types` | Performance optimization by blocking resources |

**Advanced Customization** ([TikTokApi/tiktok.py:478-502]()):

- `page_factory`: Custom function for page instantiation (e.g., login automation)
- `browser_context_factory`: Custom browser/context creation (e.g., persistent sessions)
- `enable_session_recovery`: Toggle automatic recovery on failures
- `allow_partial_sessions`: Succeed if minimum sessions created

**Sources:** [TikTokApi/tiktok.py:429-503](), [TikTokApi/tiktok.py:312-326]()

## Resource Management and Cleanup

```mermaid
graph TB
    START["TikTokApi Instance Created"]
    SESSIONS_OPEN["create_sessions() called"]
    ACTIVE["Sessions Active"]
    CLEANUP["close_sessions() called"]
    CLOSED["Resources Released"]
    DESTRUCTOR["__del__() warning if not cleaned"]
    
    START --> SESSIONS_OPEN
    SESSIONS_OPEN --> ACTIVE
    
    ACTIVE -->|"async with exit"| CLEANUP
    ACTIVE -->|"explicit call"| CLEANUP
    ACTIVE -->|"forgot to cleanup"| DESTRUCTOR
    
    CLEANUP --> CLOSED
    
    CLEANUP -.->|"For each session"| CLOSE_PAGE["page.close()"]
    CLEANUP -.->|"For each session"| CLOSE_CONTEXT["context.close()"]
    CLEANUP -.-> CLOSE_BROWSER["browser.close()"]
    CLEANUP -.-> STOP_PLAYWRIGHT["playwright.stop()"]
    
    CLOSE_PAGE --> SESSIONS_CLEARED["sessions.clear()"]
    CLOSE_CONTEXT --> SESSIONS_CLEARED
    CLOSE_BROWSER --> SESSIONS_CLEARED
    STOP_PLAYWRIGHT --> SESSIONS_CLEARED
    SESSIONS_CLEARED --> SET_FLAG["_cleanup_called = True"]
    SET_FLAG --> CLOSED
```

**Proper Cleanup Pattern**

```python
# Recommended: Context manager
async with TikTokApi() as api:
    await api.create_sessions(num_sessions=5)
    # Use API
# Automatic cleanup on exit

# Alternative: Explicit cleanup
api = TikTokApi()
await api.create_sessions(num_sessions=5)
# Use API
await api.close_sessions()  # Must call explicitly
```

The `__del__()` destructor logs warnings if cleanup wasn't called ([TikTokApi/tiktok.py:120-136]()), helping detect resource leaks during development. However, users should always use the context manager or call `close_sessions()` explicitly in async contexts.

**Health Monitoring**

The `get_resource_stats()` and `health_check()` methods ([TikTokApi/tiktok.py:957-1013]()) provide runtime visibility:

```python
stats = api.get_resource_stats()
# Returns: {
#   'total_sessions': 5,
#   'valid_sessions': 4,
#   'invalid_sessions': 1,
#   'has_browser': True,
#   'auto_cleanup_enabled': True,
#   'recovery_enabled': True
# }

health = await api.health_check()
# Actively validates all sessions
```

**Sources:** [TikTokApi/tiktok.py:120-136](), [TikTokApi/tiktok.py:612-650](), [TikTokApi/tiktok.py:957-1013](), [TikTokApi/tiktok.py:1015-1023]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



This document provides an overview of the fundamental systems that power the TikTokApi library. It covers the primary architectural components, their interactions, and the critical code structures that enable browser-based TikTok data retrieval. This page focuses on the core orchestration layer rather than specific API endpoints (covered in [API Endpoints](#3)) or advanced configuration options (covered in [Advanced Usage](#4)).

The core components include the main `TikTokApi` class, the session management system built on Playwright browser automation, the request execution pipeline with anti-bot circumvention, and the error handling infrastructure.

---

## System Overview

The TikTokApi library is built around a hub-and-spoke architecture where a central `TikTokApi` class orchestrates all operations through a pool of browser sessions. The system maintains multiple Playwright browser sessions to distribute load, enable concurrent requests, and provide fault tolerance through automatic recovery.

### Core Component Architecture

```mermaid
graph TB
    subgraph "TikTokApi Class [TikTokApi/tiktok.py:58-1024]"
        INIT["__init__()<br/>[lines 77-107]"]
        CREATE["create_sessions()<br/>[lines 429-610]"]
        MAKE_REQ["make_request()<br/>[lines 810-920]"]
        SIGN["sign_url()<br/>[lines 787-808]"]
        XBOGUS["generate_x_bogus()<br/>[lines 738-785]"]
        RUN_FETCH["run_fetch_script()<br/>[lines 710-736]"]
        CLOSE["close_sessions()<br/>[lines 612-650]"]
    end
    
    subgraph "Session Pool [TikTokApi/tiktok.py:85]"
        POOL["sessions: list[TikTokPlaywrightSession]"]
        SESSION1["TikTokPlaywrightSession<br/>[lines 44-55]"]
        SESSION2["TikTokPlaywrightSession"]
        SESSION3["TikTokPlaywrightSession"]
    end
    
    subgraph "Session Management"
        GET_VALID["_get_valid_session_index()<br/>[lines 239-288]"]
        IS_VALID["_is_session_valid()<br/>[lines 183-204]"]
        MARK_INVALID["_mark_session_invalid()<br/>[lines 206-237]"]
        RECOVER["_recover_sessions()<br/>[lines 290-310]"]
    end
    
    subgraph "Playwright Integration"
        PW["playwright: Playwright<br/>[line 107]"]
        BROWSER["browser: Browser<br/>[line 106]"]
        CONTEXT["BrowserContext<br/>[session.context]"]
        PAGE["Page<br/>[session.page]"]
    end
    
    INIT --> CREATE
    CREATE --> SESSION1
    CREATE --> SESSION2
    CREATE --> SESSION3
    SESSION1 --> POOL
    SESSION2 --> POOL
    SESSION3 --> POOL
    
    MAKE_REQ --> GET_VALID
    GET_VALID --> IS_VALID
    GET_VALID --> RECOVER
    IS_VALID --> MARK_INVALID
    RECOVER --> CREATE
    
    MAKE_REQ --> SIGN
    SIGN --> XBOGUS
    XBOGUS --> PAGE
    MAKE_REQ --> RUN_FETCH
    RUN_FETCH --> PAGE
    
    CREATE --> PW
    PW --> BROWSER
    BROWSER --> CONTEXT
    CONTEXT --> PAGE
    PAGE --> SESSION1
    
    CLOSE --> POOL
    CLOSE --> BROWSER
    CLOSE --> PW
```

**Sources:** [TikTokApi/tiktok.py:44-1024]()

---

## TikTokApi Main Class

The `TikTokApi` class serves as the central orchestrator for all TikTok data retrieval operations. It manages the lifecycle of browser sessions, handles authentication, coordinates request execution, and provides factory methods for creating API entity objects.

### Key Responsibilities

| Responsibility | Methods | Line References |
|---------------|---------|-----------------|
| Initialization | `__init__()` | [TikTokApi/tiktok.py:77-107]() |
| Session Creation | `create_sessions()`, `__create_session()` | [TikTokApi/tiktok.py:429-610](), [312-427]() |
| Request Execution | `make_request()`, `run_fetch_script()` | [TikTokApi/tiktok.py:810-920](), [710-736]() |
| URL Signing | `sign_url()`, `generate_x_bogus()` | [TikTokApi/tiktok.py:787-808](), [738-785]() |
| Session Management | `_get_valid_session_index()`, `_is_session_valid()` | [TikTokApi/tiktok.py:239-288](), [183-204]() |
| Cleanup | `close_sessions()`, `stop_playwright()` | [TikTokApi/tiktok.py:612-650](), [922-940]() |

### Entity Factory Pattern

The `TikTokApi` class uses a factory pattern to create API entity instances. All entity classes are assigned as class attributes, and each entity maintains a reference to its parent `TikTokApi` instance:

```mermaid
graph LR
    API["TikTokApi instance"]
    
    subgraph "Class Attributes [lines 68-75]"
        USER_CLS["User class"]
        VIDEO_CLS["Video class"]
        HASHTAG_CLS["Hashtag class"]
        SOUND_CLS["Sound class"]
        TRENDING_CLS["Trending class"]
        SEARCH_CLS["Search class"]
        COMMENT_CLS["Comment class"]
        PLAYLIST_CLS["Playlist class"]
    end
    
    subgraph "Parent Assignment [lines 97-104]"
        PARENT_ASSIGN["User.parent = self<br/>Video.parent = self<br/>...all entities"]
    end
    
    USER_CLS --> API
    VIDEO_CLS --> API
    HASHTAG_CLS --> API
    SOUND_CLS --> API
    TRENDING_CLS --> API
    SEARCH_CLS --> API
    COMMENT_CLS --> API
    PLAYLIST_CLS --> API
    
    API --> PARENT_ASSIGN
    PARENT_ASSIGN --> USER_CLS
    PARENT_ASSIGN --> VIDEO_CLS
    PARENT_ASSIGN --> HASHTAG_CLS
```

This pattern enables entity instances to delegate all HTTP operations back to the parent `TikTokApi` instance, ensuring centralized session management and authentication.

**Sources:** [TikTokApi/tiktok.py:68-107]()

---

## Session Management & Lifecycle

Session management is the most complex component of the TikTokApi system. The library maintains a pool of `TikTokPlaywrightSession` objects, each representing an independent browser context with its own cookies, authentication tokens, and state.

### TikTokPlaywrightSession Dataclass

```mermaid
classDiagram
    class TikTokPlaywrightSession {
        +BrowserContext context
        +Page page
        +str proxy
        +dict params
        +dict headers
        +str ms_token
        +str base_url
        +bool is_valid
    }
    
    class TikTokApi {
        +list sessions
        +Browser browser
        +Playwright playwright
        +create_sessions()
        +_get_valid_session_index()
        +_is_session_valid()
        +_mark_session_invalid()
        +_recover_sessions()
    }
    
    TikTokApi "1" --> "*" TikTokPlaywrightSession : manages
```

The `TikTokPlaywrightSession` dataclass [TikTokApi/tiktok.py:44-55]() encapsulates all state for a single browser session:

- **context**: The Playwright `BrowserContext` instance
- **page**: The Playwright `Page` instance within the context
- **proxy**: Proxy configuration for this session
- **params**: Session-specific URL parameters (device_id, language, etc.)
- **headers**: Session-specific HTTP headers
- **ms_token**: Critical authentication token from TikTok cookies
- **base_url**: Starting URL for the session (default: "https://www.tiktok.com")
- **is_valid**: Boolean flag tracking whether the session is still operational

**Sources:** [TikTokApi/tiktok.py:44-55]()

### Session Creation Process

The `create_sessions()` method [TikTokApi/tiktok.py:429-610]() orchestrates the initialization of multiple browser sessions concurrently:

```mermaid
sequenceDiagram
    participant User
    participant API as "TikTokApi"
    participant PW as "async_playwright()"
    participant Browser as "Browser"
    participant Create as "__create_session()"
    participant Session as "TikTokPlaywrightSession"
    
    User->>API: "await api.create_sessions(num_sessions=5)"
    API->>API: "Check for proxy conflicts [lines 508-512]"
    API->>PW: "async_playwright().start() [line 514]"
    PW-->>API: "Playwright instance"
    API->>Browser: "playwright.chromium.launch() [lines 521-526]"
    Browser-->>API: "Browser instance"
    
    loop "Concurrent creation [lines 544-610]"
        API->>Create: "asyncio.gather(__create_session()...)"
        Create->>Browser: "browser.new_context(proxy) [line 341]"
        Browser-->>Create: "BrowserContext"
        Create->>Create: "context.add_cookies() [line 348]"
        Create->>Create: "stealth_async(page) [line 354]"
        Create->>Create: "page.goto(url) [line 355]"
        Create->>Create: "Simulate mouse movements [lines 383-388]"
        Create->>Create: "Extract msToken [lines 404-406]"
        Create->>API: "__set_session_params() [line 412]"
        Create-->>Session: "TikTokPlaywrightSession created"
        Session-->>API: "Appended to sessions list [line 411]"
    end
    
    API-->>User: "Sessions created"
```

Key steps in session creation [TikTokApi/tiktok.py:312-427]():

1. **Proxy configuration**: Apply proxy from `proxy_provider` or `proxies` parameter [lines 334-336]()
2. **Cookie injection**: Add `msToken` and other cookies if provided [lines 342-348]()
3. **Stealth measures**: Apply anti-detection techniques [line 354]()
4. **Page navigation**: Load TikTok URL [line 355]()
5. **User simulation**: Perform random mouse movements [lines 383-388]()
6. **Token extraction**: Retrieve `msToken` from cookies [lines 404-406]()
7. **Parameter generation**: Set device-specific parameters [line 412]()

**Sources:** [TikTokApi/tiktok.py:312-610]()

### Session Validation and Recovery

The session management system includes automatic validation and recovery mechanisms to handle session failures gracefully.

#### Validation Flow

```mermaid
stateDiagram-v2
    [*] --> CheckCache: "_get_valid_session_index() called"
    
    CheckCache --> CheckSpecific: "session_index specified"
    CheckCache --> CheckAny: "no session_index"
    
    CheckSpecific --> ValidateOne: "Get sessions[i]"
    ValidateOne --> IsValid: "_is_session_valid()"
    
    CheckAny --> ValidateAll: "Loop through sessions"
    ValidateAll --> IsValid
    
    IsValid --> QuickCheck: "Check is_valid flag [line 193]"
    QuickCheck --> PageURL: "Access page.url [line 199]"
    PageURL --> Valid: "No exception"
    PageURL --> Invalid: "PlaywrightError"
    
    Valid --> Return: "Return (index, session)"
    
    Invalid --> MarkInvalid: "Set is_valid = False [line 203]"
    MarkInvalid --> CheckRecovery: "More attempts?"
    
    CheckRecovery --> Recover: "Yes, attempt < max_attempts"
    CheckRecovery --> Fail: "No, raise Exception"
    
    Recover --> RecoverSessions: "_recover_sessions() [line 281]"
    RecoverSessions --> RemoveDead: "Filter out invalid [lines 300-302]"
    RemoveDead --> CheckCache: "Retry"
    
    Return --> [*]
    Fail --> [*]
```

The `_is_session_valid()` method [TikTokApi/tiktok.py:183-204]() performs lightweight validation:
- Checks the `is_valid` flag [line 193]()
- Attempts to access `session.page.url` [line 199]()
- Catches `PlaywrightError` exceptions indicating dead sessions [line 201]()

The `_mark_session_invalid()` method [TikTokApi/tiktok.py:206-237]() handles cleanup:
- Sets `is_valid = False` [line 213]()
- Closes page and context gracefully [lines 217-226]()
- Removes from pool if `_auto_cleanup_dead_sessions` is enabled [lines 230-237]()

**Sources:** [TikTokApi/tiktok.py:183-288]()

### Session Recovery

The `_recover_sessions()` method [TikTokApi/tiktok.py:290-310]() attempts to restore a healthy session pool:

1. Acquires `_session_creation_lock` to prevent concurrent recovery [line 295]()
2. Filters out invalid sessions [lines 300-302]()
3. Logs removal count [lines 305-306]()
4. Does not automatically create new sessions (users must call `create_sessions()` again)

**Sources:** [TikTokApi/tiktok.py:290-310]()

---

## Request Pipeline & X-Bogus Signing

Every request to TikTok follows a sophisticated pipeline that handles authentication, anti-bot measures, and error recovery. The core of this system is the `make_request()` method.

### Request Execution Flow

```mermaid
sequenceDiagram
    participant Entity as "API Entity"
    participant API as "TikTokApi"
    participant Session as "Session Manager"
    participant Sign as "sign_url()"
    participant Bogus as "generate_x_bogus()"
    participant Fetch as "run_fetch_script()"
    participant Page as "Playwright Page"
    participant TikTok as "TikTok.com"
    
    Entity->>API: "make_request(url, params)"
    API->>Session: "_get_valid_session_index() [line 837]"
    Session-->>API: "(i, session)"
    
    API->>API: "Merge session.params [lines 842-843]"
    API->>API: "Merge session.headers [lines 845-848]"
    API->>API: "Get msToken [lines 851-863]"
    API->>API: "urlencode(params) [line 865]"
    
    API->>Sign: "sign_url(encoded_params, i)"
    Sign->>Bogus: "generate_x_bogus(url, i) [line 798]"
    Bogus->>Page: "Wait for window.byted_acrawler [lines 752-754]"
    Page-->>Bogus: "Ready"
    Bogus->>Page: "byted_acrawler.frontierSign(url) [lines 777-779]"
    Page-->>Bogus: "{X-Bogus: value}"
    Bogus-->>Sign: "X-Bogus value"
    Sign->>Sign: "Append X-Bogus to URL [lines 802-806]"
    Sign-->>API: "signed_url"
    
    API->>Fetch: "run_fetch_script(signed_url, headers, i)"
    Fetch->>Fetch: "generate_js_fetch() [lines 652-664]"
    Fetch->>Page: "page.evaluate(js_script) [line 730]"
    Page->>TikTok: "JavaScript fetch(url, headers)"
    TikTok-->>Page: "JSON response"
    Page-->>Fetch: "result string"
    Fetch-->>API: "result"
    
    API->>API: "json.loads(result) [line 886]"
    API->>API: "Check status_code [line 887]"
    API-->>Entity: "data dict"
```

**Sources:** [TikTokApi/tiktok.py:810-920](), [738-808](), [710-736]()

### URL Signing with X-Bogus

TikTok requires an `X-Bogus` parameter on all API requests to prevent bot access. This parameter is generated by executing JavaScript in the browser context using TikTok's own anti-bot library (`window.byted_acrawler`).

#### X-Bogus Generation Process

The `generate_x_bogus()` method [TikTokApi/tiktok.py:738-785]() implements this critical security measure:

1. **Wait for library load**: Polls for `window.byted_acrawler` [lines 752-754]()
2. **Retry on timeout**: Navigates to alternate TikTok URLs if library fails to load [lines 762-769]()
3. **Execute signing**: Calls `window.byted_acrawler.frontierSign(url)` [lines 777-779]()
4. **Handle errors**: Marks session invalid on `PlaywrightError` [lines 770-774](), [781-785]()

The `sign_url()` method [TikTokApi/tiktok.py:787-808]() then appends the X-Bogus value to the URL:

```python
# Simplified logic from lines 798-806
x_bogus = (await self.generate_x_bogus(url, session_index=i)).get("X-Bogus")
if "?" in url:
    url += "&"
else:
    url += "?"
url += f"X-Bogus={x_bogus}"
```

**Sources:** [TikTokApi/tiktok.py:738-808]()

### JavaScript Fetch Execution

The `run_fetch_script()` method [TikTokApi/tiktok.py:710-736]() executes HTTP requests using JavaScript's `fetch()` API within the browser context. This is necessary because:

1. **Browser context preservation**: Maintains cookies and session state
2. **Anti-bot evasion**: Requests appear to originate from a real browser
3. **JavaScript execution environment**: Required for X-Bogus generation

The method generates JavaScript code using `generate_js_fetch()` [lines 652-664]():

```javascript
// Generated JavaScript (lines 655-664)
() => {
    return new Promise((resolve, reject) => {
        fetch('URL', { method: 'GET', headers: HEADERS })
            .then(response => response.text())
            .then(data => resolve(data))
            .catch(error => reject(error.message));
    });
}
```

This JavaScript is then evaluated in the page context [line 730](), returning the response as a string.

**Sources:** [TikTokApi/tiktok.py:652-664](), [710-736]()

### Retry Logic with Exponential Backoff

The `make_request()` method includes sophisticated retry logic [TikTokApi/tiktok.py:868-920]():

| Scenario | Handling | Code Reference |
|----------|----------|----------------|
| Empty response | Raise `EmptyResponseException` | [lines 879-883]() |
| Invalid JSON | Retry with backoff | [lines 890-901]() |
| `PlaywrightError` | Mark session invalid, get new session, retry | [lines 902-920]() |
| Exponential backoff | Sleep for `2^retry_count` seconds | [line 899]() |

**Sources:** [TikTokApi/tiktok.py:868-920]()

---

## Error Handling & Recovery

The TikTokApi implements multi-layered error handling to ensure resilience against session failures, network issues, and TikTok's anti-bot measures.

### Exception Hierarchy

```mermaid
graph TD
    TIKEXC["TikTokException<br/>[exceptions.py]"]
    INVALID["InvalidJSONException<br/>[line 40]"]
    EMPTY["EmptyResponseException<br/>[line 41]"]
    PWERR["PlaywrightError<br/>[playwright.async_api]"]
    
    TIKEXC --> INVALID
    TIKEXC --> EMPTY
    PWERR --> SESSION_FAILURE["Session Failure Handler"]
```

The library defines custom exceptions [TikTokApi/tiktok.py:38-41]():

- **`InvalidJSONException`**: Raised when TikTok returns malformed JSON [line 893]()
- **`EmptyResponseException`**: Raised when TikTok returns an empty response (bot detection) [lines 879-883]()

**Sources:** [TikTokApi/tiktok.py:38-41]()

### Session Failure Recovery

Session failures (indicated by `PlaywrightError` exceptions) trigger automatic recovery across multiple methods:

#### Recovery Points

| Method | Recovery Action | Code Reference |
|--------|----------------|----------------|
| `make_request()` | Mark invalid, get new session, retry | [lines 902-920]() |
| `run_fetch_script()` | Mark invalid, raise | [lines 732-736]() |
| `generate_x_bogus()` | Mark invalid, raise | [lines 770-774](), [781-785]() |
| `get_session_content()` | Mark invalid, raise | [lines 952-955]() |

#### Recovery Architecture

```mermaid
graph TB
    REQ["Request Method Called"]
    EXEC["Execute Operation"]
    CATCH["Catch PlaywrightError"]
    MARK["_mark_session_invalid()"]
    CHECK["Check retry_count"]
    GET_NEW["_get_valid_session_index()"]
    RETRY["Retry operation"]
    FAIL["Raise exception"]
    
    REQ --> EXEC
    EXEC --> CATCH
    CATCH --> MARK
    MARK --> CHECK
    CHECK -->|"retry_count < retries"| GET_NEW
    CHECK -->|"retry_count >= retries"| FAIL
    GET_NEW --> RETRY
    RETRY --> EXEC
```

**Sources:** [TikTokApi/tiktok.py:206-237](), [902-920]()

### Resource Cleanup

The library provides both automatic and manual cleanup mechanisms:

#### Cleanup Methods

**`close_sessions()`** [TikTokApi/tiktok.py:612-650]():
- Closes all pages [lines 621-625]()
- Closes all contexts [lines 627-631]()
- Clears sessions list [line 633]()
- Closes browser [lines 636-640]()
- Stops Playwright [lines 642-647]()
- Sets `_cleanup_called = True` [line 649]()

**Context Manager Support** [lines 1015-1023]():
- `__aenter__()`: Returns self [lines 1015-1016]()
- `__aexit__()`: Calls `close_sessions()` [lines 1018-1023]()

**Destructor Warning** [lines 120-136]():
- Logs warning if cleanup wasn't called [lines 129-135]()
- Helps detect resource leaks in development

#### Automatic Dead Session Cleanup

The `_auto_cleanup_dead_sessions` flag [line 89]() controls whether invalid sessions are immediately removed from the pool [lines 230-237](). When enabled:
- Dead sessions are removed immediately after marking invalid
- Prevents memory leaks from accumulating invalid session objects
- Reduces pool size, potentially triggering recovery

**Sources:** [TikTokApi/tiktok.py:89](), [230-237](), [612-650](), [1015-1023]()

---

## Health Monitoring

The TikTokApi provides methods for monitoring system health and resource usage, useful for long-running applications and debugging.

### Resource Statistics

The `get_resource_stats()` method [TikTokApi/tiktok.py:957-978]() returns snapshot statistics:

```python
{
    "total_sessions": len(self.sessions),
    "valid_sessions": count_valid,
    "invalid_sessions": count_invalid,
    "has_browser": self.browser is not None,
    "has_playwright": self.playwright is not None,
    "cleanup_called": self._cleanup_called,
    "auto_cleanup_enabled": self._auto_cleanup_dead_sessions,
    "recovery_enabled": self._session_recovery_enabled,
}
```

### Active Health Check

The `health_check()` method [TikTokApi/tiktok.py:980-1013]() actively validates all sessions:
- Calls `_is_session_valid()` on each session [line 995]()
- Returns detailed per-session health information [lines 996-1002]()
- Detects potential memory leaks [lines 1008-1011]()

**Sources:** [TikTokApi/tiktok.py:957-1013]()

---

## Configuration and Initialization

The TikTokApi initialization establishes logging and entity parent relationships.

### Initialization Flow

```mermaid
graph LR
    INIT["__init__() called"]
    EMPTY_SESSIONS["sessions = []"]
    FLAGS["Set internal flags"]
    LOGGER["Create logger"]
    PARENT["Set entity parent refs"]
    NULL_RESOURCES["browser = None<br/>playwright = None"]
    
    INIT --> EMPTY_SESSIONS
    EMPTY_SESSIONS --> FLAGS
    FLAGS --> LOGGER
    LOGGER --> PARENT
    PARENT --> NULL_RESOURCES
```

#### Key Initialization Steps

From [TikTokApi/tiktok.py:77-107]():

1. **Initialize empty session list** [line 85]()
2. **Set recovery and cleanup flags** [lines 86-89]()
3. **Initialize proxy provider references** [lines 90-91]()
4. **Create logger** [line 95]()
5. **Assign parent to all entity classes** [lines 97-104]()
6. **Initialize Playwright references to None** [lines 106-107]()

### Logging Configuration

The `__create_logger()` method [lines 109-118]() creates a structured logger:
- Logger name defaults to `__name__` [line 94]()
- Log level configurable via constructor [line 77]()
- StreamHandler with formatted output [lines 113-118]()

**Sources:** [TikTokApi/tiktok.py:77-118]()

---

## Dependencies

The core components rely on several external libraries defined in [setup.py:21-26]():

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `playwright` | >=1.36.0,<2.0 | Browser automation and control |
| `requests` | >=2.31.0,<3.0 | HTTP library (legacy support) |
| `httpx` | >=0.27.0,<1.0 | Async HTTP library |
| `proxyproviders` | >=0.2.1,<0.3.0 | Proxy rotation and management |

**Sources:** [setup.py:21-26]()

---

## Summary

The core components of TikTokApi work together to provide a robust, fault-tolerant system for TikTok data retrieval:

- **TikTokApi class**: Central orchestrator managing all operations
- **Session management**: Pool-based architecture with automatic validation and recovery
- **Request pipeline**: Multi-stage execution with X-Bogus signing and retry logic
- **Error handling**: Comprehensive exception handling and session recovery
- **Resource management**: Cleanup mechanisms and health monitoring

For information on specific API endpoints built on these core components, see [API Endpoints](#3). For advanced configuration options, see [Advanced Usage](#4).

---

# Page: TikTokApi Main Class

# TikTokApi Main Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/__init__.py](TikTokApi/__init__.py)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document covers the `TikTokApi` class, which serves as the central orchestrator for all TikTok data retrieval operations. The class manages browser sessions, implements factory methods for creating API entity objects, and provides the core request pipeline infrastructure.

For detailed information about session lifecycle and management, see [Session Management & Lifecycle](#2.2). For details on browser automation mechanics, see [Browser Automation with Playwright](#2.3). For request execution and signing, see [Request Pipeline & X-Bogus Signing](#2.4).

**Sources:** [TikTokApi/tiktok.py:58-108]()

---

## Class Architecture Overview

The `TikTokApi` class follows a hub-and-spoke architecture where it acts as the central hub managing all browser sessions and entity objects. Every API entity class maintains a `parent` class variable pointing to the `TikTokApi` instance that created it.

**Diagram: TikTokApi Class Architecture**

```mermaid
graph TB
    subgraph "TikTokApi Instance"
        API["TikTokApi<br/>tiktok.py:58"]
        SESSIONS["sessions: list[TikTokPlaywrightSession]"]
        BROWSER["browser: Browser"]
        PLAYWRIGHT["playwright: Playwright"]
        LOGGER["logger: logging.Logger"]
    end
    
    subgraph "Entity Factory Attributes"
        USER_FACTORY["user = User"]
        VIDEO_FACTORY["video = Video"]
        SOUND_FACTORY["sound = Sound"]
        HASHTAG_FACTORY["hashtag = Hashtag"]
        COMMENT_FACTORY["comment = Comment"]
        TRENDING_FACTORY["trending = Trending"]
        SEARCH_FACTORY["search = Search"]
        PLAYLIST_FACTORY["playlist = Playlist"]
    end
    
    subgraph "Configuration State"
        PROXY_PROVIDER["_proxy_provider: ProxyProvider"]
        PROXY_ALGO["_proxy_algorithm: Algorithm"]
        RECOVERY["_session_recovery_enabled: bool"]
        AUTO_CLEANUP["_auto_cleanup_dead_sessions: bool"]
        CLEANUP_FLAG["_cleanup_called: bool"]
    end
    
    API --> SESSIONS
    API --> BROWSER
    API --> PLAYWRIGHT
    API --> LOGGER
    
    API --> USER_FACTORY
    API --> VIDEO_FACTORY
    API --> SOUND_FACTORY
    API --> HASHTAG_FACTORY
    API --> COMMENT_FACTORY
    API --> TRENDING_FACTORY
    API --> SEARCH_FACTORY
    API --> PLAYLIST_FACTORY
    
    API --> PROXY_PROVIDER
    API --> PROXY_ALGO
    API --> RECOVERY
    API --> AUTO_CLEANUP
    API --> CLEANUP_FLAG
    
    USER_FACTORY -.->|"parent = api"| API
    VIDEO_FACTORY -.->|"parent = api"| API
    SOUND_FACTORY -.->|"parent = api"| API
    HASHTAG_FACTORY -.->|"parent = api"| API
```

**Sources:** [TikTokApi/tiktok.py:58-108]()

---

## Initialization

The `TikTokApi` constructor initializes the core orchestrator with minimal configuration. Browser and session setup happens separately through the `create_sessions()` method.

**Constructor Signature:**

```python
def __init__(self, logging_level: int = logging.WARN, logger_name: str = None)
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `logging_level` | `int` | `logging.WARN` | Logging level (e.g., `logging.DEBUG`, `logging.INFO`) |
| `logger_name` | `str` | `None` | Custom logger name. Defaults to module name if not provided |

**Initialization Process:**

The constructor performs several critical setup operations [TikTokApi/tiktok.py:77-108]():

1. **Session Infrastructure**: Initializes empty `sessions` list and session management flags
2. **Logging Setup**: Creates and configures a logger instance via `__create_logger()` [TikTokApi/tiktok.py:109-118]()
3. **Parent Reference Assignment**: Sets `parent` class variable for all entity classes (lines 97-104)
4. **Browser State**: Initializes `browser` and `playwright` to `None` (lines 106-107)

**Example Usage:**

```python
from TikTokApi import TikTokApi
import logging

# Basic initialization
api = TikTokApi()

# With debug logging
api = TikTokApi(logging_level=logging.DEBUG)

# With custom logger name
api = TikTokApi(logger_name="my_app.tiktok")
```

**Sources:** [TikTokApi/tiktok.py:77-108](), [TikTokApi/tiktok.py:109-118]()

---

## Factory Methods and Entity Creation

The `TikTokApi` class uses class attributes to implement factory methods for creating API entity objects. Each entity class is assigned as a class attribute [TikTokApi/tiktok.py:68-75]().

**Diagram: Factory Method Pattern**

```mermaid
graph LR
    API["TikTokApi Instance"]
    
    subgraph "Class Attributes (Factories)"
        USER_CLS["User class<br/>tiktok.py:68"]
        VIDEO_CLS["Video class<br/>tiktok.py:69"]
        SOUND_CLS["Sound class<br/>tiktok.py:70"]
        HASHTAG_CLS["Hashtag class<br/>tiktok.py:71"]
    end
    
    subgraph "Entity Instances"
        USER_INST["User instance<br/>username='therock'"]
        VIDEO_INST["Video instance<br/>id='123456'"]
        SOUND_INST["Sound instance<br/>id='789'"]
        HASHTAG_INST["Hashtag instance<br/>name='fyp'"]
    end
    
    API -->|"user(username='therock')"| USER_CLS
    USER_CLS -->|"creates"| USER_INST
    
    API -->|"video(id='123456')"| VIDEO_CLS
    VIDEO_CLS -->|"creates"| VIDEO_INST
    
    API -->|"sound(id='789')"| SOUND_CLS
    SOUND_CLS -->|"creates"| SOUND_INST
    
    API -->|"hashtag(name='fyp')"| HASHTAG_CLS
    HASHTAG_CLS -->|"creates"| HASHTAG_INST
```

**Available Factory Methods:**

| Factory Method | Entity Class | Typical Parameters |
|---------------|--------------|-------------------|
| `api.user()` | `User` | `username`, `user_id`, `sec_uid`, `data` |
| `api.video()` | `Video` | `id`, `url`, `data` |
| `api.sound()` | `Sound` | `id`, `data` |
| `api.hashtag()` | `Hashtag` | `name`, `id`, `data` |
| `api.comment()` | `Comment` | `id`, `data` |
| `api.trending()` | `Trending` | (static methods) |
| `api.search()` | `Search` | `query` |
| `api.playlist()` | `Playlist` | `id`, `data` |

**Example Usage:**

```python
async with TikTokApi() as api:
    await api.create_sessions(num_sessions=1)
    
    # Create user entity
    user = api.user(username='therock')
    
    # Create video entity
    video = api.video(id='7234567890123456789')
    
    # Create hashtag entity
    hashtag = api.hashtag(name='foryou')
```

**Sources:** [TikTokApi/tiktok.py:68-75]()

---

## Parent Reference Pattern

The parent reference pattern is fundamental to the TikTokApi architecture. During initialization, the `TikTokApi` instance assigns itself as the `parent` class variable for all entity classes [TikTokApi/tiktok.py:97-104]().

**Diagram: Parent Reference Pattern**

```mermaid
graph TB
    API["TikTokApi instance<br/>(self)"]
    
    subgraph "Entity Classes (Class Variables)"
        USER["User.parent = api"]
        VIDEO["Video.parent = api"]
        SOUND["Sound.parent = api"]
        HASHTAG["Hashtag.parent = api"]
        COMMENT["Comment.parent = api"]
        TRENDING["Trending.parent = api"]
        SEARCH["Search.parent = api"]
        PLAYLIST["Playlist.parent = api"]
    end
    
    subgraph "Entity Methods Delegate to Parent"
        USER_INFO["User.info()"]
        USER_VIDEOS["User.videos()"]
        VIDEO_INFO["Video.info()"]
        VIDEO_BYTES["Video.bytes()"]
    end
    
    API -->|"Line 97: User.parent = self"| USER
    API -->|"Line 98: Video.parent = self"| VIDEO
    API -->|"Line 99: Sound.parent = self"| SOUND
    API -->|"Line 100: Hashtag.parent = self"| HASHTAG
    API -->|"Line 101: Comment.parent = self"| COMMENT
    API -->|"Line 102: Trending.parent = self"| TRENDING
    API -->|"Line 103: Search.parent = self"| SEARCH
    API -->|"Line 104: Playlist.parent = self"| PLAYLIST
    
    USER_INFO -.->|"calls self.parent.make_request()"| API
    USER_VIDEOS -.->|"calls self.parent.make_request()"| API
    VIDEO_INFO -.->|"calls self.parent.make_request()"| API
    VIDEO_BYTES -.->|"calls self.parent.make_request()"| API
```

**How It Works:**

1. **Assignment Phase**: During `__init__()`, each entity class receives a reference to the `TikTokApi` instance via its `parent` class variable
2. **Delegation**: Entity methods do not make HTTP requests directly; they delegate to `parent.make_request()`
3. **Centralized Control**: This ensures all requests go through the same session pool, authentication, and error handling

**Benefits:**

- **Session Management**: All entities share the same browser session pool
- **Authentication**: msToken and cookies are managed centrally
- **Error Handling**: Consistent retry logic and session recovery across all entities
- **Resource Cleanup**: Single point of cleanup when API instance is destroyed

**Sources:** [TikTokApi/tiktok.py:97-104]()

---

## Context Manager Usage

The `TikTokApi` class implements the async context manager protocol [TikTokApi/tiktok.py:1015-1024](), enabling automatic resource cleanup through the `async with` pattern.

**Context Manager Methods:**

| Method | Line | Purpose |
|--------|------|---------|
| `__aenter__()` | [TikTokApi/tiktok.py:1015-1016]() | Returns `self` for use in `async with` statement |
| `__aexit__()` | [TikTokApi/tiktok.py:1018-1024]() | Automatically calls `close_sessions()` and cleanup |

**Recommended Usage Pattern:**

```python
from TikTokApi import TikTokApi

async with TikTokApi() as api:
    await api.create_sessions(num_sessions=1, headless=True)
    
    # Use API
    user = api.user(username='example')
    async for video in user.videos(count=30):
        print(video.id)
    
    # Cleanup happens automatically when exiting context
```

**What Happens on Exit:**

The `__aexit__()` method performs comprehensive cleanup [TikTokApi/tiktok.py:1018-1024]():

1. Calls `close_sessions()` which:
   - Closes all page objects
   - Closes all browser contexts
   - Closes the browser instance
   - Stops the Playwright instance
2. Sets `_cleanup_called = True` to prevent destructor warnings
3. Ensures no resource leaks even if exceptions occur

**Manual Cleanup Alternative:**

If not using context manager, you must manually call cleanup:

```python
api = TikTokApi()
try:
    await api.create_sessions(num_sessions=1)
    # Use API...
finally:
    await api.close_sessions()  # Must call manually
```

**Sources:** [TikTokApi/tiktok.py:1015-1024]()

---

## Resource Management and Cleanup

The `TikTokApi` class provides multiple layers of resource management to prevent memory leaks and ensure proper cleanup of browser resources.

**Diagram: Resource Cleanup Flow**

```mermaid
flowchart TD
    START["Context Manager Exit<br/>or Manual Call"]
    
    CLOSE_SESSIONS["close_sessions()<br/>tiktok.py:612"]
    
    CLOSE_PAGES["Close all session.page<br/>tiktok.py:621-625"]
    CLOSE_CONTEXTS["Close all session.context<br/>tiktok.py:627-631"]
    CLEAR_LIST["sessions.clear()<br/>tiktok.py:633"]
    
    CLOSE_BROWSER["Close browser instance<br/>tiktok.py:636-640"]
    STOP_PLAYWRIGHT["Stop playwright instance<br/>tiktok.py:642-647"]
    
    SET_FLAG["_cleanup_called = True<br/>tiktok.py:649"]
    
    END["Resources Released"]
    
    START --> CLOSE_SESSIONS
    CLOSE_SESSIONS --> CLOSE_PAGES
    CLOSE_PAGES --> CLOSE_CONTEXTS
    CLOSE_CONTEXTS --> CLEAR_LIST
    CLEAR_LIST --> CLOSE_BROWSER
    CLOSE_BROWSER --> STOP_PLAYWRIGHT
    STOP_PLAYWRIGHT --> SET_FLAG
    SET_FLAG --> END
```

**Key Cleanup Methods:**

### `close_sessions()`

Primary cleanup method [TikTokApi/tiktok.py:612-651]():

```python
async def close_sessions(self):
    """
    Close all sessions. Should be called when done with TikTokApi.
    Called automatically when using context manager.
    """
```

**Cleanup Sequence:**

1. Closes all page objects (one per session)
2. Closes all browser contexts (one per session)
3. Clears the sessions list
4. Closes the browser instance
5. Stops the Playwright instance
6. Sets `_cleanup_called` flag

### `stop_playwright()`

Lower-level method for stopping browser [TikTokApi/tiktok.py:922-940]():

- Called by `close_sessions()`
- Can be called independently if needed
- Safer to use `close_sessions()` which handles sessions first

### `__del__()` Destructor

Safety net destructor [TikTokApi/tiktok.py:120-136]():

- Logs warning if cleanup was not called
- Does not perform actual cleanup (cannot await in destructor)
- Helps detect resource leaks during development

**Automatic Dead Session Cleanup:**

The `_auto_cleanup_dead_sessions` flag controls whether invalid sessions are immediately removed from the pool [TikTokApi/tiktok.py:228-237]():

```python
# When _auto_cleanup_dead_sessions is True (default)
# Invalid sessions are automatically removed during _mark_session_invalid()
if self._auto_cleanup_dead_sessions and session in self.sessions:
    self.sessions.remove(session)
```

**Resource Monitoring:**

Two methods provide visibility into resource usage:

| Method | Purpose |
|--------|---------|
| `get_resource_stats()` | [TikTokApi/tiktok.py:957-978]() - Returns dict with session counts, flags |
| `health_check()` | [TikTokApi/tiktok.py:980-1013]() - Actively validates all sessions |

**Sources:** [TikTokApi/tiktok.py:612-651](), [TikTokApi/tiktok.py:922-940](), [TikTokApi/tiktok.py:120-136](), [TikTokApi/tiktok.py:228-237](), [TikTokApi/tiktok.py:957-1013]()

---

## Session Management Methods

While detailed session lifecycle is covered in [Session Management & Lifecycle](#2.2), several session-related methods on the `TikTokApi` class are important for understanding its role as orchestrator.

**Core Session Methods:**

| Method | Location | Purpose |
|--------|----------|---------|
| `create_sessions()` | [TikTokApi/tiktok.py:429-610]() | Initialize browser sessions with Playwright |
| `_get_valid_session_index()` | [TikTokApi/tiktok.py:239-288]() | Get a valid session with automatic recovery |
| `_is_session_valid()` | [TikTokApi/tiktok.py:183-204]() | Check if session is still alive |
| `_mark_session_invalid()` | [TikTokApi/tiktok.py:206-237]() | Mark session as invalid and cleanup |
| `_recover_sessions()` | [TikTokApi/tiktok.py:290-310]() | Attempt to recover from session failures |
| `get_session_cookies()` | [TikTokApi/tiktok.py:697-708]() | Get cookies from a session |
| `set_session_cookies()` | [TikTokApi/tiktok.py:687-695]() | Set cookies for a session |

**Session State Tracking:**

The class maintains several flags for session management:

```python
self._session_recovery_enabled = True      # Enable automatic recovery
self._auto_cleanup_dead_sessions = True    # Auto-remove invalid sessions
self._session_creation_lock = asyncio.Lock()  # Prevent concurrent creation
```

**Sources:** [TikTokApi/tiktok.py:183-310](), [TikTokApi/tiktok.py:429-610](), [TikTokApi/tiktok.py:687-708]()

---

## Request Pipeline Methods

The `TikTokApi` class provides the core request infrastructure used by all entity classes. These methods form the foundation of the request pipeline detailed in [Request Pipeline & X-Bogus Signing](#2.4).

**Core Request Methods:**

| Method | Location | Purpose |
|--------|----------|---------|
| `make_request()` | [TikTokApi/tiktok.py:810-920]() | Main request method with retries and error handling |
| `sign_url()` | [TikTokApi/tiktok.py:787-808]() | Add X-Bogus signature to URL |
| `generate_x_bogus()` | [TikTokApi/tiktok.py:738-785]() | Generate X-Bogus via browser JavaScript |
| `run_fetch_script()` | [TikTokApi/tiktok.py:710-736]() | Execute JavaScript fetch in browser |
| `generate_js_fetch()` | [TikTokApi/tiktok.py:652-664]() | Generate JavaScript fetch code |

**Request Flow Summary:**

```mermaid
sequenceDiagram
    participant Entity as "Entity Object<br/>(User/Video/etc)"
    participant API as "TikTokApi<br/>make_request()"
    participant Session as "Session Management"
    participant Sign as "sign_url()"
    participant XBogus as "generate_x_bogus()"
    participant Fetch as "run_fetch_script()"
    participant Browser as "Playwright Browser"
    
    Entity->>API: "make_request(url, params)"
    API->>Session: "_get_valid_session_index()"
    Session-->>API: "session"
    API->>API: "Merge params & headers"
    API->>Sign: "sign_url(url + params)"
    Sign->>XBogus: "generate_x_bogus(url)"
    XBogus->>Browser: "Execute frontierSign() JS"
    Browser-->>XBogus: "X-Bogus value"
    XBogus-->>Sign: "X-Bogus"
    Sign-->>API: "Signed URL"
    API->>Fetch: "run_fetch_script(signed_url)"
    Fetch->>Browser: "Execute fetch() JS"
    Browser-->>Fetch: "JSON response"
    Fetch-->>API: "Response data"
    API-->>Entity: "Parsed JSON"
```

**Error Handling:**

The `make_request()` method implements robust error handling [TikTokApi/tiktok.py:869-920]():

- **Retries**: Configurable retry count with exponential backoff
- **Session Recovery**: Automatically gets new session on `PlaywrightError`
- **Empty Response Detection**: Raises `EmptyResponseException` when TikTok returns empty string
- **JSON Validation**: Raises `InvalidJSONException` on decode errors

**Sources:** [TikTokApi/tiktok.py:652-920]()

---

## Configuration and State

The `TikTokApi` class maintains various configuration options and state flags that control its behavior.

**Configuration Attributes:**

| Attribute | Type | Default | Purpose |
|-----------|------|---------|---------|
| `_session_recovery_enabled` | `bool` | `True` | Enable automatic session recovery on failures |
| `_auto_cleanup_dead_sessions` | `bool` | `True` | Automatically remove invalid sessions from pool |
| `_cleanup_called` | `bool` | `False` | Track if cleanup was called (for destructor warning) |
| `_proxy_provider` | `ProxyProvider` | `None` | Proxy provider for rotation (see [Proxy Configuration](#4.2)) |
| `_proxy_algorithm` | `Algorithm` | `None` | Algorithm for proxy selection |
| `_session_creation_lock` | `asyncio.Lock` | new Lock | Prevent concurrent session creation |

**Session State:**

```python
self.sessions = []              # List of TikTokPlaywrightSession objects
self.browser: Browser = None    # Playwright browser instance  
self.playwright: Playwright = None  # Playwright instance
```

**Configuration via create_sessions():**

Most configuration happens through parameters to `create_sessions()` [TikTokApi/tiktok.py:429-610]():

- `num_sessions`: Number of browser sessions to create
- `headless`: Whether to run browser in headless mode
- `ms_tokens`: List of msToken cookies for authentication
- `proxy_provider`: ProxyProvider instance for proxy rotation
- `proxy_algorithm`: Algorithm for selecting proxies
- `enable_session_recovery`: Enable/disable automatic recovery
- `browser`: Browser type (`chromium`, `firefox`, `webkit`)
- `page_factory`: Custom page creation function
- `browser_context_factory`: Custom browser context creation function

**Sources:** [TikTokApi/tiktok.py:85-91](), [TikTokApi/tiktok.py:429-610]()

---

## Helper and Utility Methods

The `TikTokApi` class provides several utility methods for monitoring and debugging.

**Monitoring Methods:**

### `get_resource_stats()`

Returns current resource statistics [TikTokApi/tiktok.py:957-978]():

```python
{
    "total_sessions": 5,
    "valid_sessions": 4,
    "invalid_sessions": 1,
    "has_browser": True,
    "has_playwright": True,
    "cleanup_called": False,
    "auto_cleanup_enabled": True,
    "recovery_enabled": True
}
```

### `health_check()`

Performs active health check on all resources [TikTokApi/tiktok.py:980-1013]():

- Validates all sessions by checking their state
- Returns detailed health information including per-session status
- Warns about invalid sessions accumulating if auto-cleanup disabled

**Session Utility Methods:**

| Method | Location | Purpose |
|--------|----------|---------|
| `get_session_content()` | [TikTokApi/tiktok.py:942-955]() | Get HTML content from session page |
| `get_session_cookies()` | [TikTokApi/tiktok.py:697-708]() | Extract cookies from session |
| `set_session_cookies()` | [TikTokApi/tiktok.py:687-695]() | Set cookies for session |

**Private Session Methods:**

The `__set_session_params()` method [TikTokApi/tiktok.py:138-181]() initializes session parameters by extracting browser information:

- User agent
- Language settings
- Platform information
- Screen dimensions
- Timezone
- Device ID (randomly generated)

These parameters are sent with every request to mimic a real browser.

**Deprecated Methods:**

- `_get_session()` [TikTokApi/tiktok.py:666-685](): Deprecated in favor of `_get_valid_session_index()` for better error handling

**Sources:** [TikTokApi/tiktok.py:138-181](), [TikTokApi/tiktok.py:666-685](), [TikTokApi/tiktok.py:687-708](), [TikTokApi/tiktok.py:942-955](), [TikTokApi/tiktok.py:957-1013]()

---

## Import and Package Structure

The `TikTokApi` class is exported from the main package for convenient importing [TikTokApi/__init__.py:1]():

```python
from TikTokApi.tiktok import TikTokApi, TikTokPlaywrightSession
```

**Recommended Import Pattern:**

```python
from TikTokApi import TikTokApi

# TikTokPlaywrightSession is also available if needed
from TikTokApi import TikTokPlaywrightSession
```

**Package Dependencies:**

The package requires the following key dependencies [setup.py:21-26]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `playwright` | `>=1.36.0,<2.0` | Browser automation |
| `requests` | `>=2.31.0,<3.0` | HTTP requests (legacy support) |
| `httpx` | `>=0.27.0,<1.0` | Async HTTP client |
| `proxyproviders` | `>=0.2.1,<0.3.0` | Proxy rotation and management |

**Sources:** [TikTokApi/__init__.py:1](), [setup.py:21-26]()

---

# Page: Session Management & Lifecycle

# Session Management & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents the session management and lifecycle subsystem within the TikTokApi library. The session management component is responsible for creating, maintaining, validating, recovering, and cleaning up browser sessions via Playwright to communicate with TikTok's website. Sessions progress through multiple lifecycle states and include robust error handling mechanisms to ensure reliable long-running operations. Sessions handle authentication, request signing, and cookie management, enabling the API to bypass TikTok's anti-bot measures.

For information about how these sessions are used to sign requests with X-Bogus tokens, see page 2.4.
</thinking>

## Session Lifecycle States

Sessions in TikTokApi progress through a well-defined lifecycle with automatic validation and recovery mechanisms:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: "TikTokApi() instantiated"
    
    Uninitialized --> Creating: "create_sessions() called"
    
    state Creating {
        [*] --> StartPlaywright: "async_playwright().start()"
        StartPlaywright --> LaunchBrowser: "browser.launch()"
        LaunchBrowser --> CreateContext: "browser.new_context()"
        CreateContext --> CreatePage: "context.new_page()"
        CreatePage --> ApplyStealth: "stealth_async(page)"
        ApplyStealth --> Navigate: "page.goto(url)"
        Navigate --> SimulateUser: "page.mouse.move()"
        SimulateUser --> ExtractToken: "Extract msToken from cookies"
        ExtractToken --> SetParams: "__set_session_params()"
        SetParams --> [*]: "is_valid = True"
    }
    
    Creating --> Active: "All sessions created"
    
    state Active {
        [*] --> Available: "is_valid = True"
        Available --> InUse: "Selected by _get_valid_session_index()"
        InUse --> Available: "Request complete"
        
        Available --> Validating: "_is_session_valid() called"
        Validating --> Available: "page.url accessible"
        Validating --> Invalid: "PlaywrightError"
        
        InUse --> Invalid: "PlaywrightError during operation"
    }
    
    Invalid --> Recovery: "_recover_sessions() triggered"
    state Recovery {
        [*] --> CleanupDead: "Remove invalid sessions"
        CleanupDead --> CheckAutoCleanup: "_auto_cleanup_dead_sessions?"
        CheckAutoCleanup --> RemoveFromPool: "Yes - sessions.remove()"
        CheckAutoCleanup --> KeepMarkedInvalid: "No - keep in pool"
    }
    
    Recovery --> Active: "Valid sessions remain"
    
    Active --> Closing: "close_sessions() called"
    state Closing {
        [*] --> ClosePages: "page.close()"
        ClosePages --> CloseContexts: "context.close()"
        CloseContexts --> CloseBrowser: "browser.close()"
        CloseBrowser --> StopPlaywright: "playwright.stop()"
        StopPlaywright --> [*]: "_cleanup_called = True"
    }
    
    Closing --> [*]
```

Sources: [TikTokApi/tiktok.py:44-56](), [TikTokApi/tiktok.py:183-205](), [TikTokApi/tiktok.py:206-238](), [TikTokApi/tiktok.py:239-289](), [TikTokApi/tiktok.py:290-311](), [TikTokApi/tiktok.py:612-651]()

## Session Management Overview

```mermaid
flowchart TD
    TikTokApi["TikTokApi Class"] --> SessionMgr["Session Management"]
    SessionMgr --> Create["Session Creation"]
    SessionMgr --> Manage["Session Handling"]
    SessionMgr --> Cleanup["Session Cleanup"]
    
    Create --> Browser["Browser Initialization"]
    Create --> Context["Context Creation"]
    Create --> SetParams["Parameter Setup"]
    
    Manage --> GetSession["Session Selection"]
    Manage --> Cookies["Cookie Management"]
    Manage --> Requests["Request Handling"]
    
    Cleanup --> ClosePages["Close Pages"]
    Cleanup --> CloseContext["Close Contexts"]
    Cleanup --> StopPlaywright["Stop Playwright"]
```

Sources: [TikTokApi/tiktok.py:29-40](), [TikTokApi/tiktok.py:95-138](), [TikTokApi/tiktok.py:140-229](), [TikTokApi/tiktok.py:230-307](), [TikTokApi/tiktok.py:309-322]()

## TikTokPlaywrightSession Dataclass

The `TikTokPlaywrightSession` dataclass encapsulates all components of a browser session:

```mermaid
classDiagram
    class TikTokPlaywrightSession {
        +context: Any
        +page: Any
        +proxy: str
        +params: dict
        +headers: dict
        +ms_token: str
        +base_url: str
        +is_valid: bool
    }
```

| Field | Type | Description |
|-------|------|-------------|
| `context` | Any | The Playwright BrowserContext instance |
| `page` | Any | The Playwright Page object for browser interaction |
| `proxy` | str | Optional proxy configuration (default: None) |
| `params` | dict | Request parameters merged with API request params |
| `headers` | dict | HTTP headers extracted during session initialization |
| `ms_token` | str | TikTok's msToken for authentication |
| `base_url` | str | Base URL, typically "https://www.tiktok.com" |
| `is_valid` | bool | Session validity flag, set to False when errors occur (default: True) |

The `is_valid` field is critical for session lifecycle management. When set to `False`, the session is excluded from `_get_valid_session_index()` selection and may be cleaned up automatically if `_auto_cleanup_dead_sessions` is enabled.

Sources: [TikTokApi/tiktok.py:44-56]()

## Session Creation Process

Creating sessions is a critical step when using the TikTokApi library. The process involves:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "TikTokApi"
    participant Playwright as "Playwright"
    participant Browser as "Browser Instance"
    participant TikTok as "TikTok Website"
    
    Client->>API: create_sessions(num_sessions, ms_tokens, proxies, ...)
    API->>Playwright: async_playwright().start()
    Playwright-->>API: playwright instance
    API->>Playwright: playwright.browser.launch(headless, args, proxy)
    Playwright-->>API: browser instance
    
    loop For each session
        API->>Browser: new_context(proxy, context_options)
        Browser-->>API: context
        API->>Browser: context.new_page()
        Browser-->>API: page
        API->>Browser: stealth_async(page)
        API->>Browser: page.goto(url)
        Browser->>TikTok: HTTP Request
        TikTok-->>Browser: Response
        API->>Browser: page.mouse.move() (simulates human interaction)
        API->>API: Create TikTokPlaywrightSession
        alt If ms_token not provided
            API->>Browser: get_session_cookies()
            Browser-->>API: cookies
            API->>API: Extract msToken from cookies
        end
        API->>API: __set_session_params(session)
        API->>API: Add session to self.sessions list
    end
    API-->>Client: Sessions ready
```

### Creating Sessions with `create_sessions` Method

The `create_sessions` method initializes Playwright and creates multiple browser sessions:

```python
async def create_sessions(
    self,
    num_sessions=5,
    headless=True,
    ms_tokens: list[str] = None,
    proxies: list = None,
    sleep_after=1,
    starting_url="https://www.tiktok.com",
    context_options: dict = {},
    override_browser_args: list[dict] = None,
    cookies: list[dict] = None,
    suppress_resource_load_types: list[str] = None,
    browser: str = "chromium",
    executable_path: str = None,
    timeout: int = 30000,
)
```

Key parameters:
- `num_sessions`: Number of sessions to create (default: 5)
- `headless`: Whether to run browsers in headless mode (default: True)
- `ms_tokens`: Optional list of TikTok msTokens for authentication
- `proxies`: Optional list of proxy servers to use
- `browser`: Browser to use - "chromium", "firefox", or "webkit"
- `timeout`: Navigation timeout in milliseconds

Sources: [TikTokApi/tiktok.py:230-307]()

### Low-Level Session Creation

The internal `__create_session` method handles the creation of individual sessions:

```mermaid
flowchart TD
    Start["__create_session()"] --> InitContext["Initialize browser context"]
    InitContext --> AddCookies["Add cookies if provided"]
    AddCookies --> CreatePage["Create new page"]
    CreatePage --> ApplyStealth["Apply stealth techniques"]
    ApplyStealth --> SuppressResources["Suppress unwanted resource types (optional)"]
    SuppressResources --> Navigate["Navigate to starting URL"]
    Navigate --> SimulateHuman["Simulate human interaction"]
    SimulateHuman --> CreateSession["Create TikTokPlaywrightSession object"]
    
    CreateSession --> MsTokenProvided{"msToken\nprovided?"}
    MsTokenProvided -->|Yes| AddToSessions["Add session to sessions list"]
    MsTokenProvided -->|No| WaitAndGet["Wait and extract msToken from cookies"]
    WaitAndGet --> AddToSessions
    
    AddToSessions --> SetParams["Set session parameters"]
    SetParams --> End["Return"]
```

The method:
1. Creates a new browser context with optional proxy
2. Adds cookies if provided (including msToken)
3. Creates a new page
4. Applies stealth techniques to avoid detection
5. Optionally suppresses specific resource types for faster loading
6. Navigates to the starting URL (typically TikTok's homepage)
7. Simulates human interaction by moving the mouse
8. Creates a `TikTokPlaywrightSession` object
9. Extracts the msToken if not provided
10. Sets session parameters based on browser information

Sources: [TikTokApi/tiktok.py:140-229]()

## Session Parameters

Session parameters are essential for making requests to TikTok's API that appear legitimate. The `__set_session_params` method gathers browser information and sets up parameters for the session:

```python
async def __set_session_params(self, session: TikTokPlaywrightSession):
    # Extracts from browser:
    # - User agent
    # - Language
    # - Platform
    # - Timezone
    # Then creates a parameter dictionary
```

Parameters include:
- Browser information (name, version, platform)
- Device information (randomly generated ID, screen dimensions)
- Language settings
- Region settings (defaulted to "US")
- Time zone

These parameters are attached to the session and used in future API requests.

Sources: [TikTokApi/tiktok.py:95-138]()

## Session Validation

The session validation system ensures sessions remain operational throughout their lifecycle.

### Validation Logic

The `_is_session_valid()` method performs lightweight validation by checking if the session's page is still accessible:

```mermaid
flowchart TD
    Start["_is_session_valid(session)"] --> CheckFlag{"session.is_valid?"}
    CheckFlag -->|False| ReturnFalse["Return False"]
    CheckFlag -->|True| TryAccess["Try: _ = session.page.url"]
    TryAccess --> Success["Return True"]
    TryAccess --> Catch["Catch: PlaywrightError or AttributeError"]
    Catch --> LogWarning["Log warning"]
    Catch --> MarkInvalid["session.is_valid = False"]
    MarkInvalid --> ReturnFalse
```

This method:
1. First checks the `is_valid` flag as a fast-path check
2. Attempts to access the page URL property
3. If successful, the session is valid
4. If a `PlaywrightError` or `AttributeError` occurs, marks the session invalid

Sources: [TikTokApi/tiktok.py:183-205]()

### Session Selection with Validation

The `_get_valid_session_index()` method replaces the deprecated `_get_session()` and includes automatic validation and recovery:

```mermaid
flowchart TD
    Start["_get_valid_session_index(**kwargs)"] --> CheckIndex{"session_index provided?"}
    CheckIndex -->|Yes| ValidateSpecific["Validate specific session"]
    CheckIndex -->|No| FindValid["Find any valid session"]
    
    ValidateSpecific --> IsValid1{"Session valid?"}
    IsValid1 -->|Yes| Return["Return (index, session)"]
    IsValid1 -->|No| LogWarning["Log warning"]
    
    FindValid --> Loop["Loop through self.sessions"]
    Loop --> IsValid2{"_is_session_valid()?"}
    IsValid2 -->|Yes| AddToList["Add to valid_sessions"]
    IsValid2 -->|No| Continue["Continue"]
    AddToList --> CheckList{"valid_sessions not empty?"}
    CheckList -->|Yes| RandomChoice["random.choice(valid_sessions)"]
    RandomChoice --> Return
    
    LogWarning --> CheckRecovery{"recovery_enabled and attempt < max_attempts?"}
    CheckList -->|No| CheckRecovery
    CheckRecovery -->|Yes| Recover["_recover_sessions()"]
    Recover --> Retry["Retry (max 3 attempts)"]
    Retry --> CheckIndex
    CheckRecovery -->|No| RaiseException["Raise Exception"]
```

Key features:
- Performs validation checks on sessions before returning them
- Supports requesting a specific session by index via `session_index` kwarg
- Randomly selects from available valid sessions if no index specified
- Automatically triggers recovery if no valid sessions found
- Retries up to 3 times before raising an exception

Sources: [TikTokApi/tiktok.py:239-289]()

### Marking Sessions Invalid

When a session fails during operation, `_mark_session_invalid()` handles cleanup:

```mermaid
flowchart TD
    Start["_mark_session_invalid(session)"] --> SetFlag["session.is_valid = False"]
    SetFlag --> TryClosePage["Try: session.page.close()"]
    TryClosePage --> CatchPageError["Catch: Log error"]
    CatchPageError --> TryCloseContext["Try: session.context.close()"]
    TryCloseContext --> CatchContextError["Catch: Log error"]
    CatchContextError --> CheckAutoCleanup{"_auto_cleanup_dead_sessions?"}
    CheckAutoCleanup -->|Yes| RemoveFromList["self.sessions.remove(session)"]
    RemoveFromList --> LogRemoval["Log removal"]
    CheckAutoCleanup -->|No| End["End"]
    LogRemoval --> End
```

This method:
1. Sets `session.is_valid = False`
2. Attempts graceful cleanup of page and context
3. If `_auto_cleanup_dead_sessions` is enabled, immediately removes the session from the pool
4. Prevents memory leaks from accumulating dead sessions

Sources: [TikTokApi/tiktok.py:206-238]()

## Session Recovery

The session recovery system handles session failures gracefully to maintain long-running operations.

### Recovery Process

The `_recover_sessions()` method is automatically triggered when no valid sessions are found:

```mermaid
flowchart TD
    Start["_recover_sessions()"] --> AcquireLock["async with _session_creation_lock"]
    AcquireLock --> LogStart["Log: Starting session recovery"]
    LogStart --> CountInitial["initial_count = len(self.sessions)"]
    CountInitial --> Filter["Filter sessions: keep only valid ones"]
    Filter --> CheckRemoved{"removed_count > 0?"}
    CheckRemoved -->|Yes| LogRemoved["Log: Removed N dead sessions"]
    CheckRemoved -->|No| End["End"]
    LogRemoved --> End
```

The recovery process:
1. Acquires `_session_creation_lock` to prevent concurrent recovery attempts
2. Validates all sessions using `_is_session_valid()`
3. Removes invalid sessions from the pool
4. Logs the number of removed sessions

**Note**: This method does not automatically create new sessions because it lacks the original parameters (proxies, ms_tokens, etc.). Users must call `create_sessions()` again to replenish the session pool.

Sources: [TikTokApi/tiktok.py:290-311]()

### Recovery Configuration

Session recovery behavior is controlled by flags set during initialization:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `_session_recovery_enabled` | bool | True | Enables automatic recovery in `_get_valid_session_index()` |
| `_auto_cleanup_dead_sessions` | bool | True | Automatically removes invalid sessions from pool |
| `_session_creation_lock` | asyncio.Lock | - | Prevents concurrent session creation/recovery |

These flags can be configured via the `create_sessions()` method's `enable_session_recovery` parameter.

Sources: [TikTokApi/tiktok.py:85-89](), [TikTokApi/tiktok.py:504]()

## Session Creation with Enhanced Error Handling

The `create_sessions()` method includes enhanced error handling for partial session creation:

### New Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_session_recovery` | bool | True | Enable automatic session recovery on failures |
| `allow_partial_sessions` | bool | False | Succeed even if some sessions fail to create |
| `min_sessions` | int \| None | None | Minimum sessions required (only with `allow_partial_sessions=True`) |

### Partial Session Creation

When `allow_partial_sessions=True`, the method uses `asyncio.gather(..., return_exceptions=True)` to handle individual session failures gracefully:

```mermaid
flowchart TD
    Start["create_sessions(allow_partial_sessions=True)"] --> Gather["asyncio.gather(*tasks, return_exceptions=True)"]
    Gather --> CountResults["Count successes and failures"]
    CountResults --> CheckMinimum{"success_count >= min_sessions?"}
    CheckMinimum -->|No| RaiseException["Raise Exception with error details"]
    CheckMinimum -->|Yes| CheckFailures{"failed_count > 0?"}
    CheckFailures -->|Yes| LogWarning["Log warning about partial success"]
    CheckFailures -->|No| Success["Return successfully"]
    LogWarning --> Success
```

If `allow_partial_sessions=False` (default), any session creation failure causes the entire operation to fail.

Sources: [TikTokApi/tiktok.py:429-611]()

## Health Monitoring

The TikTokApi class provides methods for monitoring session health and resource usage.

### Resource Statistics

The `get_resource_stats()` method returns current resource usage:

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

This method is non-blocking and provides a snapshot of session pool state without performing validation.

Sources: [TikTokApi/tiktok.py:957-979]()

### Active Health Checks

The `health_check()` method performs active validation of all sessions:

```mermaid
flowchart TD
    Start["health_check()"] --> GetStats["Get basic resource stats"]
    GetStats --> ValidateAll["Validate each session with _is_session_valid()"]
    ValidateAll --> BuildDetails["Build session_details list"]
    BuildDetails --> CountHealthy["Count healthy_sessions"]
    CountHealthy --> CheckLeaks{"invalid_sessions > 0 AND auto_cleanup disabled?"}
    CheckLeaks -->|Yes| AddWarning["Add warning about accumulating sessions"]
    CheckLeaks -->|No| Return["Return health dict"]
    AddWarning --> Return
```

The returned dictionary includes:
- All fields from `get_resource_stats()`
- `session_details`: List of per-session validation results with `index`, `valid`, and `marked_valid` fields
- `healthy_sessions`: Count of currently valid sessions
- `warning`: Optional warning about potential memory leaks

Sources: [TikTokApi/tiktok.py:980-1014]()

## Managing Sessions

### Session Selection (Deprecated Method)

The `_get_session()` method is deprecated in favor of `_get_valid_session_index()`:

```python
def _get_session(self, **kwargs):
    """DEPRECATED: Use _get_valid_session_index() for better error handling"""
    # Returns random session or specific session by index
    # Does NOT validate session health
```

This method is maintained for backwards compatibility but does not include validation or recovery mechanisms.

Sources: [TikTokApi/tiktok.py:666-686]()

### Cookie Management

Two methods handle cookie management:

1. `get_session_cookies`: Retrieves cookies from a session
2. `set_session_cookies`: Sets cookies for a session

```python
async def get_session_cookies(self, session):
    """Get cookies from a session"""
    cookies = await session.context.cookies()
    return {cookie["name"]: cookie["value"] for cookie in cookies}

async def set_session_cookies(self, session, cookies):
    """Set cookies for a session"""
    await session.context.add_cookies(cookies)
```

These methods are particularly important for handling authentication via the msToken cookie.

Sources: [TikTokApi/tiktok.py:356-377]()

## Using Sessions for Requests

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant TikTokApi as "TikTokApi"
    participant Session as "TikTokPlaywrightSession"
    participant Browser as "Browser"
    participant TikTok as "TikTok Server"
    
    Client->>TikTokApi: make_request(url, params)
    TikTokApi->>TikTokApi: _get_session()
    TikTokApi->>TikTokApi: Combine params with session.params
    TikTokApi->>TikTokApi: Combine headers with session.headers
    
    alt msToken not in params
        TikTokApi->>TikTokApi: Get msToken from session or cookies
    end
    
    TikTokApi->>TikTokApi: Encode URL with parameters
    TikTokApi->>TikTokApi: sign_url(encoded_params)
    TikTokApi->>TikTokApi: generate_x_bogus(url)
    TikTokApi->>TikTokApi: Add X-Bogus to URL
    
    TikTokApi->>TikTokApi: run_fetch_script(signed_url, headers)
    TikTokApi->>Session: page.evaluate(js_script)
    Session->>Browser: Execute JavaScript fetch
    Browser->>TikTok: HTTP Request
    TikTok-->>Browser: JSON Response
    Browser-->>Session: Response data
    Session-->>TikTokApi: Result
    
    alt Valid response
        TikTokApi->>TikTokApi: Parse JSON
        TikTokApi-->>Client: Return data
    else Invalid/Empty response
        TikTokApi->>TikTokApi: Retry or raise exception
    end
```

The primary method for using sessions to make requests is `make_request`, which:
1. Selects a session
2. Combines session parameters and headers with request-specific ones
3. Ensures msToken is included
4. Signs the URL with X-Bogus (see [Request Signing](#2.2))
5. Executes a JavaScript fetch in the browser session
6. Handles retries and error handling

Sources: [TikTokApi/tiktok.py:439-522]()

## Session Cleanup

Proper resource cleanup is essential to prevent memory leaks. The TikTokApi class provides multiple cleanup mechanisms.

### Automatic Cleanup via Context Manager

The recommended approach is to use the async context manager, which guarantees cleanup:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "TikTokApi"
    participant Sessions as "Session Pool"
    participant Browser as "Browser/Playwright"
    
    App->>API: "async with TikTokApi() as api:"
    API->>API: "__aenter__()"
    App->>API: "await api.create_sessions()"
    App->>API: "Use API..."
    App->>API: "Exit context"
    API->>API: "__aexit__()"
    API->>Sessions: "close_sessions()"
    
    loop "For each session"
        Sessions->>Sessions: "page.close()"
        Sessions->>Sessions: "context.close()"
    end
    
    Sessions->>Sessions: "sessions.clear()"
    Sessions->>Browser: "browser.close()"
    Browser->>Browser: "playwright.stop()"
    Sessions->>API: "_cleanup_called = True"
```

Sources: [TikTokApi/tiktok.py:1015-1024]()

### Manual Cleanup

The `close_sessions()` method can be called explicitly:

```python
async def close_sessions(self):
    """Close all sessions and browser resources"""
    # Close each session's page and context
    for session in self.sessions:
        try:
            if session.page:
                await session.page.close()
        except Exception as e:
            self.logger.debug(f"Error closing page: {e}")
        
        try:
            if session.context:
                await session.context.close()
        except Exception as e:
            self.logger.debug(f"Error closing context: {e}")
    
    self.sessions.clear()
    
    # Close browser
    if self.browser:
        await self.browser.close()
        self.browser = None
    
    # Stop playwright
    if self.playwright:
        await self.playwright.stop()
        self.playwright = None
    
    self._cleanup_called = True
```

This method:
1. Closes all page and context objects with error handling
2. Clears the sessions list
3. Closes the browser instance
4. Stops Playwright
5. Sets `_cleanup_called = True` to track cleanup status

Sources: [TikTokApi/tiktok.py:612-651]()

### Destructor Warning System

The `__del__()` destructor logs warnings if cleanup was not called properly:

```python
def __del__(self):
    """Destructor - warns if cleanup wasn't called"""
    if not self._cleanup_called:
        if self.sessions or self.browser or self.playwright:
            self.logger.warning(
                "TikTokApi object is being destroyed but cleanup was not called. "
                "Please use 'async with TikTokApi()' or call 'await api.close_sessions()' "
                "explicitly to avoid resource leaks."
            )
```

This safety net detects resource leaks but should not be relied upon. Always use explicit cleanup.

Sources: [TikTokApi/tiktok.py:120-137]()

### Auto-Cleanup During Operations

When `_auto_cleanup_dead_sessions=True` (default), invalid sessions are automatically removed from the pool as they fail, preventing memory accumulation.

Sources: [TikTokApi/tiktok.py:89](), [TikTokApi/tiktok.py:228-238]()

## Common Issues and Solutions

When working with sessions, users may encounter several common issues:

| Issue | Description | Solution |
|-------|-------------|----------|
| Empty Response | TikTok returns an empty response, detecting bot activity | Use headless=False, try webkit browser, consider using a proxy |
| msToken Missing | Failed to obtain msToken from TikTok | Provide msTokens manually when creating sessions |
| Timeout Errors | Playwright navigation times out | Increase timeout value, use a different proxy |
| Session Creation Failure | Unable to create sessions | Verify Playwright is installed properly, check proxy settings |
| Resource Leaks | Browser resources not properly cleaned up | Always use API in an async context manager or explicitly call close_sessions() |

Sources: [TikTokApi/tiktok.py:140-229](), [README.md:102-110]()

## Best Practices

For optimal session management when using the TikTokApi:

1. **Use context manager**: Always use the API with an async context manager to ensure proper resource cleanup
2. **Provide msTokens**: When possible, provide msTokens when creating sessions for better reliability
3. **Use proxies**: Rotating proxies help avoid rate limiting and IP blocking
4. **Adjust session count**: Use an appropriate number of sessions based on your workload
5. **Suppress resource loading**: Use suppress_resource_load_types to speed up page loading
6. **Balance headless mode**: Non-headless browsers are less likely to be detected but use more resources

Sources: [README.md:124-133](), [TikTokApi/tiktok.py:230-307]()

---

# Page: Browser Automation with Playwright

# Browser Automation with Playwright

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



This document explains how the TikTok-Api library uses Playwright for browser automation to interact with TikTok's web platform. It covers browser initialization, stealth measures, cookie management, JavaScript execution, and why this approach is necessary for circumventing TikTok's bot detection systems.

For information about session lifecycle management and session pool operations, see [Session Management & Lifecycle](#2.2). For details on the request pipeline and X-Bogus signature generation, see [Request Pipeline & X-Bogus Signing](#2.4).

## Why Browser Automation is Required

TikTok implements sophisticated anti-bot measures that make traditional HTTP client libraries insufficient for data retrieval. The platform requires:

| Requirement | Traditional HTTP Client | Browser Automation |
|------------|------------------------|-------------------|
| JavaScript execution for security headers | ❌ Cannot execute JS | ✅ Full JS environment |
| Browser fingerprinting resistance | ❌ Easily detectable | ✅ Real browser fingerprint |
| Cookie-based session management | ⚠️ Partial support | ✅ Full cookie handling |
| Dynamic X-Bogus signature generation | ❌ Cannot access `window.byted_acrawler` | ✅ Browser context available |
| Human-like behavior simulation | ❌ No interaction capability | ✅ Mouse movement, scrolling |

Playwright provides a programmatic interface to control Chromium, Firefox, or WebKit browsers, allowing the library to:
- Execute JavaScript in a real browser context to generate security signatures
- Maintain authenticated sessions through browser cookies
- Simulate human-like behavior to avoid detection
- Access TikTok's internal JavaScript functions (e.g., `window.byted_acrawler.frontierSign`)

Sources: [TikTokApi/tiktok.py:11-20](), [README.md:102-104]()

## Playwright Architecture in TikTokApi

The library uses Playwright to manage browser instances and sessions through a three-tier hierarchy:

```mermaid
graph TD
    TikTokApi["TikTokApi Instance"]
    Playwright["playwright: Playwright<br/>(async_playwright)"]
    Browser["browser: Browser<br/>(Chromium/Firefox/WebKit)"]
    Context1["BrowserContext 1<br/>(proxy, cookies)"]
    Context2["BrowserContext 2<br/>(proxy, cookies)"]
    ContextN["BrowserContext N"]
    Page1["Page 1<br/>(stealth applied)"]
    Page2["Page 2<br/>(stealth applied)"]
    PageN["Page N"]
    Session1["TikTokPlaywrightSession 1<br/>(context, page, ms_token)"]
    Session2["TikTokPlaywrightSession 2"]
    SessionN["TikTokPlaywrightSession N"]
    
    TikTokApi -->|"owns"| Playwright
    TikTokApi -->|"owns"| Browser
    TikTokApi -->|"manages pool of"| Session1
    TikTokApi -->|"manages pool of"| Session2
    TikTokApi -->|"manages pool of"| SessionN
    
    Playwright -->|"creates"| Browser
    Browser -->|"creates"| Context1
    Browser -->|"creates"| Context2
    Browser -->|"creates"| ContextN
    Context1 -->|"creates"| Page1
    Context2 -->|"creates"| Page2
    ContextN -->|"creates"| PageN
    
    Session1 -->|"wraps"| Context1
    Session1 -->|"wraps"| Page1
    Session2 -->|"wraps"| Context2
    Session2 -->|"wraps"| Page2
    SessionN -->|"wraps"| ContextN
    SessionN -->|"wraps"| PageN
```

**TikTokPlaywrightSession Dataclass Structure**

The `TikTokPlaywrightSession` dataclass encapsulates all components needed for a browser session:

| Field | Type | Purpose |
|-------|------|---------|
| `context` | `BrowserContext` | Isolated browser context with cookies and proxy |
| `page` | `Page` | Browser page for navigation and JS execution |
| `proxy` | `str` | Proxy configuration if used |
| `params` | `dict` | Session-specific request parameters (device_id, etc.) |
| `headers` | `dict` | Request headers extracted from browser |
| `ms_token` | `str` | TikTok authentication token from cookies |
| `base_url` | `str` | Starting URL (default: "https://www.tiktok.com") |
| `is_valid` | `bool` | Session health status flag |

Sources: [TikTokApi/tiktok.py:44-56](), [TikTokApi/tiktok.py:106-107]()

## Browser and Context Initialization

### Browser Launch Process

The `create_sessions` method initializes the Playwright browser based on configuration:

```mermaid
sequenceDiagram
    participant API as TikTokApi.create_sessions()
    participant PW as async_playwright()
    participant Browser as Browser Instance
    
    API->>PW: start()
    PW-->>API: Playwright instance
    
    alt browser == "chromium"
        API->>Browser: playwright.chromium.launch(<br/>headless, args, proxy, executable_path)
    else browser == "firefox"
        API->>Browser: playwright.firefox.launch(...)
    else browser == "webkit"
        API->>Browser: playwright.webkit.launch(...)
    else custom browser_context_factory
        API->>Browser: browser_context_factory(playwright)
    end
    
    Browser-->>API: Browser instance
    
    Note over API: Store in self.playwright<br/>and self.browser
```

**Browser Selection Logic**

| Browser | Line Reference | Use Case |
|---------|---------------|----------|
| Chromium (default) | [TikTokApi/tiktok.py:517-526]() | Best compatibility, supports headless mode with `--headless=new` |
| Firefox | [TikTokApi/tiktok.py:527-533]() | Alternative browser, may bypass different detection systems |
| WebKit | [TikTokApi/tiktok.py:534-540]() | Safari engine, useful for iOS-like fingerprints |
| Custom | [TikTokApi/tiktok.py:515-516]() | Via `browser_context_factory` parameter |

**Headless Mode Configuration**

For Chromium, headless mode is implemented using the `--headless=new` argument rather than Playwright's built-in `headless=True` parameter:

```python
# Lines 518-520 show the headless configuration
if headless and override_browser_args is None:
    override_browser_args = ["--headless=new"]
    headless = False  # managed by the arg
```

This approach uses Chrome's newer headless implementation which is harder to detect than the traditional headless mode.

Sources: [TikTokApi/tiktok.py:514-542](), [TikTokApi/tiktok.py:429-503]()

### Browser Context Creation

Each session gets an isolated `BrowserContext` that maintains independent cookies, storage, and network state:

```mermaid
flowchart TD
    Start["__create_session() called"]
    CheckFactory{"browser_context_factory<br/>provided?"}
    UseFactory["context = browser"]
    CreateContext["context = browser.new_context(<br/>proxy, context_options)"]
    AddCookies{"cookies or<br/>ms_token provided?"}
    FormatCookies["Format cookies with<br/>name, value, domain, path"]
    InjectCookies["context.add_cookies(<br/>formatted_cookies)"]
    CreatePage["Create and configure page"]
    
    Start --> CheckFactory
    CheckFactory -->|Yes| UseFactory
    CheckFactory -->|No| CreateContext
    UseFactory --> AddCookies
    CreateContext --> AddCookies
    AddCookies -->|Yes| FormatCookies
    FormatCookies --> InjectCookies
    InjectCookies --> CreatePage
    AddCookies -->|No| CreatePage
```

The context creation includes:
1. **Proxy configuration**: Applied per-context for isolation
2. **Cookie injection**: Pre-load authentication tokens before navigation
3. **Context options**: Custom settings like viewport, user agent, etc.

Sources: [TikTokApi/tiktok.py:334-348]()

## Stealth Measures and Bot Detection Avoidance

### Stealth Plugin Application

The library uses `playwright-stealth` to modify browser properties that TikTok checks for bot detection:

```mermaid
graph LR
    Page["Playwright Page"]
    Stealth["stealth_async(page)"]
    Modifications["Browser Property Modifications"]
    
    subgraph "Modified Properties"
        WebDriver["navigator.webdriver = undefined"]
        Permissions["navigator.permissions override"]
        Plugins["navigator.plugins population"]
        Languages["navigator.languages"]
        Chrome["window.chrome object"]
    end
    
    Page --> Stealth
    Stealth --> Modifications
    Modifications --> WebDriver
    Modifications --> Permissions
    Modifications --> Plugins
    Modifications --> Languages
    Modifications --> Chrome
```

The stealth plugin is applied immediately after page creation but before navigation:

- **Import**: [TikTokApi/stealth.py]() (imported at line 26)
- **Application**: [TikTokApi/tiktok.py:354]() - `await stealth_async(page)`

This happens inside the `__create_session` method when `page_factory` is not provided, ensuring all automated browser characteristics are masked before TikTok's JavaScript can detect them.

Sources: [TikTokApi/tiktok.py:26](), [TikTokApi/tiktok.py:350-355]()

### User Behavior Simulation

After page load, the library simulates human-like mouse movements to avoid behavioral detection:

```mermaid
sequenceDiagram
    participant Session as __create_session()
    participant Page as page: Page
    participant Mouse as page.mouse
    participant Network as Network State
    
    Session->>Page: goto(url)
    Page-->>Session: Navigation complete
    
    Note over Session: Generate random coordinates
    Note over Session: x, y = random(0-50)
    Note over Session: a, b = random(1-50, 100-200)
    
    Session->>Mouse: move(x, y)
    Session->>Network: wait_for_load_state("networkidle")
    Network-->>Session: Network idle
    Session->>Mouse: move(a, b)
    
    Note over Session: Simulates scroll-like<br/>mouse interaction
```

The simulation includes:
- **Initial mouse movement**: Random position (0-50, 0-50 pixels)
- **Network idle wait**: Ensures page fully loaded
- **Second mouse movement**: Simulates user scrolling (1-50, 100-200 pixels)

These movements create realistic browser events that TikTok's monitoring systems expect from human users.

Sources: [TikTokApi/tiktok.py:382-388]()

### Resource Load Suppression

For improved performance and reduced detection surface, the library can suppress loading of specific resource types:

```python
# If suppress_resource_load_types is specified
if suppress_resource_load_types is not None:
    await page.route(
        "**/*",
        lambda route, request: (
            route.abort()
            if request.resource_type in suppress_resource_load_types
            else route.continue_()
        ),
    )
```

Common resource types to suppress: `image`, `stylesheet`, `font`, `media` - these are not needed for API requests but slow down page loads.

Sources: [TikTokApi/tiktok.py:369-377](), [TikTokApi/tiktok.py:475]()

## Cookie Management

### msToken Extraction and Management

The `msToken` is a critical authentication token that TikTok uses to verify session authenticity:

```mermaid
flowchart TD
    Start["Session Creation"]
    ProvidedCheck{"ms_token<br/>provided?"}
    InjectCookie["Inject ms_token into<br/>context.add_cookies()"]
    Navigate["Navigate to TikTok"]
    Wait["Sleep after navigation<br/>(default 1 second)"]
    ReadCookies["Read cookies from<br/>context.cookies()"]
    ExtractToken["Extract msToken<br/>from cookies"]
    TokenCheck{"msToken<br/>found?"}
    StoreToken["Store in session.ms_token"]
    LogWarning["Log warning:<br/>'consider specifying ms_tokens'"]
    Complete["Session ready"]
    
    Start --> ProvidedCheck
    ProvidedCheck -->|Yes| InjectCookie
    ProvidedCheck -->|No| Navigate
    InjectCookie --> Navigate
    Navigate --> Wait
    Wait --> ReadCookies
    ReadCookies --> ExtractToken
    ExtractToken --> TokenCheck
    TokenCheck -->|Yes| StoreToken
    TokenCheck -->|No| LogWarning
    StoreToken --> Complete
    LogWarning --> Complete
```

**Cookie Helper Methods**

| Method | Purpose | Line Reference |
|--------|---------|---------------|
| `get_session_cookies(session)` | Retrieve all cookies from a session context | [TikTokApi/tiktok.py:697-708]() |
| `set_session_cookies(session, cookies)` | Add cookies to a session context | [TikTokApi/tiktok.py:687-695]() |

The cookie retrieval converts Playwright's cookie format to a simple dictionary:

```python
async def get_session_cookies(self, session):
    cookies = await session.context.cookies()
    return {cookie["name"]: cookie["value"] for cookie in cookies}
```

Sources: [TikTokApi/tiktok.py:329-410](), [TikTokApi/tiktok.py:687-708]()

### Cookie Injection During Session Creation

When creating sessions, cookies (including `msToken`) can be provided upfront:

```mermaid
graph TB
    Input["cookies dict or ms_token"]
    Process["__create_session()"]
    
    subgraph "Cookie Processing"
        CheckMsToken{"ms_token<br/>provided?"}
        CreateDict["cookies = cookies or {}"]
        AddMsToken["cookies['msToken'] = ms_token"]
        Format["Format for Playwright:<br/>{name, value, domain, path}"]
        Inject["context.add_cookies(<br/>formatted_cookies)"]
    end
    
    Output["Cookies active before navigation"]
    
    Input --> Process
    Process --> CheckMsToken
    CheckMsToken -->|Yes| CreateDict
    CreateDict --> AddMsToken
    CheckMsToken -->|No| Format
    AddMsToken --> Format
    Format --> Inject
    Inject --> Output
```

Cookie formatting for Playwright requires:
- `name`: Cookie name
- `value`: Cookie value  
- `domain`: Extracted from URL using `urlparse(url).netloc`
- `path`: Always "/"

This ensures cookies are available during the initial page load, avoiding the need to reload after setting cookies.

Sources: [TikTokApi/tiktok.py:329-348]()

## JavaScript Execution Environment

### JavaScript Fetch Script Generation

The library generates JavaScript code to execute fetch requests from within the browser context:

```mermaid
classDiagram
    class TikTokApi {
        +generate_js_fetch(method, url, headers) str
        +run_fetch_script(url, headers) any
    }
    
    class JavaScriptTemplate {
        <<generated>>
        +fetch(url, options)
        +Promise resolve/reject
        +response.text()
    }
    
    class PlaywrightPage {
        +evaluate(js_script)
    }
    
    TikTokApi --> JavaScriptTemplate: generates
    TikTokApi --> PlaywrightPage: executes via
    JavaScriptTemplate --> PlaywrightPage: evaluated in
```

The `generate_js_fetch` method creates a JavaScript function that:
1. Uses the browser's native `fetch()` API
2. Returns a Promise for async execution
3. Converts the response to text
4. Handles errors through rejection

**Generated Script Structure**:

```javascript
() => {
    return new Promise((resolve, reject) => {
        fetch('{url}', { method: '{method}', headers: {headers_json} })
            .then(response => response.text())
            .then(data => resolve(data))
            .catch(error => reject(error.message));
    });
}
```

Sources: [TikTokApi/tiktok.py:652-664]()

### Executing Fetch Requests via Browser

The `run_fetch_script` method executes the generated JavaScript in a browser page:

```mermaid
sequenceDiagram
    participant Caller as API Method
    participant API as TikTokApi
    participant Gen as generate_js_fetch()
    participant Session as TikTokPlaywrightSession
    participant Page as page.evaluate()
    participant Browser as Browser Context
    participant TikTok as TikTok Server
    
    Caller->>API: run_fetch_script(url, headers)
    API->>API: _get_valid_session_index()
    API->>Gen: generate_js_fetch("GET", url, headers)
    Gen-->>API: js_script
    
    API->>Session: Get session.page
    API->>Page: evaluate(js_script)
    Page->>Browser: Execute in browser context
    Browser->>TikTok: Native fetch() request
    TikTok-->>Browser: Response
    Browser-->>Page: Response text
    Page-->>API: result (string or dict)
    
    alt Session died during operation
        Page--xAPI: PlaywrightError
        API->>API: _mark_session_invalid(session)
        API-->>Caller: Raise exception
    end
    
    API-->>Caller: Return result
```

This approach provides several advantages:
- **Correct headers**: Browser automatically includes standard headers
- **Cookie handling**: Browser manages cookies automatically
- **TLS fingerprint**: Uses the browser's genuine TLS fingerprint
- **JavaScript environment**: Access to TikTok's client-side code

Sources: [TikTokApi/tiktok.py:710-736]()

### X-Bogus Generation via Browser JavaScript

The most critical JavaScript execution is X-Bogus signature generation:

```mermaid
flowchart TD
    Start["generate_x_bogus(url)"]
    GetSession["Get valid session"]
    WaitFunction["page.wait_for_function(<br/>'window.byted_acrawler !== undefined')"]
    
    subgraph "Retry Logic"
        CheckTimeout{"Timeout?"}
        IncrementAttempts["attempts++"]
        MaxCheck{"attempts >= 5?"}
        RaiseError["Raise TimeoutError"]
        TryReload["Navigate to random TikTok URL"]
    end
    
    Evaluate["page.evaluate(<br/>'window.byted_acrawler.frontierSign(url)')"]
    Return["Return X-Bogus signature"]
    
    SessionError{"PlaywrightError?"}
    MarkInvalid["_mark_session_invalid()"]
    
    Start --> GetSession
    GetSession --> WaitFunction
    WaitFunction --> CheckTimeout
    CheckTimeout -->|Timeout| IncrementAttempts
    IncrementAttempts --> MaxCheck
    MaxCheck -->|Yes| RaiseError
    MaxCheck -->|No| TryReload
    TryReload --> WaitFunction
    CheckTimeout -->|Success| Evaluate
    Evaluate --> SessionError
    SessionError -->|Yes| MarkInvalid
    MarkInvalid --> RaiseError
    SessionError -->|No| Return
```

**Critical Details**:

1. **Waiting for TikTok's JavaScript**: The method waits for `window.byted_acrawler` to be defined, with randomized timeout (5-20 seconds) to avoid detection patterns.

2. **Retry mechanism**: If the object isn't available, it navigates to different TikTok URLs to trigger script loading:
   - https://www.tiktok.com/foryou
   - https://www.tiktok.com
   - https://www.tiktok.com/@tiktok

3. **Signature generation**: Calls TikTok's own `frontierSign()` function with the URL to generate the X-Bogus value.

4. **Error handling**: If the session dies during execution, it's marked invalid and potentially recovered.

Sources: [TikTokApi/tiktok.py:738-785]()

## Page Navigation and Timeout Configuration

### Navigation Strategy

The session creation process includes intelligent navigation handling:

```mermaid
flowchart TD
    PageCreated["Page created"]
    InitialGoto["page.goto(starting_url)"]
    CheckURL{"'tiktok' in<br/>page.url?"}
    FallbackGoto["page.goto('https://www.tiktok.com')"]
    SetupHandler["Setup request handler"]
    SetTimeout["page.set_default_navigation_timeout(<br/>timeout)"]
    Complete["Navigation complete"]
    
    PageCreated --> InitialGoto
    InitialGoto --> CheckURL
    CheckURL -->|No| FallbackGoto
    CheckURL -->|Yes| SetupHandler
    FallbackGoto --> SetupHandler
    SetupHandler --> SetTimeout
    SetTimeout --> Complete
```

**Navigation Parameters**:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `starting_url` | "https://www.tiktok.com" | Initial page to load |
| `timeout` | 30000 (30 seconds) | Navigation timeout in milliseconds |

The double-navigation pattern ensures the session is on a TikTok domain even if custom URLs are provided, which is necessary for cookie scoping and JavaScript availability.

Sources: [TikTokApi/tiktok.py:355-380]()

### Request Header Extraction

During navigation, the library captures request headers for later use:

```python
# Lines 361-367
request_headers = None

def handle_request(request):
    nonlocal request_headers
    request_headers = request.headers

page.once("request", handle_request)
```

The `once` listener captures headers from the first request, which includes:
- User-Agent
- Accept headers
- Accept-Language
- Browser-specific headers

These headers are stored in `session.headers` and merged with request-specific headers during API calls.

Sources: [TikTokApi/tiktok.py:360-367]()

## Session Parameters Generation

### Browser Property Extraction

The `__set_session_params` method extracts browser properties to create request parameters that match the browser fingerprint:

```mermaid
graph TD
    Session["TikTokPlaywrightSession"]
    
    subgraph "JavaScript Evaluation"
        UserAgent["navigator.userAgent"]
        Language["navigator.language"]
        Platform["navigator.platform"]
        Timezone["Intl.DateTimeFormat()<br/>.resolvedOptions().timeZone"]
    end
    
    subgraph "Random Generation"
        DeviceID["device_id: 19-digit random"]
        HistoryLen["history_len: 1-10"]
        ScreenHeight["screen_height: 600-1080"]
        ScreenWidth["screen_width: 800-1920"]
    end
    
    subgraph "Session Parameters"
        Aid["aid: 1988"]
        AppName["app_name: tiktok_web"]
        Region["region: US"]
        OtherParams["20+ additional parameters"]
    end
    
    Session --> UserAgent
    Session --> Language
    Session --> Platform
    Session --> Timezone
    Session --> DeviceID
    Session --> HistoryLen
    Session --> ScreenHeight
    Session --> ScreenWidth
    
    UserAgent --> Aid
    Language --> Aid
    Platform --> Aid
    Timezone --> Aid
    DeviceID --> AppName
    HistoryLen --> AppName
    ScreenHeight --> AppName
    ScreenWidth --> AppName
    
    Aid --> OtherParams
    AppName --> OtherParams
    Region --> OtherParams
    OtherParams --> Session
```

**Key Parameters Extracted**:

| Parameter | Source | Example Value |
|-----------|--------|---------------|
| `browser_version` | `navigator.userAgent` | Full UA string |
| `browser_language` | `navigator.language` | "en-US" |
| `browser_platform` | `navigator.platform` | "MacIntel", "Win32" |
| `tz_name` | `Intl.DateTimeFormat()` | "America/New_York" |
| `device_id` | Random generation | "1234567890123456789" |
| `screen_height` | Random (600-1080) | "1080" |
| `screen_width` | Random (800-1920) | "1920" |

These parameters are included in every API request to TikTok, providing a consistent fingerprint that matches the browser session.

Sources: [TikTokApi/tiktok.py:138-181]()

## Custom Browser and Page Factories

### Advanced Session Customization

For use cases requiring custom initialization (e.g., login flows, CAPTCHA solving), the library supports factory functions:

```mermaid
graph TB
    CreateSessions["create_sessions()"]
    
    subgraph "Standard Path"
        DefaultBrowser["playwright.chromium.launch()"]
        DefaultContext["browser.new_context()"]
        DefaultPage["context.new_page()"]
        ApplyStealth["stealth_async(page)"]
        DefaultGoto["page.goto(url)"]
    end
    
    subgraph "Custom Browser Factory Path"
        BrowserFactory["browser_context_factory(playwright)"]
        CustomBrowser["User-defined browser/context"]
    end
    
    subgraph "Custom Page Factory Path"
        PageFactory["page_factory(context)"]
        CustomPage["User-defined page setup"]
    end
    
    CreateSessions --> BrowserFactory
    CreateSessions --> DefaultBrowser
    
    DefaultBrowser --> DefaultContext
    DefaultContext --> PageFactory
    DefaultContext --> DefaultPage
    
    DefaultPage --> ApplyStealth
    ApplyStealth --> DefaultGoto
    
    BrowserFactory --> CustomBrowser
    CustomBrowser --> PageFactory
    CustomBrowser --> DefaultPage
    
    PageFactory --> CustomPage
```

**Factory Function Signatures**:

```python
# Browser context factory
async def browser_context_factory(playwright: Playwright) -> BrowserContext:
    # Custom browser initialization
    return await custom_browser_setup(playwright)

# Page factory
async def page_factory(context: BrowserContext) -> Page:
    # Custom page initialization
    page = await context.new_page()
    await custom_page_setup(page)
    return page
```

When `page_factory` is provided, stealth measures and default navigation are skipped, giving full control to the user. When `browser_context_factory` is provided, the `browser` parameter is ignored entirely.

Sources: [TikTokApi/tiktok.py:322-325](), [TikTokApi/tiktok.py:338-355](), [TikTokApi/tiktok.py:478-502]()

## Resource Management and Cleanup

### Browser Resource Lifecycle

Proper resource management is critical to prevent memory leaks and zombie processes:

```mermaid
stateDiagram-v2
    [*] --> Created: TikTokApi()
    Created --> BrowserLaunched: create_sessions()
    
    state BrowserLaunched {
        [*] --> PlaywrightStarted
        PlaywrightStarted --> BrowserProcess
        BrowserProcess --> Contexts
        Contexts --> Pages
    }
    
    BrowserLaunched --> Closing: close_sessions()
    
    state Closing {
        [*] --> ClosePages
        ClosePages --> CloseContexts
        CloseContexts --> CloseBrowser
        CloseBrowser --> StopPlaywright
    }
    
    Closing --> [*]: Resources released
    
    note right of BrowserLaunched
        Resources stored in:
        - self.playwright
        - self.browser
        - self.sessions (list)
    end note
    
    note right of Closing
        Cleanup order matters:
        Pages → Contexts → Browser → Playwright
    end note
```

**Cleanup Method Reference**:

| Method | Purpose | Line Reference |
|--------|---------|---------------|
| `close_sessions()` | Close all sessions, browser, and Playwright | [TikTokApi/tiktok.py:612-650]() |
| `stop_playwright()` | Stop browser and Playwright only | [TikTokApi/tiktok.py:922-940]() |
| `__aexit__()` | Context manager cleanup | [TikTokApi/tiktok.py:1018-1023]() |

The `close_sessions` method iterates through all sessions, attempting to close pages and contexts even if some fail, ensuring maximum cleanup effort:

```python
for session in self.sessions:
    try:
        if session.page:
            await session.page.close()
    except Exception as e:
        self.logger.debug(f"Error closing page: {e}")
    
    try:
        if session.context:
            await session.context.close()
    except Exception as e:
        self.logger.debug(f"Error closing context: {e}")
```

The library also implements a destructor (`__del__`) that logs warnings if cleanup wasn't called, helping developers identify resource leaks.

Sources: [TikTokApi/tiktok.py:612-650](), [TikTokApi/tiktok.py:120-136]()

## Performance Considerations

### Concurrent Session Creation

Sessions are created concurrently using `asyncio.gather` to minimize initialization time:

```mermaid
sequenceDiagram
    participant API as create_sessions()
    participant Task1 as __create_session() 1
    participant Task2 as __create_session() 2
    participant TaskN as __create_session() N
    
    API->>Task1: Create concurrently
    API->>Task2: Create concurrently
    API->>TaskN: Create concurrently
    
    par Parallel Execution
        Task1->>Task1: Launch context<br/>Apply stealth<br/>Navigate<br/>Extract msToken
        Task2->>Task2: Launch context<br/>Apply stealth<br/>Navigate<br/>Extract msToken
        TaskN->>TaskN: Launch context<br/>Apply stealth<br/>Navigate<br/>Extract msToken
    end
    
    Task1-->>API: Session ready
    Task2-->>API: Session ready
    TaskN-->>API: Session ready
    
    Note over API: All sessions ready<br/>in ~same time as 1 session
```

This parallelization is critical because each session requires:
- Browser context launch (~1-2 seconds)
- Page navigation (~2-3 seconds)  
- msToken extraction delay (1+ second)

With 5 sessions, serial creation would take ~20-30 seconds, while concurrent creation takes ~4-6 seconds.

**Partial Session Creation**:

The `allow_partial_sessions` parameter enables resilient initialization:
- `allow_partial_sessions=False` (default): Fails if any session fails
- `allow_partial_sessions=True`: Succeeds if minimum sessions created
- `min_sessions`: Minimum required (defaults to 1)

This is useful in production environments where network issues or temporary blocks might prevent some sessions from initializing.

Sources: [TikTokApi/tiktok.py:544-610](), [TikTokApi/tiktok.py:482-483]()

### Resource Suppression

Suppressing unnecessary resource loads significantly improves performance:

| Resource Type | Impact if Loaded | Recommended to Suppress? |
|--------------|------------------|-------------------------|
| `document` | HTML pages | ❌ No (needed for navigation) |
| `script` | JavaScript files | ❌ No (needed for X-Bogus) |
| `xhr` / `fetch` | API requests | ❌ No (used by TikTok's JS) |
| `stylesheet` | CSS files | ✅ Yes (not needed for API) |
| `image` | Images | ✅ Yes (not needed for API) |
| `font` | Web fonts | ✅ Yes (not needed for API) |
| `media` | Video/audio | ✅ Yes (not needed for API) |

Suppressing images, stylesheets, and fonts can reduce page load time by 50-70% without affecting API functionality.

Sources: [TikTokApi/tiktok.py:369-377](), [TikTokApi/tiktok.py:475]()

---

# Page: Request Pipeline & X-Bogus Signing

# Request Pipeline & X-Bogus Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document explains the complete request execution pipeline in the TikTokApi library, from initial request to final response. The pipeline integrates session management, parameter merging, X-Bogus token generation, and browser-based fetch execution to successfully interact with TikTok's API endpoints. This page covers the `make_request` method flow, URL signing with X-Bogus generation, the `run_fetch_script` mechanism, and error handling with retries.

For information about session creation and lifecycle, see page 2.2. For browser automation details, see page 2.3.

Sources: [TikTokApi/tiktok.py:810-921]()

## Request Pipeline Architecture

The request pipeline in TikTokApi is implemented primarily through the `make_request` method, which orchestrates multiple subsystems to execute authenticated API calls. The pipeline handles session selection, parameter/header merging, authentication token management, URL signing, request execution via Playwright, and retry logic with exponential backoff.

### Complete Request Pipeline Flow

```mermaid
flowchart TD
    A["make_request(url, headers, params)"] --> B["_get_valid_session_index()"]
    B --> C["Merge session.params with params"]
    C --> D["Merge session.headers with headers"]
    D --> E{"msToken in params?"}
    E -->|No| F["Get msToken from session or cookies"]
    E -->|Yes| G["urlencode params"]
    F --> G
    G --> H["sign_url(encoded_url)"]
    H --> I["generate_x_bogus(url)"]
    I --> J["Append X-Bogus to URL"]
    J --> K["run_fetch_script(signed_url, headers)"]
    K --> L["generate_js_fetch(method, url, headers)"]
    L --> M["session.page.evaluate(js_script)"]
    M --> N{"Response valid?"}
    N -->|JSON with status_code=0| O["Return parsed data"]
    N -->|Empty or invalid| P{"Retries remaining?"}
    P -->|Yes| Q["Exponential backoff sleep"]
    Q --> B
    P -->|No| R["Raise exception"]
```

Sources: [TikTokApi/tiktok.py:810-921](), [TikTokApi/tiktok.py:787-808](), [TikTokApi/tiktok.py:738-785](), [TikTokApi/tiktok.py:710-736]()

## The make_request Method

The `make_request` method is the central orchestrator for all API requests. It accepts a URL, optional headers and parameters, and retry configuration, then executes the complete pipeline.

### Method Signature and Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | str | Required | Base API endpoint URL |
| `headers` | dict | None | Custom headers (merged with session headers) |
| `params` | dict | None | Query parameters (merged with session params) |
| `retries` | int | 3 | Number of retry attempts on failure |
| `exponential_backoff` | bool | True | Enable exponential backoff between retries |
| `session_index` | int | None | Optional specific session index to use |

### Session Selection and Parameter Merging

The pipeline begins by obtaining a valid session and merging its default parameters and headers with those provided in the request:

1. **Session Selection**: Calls `_get_valid_session_index()` to get a healthy session from the pool
2. **Parameter Merging**: Combines `session.params` with request-specific `params` (request params take precedence)
3. **Header Merging**: Combines `session.headers` with request-specific `headers`

```mermaid
sequenceDiagram
    participant C as "make_request"
    participant V as "_get_valid_session_index"
    participant S as "TikTokPlaywrightSession"
    
    C->>V: Get valid session
    V->>V: Validate sessions in pool
    V-->>C: Return (index, session)
    
    Note over C: Parameter Merging
    C->>C: params = {**session.params, **params}
    C->>C: headers = {**session.headers, **headers}
    
    Note over C: msToken Management
    C->>S: Check params.get("msToken")
    alt msToken not in params
        C->>S: Use session.ms_token
        alt session.ms_token is None
            C->>S: get_session_cookies(session)
            S-->>C: msToken from cookies
        end
    end
```

Sources: [TikTokApi/tiktok.py:836-863]()

### Authentication Token Management (msToken)

The `msToken` is a session-based authentication token required by TikTok. The pipeline attempts to obtain it from three sources, in order:

1. From the request `params` (if explicitly provided)
2. From `session.ms_token` (set during session creation)
3. From session cookies via `get_session_cookies(session)`

If all sources fail, a warning is logged and the request proceeds anyway (likely to fail).

Sources: [TikTokApi/tiktok.py:850-863]()

## URL Signing with X-Bogus

After parameter merging and encoding, the URL must be signed with an X-Bogus token before execution. This signing process is split between `sign_url` and `generate_x_bogus` methods.

### The sign_url Method

The `sign_url` method orchestrates the signing process:

1. Obtains a valid session (if not already provided)
2. Calls `generate_x_bogus(url, session_index=i)` to generate the token
3. Extracts the `"X-Bogus"` field from the result
4. Appends the X-Bogus token as a query parameter to the URL

```mermaid
flowchart LR
    A["sign_url(url)"] --> B["_get_valid_session_index()"]
    B --> C["generate_x_bogus(url, session_index)"]
    C --> D["Extract X-Bogus from result"]
    D --> E{"URL contains '?'?"}
    E -->|Yes| F["url += '&X-Bogus=' + x_bogus"]
    E -->|No| G["url += '?X-Bogus=' + x_bogus"]
    F --> H["Return signed URL"]
    G --> H
```

Sources: [TikTokApi/tiktok.py:787-808]()

### X-Bogus Token Generation

The X-Bogus token is a cryptographic signature generated by TikTok's own JavaScript code running in the browser. The `generate_x_bogus` method executes this code via Playwright.

#### X-Bogus Generation Algorithm

```mermaid
sequenceDiagram
    participant M as "make_request/sign_url"
    participant G as "generate_x_bogus"
    participant S as "TikTokPlaywrightSession"
    participant P as "session.page"
    
    M->>G: generate_x_bogus(url, session_index)
    G->>G: _get_valid_session_index()
    
    Note over G: Wait for TikTok JavaScript
    loop Max 5 attempts
        G->>P: wait_for_function("window.byted_acrawler !== undefined")
        alt Timeout
            G->>P: page.goto(random TikTok URL)
        else Success
            Note over G: acrawler loaded, break loop
        end
    end
    
    G->>P: evaluate('window.byted_acrawler.frontierSign(url)')
    P->>P: Execute TikTok's signing function
    P-->>G: {"X-Bogus": "signed_value", ...}
    G-->>M: Return result dict
```

The implementation performs these steps:

1. **Session Validation**: Obtains a valid session using `_get_valid_session_index()`
2. **JavaScript Library Check**: Waits for `window.byted_acrawler` to be defined (up to 5-20 seconds)
3. **Fallback Navigation**: If acrawler isn't loaded after timeout, navigates to various TikTok URLs:
   - `https://www.tiktok.com/foryou`
   - `https://www.tiktok.com`
   - `https://www.tiktok.com/@tiktok`
4. **Token Generation**: Executes `window.byted_acrawler.frontierSign(url)` in the browser context
5. **Result Return**: Returns a dict containing the `"X-Bogus"` field

Sources: [TikTokApi/tiktok.py:738-785]()

### Session Failure During X-Bogus Generation

If a `PlaywrightError` occurs during X-Bogus generation (indicating the session died), the method:

1. Logs an error: `"Session died during x-bogus generation"`
2. Calls `_mark_session_invalid(session)` to clean up the session
3. Re-raises the exception to trigger retry logic in `make_request`

Sources: [TikTokApi/tiktok.py:770-774](), [TikTokApi/tiktok.py:781-785]()

## Request Execution via run_fetch_script

After URL signing, the actual HTTP request is executed using `run_fetch_script`, which runs a JavaScript `fetch()` call inside the browser context. This approach is necessary because TikTok's anti-bot measures detect and block requests made with standard HTTP libraries.

### The run_fetch_script Method

The `run_fetch_script` method bridges between Python code and browser-executed JavaScript:

```mermaid
flowchart TD
    A["run_fetch_script(url, headers)"] --> B["generate_js_fetch('GET', url, headers)"]
    B --> C["_get_valid_session_index()"]
    C --> D["session.page.evaluate(js_script)"]
    D --> E["Browser executes fetch()"]
    E --> F["Return response text"]
    
    D -.->|PlaywrightError| G["_mark_session_invalid(session)"]
    G --> H["Re-raise exception"]
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | str | Fully signed URL with X-Bogus parameter |
| `headers` | dict | Merged session and request headers |
| `session_index` | int (optional) | Specific session to use |

Sources: [TikTokApi/tiktok.py:710-736]()

### JavaScript Fetch Generation

The `generate_js_fetch` method creates a JavaScript snippet that will be executed in the browser:

```javascript
() => {
    return new Promise((resolve, reject) => {
        fetch('url', { method: 'GET', headers: {headers_json} })
            .then(response => response.text())
            .then(data => resolve(data))
            .catch(error => reject(error.message));
    });
}
```

This JavaScript:
1. Creates a Promise-based wrapper around `fetch()`
2. Calls `fetch()` with the specified method (always 'GET' currently) and headers
3. Converts the response to text via `.text()`
4. Resolves with the response data or rejects with error message

Sources: [TikTokApi/tiktok.py:652-664]()

### Browser-Based Fetch Execution

The generated JavaScript is executed in the browser via Playwright's `page.evaluate()`:

```python
result = await session.page.evaluate(js_script)
```

This execution:
- Runs in the full browser context with cookies, session state, and TikTok's JavaScript
- Appears to TikTok as a legitimate browser request
- Returns the response as a string (typically JSON)

If a `PlaywrightError` occurs during evaluation:
1. The error is logged: `"Session failed during fetch"`
2. The session is marked invalid via `_mark_session_invalid(session)`
3. The exception is re-raised to trigger retry logic

Sources: [TikTokApi/tiktok.py:729-736]()

## Response Handling and Retry Logic

After the fetch executes, `make_request` processes the response and implements retry logic for failures.

### Response Processing

The response text from `run_fetch_script` goes through several validation stages:

1. **Null Check**: If `result is None`, raise exception
2. **Empty Response Check**: If `result == ""`, raise `EmptyResponseException` with message about bot detection
3. **JSON Parsing**: Attempt to parse result as JSON via `json.loads(result)`
4. **Status Code Check**: Verify `data.get("status_code") == 0`

```mermaid
flowchart TD
    A["Response from run_fetch_script"] --> B{"result is None?"}
    B -->|Yes| C["Raise Exception"]
    B -->|No| D{"result == ''?"}
    D -->|Yes| E["Raise EmptyResponseException"]
    D -->|No| F["json.loads(result)"]
    F --> G{"status_code == 0?"}
    G -->|Yes| H["Return data dict"]
    G -->|No| I["Log error, continue to retry"]
    
    F -.->|JSONDecodeError| J{"retry_count < retries?"}
    J -->|Yes| K["Retry with backoff"]
    J -->|No| L["Raise InvalidJSONException"]
```

Sources: [TikTokApi/tiktok.py:876-893]()

### Retry Mechanism with Exponential Backoff

The retry logic handles transient failures and session issues:

| Retry Trigger | Action |
|---------------|--------|
| JSON decode error | Sleep and retry (up to `retries` times) |
| `PlaywrightError` | Mark session invalid, get new session, retry |
| Empty response | Retry with backoff |
| Session recovery fails | Raise exception after max attempts |

**Exponential Backoff Calculation**:
- When `exponential_backoff=True`: Sleep for `2^retry_count` seconds
- When `exponential_backoff=False`: Sleep for 1 second

```python
if exponential_backoff:
    await asyncio.sleep(2**retry_count)  # 2, 4, 8 seconds...
else:
    await asyncio.sleep(1)
```

Sources: [TikTokApi/tiktok.py:868-901]()

### Session Failure Handling

When a `PlaywrightError` occurs during request execution:

1. **Error Logging**: `"Playwright error during request: {e}"`
2. **Session Invalidation**: Call `_mark_session_invalid(session)`
3. **Retry with New Session**: If retries remain, get a new valid session via `_get_valid_session_index()`
4. **Exception Propagation**: If all retries exhausted, re-raise the exception

```mermaid
sequenceDiagram
    participant M as "make_request"
    participant R as "run_fetch_script"
    participant S as "Session"
    
    M->>R: Execute request (attempt 1)
    R->>S: session.page.evaluate()
    S-->>R: PlaywrightError
    R-->>M: Raise exception
    
    Note over M: Catch PlaywrightError
    M->>M: _mark_session_invalid(session)
    M->>M: Log retry message
    M->>M: _get_valid_session_index()
    
    M->>R: Execute request (attempt 2)
    R->>S: session.page.evaluate()
    S-->>R: Success
    R-->>M: Return data
```

Sources: [TikTokApi/tiktok.py:902-920]()

## Session Parameters and Headers

Each `TikTokPlaywrightSession` has default parameters and headers that are merged into every request. These defaults are set during session creation by `__set_session_params`.

### Session Parameters Structure

The session parameters simulate a legitimate browser environment:

| Parameter | Source | Example Value |
|-----------|--------|---------------|
| `aid` | Static | `"1988"` |
| `app_name` | Static | `"tiktok_web"` |
| `device_platform` | Static | `"web_pc"` |
| `channel` | Static | `"tiktok_web"` |
| `browser_name` | Static | `"Mozilla"` |
| `app_language` | `navigator.language` | `"en-US"` |
| `browser_language` | `navigator.language` | `"en-US"` |
| `browser_platform` | `navigator.platform` | `"Win32"` |
| `browser_version` | `navigator.userAgent` | Full user agent string |
| `device_id` | Random | Random 19-digit number |
| `history_len` | Random | Random 1-10 |
| `screen_height` | Random | Random 600-1080 |
| `screen_width` | Random | Random 800-1920 |
| `tz_name` | `Intl.DateTimeFormat()` | `"America/New_York"` |
| `region` | Static | `"US"` |

These parameters are extracted from the browser context using JavaScript evaluation:

```python
user_agent = await session.page.evaluate("() => navigator.userAgent")
language = await session.page.evaluate("() => navigator.language || navigator.userLanguage")
timezone = await session.page.evaluate("() => Intl.DateTimeFormat().resolvedOptions().timeZone")
```

Sources: [TikTokApi/tiktok.py:138-181]()

### Session Headers

The session headers are captured from actual browser requests made to TikTok:

1. During session creation, a request handler is registered: `page.once("request", handle_request)`
2. The handler captures `request.headers` from the first request
3. These headers are stored in `session.headers`
4. They include authentic browser headers like `User-Agent`, `Accept`, `Accept-Language`, etc.

Sources: [TikTokApi/tiktok.py:360-368](), [TikTokApi/tiktok.py:395]()

## Complete Request Pipeline Example

Here's how all components work together when an API entity calls `make_request`:

```mermaid
sequenceDiagram
    participant E as "Entity (User/Video/etc)"
    participant M as "make_request"
    participant V as "_get_valid_session_index"
    participant S as "sign_url"
    participant G as "generate_x_bogus"
    participant R as "run_fetch_script"
    participant P as "session.page"
    participant T as "TikTok Server"
    
    E->>M: make_request(url="/api/user/detail/", params={...})
    
    Note over M: Step 1: Session & Parameter Setup
    M->>V: Get valid session
    V-->>M: (index, session)
    M->>M: Merge session.params with params
    M->>M: Merge session.headers with headers
    M->>M: Add msToken to params
    
    Note over M: Step 2: URL Construction
    M->>M: urlencode params into URL
    
    Note over M: Step 3: URL Signing
    M->>S: sign_url(encoded_url, session_index)
    S->>G: generate_x_bogus(url, session_index)
    G->>P: wait_for_function("window.byted_acrawler")
    P-->>G: acrawler ready
    G->>P: evaluate("window.byted_acrawler.frontierSign(url)")
    P-->>G: {"X-Bogus": "value"}
    G-->>S: Return result
    S->>S: Append X-Bogus to URL
    S-->>M: Signed URL
    
    Note over M: Step 4: Request Execution
    M->>R: run_fetch_script(signed_url, headers, session_index)
    R->>R: generate_js_fetch("GET", signed_url, headers)
    R->>P: evaluate(js_fetch_script)
    P->>T: JavaScript fetch() with headers
    T-->>P: JSON response
    P-->>R: Response text
    R-->>M: Result string
    
    Note over M: Step 5: Response Processing
    M->>M: json.loads(result)
    M->>M: Validate status_code == 0
    M-->>E: Return data dict
```

Sources: [TikTokApi/tiktok.py:810-921]()

## Error Scenarios and Handling

### Common Failure Modes

| Error Type | Detection | Handling |
|------------|-----------|----------|
| `PlaywrightError` during fetch | Exception raised by `page.evaluate()` | Mark session invalid, get new session, retry |
| Empty response (`""`) | `result == ""` check | Raise `EmptyResponseException`, retry with backoff |
| Invalid JSON | `json.decoder.JSONDecodeError` | Log error, retry with backoff |
| X-Bogus generation timeout | `TimeoutError` from `wait_for_function` | Navigate to TikTok URLs to load acrawler, retry |
| No valid sessions available | All sessions fail validation | Raise exception with recovery instructions |
| `status_code != 0` in response | Check parsed JSON | Log error, return data anyway (caller handles) |

Sources: [TikTokApi/tiktok.py:876-920](), [TikTokApi/tiktok.py:746-774]()

### Best Practices for Reliable Requests

1. **Create Multiple Sessions**: Use `num_sessions=5` or higher for concurrent request capacity and fault tolerance
2. **Provide msTokens**: Supply `ms_tokens` list during session creation for better authentication success
3. **Enable Session Recovery**: Keep `enable_session_recovery=True` (default) for automatic session pool maintenance
4. **Use Proxies**: Configure proxy provider to avoid rate limiting and IP blocks
5. **Handle Retries**: Let `make_request` handle retries automatically via `retries=3` default
6. **Monitor Session Health**: Use `api.health_check()` to monitor session pool status

Sources: [TikTokApi/tiktok.py:429-503](), [TikTokApi/tiktok.py:980-1013]()

## Integration with API Entities

All API entity classes (User, Video, Hashtag, Sound, etc.) delegate to `make_request` through their `parent` reference:

```python
class User:
    parent: ClassVar[TikTokApi]
    
    async def info(self, **kwargs):
        # Constructs URL and params
        url = "https://www.tiktok.com/api/user/detail/"
        params = {"uniqueId": self.username, ...}
        
        # Delegates to parent's make_request
        return await self.parent.make_request(url=url, params=params, **kwargs)
```

This architecture ensures:
- All requests go through the same pipeline with consistent signing
- Session management is centralized
- Error handling and retries are uniform across all entity types

Sources: [TikTokApi/tiktok.py:97-104]()

## Summary

Request signing is a vital component of the TikTokApi library that enables it to make authenticated requests to TikTok's web endpoints. The process involves:

1. Generating an X-Bogus token using TikTok's own JavaScript
2. Signing the URL by appending the X-Bogus token
3. Including additional parameters like msToken
4. Making the request with the fully signed URL

By understanding these components, you can effectively use the TikTokApi library to interact with TikTok's undocumented API endpoints while minimizing the risk of being blocked as a bot.

Sources: [TikTokApi/tiktok.py:395-522]()

---

# Page: Error Handling & Recovery

# Error Handling & Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TikTokApi/api/hashtag.py](TikTokApi/api/hashtag.py)
- [TikTokApi/api/sound.py](TikTokApi/api/sound.py)
- [TikTokApi/api/trending.py](TikTokApi/api/trending.py)
- [TikTokApi/exceptions.py](TikTokApi/exceptions.py)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [imgs/tikhub.png](imgs/tikhub.png)
- [setup.py](setup.py)

</details>



This page documents the exception handling, session validation, automatic recovery mechanisms, and retry logic implemented in the TikTok-Api library. These systems ensure robust operation despite network failures, TikTok's anti-bot measures, and browser session instability.

For information about session lifecycle management, see [Session Management & Lifecycle](#2.2). For details on the request pipeline itself, see [Request Pipeline & X-Bogus Signing](#2.4).

---

## Exception Hierarchy

The library defines a comprehensive exception hierarchy rooted in `TikTokException`, which serves as the base class for all TikTok-specific errors. All custom exceptions include contextual information through the `raw_response`, `message`, and optional `error_code` attributes.

### Exception Class Diagram

```mermaid
classDiagram
    class TikTokException {
        +raw_response
        +message
        +error_code
        +__init__(raw_response, message, error_code)
        +__str__()
    }
    
    class CaptchaException {
        "TikTok is showing captcha"
    }
    
    class NotFoundException {
        "Object does not exist"
    }
    
    class EmptyResponseException {
        "TikTok sent empty response"
    }
    
    class SoundRemovedException {
        "Sound has no ID (removed)"
    }
    
    class InvalidJSONException {
        "TikTok returned invalid JSON"
    }
    
    class InvalidResponseException {
        "Response was invalid"
    }
    
    TikTokException <|-- CaptchaException
    TikTokException <|-- NotFoundException
    TikTokException <|-- EmptyResponseException
    TikTokException <|-- SoundRemovedException
    TikTokException <|-- InvalidJSONException
    TikTokException <|-- InvalidResponseException
```

**Sources:** [TikTokApi/exceptions.py:1-36]()

### Exception Types

| Exception Class | Purpose | Typical Cause |
|----------------|---------|---------------|
| `TikTokException` | Base class for all TikTok errors | N/A - not raised directly |
| `CaptchaException` | TikTok is presenting a CAPTCHA challenge | Anti-bot detection triggered |
| `NotFoundException` | Requested object does not exist | Invalid ID, deleted content |
| `EmptyResponseException` | TikTok returned an empty response body | Bot detection, rate limiting |
| `SoundRemovedException` | Sound object has no ID (removed by TikTok) | Content moderation, copyright |
| `InvalidJSONException` | Response body is not valid JSON | Network corruption, TikTok errors |
| `InvalidResponseException` | Response structure doesn't match expectations | API changes, malformed data |

**Sources:** [TikTokApi/exceptions.py:1-36]()

---

## Session Validation & Health Checks

The `TikTokApi` class maintains a pool of `TikTokPlaywrightSession` objects, each of which can fail due to browser crashes, network issues, or TikTok blocking. The library implements continuous session validation to detect and handle these failures.

### Session Validity States

```mermaid
stateDiagram-v2
    [*] --> Valid: "Session created"
    Valid --> Checking: "_is_session_valid() called"
    Checking --> Valid: "page.url accessible"
    Checking --> Invalid: "PlaywrightError or AttributeError"
    Valid --> Invalid: "Session failure detected"
    Invalid --> Cleanup: "_mark_session_invalid() called"
    Cleanup --> RemovedFromPool: "Auto-cleanup enabled"
    Cleanup --> KeptInPool: "Auto-cleanup disabled"
    RemovedFromPool --> [*]
```

**Sources:** [TikTokApi/tiktok.py:183-237]()

### `_is_session_valid()` Method

The `_is_session_valid()` method performs a lightweight validation check by attempting to access the session's page URL. This operation fails immediately if the underlying Playwright page, context, or browser has been closed.

```python
# Implemented at TikTokApi/tiktok.py:183-204
async def _is_session_valid(self, session: TikTokPlaywrightSession) -> bool
```

**Validation Logic:**
1. Check `session.is_valid` flag (fast path)
2. Attempt to access `session.page.url` attribute
3. If `PlaywrightError` or `AttributeError` raised, mark as invalid
4. Return boolean validation result

**Sources:** [TikTokApi/tiktok.py:183-204]()

### `_mark_session_invalid()` Method

When a session is detected as invalid, `_mark_session_invalid()` performs graceful cleanup and optionally removes the session from the pool.

```python
# Implemented at TikTokApi/tiktok.py:206-237
async def _mark_session_invalid(self, session: TikTokPlaywrightSession)
```

**Cleanup Process:**
1. Set `session.is_valid = False`
2. Attempt to close `session.page` (errors suppressed)
3. Attempt to close `session.context` (errors suppressed)
4. If `_auto_cleanup_dead_sessions` is `True`, remove from `self.sessions` list
5. Log cleanup actions at debug level

**Sources:** [TikTokApi/tiktok.py:206-237]()

---

## Session Recovery Mechanism

The library implements automatic session recovery when all sessions in the pool become invalid. This mechanism is controlled by the `_session_recovery_enabled` flag and uses a lock to prevent concurrent recovery attempts.

### Recovery Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "API Client Code"
    participant GVS as "_get_valid_session_index()"
    participant RS as "_recover_sessions()"
    participant Pool as "self.sessions"
    
    Client->>GVS: Request valid session
    
    loop "max_attempts = 3"
        GVS->>Pool: Check for valid sessions
        
        alt "Valid session found"
            Pool-->>GVS: Return (index, session)
            GVS-->>Client: Return valid session
        else "No valid sessions"
            alt "Recovery enabled & attempts remaining"
                GVS->>RS: Attempt recovery
                RS->>RS: Acquire _session_creation_lock
                RS->>Pool: Filter out invalid sessions
                RS->>RS: Log removed count
                Note over RS: Note: Does not auto-create new sessions<br/>Users must call create_sessions() again
                RS-->>GVS: Recovery complete
            else "Recovery disabled or exhausted"
                GVS-->>Client: Raise Exception<br/>"No valid sessions available"
            end
        end
    end
```

**Sources:** [TikTokApi/tiktok.py:239-311]()

### `_get_valid_session_index()` Method

This method is the primary entry point for obtaining a valid session with automatic recovery fallback.

```python
# Implemented at TikTokApi/tiktok.py:239-288
async def _get_valid_session_index(self, **kwargs) -> tuple[int, TikTokPlaywrightSession]
```

**Algorithm:**
1. Attempt up to 3 times to find a valid session
2. If `session_index` kwarg provided, validate that specific session
3. Otherwise, iterate through all sessions and collect valid ones
4. Return random valid session if any found
5. If no valid sessions and recovery enabled, call `_recover_sessions()`
6. After max attempts, raise exception indicating session pool is dead

**Sources:** [TikTokApi/tiktok.py:239-288]()

### `_recover_sessions()` Method

The recovery method cleans up dead sessions but does NOT automatically create new ones, as it lacks the original configuration parameters.

```python
# Implemented at TikTokApi/tiktok.py:290-310
async def _recover_sessions(self)
```

**Recovery Process:**
1. Acquire `_session_creation_lock` to prevent concurrent recovery
2. Count initial session pool size
3. Filter `self.sessions` to keep only valid sessions
4. Log number of removed dead sessions
5. **Note:** Does not create new sessions - users must call `create_sessions()` again

**Sources:** [TikTokApi/tiktok.py:290-310]()

---

## Request Retry Logic

The `make_request()` method implements robust retry logic with exponential backoff to handle transient failures, network issues, and session deaths.

### Retry Flow with Error Handling

```mermaid
flowchart TD
    Start["make_request() called"] --> GetSession["_get_valid_session_index()"]
    GetSession --> MergeParams["Merge session.params & request params"]
    MergeParams --> AddMsToken["Add msToken to params"]
    AddMsToken --> SignURL["sign_url() with X-Bogus"]
    SignURL --> InitRetry["retry_count = 0"]
    
    InitRetry --> CheckRetries{"retry_count < retries?"}
    CheckRetries -->|Yes| IncrRetry["retry_count++"]
    CheckRetries -->|No| Failed["Raise Exception"]
    
    IncrRetry --> RunFetch["run_fetch_script()"]
    
    RunFetch --> CheckNull{"result == None?"}
    CheckNull -->|Yes| RaiseNull["Raise Exception<br/>'returned None'"]
    
    CheckNull -->|No| CheckEmpty{"result == ''?"}
    CheckEmpty -->|Yes| RaiseEmpty["Raise EmptyResponseException<br/>'bot detected'"]
    
    CheckEmpty -->|No| ParseJSON["json.loads(result)"]
    
    ParseJSON --> CheckStatus{"status_code == 0?"}
    CheckStatus -->|No| LogError["Log unexpected status"]
    CheckStatus -->|Yes| ReturnData["Return data"]
    
    ParseJSON -->|"JSONDecodeError"| CheckMaxRetries{"retry_count == retries?"}
    CheckMaxRetries -->|Yes| RaiseInvalidJSON["Raise InvalidJSONException"]
    CheckMaxRetries -->|No| LogRetry["Log retry attempt"]
    
    LogRetry --> Backoff{"exponential_backoff?"}
    Backoff -->|Yes| SleepExp["sleep(2^retry_count)"]
    Backoff -->|No| Sleep1["sleep(1)"]
    SleepExp --> CheckRetries
    Sleep1 --> CheckRetries
    
    RunFetch -->|"PlaywrightError"| MarkInvalid["_mark_session_invalid(session)"]
    MarkInvalid --> CheckRetryPW{"retry_count < retries?"}
    CheckRetryPW -->|Yes| GetNewSession["_get_valid_session_index()<br/>Get new session"]
    CheckRetryPW -->|No| RaisePW["Raise PlaywrightError"]
    GetNewSession --> CheckRetries
    
    RaiseNull --> Failed
    RaiseEmpty --> Failed
    RaiseInvalidJSON --> Failed
    RaisePW --> Failed
```

**Sources:** [TikTokApi/tiktok.py:810-920]()

### `make_request()` Error Handling

The method signature and parameters:

```python
# Implemented at TikTokApi/tiktok.py:810-920
async def make_request(
    self,
    url: str,
    headers: dict = None,
    params: dict = None,
    retries: int = 3,
    exponential_backoff: bool = True,
    **kwargs,
)
```

**Error Handling Paths:**

| Error Type | Detection | Response | Recovery |
|------------|-----------|----------|----------|
| `PlaywrightError` | Exception during `run_fetch_script()` | Log error, mark session invalid | Get new valid session, retry |
| Empty response (`""`) | String equality check | Raise `EmptyResponseException` | None - indicates bot detection |
| `None` response | None equality check | Raise generic `Exception` | None - fatal error |
| Invalid JSON | `json.decoder.JSONDecodeError` | Log warning, retry | Exponential backoff |
| Non-zero status | `status_code != 0` in response | Log error, return data anyway | None - data still returned |

**Sources:** [TikTokApi/tiktok.py:810-920]()

### Exponential Backoff Implementation

When `exponential_backoff=True` (default), retry delays follow the formula: `sleep(2^retry_count)` seconds.

**Delay Schedule:**
- Retry 1: 2 seconds
- Retry 2: 4 seconds  
- Retry 3: 8 seconds

This prevents overwhelming TikTok's servers and increases success rate for transient failures.

**Sources:** [TikTokApi/tiktok.py:898-901]()

---

## X-Bogus Generation Error Handling

The `generate_x_bogus()` method includes specialized error handling for failures during anti-bot signature generation.

### X-Bogus Generation Flow

```mermaid
sequenceDiagram
    participant Caller as "Calling Code"
    participant GXB as "generate_x_bogus()"
    participant Session as "session.page"
    participant TikTok as "window.byted_acrawler"
    
    Caller->>GXB: generate_x_bogus(url)
    GXB->>GXB: _get_valid_session_index()
    GXB->>GXB: attempts = 0
    
    loop "while attempts < 5"
        GXB->>GXB: attempts++
        GXB->>Session: wait_for_function("window.byted_acrawler !== undefined")
        
        alt "Success"
            Session-->>GXB: byted_acrawler loaded
            GXB->>TikTok: frontierSign(url)
            TikTok-->>GXB: {"X-Bogus": "..."}
            GXB-->>Caller: Return result
        else "TimeoutError"
            alt "attempts == max_attempts"
                GXB-->>Caller: Raise TimeoutError<br/>"consider using a proxy"
            else "attempts < max_attempts"
                GXB->>Session: goto(random TikTok URL)
                Note over GXB: Try alternate URLs:<br/>- /foryou<br/>- /<br/>- /@tiktok
            end
        else "PlaywrightError"
            GXB->>GXB: _mark_session_invalid(session)
            GXB-->>Caller: Raise PlaywrightError
        end
    end
```

**Sources:** [TikTokApi/tiktok.py:738-785]()

### Recovery Strategy for X-Bogus Failures

When `window.byted_acrawler` fails to load (indicating TikTok's anti-bot JavaScript isn't available), the method:

1. **Retries up to 5 times** with random timeout between 5-20 seconds
2. **Navigates to alternate TikTok URLs** if timeout occurs:
   - `https://www.tiktok.com/foryou`
   - `https://www.tiktok.com`
   - `https://www.tiktok.com/@tiktok`
3. **Marks session invalid** if `PlaywrightError` occurs during evaluation
4. **Raises informative error** suggesting proxy use after exhausting retries

**Sources:** [TikTokApi/tiktok.py:738-785]()

---

## Common Error Scenarios & Solutions

### Scenario 1: All Sessions Invalid

**Symptoms:**
```
Exception: No valid sessions available. All sessions appear to be dead.
Please call create_sessions() again or restart the API.
```

**Causes:**
- Network connectivity issues
- All sessions blocked by TikTok
- Browser crashes
- Proxy failures (if using proxies)

**Solution:**
```python
# Manually trigger session recreation
await api.create_sessions(
    num_sessions=5,
    ms_tokens=["your_tokens"],
    enable_session_recovery=True
)
```

**Sources:** [TikTokApi/tiktok.py:285-288]()

### Scenario 2: Empty Response (Bot Detection)

**Symptoms:**
```
EmptyResponseException: TikTok returned an empty response. They are detecting you're a bot,
try some of these: headless=False, browser='webkit', consider using a proxy
```

**Causes:**
- TikTok's anti-bot measures triggered
- Session fingerprint detected as automated
- Missing or invalid msToken

**Solutions:**
1. **Use visible browser:** `headless=False`
2. **Switch browser engine:** `browser='webkit'` or `browser='firefox'`
3. **Add proxies:** Use `proxy_provider` parameter
4. **Provide valid msToken:** Extract from real browser cookies

**Sources:** [TikTokApi/tiktok.py:879-883]()

### Scenario 3: Invalid JSON Response

**Symptoms:**
```
InvalidJSONException: TikTok returned invalid JSON.
```

**Causes:**
- Network corruption
- TikTok server errors
- Captcha page served as response

**Automatic Recovery:**
- Retries up to 3 times with exponential backoff
- Logs failure details at each retry

**Sources:** [TikTokApi/tiktok.py:890-893]()

### Scenario 4: X-Bogus Generation Timeout

**Symptoms:**
```
TimeoutError: Failed to load tiktok after 5 attempts, consider using a proxy
```

**Causes:**
- TikTok blocking browser access
- Slow network preventing JavaScript load
- Geographic restrictions

**Solutions:**
1. **Enable proxy:** Distribute requests across IP addresses
2. **Increase timeout:** Modify `timeout` parameter in `create_sessions()`
3. **Use residential proxies:** Better success rate than datacenter IPs

**Sources:** [TikTokApi/tiktok.py:757-760]()

---

## Configuration Options

### Session Recovery Configuration

Control automatic recovery behavior during `create_sessions()`:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `enable_session_recovery` | `bool` | `True` | Enable automatic session recovery on failures |
| `allow_partial_sessions` | `bool` | `False` | Succeed even if some sessions fail to create |
| `min_sessions` | `int \| None` | `None` | Minimum sessions required (with `allow_partial_sessions=True`) |

**Example:**
```python
await api.create_sessions(
    num_sessions=10,
    enable_session_recovery=True,
    allow_partial_sessions=True,
    min_sessions=5  # Succeed if at least 5/10 sessions created
)
```

**Sources:** [TikTokApi/tiktok.py:450-452, 480-483]()

### Retry Configuration

Control retry behavior in `make_request()`:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `retries` | `int` | `3` | Number of retry attempts |
| `exponential_backoff` | `bool` | `True` | Use exponential backoff vs fixed 1s delay |

**Example:**
```python
# Increase retries with linear backoff
data = await api.make_request(
    url="...",
    params={...},
    retries=5,
    exponential_backoff=False
)
```

**Sources:** [TikTokApi/tiktok.py:815-816]()

### Auto-Cleanup Configuration

Control dead session removal from pool via instance attribute:

```python
api = TikTokApi()
api._auto_cleanup_dead_sessions = False  # Keep invalid sessions in pool
```

When `False`, invalid sessions remain in `self.sessions` list but are marked with `is_valid=False`. This preserves session history for debugging but may cause memory accumulation.

**Sources:** [TikTokApi/tiktok.py:89, 228-237]()

---

## Error Handling in API Entity Classes

API entity classes (`User`, `Video`, `Hashtag`, `Sound`, `Trending`, `Search`, `Playlist`) delegate error handling to the parent `TikTokApi` instance but perform their own validation.

### Entity-Level Error Handling Pattern

```mermaid
sequenceDiagram
    participant Client as "User Code"
    participant Entity as "Hashtag/User/etc"
    participant API as "TikTokApi.make_request()"
    participant Recovery as "Error Recovery"
    
    Client->>Entity: await hashtag.videos()
    Entity->>Entity: Validate required attributes<br/>(e.g., self.id exists)
    
    alt "Missing required data"
        Entity->>Entity: await self.info()<br/>to fetch missing data
    end
    
    Entity->>API: make_request(url, params)
    API->>Recovery: Handle retries, session recovery
    Recovery-->>API: Success or raise exception
    
    alt "resp is None"
        API-->>Entity: Return None
        Entity->>Entity: Raise InvalidResponseException
    end
    
    API-->>Entity: Return data dict
    Entity->>Entity: Validate response structure<br/>(e.g., "itemList" key exists)
    
    alt "Invalid structure"
        Entity-->>Client: Raise InvalidResponseException
    end
    
    Entity->>Entity: Parse and yield results
    Entity-->>Client: Yield Video/User objects
```

**Sources:** [TikTokApi/api/hashtag.py:85-137](), [TikTokApi/api/sound.py:87-140](), [TikTokApi/api/trending.py:17-60]()

### Validation Examples

**Hashtag API Validation:**
```python
# From TikTokApi/api/hashtag.py:105-108
id = getattr(self, "id", None)
if id is None:
    await self.info(**kwargs)  # Fetch missing ID before proceeding
```

**Response Validation:**
```python
# From TikTokApi/api/hashtag.py:125-128
if resp is None:
    raise InvalidResponseException(
        resp, "TikTok returned an invalid response."
    )
```

**Sources:** [TikTokApi/api/hashtag.py:105-128](), [TikTokApi/api/sound.py:107-131]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TikTokApi/api/hashtag.py](TikTokApi/api/hashtag.py)
- [TikTokApi/api/sound.py](TikTokApi/api/sound.py)
- [TikTokApi/api/trending.py](TikTokApi/api/trending.py)
- [TikTokApi/api/user.py](TikTokApi/api/user.py)
- [TikTokApi/api/video.py](TikTokApi/api/video.py)
- [TikTokApi/exceptions.py](TikTokApi/exceptions.py)
- [TikTokApi/helpers.py](TikTokApi/helpers.py)
- [examples/user_example.py](examples/user_example.py)
- [examples/video_example.py](examples/video_example.py)
- [imgs/tikhub.png](imgs/tikhub.png)
- [tests/test_video.py](tests/test_video.py)

</details>



This page provides an overview of the API entity classes in TikTokApi. These classes provide high-level interfaces for interacting with different TikTok data types such as users, videos, hashtags, sounds, and more. Each entity class follows common design patterns and delegates HTTP requests to the parent `TikTokApi` instance.

For details on specific entity classes, see the individual pages: [User API](#3.1), [Video API](#3.2), [Hashtag API](#3.3), [Sound API](#3.4), [Trending API](#3.5), [Search API](#3.6), [Comment API](#3.7), and [Playlist API](#3.8). For information about the core `TikTokApi` class that manages these entities, see [TikTokApi Main Class](#2.1).

---

## Entity Class Architecture

All API entity classes follow a consistent architectural pattern centered around the parent reference and factory method design.

### Parent Reference Pattern

Every entity class maintains a `parent: ClassVar[TikTokApi]` class variable that references the parent `TikTokApi` instance. This reference is critical because:

- **All HTTP requests are delegated** to `parent.make_request()` rather than being executed directly
- **Session management is centralized** through the parent's session pool
- **Entity creation uses factory methods** on the parent to maintain the reference chain
- **Authentication and headers** are managed by the parent

Example from [TikTokApi/api/user.py:21]():
```python
parent: ClassVar[TikTokApi]
```

Example from [TikTokApi/api/video.py:29]():
```python
parent: ClassVar[TikTokApi]
```

### Factory Method Pattern

Entity objects are created using factory methods on the `TikTokApi` class. These methods ensure the parent reference is properly established. Factory methods accept either initialization parameters (like `username`, `id`, `url`) or raw data dictionaries from API responses.

**Factory Method Pattern Diagram**

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant API as "TikTokApi Instance"
    participant Entity as "Entity Object<br/>(User/Video/etc)"
    
    App->>API: "api.user(username='therock')"
    API->>Entity: "Create User instance"
    API->>Entity: "Set parent = self"
    API-->>App: "Return User object"
    
    App->>Entity: "async for video in user.videos()"
    Entity->>API: "parent.make_request(url, params)"
    API-->>Entity: "Response data"
    
    loop "For each item in response"
        Entity->>API: "parent.video(data=item)"
        API->>Entity: "Create Video instance"
        API-->>Entity: "Video object with parent set"
    end
    
    Entity-->>App: "yield Video objects"
```

Sources: [TikTokApi/api/user.py:141-192](), [TikTokApi/api/video.py:48-76]()

### Request Delegation

Entity classes never make HTTP requests directly. All requests flow through `parent.make_request()`, which handles:

- Session selection from the pool
- X-Bogus signature generation
- msToken parameter injection
- Header merging
- Error handling and retry logic
- Session recovery on failure

Example from [TikTokApi/api/user.py:77-82]():
```python
resp = await self.parent.make_request(
    url="https://www.tiktok.com/api/user/detail/",
    params=url_params,
    headers=kwargs.get("headers"),
    session_index=kwargs.get("session_index"),
)
```

Sources: [TikTokApi/api/user.py:77-82](), [TikTokApi/api/hashtag.py:71-76](), [TikTokApi/api/video.py:283-288]()

---

## Common Method Patterns

API entity classes implement two primary data retrieval patterns: `info()` methods for single entity metadata and async generator methods for paginated collections.

### info() Method Pattern

The `info()` method returns a single dictionary containing all metadata for an entity. This method:

- Makes an HTTP request to fetch entity details
- Updates the entity's internal state (`as_dict`, extracted fields)
- Returns the raw response dictionary
- Raises `InvalidResponseException` if TikTok returns an invalid response

**Common info() Method Signature**:
```python
async def info(self, **kwargs) -> dict:
    """Returns a dictionary of all data associated with this entity."""
```

Implementations:
- [TikTokApi/api/user.py:48-89]() - User profile data
- [TikTokApi/api/video.py:78-178]() - Video metadata (HTML parsing required)
- [TikTokApi/api/hashtag.py:51-83]() - Hashtag/challenge details
- [TikTokApi/api/sound.py:46-85]() - Sound/music metadata

Sources: [TikTokApi/api/user.py:48-89](), [TikTokApi/api/video.py:78-178](), [TikTokApi/api/hashtag.py:51-83](), [TikTokApi/api/sound.py:46-85]()

### Async Generator Pattern

Async generator methods yield collections of related entities using pagination. These methods:

- Accept `count` (number of items to retrieve) and `cursor` (pagination offset) parameters
- Yield entity objects (not raw dictionaries)
- Handle pagination automatically using `hasMore` flags and cursor values
- Use the factory pattern to create yielded entities

**Common Async Generator Signature**:
```python
async def videos(self, count=30, cursor=0, **kwargs) -> AsyncIterator[Video]:
    """Returns videos associated with this entity."""
```

Implementations:
- [TikTokApi/api/user.py:141-192]() - `User.videos()`
- [TikTokApi/api/user.py:194-247]() - `User.liked()`
- [TikTokApi/api/user.py:91-139]() - `User.playlists()`
- [TikTokApi/api/hashtag.py:85-137]() - `Hashtag.videos()`
- [TikTokApi/api/sound.py:87-140]() - `Sound.videos()`
- [TikTokApi/api/video.py:257-302]() - `Video.comments()`
- [TikTokApi/api/video.py:304-345]() - `Video.related_videos()`

Sources: [TikTokApi/api/user.py:141-192](), [TikTokApi/api/hashtag.py:85-137](), [TikTokApi/api/sound.py:87-140](), [TikTokApi/api/video.py:257-302]()

### Pagination Loop Pattern

All async generators follow a consistent pagination pattern:

```python
found = 0
while found < count:
    params = {
        # Entity-specific parameters
        "count": 35,
        "cursor": cursor,
    }
    
    resp = await self.parent.make_request(url=api_url, params=params, ...)
    
    if resp is None:
        raise InvalidResponseException(resp, "TikTok returned an invalid response.")
    
    for item in resp.get("itemList", []):  # or "playList", "comments"
        yield self.parent.video(data=item)  # Factory method creates entity
        found += 1
    
    if not resp.get("hasMore", False):
        return
    
    cursor = resp.get("cursor")
```

Sources: [TikTokApi/api/user.py:166-192](), [TikTokApi/api/hashtag.py:111-137]()

---

## Entity Class Relationships

Entity classes have compositional relationships where one entity type can contain references to others.

**Entity Compositional Relationships**

```mermaid
graph TB
    Video["Video"]
    User["User"]
    Sound["Sound"]
    Hashtag["Hashtag"]
    Playlist["Playlist"]
    Comment["Comment"]
    
    Video -->|"author: User"| User
    Video -->|"sound: Sound"| Sound
    Video -->|"hashtags: List[Hashtag]"| Hashtag
    
    Sound -->|"author: User"| User
    Playlist -->|"creator: User"| User
    
    User -.->|"videos() yields"| Video
    User -.->|"liked() yields"| Video
    User -.->|"playlists() yields"| Playlist
    
    Hashtag -.->|"videos() yields"| Video
    Sound -.->|"videos() yields"| Video
    Playlist -.->|"videos() yields"| Video
    
    Video -.->|"comments() yields"| Comment
    Video -.->|"related_videos() yields"| Video
```

Sources: [TikTokApi/api/video.py:227-250](), [TikTokApi/api/sound.py:142-173]()

### Video Composition

When a `Video` object is created from API data, it automatically creates related entity objects:

From [TikTokApi/api/video.py:227-250]():
- **author**: Created using `self.parent.user(data=author)` or `self.parent.user(username=author)`
- **sound**: Created using `self.parent.sound(data=data)`
- **hashtags**: List created using `[self.parent.hashtag(data=hashtag) for hashtag in data.get("challenges", [])]`

### Sound and Playlist Composition

From [TikTokApi/api/sound.py:146-151]():
- **Sound.author**: Created using `self.parent.user(data=author)` or `self.parent.user(username=author)`

Playlists similarly have a creator field that references a User object.

Sources: [TikTokApi/api/video.py:227-250](), [TikTokApi/api/sound.py:146-151]()

---

## Entity Initialization Patterns

Each entity class supports multiple initialization patterns to accommodate different use cases.

### Initialization Parameters by Entity Type

| Entity Class | Primary Parameters | Data Parameter | Notes |
|--------------|-------------------|----------------|-------|
| **User** | `username`, `user_id`, `sec_uid` | `data: dict` | Must provide `username` OR (`user_id` AND `sec_uid`) |
| **Video** | `id`, `url` | `data: dict` | Must provide `id` OR `url`; URL extraction uses `extract_video_id_from_url()` |
| **Hashtag** | `name`, `id` | `data: dict` | Must provide `name` OR `id` |
| **Sound** | `id` | `data: dict` | Must provide `id` |
| **Playlist** | `id` | `data: dict` | Must provide `id` |
| **Comment** | `id` | `data: dict` | Must provide `id` |

Sources: [TikTokApi/api/user.py:32-46](), [TikTokApi/api/video.py:48-76](), [TikTokApi/api/hashtag.py:32-49](), [TikTokApi/api/sound.py:34-44]()

### Direct Initialization vs. Factory Methods

Entities can be created in two ways:

**1. Direct instantiation** (not recommended):
```python
# This will not have a parent reference set
video = Video(id='7041997751718137094')
```

**2. Factory method** (recommended):
```python
# Parent reference is automatically set
video = api.video(id='7041997751718137094')
```

The factory method approach is required for entity methods to function because they depend on `self.parent.make_request()`.

Sources: [examples/video_example.py:18-20](), [examples/user_example.py:18-19]()

### Data Extraction Pattern

When an entity is initialized with a `data` dictionary, it calls a private `__extract_from_data()` method to populate fields:

From [TikTokApi/api/video.py:60-62]():
```python
if data is not None:
    self.as_dict = data
    self.__extract_from_data()
```

The extraction method parses the raw API response and populates strongly-typed fields like `id`, `username`, `create_time`, etc.

Sources: [TikTokApi/api/video.py:60-62](), [TikTokApi/api/user.py:44-46](), [TikTokApi/api/hashtag.py:47-49]()

---

## Available Entity Classes

The TikTokApi library provides the following entity classes:

### Primary Content Entities

| Class | Purpose | Key Methods | Detailed Documentation |
|-------|---------|-------------|----------------------|
| **User** | Represents a TikTok user/profile | `info()`, `videos()`, `liked()`, `playlists()` | [User API](#3.1) |
| **Video** | Represents a TikTok video | `info()`, `bytes()`, `comments()`, `related_videos()` | [Video API](#3.2) |
| **Hashtag** | Represents a hashtag/challenge | `info()`, `videos()` | [Hashtag API](#3.3) |
| **Sound** | Represents a sound/music track | `info()`, `videos()` | [Sound API](#3.4) |
| **Playlist** | Represents a user playlist | `info()`, `videos()` | [Playlist API](#3.8) |

### Discovery and Interaction Entities

| Class | Purpose | Key Methods | Detailed Documentation |
|-------|---------|-------------|----------------------|
| **Trending** | Static methods for trending content | `videos()` | [Trending API](#3.5) |
| **Search** | Search functionality | `users()`, `videos()` | [Search API](#3.6) |
| **Comment** | Represents a video comment | N/A (primarily used as data container) | [Comment API](#3.7) |

Sources: [TikTokApi/api/user.py:11-19](), [TikTokApi/api/video.py:19-27](), [TikTokApi/api/hashtag.py:11-21](), [TikTokApi/api/sound.py:11-19](), [TikTokApi/api/trending.py:11-12]()

### Special Case: Trending Class

The `Trending` class is unique because it uses static methods rather than instance methods. From [TikTokApi/api/trending.py:14-17]():

```python
parent: TikTokApi

@staticmethod
async def videos(count=30, **kwargs) -> AsyncIterator[Video]:
```

The `parent` class variable is still used within the static method via `Trending.parent.make_request()`.

Sources: [TikTokApi/api/trending.py:11-61]()

---

## API Endpoint URLs

Each entity class makes requests to specific TikTok API endpoints. Understanding these URLs is important for debugging and understanding rate limits.

**API Endpoints by Entity**

| Entity | Method | Endpoint URL | Response Key |
|--------|--------|--------------|--------------|
| User | `info()` | `https://www.tiktok.com/api/user/detail/` | Root object |
| User | `videos()` | `https://www.tiktok.com/api/post/item_list/` | `itemList` |
| User | `liked()` | `https://www.tiktok.com/api/favorite/item_list` | `itemList` |
| User | `playlists()` | `https://www.tiktok.com/api/user/playlist` | `playList` |
| Hashtag | `info()` | `https://www.tiktok.com/api/challenge/detail/` | Root object |
| Hashtag | `videos()` | `https://www.tiktok.com/api/challenge/item_list/` | `itemList` |
| Sound | `info()` | `https://www.tiktok.com/api/music/detail/` | Root object |
| Sound | `videos()` | `https://www.tiktok.com/api/music/item_list/` | `itemList` |
| Video | `comments()` | `https://www.tiktok.com/api/comment/list/` | `comments` |
| Video | `related_videos()` | `https://www.tiktok.com/api/related/item_list/` | `itemList` |
| Trending | `videos()` | `https://www.tiktok.com/api/recommend/item_list/` | `itemList` |

Sources: [TikTokApi/api/user.py:78](), [TikTokApi/api/user.py:174](), [TikTokApi/api/user.py:229](), [TikTokApi/api/user.py:121](), [TikTokApi/api/hashtag.py:72](), [TikTokApi/api/hashtag.py:119](), [TikTokApi/api/sound.py:74](), [TikTokApi/api/sound.py:122](), [TikTokApi/api/video.py:284](), [TikTokApi/api/video.py:332](), [TikTokApi/api/trending.py:44]()

---

## Exception Handling

All entity methods can raise exceptions from the [TikTokApi/exceptions.py]() hierarchy. The most common exception is `InvalidResponseException`, raised when TikTok returns an unexpected or invalid response.

Example from [TikTokApi/api/user.py:84-85]():
```python
if resp is None:
    raise InvalidResponseException(resp, "TikTok returned an invalid response.")
```

For detailed information about exception handling and recovery, see [Error Handling & Recovery](#2.5).

Sources: [TikTokApi/api/user.py:84-85](), [TikTokApi/api/hashtag.py:78-79](), [TikTokApi/exceptions.py:34-36]()

---

## Usage Examples

### Creating Entity Objects

**Using factory methods** (recommended):

```python
# From examples/user_example.py
user = api.user("therock")

# From examples/video_example.py
video = api.video(url="https://www.tiktok.com/@davidteathercodes/video/7074717081563942186")

# Using ID
video = api.video(id="7041997751718137094")

# Hashtag
hashtag = api.hashtag(name="funny")

# Sound
sound = api.sound(id="7016547803243022337")
```

Sources: [examples/user_example.py:18](), [examples/video_example.py:18-19]()

### Retrieving Metadata

```python
# Get user profile information
user_data = await api.user(username='therock').info()

# Get video metadata (requires HTML request)
video_info = await api.video(url=url).info()

# Get hashtag details
hashtag_data = await api.hashtag(name='funny').info()
```

Sources: [examples/user_example.py:19](), [examples/video_example.py:26]()

### Using Async Generators

```python
# From examples/user_example.py:22-24
async for video in user.videos(count=30):
    print(video)
    print(video.as_dict)

# From examples/video_example.py:22-24
async for related_video in video.related_videos(count=10):
    print(related_video)
    print(related_video.as_dict)

# User's playlists
async for playlist in user.playlists():
    print(playlist)
```

Sources: [examples/user_example.py:22-24](), [examples/video_example.py:22-24](), [examples/user_example.py:26-27]()

### Accessing Composed Entities

```python
async for video in user.videos(count=10):
    # Access the video's author
    print(video.author.username)
    
    # Access the video's sound
    if video.sound:
        print(video.sound.title)
    
    # Access hashtags
    for hashtag in video.hashtags:
        print(hashtag.name)
```

This works because `Video.__extract_from_data()` automatically creates `User`, `Sound`, and `Hashtag` objects using factory methods.

Sources: [TikTokApi/api/video.py:227-250]()

---

## Raw Data Access

Every entity object stores the raw API response in the `as_dict` attribute. This is useful when you need fields not exposed as strongly-typed properties.

```python
video = api.video(id='7041997751718137094')
video_info = await video.info()

# Access raw data
print(video.as_dict)  # Full response dictionary
print(video.stats)    # Parsed stats field
print(video.create_time)  # Parsed as datetime object
```

The `as_dict` attribute is populated:
1. During initialization if `data` parameter is provided
2. After calling `info()` method
3. Automatically when objects are created by async generators

Sources: [TikTokApi/api/video.py:45-46](), [TikTokApi/api/user.py:29-30](), [examples/user_example.py:24]()

---

# Page: User API

# User API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/api/user.py](TikTokApi/api/user.py)
- [TikTokApi/api/video.py](TikTokApi/api/video.py)
- [TikTokApi/helpers.py](TikTokApi/helpers.py)
- [examples/user_example.py](examples/user_example.py)
- [examples/video_example.py](examples/video_example.py)
- [tests/test_hashtag.py](tests/test_hashtag.py)
- [tests/test_trending.py](tests/test_trending.py)
- [tests/test_user.py](tests/test_user.py)
- [tests/test_video.py](tests/test_video.py)

</details>



This document covers the `User` class, which provides an interface for retrieving TikTok user profile information and associated content. The `User` class is one of several API entity classes that delegate to the parent `TikTokApi` instance for request execution (see [TikTokApi Main Class](#2.1) for details on the parent reference pattern).

For information about retrieving video content directly, see [Video API](#3.2). For searching users, see [Search API](#3.6).

---

## Overview

The `User` class represents a TikTok user account and provides methods to retrieve profile information, videos, liked content, and playlists. All `User` instances maintain a `parent` class variable referencing the `TikTokApi` instance that created them, following the hub-and-spoke architecture pattern.

### User Identification

TikTok users can be uniquely identified by three different identifiers:

| Identifier | Type | Description | Visibility |
|------------|------|-------------|------------|
| `username` | `str` | Human-readable unique identifier (e.g., "therock") | Public, can change |
| `user_id` | `str` | Numeric internal identifier (e.g., "5831967") | Public, immutable |
| `sec_uid` | `str` | Secure UID used for API requests (e.g., "MS4wLjABAAAA-VASjiXTh7wDDyXvjk10VFhMWUAoxr8bgfO1kAL1-9s") | Public, immutable |

**Sources:** [TikTokApi/api/user.py:23-28]()

---

## Class Architecture

```mermaid
graph TB
    subgraph "Factory Creation"
        API["TikTokApi instance"]
        FACTORY["api.user()"]
    end
    
    subgraph "User Class Structure"
        USER["User instance"]
        PARENT["parent: ClassVar[TikTokApi]"]
        
        subgraph "Identification Attributes"
            USERNAME["username: str"]
            USERID["user_id: str"]
            SECUID["sec_uid: str"]
        end
        
        subgraph "Data Storage"
            ASDICT["as_dict: dict"]
        end
        
        subgraph "Public Methods"
            INFO["info() -> dict"]
            VIDEOS["videos() -> AsyncIterator[Video]"]
            LIKED["liked() -> AsyncIterator[Video]"]
            PLAYLISTS["playlists() -> AsyncIterator[Playlist]"]
        end
        
        subgraph "Internal Methods"
            EXTRACT["__extract_from_data()"]
            UPDATE["__update_id_sec_uid_username()"]
        end
    end
    
    API -->|"creates"| FACTORY
    FACTORY -->|"returns"| USER
    USER -->|"references"| PARENT
    PARENT -.->|"same as"| API
    
    USER --> USERNAME
    USER --> USERID
    USER --> SECUID
    USER --> ASDICT
    
    USER --> INFO
    USER --> VIDEOS
    USER --> LIKED
    USER --> PLAYLISTS
    
    INFO -.->|"delegates to"| PARENT
    VIDEOS -.->|"delegates to"| PARENT
    LIKED -.->|"delegates to"| PARENT
    PLAYLISTS -.->|"delegates to"| PARENT
    
    INFO -->|"calls"| EXTRACT
    EXTRACT -->|"calls"| UPDATE
```

**Sources:** [TikTokApi/api/user.py:11-31](), [TikTokApi/api/user.py:249-274]()

---

## Initialization

### Constructor Signature

The `User` class constructor accepts four optional parameters, but requires specific combinations to function correctly:

```python
def __init__(
    self,
    username: Optional[str] = None,
    user_id: Optional[str] = None,
    sec_uid: Optional[str] = None,
    data: Optional[dict] = None,
)
```

**Sources:** [TikTokApi/api/user.py:32-46]()

### Initialization Patterns

| Pattern | Required Parameters | Use Case |
|---------|-------------------|----------|
| By username only | `username` | Simplest method, requires `info()` call before other methods |
| By username + identifiers | `username`, `user_id`, `sec_uid` | Full initialization, no `info()` call needed |
| From API response data | `data` | Used internally when creating from API responses |

### Factory Method Usage

Users should be created via the `TikTokApi.user()` factory method rather than direct instantiation:

```python
# Recommended approach
user = api.user(username='therock')

# With full identifiers
user = api.user(
    username='therock',
    user_id='5831967',
    sec_uid='MS4wLjABAAAA-VASjiXTh7wDDyXvjk10VFhMWUAoxr8bgfO1kAL1-9s'
)

# From existing data (internal usage)
user = api.user(data=response_dict)
```

The factory method ensures the `parent` class variable is correctly set to the `TikTokApi` instance.

**Sources:** [tests/test_user.py:24](), [tests/test_user.py:43](), [examples/user_example.py:18]()

---

## User Identification Flow

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant User as "User Instance"
    participant Init as "__init__"
    participant Update as "__update_id_sec_uid_username"
    participant Extract as "__extract_from_data"
    
    App->>User: "user(username='therock')"
    User->>Init: "__init__(username='therock')"
    Init->>Update: "__update_id_sec_uid_username(None, None, 'therock')"
    Update->>User: "Sets username='therock', user_id=None, sec_uid=None"
    
    Note over User: "Missing sec_uid - needs info() call"
    
    App->>User: "await user.info()"
    User->>User: "makes API request"
    User->>Extract: "__extract_from_data()"
    
    alt "Response has userInfo key"
        Extract->>Update: "__update_id_sec_uid_username(id, secUid, uniqueId)"
    else "Response has direct keys"
        Extract->>Update: "__update_id_sec_uid_username(id, secUid, uniqueId)"
    end
    
    Update->>User: "Sets all three identifiers"
    User->>App: "Returns user data dict"
```

**Sources:** [TikTokApi/api/user.py:32-46](), [TikTokApi/api/user.py:249-274]()

---

## Methods

### info()

Retrieves complete profile information for the user.

#### Signature

```python
async def info(self, **kwargs) -> dict
```

#### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `headers` | `dict` (optional) | Custom HTTP headers for the request | `None` |
| `session_index` | `int` (optional) | Specific session index to use | `None` |
| `ms_token` | `str` (optional) | msToken override for this request | `None` |

#### Behavior

1. Validates that `username` was provided during initialization
2. Makes request to `https://www.tiktok.com/api/user/detail/` with `secUid` and `uniqueId` parameters
3. Updates internal state by calling `__extract_from_data()` to populate `user_id`, `sec_uid`, and `username` attributes
4. Stores full response in `as_dict` attribute
5. Returns the response dictionary

#### Exceptions

- Raises `TypeError` if username was not provided during initialization
- Raises `InvalidResponseException` if TikTok returns invalid or `None` response

#### Example Usage

```python
user = api.user(username='therock')
user_data = await user.info()
# user_data is a dict containing profile information
# After this call, user.user_id, user.sec_uid, and user.username are populated
```

**Sources:** [TikTokApi/api/user.py:48-89](), [tests/test_user.py:14-29]()

---

### videos()

Returns an async iterator that yields the user's posted videos.

#### Signature

```python
async def videos(self, count=30, cursor=0, **kwargs) -> AsyncIterator[Video]
```

#### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `count` | `int` | Maximum number of videos to retrieve | `30` |
| `cursor` | `int` | Pagination offset (0-based) | `0` |
| `headers` | `dict` (optional) | Custom HTTP headers | `None` |
| `session_index` | `int` (optional) | Specific session to use | `None` |

#### Behavior

1. Checks if `sec_uid` is available; calls `info()` if not
2. Makes paginated requests to `https://www.tiktok.com/api/post/item_list/`
3. Fetches 35 videos per request (TikTok's API batch size)
4. Yields `Video` objects created via `parent.video(data=video)`
5. Continues pagination while `hasMore` is `True` and `found < count`

#### Pagination Mechanism

```mermaid
stateDiagram-v2
    [*] --> CheckSecUid: "videos(count=100)"
    
    CheckSecUid --> CallInfo: "sec_uid missing?"
    CheckSecUid --> MakeRequest: "sec_uid exists"
    CallInfo --> MakeRequest: "sec_uid populated"
    
    state MakeRequest {
        [*] --> BuildParams: "secUid, count=35, cursor"
        BuildParams --> APIRequest: "POST /api/post/item_list/"
        APIRequest --> ParseResponse: "Extract itemList"
        ParseResponse --> YieldVideos: "For each video in batch"
        YieldVideos --> CheckCondition
    }
    
    state CheckCondition {
        [*] --> CheckFound: "found < count?"
        CheckFound --> CheckHasMore: "Yes"
        CheckFound --> Complete: "No"
        CheckHasMore --> UpdateCursor: "hasMore == True"
        CheckHasMore --> Complete: "hasMore == False"
    }
    
    UpdateCursor --> MakeRequest: "cursor = response.cursor"
    Complete --> [*]
```

#### Example Usage

```python
user = api.user(username='davidteathercodes', sec_uid='...')

# Iterate over user's videos
async for video in user.videos(count=30):
    print(f"Video ID: {video.id}")
    print(f"Author: {video.author.username}")
    # video is a Video object with all attributes populated
```

**Sources:** [TikTokApi/api/user.py:141-192](), [tests/test_user.py:33-49]()

---

### liked()

Returns an async iterator that yields videos the user has liked (only works if the user's likes are public).

#### Signature

```python
async def liked(self, count: int = 30, cursor: int = 0, **kwargs) -> AsyncIterator[Video]
```

#### Parameters

Identical to `videos()` method parameters.

#### Behavior

1. Checks if `sec_uid` is available; calls `info()` if not
2. Makes paginated requests to `https://www.tiktok.com/api/favorite/item_list`
3. Fetches 35 liked videos per request
4. Yields `Video` objects via `parent.video(data=video)`
5. Continues pagination while `hasMore` is `True` and `found < count`

#### Exceptions

- Raises `InvalidResponseException` if TikTok returns invalid response or if user's likes are private

#### Example Usage

```python
user = api.user(
    username='publicliketest',
    sec_uid='MS4wLjABAAAAHjhwCIwmvzVZfRrDAZ2aZy74LciLnoyaPfM2rrX9N7bwbWMFuwTFG4YrByYvsH5c'
)

# Only works if likes are public
async for liked_video in user.liked(count=30):
    print(f"Liked: {liked_video.id}")
```

**Sources:** [TikTokApi/api/user.py:194-247](), [tests/test_user.py:53-72]()

---

### playlists()

Returns an async iterator that yields the user's created playlists.

#### Signature

```python
async def playlists(self, count=20, cursor=0, **kwargs) -> AsyncIterator[Playlist]
```

#### Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `count` | `int` | Maximum number of playlists to retrieve | `20` |
| `cursor` | `int` | Pagination offset | `0` |
| `headers` | `dict` (optional) | Custom HTTP headers | `None` |
| `session_index` | `int` (optional) | Specific session to use | `None` |

#### Behavior

1. Checks if `sec_uid` is available; calls `info()` if not
2. Makes paginated requests to `https://www.tiktok.com/api/user/playlist`
3. Fetches up to 20 playlists per request (minimum of `count` and 20)
4. Yields `Playlist` objects via `parent.playlist(data=playlist)`
5. Continues pagination while `hasMore` is `True` and `found < count`

#### Example Usage

```python
user = api.user(username='mrbeast')

async for playlist in user.playlists(count=5):
    print(f"Playlist: {playlist.id}")
    # Can then call playlist.videos() to get videos in playlist
```

**Sources:** [TikTokApi/api/user.py:91-139](), [tests/test_user.py:76-92]()

---

## Request Delegation Pattern

All data retrieval methods delegate to the parent `TikTokApi` instance's `make_request()` method. This ensures centralized session management, X-Bogus signing, and error handling.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant User as "User.videos()"
    participant Parent as "parent.make_request()"
    participant Session as "Session Manager"
    participant TikTok as "TikTok API"
    
    App->>User: "async for video in user.videos(count=30)"
    
    loop "While found < count"
        User->>User: "Build params: secUid, count=35, cursor"
        User->>Parent: "make_request(url, params, headers, session_index)"
        Parent->>Session: "Get valid session"
        Parent->>Parent: "Generate X-Bogus signature"
        Parent->>TikTok: "Fetch with signed URL"
        TikTok-->>Parent: "JSON response with itemList"
        Parent-->>User: "resp dict"
        
        User->>User: "Extract resp['itemList']"
        
        loop "For each item in itemList"
            User->>Parent: "parent.video(data=item)"
            Parent-->>User: "Video object"
            User-->>App: "yield Video"
        end
        
        User->>User: "Check resp['hasMore'] and found < count"
    end
```

**Sources:** [TikTokApi/api/user.py:77-82](), [TikTokApi/api/user.py:173-178]()

---

## Data Extraction

### Internal State Management

The `User` class maintains internal state through two private methods:

#### __extract_from_data()

Parses API response data and extracts user identifiers. Handles two response formats:

1. **userInfo format**: Response contains `userInfo.user` nested structure
2. **Direct format**: Response contains `id`, `secUid`, `uniqueId` at top level

**Sources:** [TikTokApi/api/user.py:249-269]()

#### __update_id_sec_uid_username()

Updates the three identifier attributes atomically. This method is called by both `__init__()` and `__extract_from_data()`.

**Sources:** [TikTokApi/api/user.py:271-274]()

### Response Format Handling

```mermaid
graph TD
    RESPONSE["API Response Dict"]
    CHECK{"Has 'userInfo' key?"}
    
    NESTED["data['userInfo']['user']"]
    DIRECT["data (top-level)"]
    
    EXTRACT_NESTED["Extract: id, secUid, uniqueId"]
    EXTRACT_DIRECT["Extract: id, secUid, uniqueId"]
    
    UPDATE["__update_id_sec_uid_username()"]
    
    ATTRS["Set: user_id, sec_uid, username"]
    
    RESPONSE --> CHECK
    CHECK -->|"Yes"| NESTED
    CHECK -->|"No"| DIRECT
    
    NESTED --> EXTRACT_NESTED
    DIRECT --> EXTRACT_DIRECT
    
    EXTRACT_NESTED --> UPDATE
    EXTRACT_DIRECT --> UPDATE
    
    UPDATE --> ATTRS
```

**Sources:** [TikTokApi/api/user.py:253-264]()

---

## Common Usage Patterns

### Pattern 1: Retrieve User Profile Information

```python
async with TikTokApi() as api:
    await api.create_sessions(ms_tokens=[ms_token], num_sessions=1, sleep_after=3)
    
    user = api.user(username='therock')
    profile_data = await user.info()
    
    print(f"User ID: {user.user_id}")
    print(f"Sec UID: {user.sec_uid}")
    print(f"Username: {user.username}")
```

**Sources:** [examples/user_example.py:10-20]()

---

### Pattern 2: Iterate Over User's Videos

```python
user = api.user(username='davidteathercodes')

async for video in user.videos(count=30):
    print(video.id)
    print(video.as_dict)  # Full video data
    print(video.author.username)  # Access nested User object
```

**Sources:** [examples/user_example.py:22-24](), [tests/test_user.py:33-49]()

---

### Pattern 3: Retrieve User's Playlists

```python
user = api.user(username='mrbeast')

async for playlist in user.playlists(count=5):
    print(f"Playlist ID: {playlist.id}")
    
    # Can iterate over videos in the playlist
    async for video in playlist.videos():
        print(f"  Video: {video.id}")
```

**Sources:** [examples/user_example.py:26-27](), [tests/test_user.py:76-92]()

---

### Pattern 4: Pre-populated User Objects

When you already have all identifiers (e.g., from a previous API call), you can skip the `info()` call:

```python
# Create with full identifiers - no info() call needed
user = api.user(
    username='charlidamelio',
    user_id='5831967',
    sec_uid='MS4wLjABAAAA-VASjiXTh7wDDyXvjk10VFhMWUAoxr8bgfO1kAL1-9s'
)

# Can immediately start iterating videos
async for video in user.videos(count=30):
    # Process video
    pass
```

**Sources:** [tests/test_user.py:43]()

---

## Relationship to Other Entities

The `User` class has compositional relationships with other API entity classes:

| Entity | Relationship | Context |
|--------|-------------|---------|
| `Video` | Author | Videos contain a `author` attribute referencing the User who created it |
| `Playlist` | Creator | Playlists contain a creator User reference |
| `Sound` | Author | Sounds have an author User reference |

All related entities are created using the `parent` factory methods:

```python
# Inside User.videos()
video = self.parent.video(data=video_data)

# Inside User.playlists()
playlist = self.parent.playlist(data=playlist_data)
```

This ensures all objects share the same parent `TikTokApi` instance and can make requests through the same session pool.

**Sources:** [TikTokApi/api/user.py:186](), [TikTokApi/api/user.py:133](), [TikTokApi/api/video.py:243-245]()

---

## Error Handling

### Common Exceptions

| Exception | Cause | Recovery |
|-----------|-------|----------|
| `TypeError` | Missing required initialization parameter (username for `info()`, url for `info()` in Video) | Provide required parameters during initialization |
| `InvalidResponseException` | TikTok returned `None` or unexpected response format | Check network connectivity, verify user exists, ensure session is valid |

### Validation Logic

The `__extract_from_data()` method logs errors when extraction fails but does not raise exceptions. Check logs for diagnostic information:

```python
if None in (self.username, self.user_id, self.sec_uid):
    User.parent.logger.error(
        f"Failed to create User with data: {data}\nwhich has keys {data.keys()}"
    )
```

**Sources:** [TikTokApi/api/user.py:266-269]()

---

## Performance Considerations

### Minimizing API Calls

1. **Provide full identifiers upfront**: If you have `user_id` and `sec_uid`, pass them during initialization to avoid the `info()` call
2. **Batch video retrieval**: Use higher `count` values to reduce pagination overhead
3. **Session reuse**: All requests use the same session pool managed by the parent `TikTokApi` instance

### Pagination Efficiency

The `videos()`, `liked()`, and `playlists()` methods fetch more items per request than typically needed:

- `videos()` and `liked()` fetch 35 items per request
- `playlists()` fetches up to 20 items per request

This reduces the number of round-trips needed for typical use cases.

**Sources:** [TikTokApi/api/user.py:169](), [TikTokApi/api/user.py:224](), [TikTokApi/api/user.py:116]()

---

## String Representation

The `User` class provides informative string representations:

```python
user = api.user(username='therock', user_id='123', sec_uid='abc...')
print(user)  
# Output: TikTokApi.user(username='therock', user_id='123', sec_uid='abc...')
```

This is implemented via `__str__()` and `__repr__()` methods which display all three identifiers when available.

**Sources:** [TikTokApi/api/user.py:276-283]()

---

# Page: Video API

# Video API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/api/user.py](TikTokApi/api/user.py)
- [TikTokApi/api/video.py](TikTokApi/api/video.py)
- [TikTokApi/helpers.py](TikTokApi/helpers.py)
- [examples/user_example.py](examples/user_example.py)
- [examples/video_example.py](examples/video_example.py)
- [tests/test_video.py](tests/test_video.py)

</details>



The Video API provides functionality to retrieve, analyze, and download TikTok videos. It enables users to access video metadata, content, comments, and related videos through the TikTokApi library. This page documents the `Video` class, its methods, and usage patterns.

## Video Class Overview

The `Video` class is the central component of the Video API, representing a TikTok video with its associated metadata and content.

```mermaid
classDiagram
    class Video {
        +id: str
        +url: str
        +create_time: datetime
        +stats: dict
        +author: User
        +sound: Sound
        +hashtags: list[Hashtag]
        +as_dict: dict
        +__init__(id, url, data)
        +info() dict
        +bytes(stream) bytes|AsyncIterator[bytes]
        +comments(count, cursor) AsyncIterator[Comment]
        +related_videos(count, cursor) AsyncIterator[Video]
    }
```

Sources: [TikTokApi/api/video.py:19-332]()

### Key Attributes

The `Video` class exposes several important attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | `str` | TikTok's unique identifier for the video |
| `url` | `str` | The URL of the video on TikTok |
| `create_time` | `datetime` | When the video was created |
| `stats` | `dict` | Video statistics (views, likes, shares, etc.) |
| `author` | `User` | The user who created the video |
| `sound` | `Sound` | The sound/music used in the video |
| `hashtags` | `list[Hashtag]` | List of hashtags associated with the video |
| `as_dict` | `dict` | Raw data associated with the video |

Sources: [TikTokApi/api/video.py:31-46]()

## Video Initialization

You can initialize a `Video` object in three different ways:

```mermaid
flowchart TD
    A["Create Video Object"] --> B{"Choose Initialization Method"}
    B -->|"Using ID"| C["api.video(id='7041997751718137094')"]
    B -->|"Using URL"| D["api.video(url='https://www.tiktok.com/@user/video/123456')"]
    B -->|"Using Data"| E["api.video(data=video_data_dict)"]
```

Sources: [TikTokApi/api/video.py:48-74](), [examples/video_example.py:13-15]()

### Initialization Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | `str` | One of these is required | TikTok's video ID |
| `url` | `str` | One of these is required | Complete TikTok video URL |
| `data` | `dict` | One of these is required | Raw video data dictionary |

If only a URL is provided, the library will extract the video ID from it automatically.

Sources: [TikTokApi/api/video.py:48-74]()

## Working with Videos

### Retrieving Video Information

The `info()` method retrieves complete information about a video:

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant VideoObj as "Video Object"
    participant TikTokApi as "TikTokApi Internal"
    participant TikTokWeb as "TikTok Website"
    
    App->>VideoObj: await video.info()
    VideoObj->>TikTokApi: Get session
    VideoObj->>TikTokWeb: HTTP GET request to video URL
    TikTokWeb-->>VideoObj: HTML response
    VideoObj->>VideoObj: Extract SIGI_STATE or UNIVERSAL_DATA
    VideoObj->>VideoObj: Parse JSON data
    VideoObj->>VideoObj: Update attributes
    VideoObj-->>App: Return video_info dictionary
```

Sources: [TikTokApi/api/video.py:76-165](), [examples/video_example.py:21-22]()

> **Note**: The `info()` method requires an HTTP request to TikTok's servers, so it should be used sparingly.

### Downloading Video Content

The `bytes()` method allows you to download the actual video content:

```python
# Download entire video at once
video_bytes = await video.bytes()
with open("video.mp4", "wb") as f:
    f.write(video_bytes)

# Stream video in chunks
async for chunk in video.bytes(stream=True):
    # Process each chunk (e.g., save to file, upload, etc.)
    pass
```

Sources: [TikTokApi/api/video.py:167-206](), [examples/video_example.py:23-25]()

### Getting Video Comments

The `comments()` method returns an async iterator of `Comment` objects for the video:

```python
async for comment in video.comments(count=30):
    print(comment.text)
    print(comment.author.username)
    print(comment.likes_count)
```

Sources: [TikTokApi/api/video.py:238-283]()

### Finding Related Videos

The `related_videos()` method returns an async iterator of related `Video` objects:

```python
async for related_video in video.related_videos(count=10):
    print(related_video.id)
    # Process related videos
```

Sources: [TikTokApi/api/video.py:285-326](), [examples/video_example.py:17-19]()

## Video Relationships

Videos in TikTok are related to various other entities. The `Video` class maintains these relationships:

```mermaid
graph TD
    subgraph "Video Object Relationships"
        Video["Video"]
        User["User (author)"]
        Sound["Sound"]
        Hashtag["Hashtag[]"]
        Comment["Comment[]"]
        RelatedVideo["Related Video[]"]
        
        Video -->|"has author"| User
        Video -->|"uses"| Sound
        Video -->|"contains"| Hashtag
        Video -->|"has"| Comment
        Video -->|"relates to"| RelatedVideo
        
        Comment -->|"has replies"| Comment
    end
```

Sources: [TikTokApi/api/video.py:209-232](), [tests/test_integration.py:18-31]()

### Video and Author

Each video has an author (a `User` object), which you can access via the `author` attribute:

```python
user = video.author
print(user.username)  # Username of the video creator
```

### Video and Sound

Videos use sounds, which you can access via the `sound` attribute:

```python
sound = video.sound
print(sound.title)  # Title of the sound
```

### Video and Hashtags

Videos can have multiple hashtags, accessible via the `hashtags` attribute:

```python
for hashtag in video.hashtags:
    print(hashtag.name)  # Name of the hashtag
```

## Complete Example

Here's a complete example of using the Video API:

```python
async with TikTokApi() as api:
    await api.create_sessions(ms_tokens=[ms_token], num_sessions=1)
    
    # Create a Video object from URL
    video = api.video(url="https://www.tiktok.com/@username/video/1234567890")
    
    # Get video information
    video_info = await video.info()
    print(f"Video ID: {video.id}")
    print(f"Author: {video.author.username}")
    print(f"Sound: {video.sound.title}")
    
    # Download the video
    video_bytes = await video.bytes()
    with open("video.mp4", "wb") as f:
        f.write(video_bytes)
    
    # Get comments
    comment_count = 0
    async for comment in video.comments(count=20):
        comment_count += 1
        print(f"Comment {comment_count}: {comment.text}")
    
    # Get related videos
    async for related_video in video.related_videos(count=5):
        print(f"Related video: {related_video.id}")
```

Sources: [examples/video_example.py:10-29]()

## Integration with Other APIs

The Video API integrates with other TikTokApi components as shown below:

```mermaid
flowchart TD
    subgraph "TikTokApi Ecosystem"
        U["User API (section 3.1)"]
        V["Video API"]
        C["Comment API (section 3.3)"]
        S["Sound API (section 3.4)"]
        H["Hashtag API (section 3.5)"]
        T["Trending API (section 3.6)"]
        
        U -->|"user.videos()"| V
        U -->|"user.liked()"| V
        V -->|"video.author"| U
        V -->|"video.comments()"| C
        V -->|"video.sound"| S
        V -->|"video.hashtags"| H
        T -->|"trending.videos()"| V
        S -->|"sound.videos()"| V
        H -->|"hashtag.videos()"| V
    end
```

Sources: [tests/test_user.py:33-36](), [tests/test_trending.py:15-16](), [tests/test_hashtag.py:17-18](), [tests/test_sound.py:17-19](), [tests/test_integration.py:15-31]()

For more information on other related APIs:
- User API: see [User API](#3.1)
- Comment API: see [Comment API](#3.3)
- Sound API: see [Sound API](#3.4)
- Hashtag API: see [Hashtag API](#3.5)
- Trending API: see [Trending API](#3.6)

---

# Page: Hashtag API

# Hashtag API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TikTokApi/api/hashtag.py](TikTokApi/api/hashtag.py)
- [TikTokApi/api/sound.py](TikTokApi/api/sound.py)
- [TikTokApi/api/trending.py](TikTokApi/api/trending.py)
- [TikTokApi/exceptions.py](TikTokApi/exceptions.py)
- [imgs/tikhub.png](imgs/tikhub.png)
- [tests/test_hashtag.py](tests/test_hashtag.py)
- [tests/test_trending.py](tests/test_trending.py)
- [tests/test_user.py](tests/test_user.py)

</details>



The Hashtag API provides an interface for retrieving TikTok hashtag (challenge) metadata and associated videos. The `Hashtag` class represents a single TikTok hashtag and provides methods for fetching hashtag information and videos tagged with that hashtag. For information about other content types, see User API ([#3.1](#3.1)), Video API ([#3.2](#3.2)), and Sound API ([#3.4](#3.4)).

---

## Class Overview

The `Hashtag` class follows the parent reference pattern used throughout TikTok-Api, where all entity classes maintain a reference to the parent `TikTokApi` instance and delegate HTTP requests through it.

### Class Structure

```mermaid
classDiagram
    class Hashtag {
        +ClassVar[TikTokApi] parent
        +Optional[str] id
        +Optional[str] name
        +dict as_dict
        +Optional[str] split_name
        +Optional[dict] stats
        +__init__(name, id, data)
        +async info(**kwargs) dict
        +async videos(count, cursor, **kwargs) AsyncIterator[Video]
        -__extract_from_data()
    }
    
    class TikTokApi {
        +hashtag(name, id, data) Hashtag
        +make_request(url, params, headers, session_index)
        +video(data) Video
    }
    
    class Video {
        +id str
        +as_dict dict
    }
    
    Hashtag --> TikTokApi : parent reference
    Hashtag ..> Video : yields via videos()
    TikTokApi ..> Hashtag : factory method
```

**Sources:** [TikTokApi/api/hashtag.py:11-168]()

### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `parent` | `ClassVar[TikTokApi]` | Reference to the parent TikTokApi instance used for making requests |
| `id` | `Optional[str]` | The unique identifier for the hashtag (e.g., "5424") |
| `name` | `Optional[str]` | The hashtag text without the "#" symbol (e.g., "funny") |
| `as_dict` | `dict` | The raw JSON response data from TikTok |
| `split_name` | `Optional[str]` | Split title format from TikTok (populated after calling `info()`) |
| `stats` | `Optional[dict]` | Statistics about the hashtag (views, videos count, etc.) |

**Sources:** [TikTokApi/api/hashtag.py:23-30]()

---

## Initialization

The `Hashtag` class can be initialized through the `TikTokApi` factory method in three ways:

### Initialization by Name

```python
hashtag = api.hashtag(name="funny")
```

This is the most common initialization pattern. The hashtag ID will be automatically fetched when needed by calling `info()`.

**Sources:** [tests/test_hashtag.py:21](), [tests/test_hashtag.py:59]()

### Initialization by Name and ID

```python
hashtag = api.hashtag(name="funny", id="5424")
```

Providing both parameters avoids an extra API call to fetch the ID when using the `videos()` method.

**Sources:** [tests/test_hashtag.py:40]()

### Initialization from Response Data

```python
hashtag = api.hashtag(data=response_dict)
```

This pattern is used internally when hashtag data is embedded in other API responses (e.g., video objects).

**Sources:** [TikTokApi/api/hashtag.py:32-49]()

### Unicode Hashtag Support

The Hashtag API supports non-Latin characters, including Cyrillic, Chinese, Arabic, and other Unicode scripts:

```python
hashtag = api.hashtag(name="селфи")  # Cyrillic
await hashtag.info()
# Returns id="4385126", name="селфи"
```

**Sources:** [tests/test_hashtag.py:67-81]()

---

## Core Methods

### info() Method

The `info()` method fetches comprehensive metadata about the hashtag from TikTok.

```mermaid
sequenceDiagram
    participant User as User Code
    participant Hashtag as Hashtag Instance
    participant Parent as TikTokApi.parent
    participant TikTok as TikTok API

    User->>Hashtag: await hashtag.info()
    Hashtag->>Hashtag: Check if self.name exists
    
    alt name is None
        Hashtag-->>User: raise TypeError
    end
    
    Hashtag->>Hashtag: Build url_params<br/>{challengeName, msToken}
    Hashtag->>Parent: make_request(<br/>"https://www.tiktok.com/api/challenge/detail/",<br/>params, headers, session_index)
    Parent->>TikTok: GET /api/challenge/detail/?challengeName=...
    TikTok-->>Parent: JSON response
    Parent-->>Hashtag: resp dict
    
    alt resp is None
        Hashtag-->>User: raise InvalidResponseException
    end
    
    Hashtag->>Hashtag: self.as_dict = resp
    Hashtag->>Hashtag: __extract_from_data()
    Hashtag->>Hashtag: Extract id, name, split_name, stats
    Hashtag-->>User: Return resp dict
```

**Method Signature:**
```python
async def info(self, **kwargs) -> dict
```

**Parameters:**
- `**kwargs`: Optional keyword arguments
  - `ms_token`: Override the session's msToken
  - `headers`: Custom headers for the request
  - `session_index`: Specify which session to use from the pool

**Returns:** `dict` containing the full TikTok API response

**Raises:** 
- `TypeError`: If `name` was not provided during initialization
- `InvalidResponseException`: If TikTok returns `None` or an invalid response

**Sources:** [TikTokApi/api/hashtag.py:51-83]()

### videos() Method

The `videos()` method is an async generator that yields `Video` objects for videos associated with the hashtag. It automatically handles pagination.

```mermaid
flowchart TD
    Start["videos(count=30, cursor=0)"] --> CheckID{Has self.id?}
    CheckID -->|No| CallInfo["await self.info()"]
    CallInfo --> SetID["Extract id from response"]
    CheckID -->|Yes| InitLoop["found = 0"]
    SetID --> InitLoop
    
    InitLoop --> LoopCheck{found < count?}
    LoopCheck -->|No| End[Return]
    
    LoopCheck -->|Yes| BuildParams["params = {<br/>challengeID: self.id,<br/>count: 35,<br/>cursor: cursor}"]
    BuildParams --> MakeRequest["resp = await parent.make_request(<br/>/api/challenge/item_list/)"]
    
    MakeRequest --> ValidateResp{resp is None?}
    ValidateResp -->|Yes| RaiseError["raise InvalidResponseException"]
    ValidateResp -->|No| ProcessItems["for video in resp['itemList']"]
    
    ProcessItems --> YieldVideo["yield parent.video(data=video)"]
    YieldVideo --> IncrementFound["found += 1"]
    IncrementFound --> CheckHasMore{resp['hasMore']?}
    
    CheckHasMore -->|False| End
    CheckHasMore -->|True| UpdateCursor["cursor = resp['cursor']"]
    UpdateCursor --> LoopCheck
```

**Method Signature:**
```python
async def videos(self, count=30, cursor=0, **kwargs) -> AsyncIterator[Video]
```

**Parameters:**
- `count` (int): Number of videos to retrieve (default: 30)
- `cursor` (int): Pagination offset to start from (default: 0)
- `**kwargs`: Optional keyword arguments
  - `headers`: Custom headers for the request
  - `session_index`: Specify which session to use

**Returns:** `AsyncIterator[Video]` - An async generator yielding Video objects

**Raises:**
- `InvalidResponseException`: If TikTok returns an invalid response

**Automatic ID Resolution:**
If the `id` attribute is not set when `videos()` is called, the method automatically invokes `info()` to fetch it.

**Sources:** [TikTokApi/api/hashtag.py:85-138]()

---

## Request Flow and API Endpoints

### API Endpoints Used

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `info()` | `/api/challenge/detail/` | Fetch hashtag metadata |
| `videos()` | `/api/challenge/item_list/` | Fetch paginated video list |

### info() Request Parameters

```mermaid
graph LR
    Params["URL Parameters"] --> ChallengeName["challengeName<br/>(from self.name)"]
    Params --> MsToken["msToken<br/>(from kwargs or session)"]
    
    Headers["HTTP Headers"] --> StandardHeaders["Standard TikTok headers<br/>(managed by parent)"]
    Headers --> XBogus["X-Bogus signature<br/>(generated by parent)"]
```

**Sources:** [TikTokApi/api/hashtag.py:66-76]()

### videos() Request Parameters

```mermaid
graph LR
    Params["URL Parameters"] --> ChallengeID["challengeID<br/>(from self.id)"]
    Params --> Count["count: 35<br/>(batch size)"]
    Params --> Cursor["cursor<br/>(pagination offset)"]
    
    Note["Note: count is fixed at 35<br/>for batch size, regardless of<br/>user's requested count"]
```

**Sources:** [TikTokApi/api/hashtag.py:112-116]()

---

## Data Extraction and Response Handling

The `__extract_from_data()` method parses TikTok's JSON responses and populates the Hashtag instance attributes. TikTok returns hashtag data in different formats depending on the endpoint.

### Response Format Variations

```mermaid
graph TB
    Response["TikTok API Response"] --> Format1{Response contains<br/>'challengeInfo'?}
    Format1 -->|Yes| DetailResponse["From /challenge/detail/"]
    Format1 -->|No| DirectFormat["Direct format with<br/>'title' and 'id'"]
    
    DetailResponse --> ExtractChallenge["data['challengeInfo']['challenge']"]
    ExtractChallenge --> SetIDName1["self.id = challenge['id']<br/>self.name = challenge['title']<br/>self.split_name = challenge['splitTitle']"]
    
    DetailResponse --> ExtractStats["data['challengeInfo']['stats']"]
    ExtractStats --> SetStats["self.stats = stats"]
    
    DirectFormat --> SetIDName2["self.id = data['id']<br/>self.name = data['title']"]
```

### Extraction Logic

The extraction method handles two response structures:

1. **Direct format** (lines 143-145): Used when hashtag data is embedded in other responses
   - Keys: `title`, `id`
   
2. **Challenge info format** (lines 147-154): Used by the `/api/challenge/detail/` endpoint
   - Nested under: `challengeInfo.challenge`
   - Keys: `id`, `title`, `splitTitle`
   - Stats available under: `challengeInfo.stats`

**Error Handling:**
If neither format successfully extracts `id` and `name`, an error is logged but no exception is raised.

**Sources:** [TikTokApi/api/hashtag.py:139-161]()

---

## Usage Patterns

### Basic Hashtag Information Retrieval

```python
async with TikTokApi() as api:
    await api.create_sessions(ms_tokens=[ms_token], num_sessions=1)
    
    hashtag = api.hashtag(name="funny")
    info = await hashtag.info()
    
    print(f"Hashtag: {hashtag.name}")
    print(f"ID: {hashtag.id}")
    print(f"Stats: {hashtag.stats}")
```

**Sources:** [tests/test_hashtag.py:49-63]()

### Fetching Videos with Pagination

```python
async with TikTokApi() as api:
    await api.create_sessions(ms_tokens=[ms_token], num_sessions=1)
    
    hashtag = api.hashtag(name="funny")
    
    # Fetch 100 videos (automatically paginated)
    video_count = 0
    async for video in hashtag.videos(count=100):
        print(f"Video ID: {video.id}")
        video_count += 1
    
    print(f"Retrieved {video_count} videos")
```

**Pagination Behavior:**
- Each request fetches up to 35 videos (hardcoded batch size)
- The generator automatically makes multiple requests until `count` is reached or no more videos are available
- The `hasMore` flag in the response controls whether to continue pagination

**Sources:** [tests/test_hashtag.py:30-45]()

### Multi-Page Retrieval Pattern

```mermaid
sequenceDiagram
    participant User as User Code
    participant Generator as videos() generator
    participant API as TikTok API
    
    User->>Generator: async for video in hashtag.videos(count=100)
    
    loop Until found >= count or hasMore == False
        Generator->>API: Request batch (count=35, cursor=N)
        API-->>Generator: {itemList: [...], hasMore: True, cursor: M}
        
        loop For each video in itemList
            Generator-->>User: yield Video object
        end
        
        Generator->>Generator: Update cursor = M<br/>Update found += len(itemList)
    end
```

**Sources:** [TikTokApi/api/hashtag.py:111-137]()

---

## Integration with Other Entities

The Hashtag class integrates with the broader TikTok-Api ecosystem through the parent reference pattern and object composition.

### Entity Relationships

```mermaid
graph TB
    TikTokApi["TikTokApi<br/>(Central Orchestrator)"]
    Hashtag["Hashtag Instance"]
    Video["Video Instance"]
    
    TikTokApi -->|"factory method:<br/>api.hashtag()"| Hashtag
    Hashtag -->|"parent reference"| TikTokApi
    
    Hashtag -->|"videos() yields"| Video
    Video -->|"data contains"| HashtagData["Hashtag data<br/>(as embedded dict)"]
    
    Hashtag -->|"delegates requests to"| TikTokApi
    TikTokApi -->|"creates via:<br/>parent.video(data=item)"| Video
    
    Video -->|"can contain reference to"| Hashtag
```

### Object Creation Flow

When `videos()` yields Video objects, it uses the parent's factory method:

```python
# In hashtag.py lines 130-131
for video in resp.get("itemList", []):
    yield self.parent.video(data=video)
```

This ensures:
1. All Video objects maintain the parent reference chain
2. Embedded hashtag data in video responses can be extracted
3. The system maintains a consistent object graph

**Sources:** [TikTokApi/api/hashtag.py:130-131]()

---

## Error Handling

### Exception Types

The Hashtag API may raise the following exceptions:

| Exception | When Raised | Recovery Strategy |
|-----------|-------------|-------------------|
| `TypeError` | `name` not provided when calling `info()` | Ensure hashtag is initialized with `name` parameter |
| `InvalidResponseException` | TikTok returns `None` or malformed response | Check network connectivity, session validity, or retry |

### Common Error Scenarios

**Missing Name on info() Call:**
```python
hashtag = api.hashtag(id="5424")  # No name provided
await hashtag.info()  # Raises TypeError
```

**Invalid Response Handling:**
The library checks for `None` responses and raises appropriate exceptions rather than allowing `None` values to propagate.

**Sources:** [TikTokApi/api/hashtag.py:61-64](), [TikTokApi/api/hashtag.py:78-79](), [TikTokApi/api/hashtag.py:125-128]()

---

## Implementation Details

### String Representation

The Hashtag class implements `__repr__()` and `__str__()` for debugging and logging:

```python
str(hashtag)
# Returns: "TikTokApi.hashtag(id='5424', name='funny')"
```

This format makes it easy to recreate the object and understand its state.

**Sources:** [TikTokApi/api/hashtag.py:163-167]()

### Attribute Safety

The class uses `getattr()` with defaults to safely access potentially unset attributes:

```python
id = getattr(self, "id", None)
name = getattr(self, "name", None)
```

This pattern prevents `AttributeError` exceptions when attributes haven't been populated yet.

**Sources:** [TikTokApi/api/hashtag.py:106](), [TikTokApi/api/hashtag.py:156-158]()

---

## Testing

The Hashtag API is validated through comprehensive integration tests that verify:

1. **Single-page video retrieval** - Fetching 30 videos ([tests/test_hashtag.py:11-26]())
2. **Multi-page video retrieval** - Fetching 100+ videos with pagination ([tests/test_hashtag.py:30-45]())
3. **Hashtag info retrieval** - Fetching metadata and validating ID/name ([tests/test_hashtag.py:49-63]())
4. **Unicode hashtag support** - Non-Latin characters (Cyrillic example) ([tests/test_hashtag.py:67-81]())

All tests follow the standard pattern:
1. Create TikTokApi instance
2. Initialize sessions with msToken
3. Create hashtag instance
4. Execute method and validate results

**Sources:** [tests/test_hashtag.py:1-82]()

---

# Page: Sound API

# Sound API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TikTokApi/api/hashtag.py](TikTokApi/api/hashtag.py)
- [TikTokApi/api/sound.py](TikTokApi/api/sound.py)
- [TikTokApi/api/trending.py](TikTokApi/api/trending.py)
- [TikTokApi/exceptions.py](TikTokApi/exceptions.py)
- [imgs/tikhub.png](imgs/tikhub.png)
- [tests/test_integration.py](tests/test_integration.py)
- [tests/test_search.py](tests/test_search.py)
- [tests/test_sound.py](tests/test_sound.py)

</details>



## Purpose and Scope

This document covers the `Sound` class, which provides an interface for retrieving TikTok sound/music/song information and related content. The Sound API allows you to fetch sound metadata and iterate through videos that use a specific sound.

For information about retrieving videos, see [Video API](#3.2). For user profiles, see [User API](#3.1). For the core API orchestrator, see [TikTokApi Main Class](#2.1).

**Sources:** [TikTokApi/api/sound.py:1-180]()

---

## Sound Class Architecture

The `Sound` class follows the hub-and-spoke pattern used by all API entity classes in this library. It maintains a reference to the parent `TikTokApi` instance and delegates all HTTP requests through the parent's `make_request()` method.

### Sound Class Structure

```mermaid
graph TB
    subgraph "TikTokApi Core"
        API["TikTokApi<br/>parent instance"]
    end
    
    subgraph "Sound Entity"
        SOUND["Sound<br/>TikTokApi/api/sound.py"]
        INIT["__init__(id, data)"]
        INFO["info(**kwargs)<br/>→ dict"]
        VIDEOS["videos(count, cursor, **kwargs)<br/>→ AsyncIterator[Video]"]
        EXTRACT["__extract_from_data()<br/>private method"]
    end
    
    subgraph "Attributes"
        ID["id: str<br/>TikTok sound ID"]
        TITLE["title: Optional[str]"]
        AUTHOR["author: Optional[User]"]
        DURATION["duration: Optional[int]"]
        ORIGINAL["original: Optional[bool]"]
        ASDICT["as_dict: dict<br/>raw API response"]
    end
    
    subgraph "Related Entities"
        USER["User<br/>sound author"]
        VIDEO["Video<br/>uses sound"]
    end
    
    API -->|"creates via<br/>api.sound()"| SOUND
    SOUND -.->|"parent reference"| API
    SOUND --> INIT
    SOUND --> INFO
    SOUND --> VIDEOS
    SOUND --> EXTRACT
    
    SOUND --> ID
    SOUND --> TITLE
    SOUND --> AUTHOR
    SOUND --> DURATION
    SOUND --> ORIGINAL
    SOUND --> ASDICT
    
    AUTHOR -.->|"references"| USER
    VIDEOS -.->|"yields"| VIDEO
    
    INFO -.->|"delegates to"| API
    VIDEOS -.->|"delegates to"| API
```

**Sources:** [TikTokApi/api/sound.py:11-44](), [TikTokApi/api/sound.py:23-32]()

---

## Initialization

The `Sound` class can be instantiated in two ways:

### Via Factory Method (Recommended)

The primary way to create a `Sound` instance is through the `TikTokApi.sound()` factory method:

```python
sound = api.sound(id='7016547803243022337')
```

This ensures the `parent` reference is properly set.

### Constructor Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | `Optional[str]` | Yes* | TikTok's unique identifier for the sound |
| `data` | `Optional[dict]` | No | Pre-populated sound data from API response |

*Either `id` or `data` must be provided. If `data` is provided, `id` is extracted from it.

**Sources:** [TikTokApi/api/sound.py:34-44]()

---

## Retrieving Sound Information

### The `info()` Method

The `info()` method retrieves comprehensive metadata about a sound from TikTok's API.

```mermaid
sequenceDiagram
    participant User as User Code
    participant Sound as Sound Instance
    participant API as TikTokApi
    participant Session as Session Manager
    participant TT as TikTok API

    User->>Sound: await sound.info()
    Sound->>Sound: Validate id exists
    Sound->>Sound: Build URL params
    
    Sound->>API: make_request(url, params, headers, session_index)
    API->>Session: Get valid session
    Session-->>API: Session with msToken
    
    API->>API: Generate X-Bogus signature
    API->>TT: GET /api/music/detail/
    TT-->>API: JSON response
    
    alt Invalid Response
        API->>API: Raise InvalidResponseException
    end
    
    API-->>Sound: Response dict
    Sound->>Sound: __extract_from_data()
    Sound->>Sound: Update attributes
    Sound-->>User: Return response dict
```

### Method Signature

```python
async def info(self, **kwargs) -> dict
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ms_token` | `str` (via kwargs) | Optional. Override default msToken for this request |
| `headers` | `dict` (via kwargs) | Optional. Custom headers for this request |
| `session_index` | `int` (via kwargs) | Optional. Specific session to use from pool |

### API Endpoint

- **URL:** `https://www.tiktok.com/api/music/detail/`
- **Method:** GET
- **Parameters:** `musicId`, `msToken`

### Return Value

Returns a dictionary containing the raw JSON response from TikTok, which includes:

```python
{
    "musicInfo": {
        "music": {
            "id": str,
            "title": str,
            "playUrl": str,
            "coverLarge": str,
            "duration": int,
            "original": bool
        },
        "author": dict or str  # User data or username
    },
    "stats": {
        # Statistics about the sound
    }
}
```

**Sources:** [TikTokApi/api/sound.py:46-85](), [TikTokApi/api/sound.py:142-173]()

---

## Retrieving Videos by Sound

### The `videos()` Method

The `videos()` method returns an async generator that yields `Video` objects for videos created with this sound. It handles pagination automatically.

```mermaid
sequenceDiagram
    participant User as User Code
    participant Sound as Sound Instance
    participant API as TikTokApi
    participant TT as TikTok API

    User->>Sound: async for video in sound.videos(count=100)
    
    loop Until count reached or no more videos
        Sound->>Sound: Check id exists
        Sound->>Sound: Build params with cursor
        
        Sound->>API: make_request(url='/api/music/item_list/', params)
        API->>TT: GET with musicID, count, cursor
        TT-->>API: JSON response with itemList
        
        alt Invalid Response
            API->>API: Raise InvalidResponseException
        end
        
        API-->>Sound: Response dict
        
        loop For each item in itemList
            Sound->>API: video(data=item)
            API-->>Sound: Video instance
            Sound-->>User: yield Video
        end
        
        Sound->>Sound: Check hasMore flag
        Sound->>Sound: Update cursor
    end
```

### Method Signature

```python
async def videos(self, count=30, cursor=0, **kwargs) -> AsyncIterator[Video]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `count` | `int` | 30 | Total number of videos to retrieve |
| `cursor` | `int` | 0 | Pagination offset (0-based) |
| `ms_token` | `str` (via kwargs) | None | Optional msToken override |
| `headers` | `dict` (via kwargs) | None | Optional custom headers |
| `session_index` | `int` (via kwargs) | None | Optional session index |

### API Endpoint

- **URL:** `https://www.tiktok.com/api/music/item_list/`
- **Method:** GET
- **Parameters:** `musicID`, `count`, `cursor`

### Pagination Logic

The method implements automatic pagination:

1. Requests batches of up to 30 videos per request
2. Continues fetching until `count` videos are yielded or `hasMore` is `false`
3. Updates `cursor` automatically between requests using the API response

**Sources:** [TikTokApi/api/sound.py:87-140]()

---

## Sound Data Model

### Core Attributes

| Attribute | Type | Source | Description |
|-----------|------|--------|-------------|
| `id` | `str` | Required | TikTok's unique identifier for the sound |
| `title` | `Optional[str]` | `info()` | The title/name of the sound |
| `author` | `Optional[User]` | `info()` | User who created the sound (if applicable) |
| `duration` | `Optional[int]` | `info()` | Duration of the sound in seconds |
| `original` | `Optional[bool]` | `info()` | Whether this is an original sound (not from music library) |
| `as_dict` | `dict` | Any method | Raw API response data |

### Extended Attributes (After `info()` Call)

After calling `info()`, additional attributes may be populated:

| Attribute | Type | Description |
|-----------|------|-------------|
| `play_url` | `str` | URL to play/download the sound |
| `cover_large` | `str` | URL to the sound's cover image |
| `stats` | `dict` | Statistics about the sound (usage count, etc.) |

### Data Extraction Flow

```mermaid
graph TB
    API_RESPONSE["API Response<br/>musicInfo or music keys"]
    EXTRACT["__extract_from_data()"]
    
    subgraph "Extraction Logic"
        CHECK_MUSICINFO{"Has 'musicInfo'<br/>key?"}
        CHECK_MUSIC{"Has 'music'<br/>key?"}
        
        EXTRACT_AUTHOR["Extract author<br/>(dict or string)"]
        CREATE_USER["parent.user(data=author)<br/>or<br/>parent.user(username=author)"]
        
        EXTRACT_FIELDS["Extract:<br/>title, id, original,<br/>playUrl, coverLarge,<br/>duration"]
    end
    
    ATTRIBUTES["Sound Attributes<br/>Updated"]
    ERROR["Logger error if<br/>id is None"]
    
    API_RESPONSE --> EXTRACT
    EXTRACT --> CHECK_MUSICINFO
    
    CHECK_MUSICINFO -->|Yes| EXTRACT_AUTHOR
    EXTRACT_AUTHOR --> CREATE_USER
    CREATE_USER --> EXTRACT_FIELDS
    
    CHECK_MUSICINFO -->|No| CHECK_MUSIC
    CHECK_MUSIC -->|Yes| EXTRACT_FIELDS
    
    EXTRACT_FIELDS --> ATTRIBUTES
    ATTRIBUTES --> ERROR
```

**Sources:** [TikTokApi/api/sound.py:142-173]()

---

## Integration with Other Entities

### Sound and Video Relationship

Videos contain references to the sounds they use:

```python
# Videos have a sound attribute
video = api.video(id='...')
await video.info()
sound = video.sound  # Sound instance
assert sound.id is not None
```

### Sound and User Relationship

Sounds can have authors (creators):

```python
sound = api.sound(id='7016547803243022337')
await sound.info()

if sound.author:
    # sound.author is a User instance
    author_username = sound.author.username
    author_id = sound.author.user_id
```

The `author` attribute is populated in two ways:

1. **As User object:** If the API returns author data as a dict, it's converted to a `User` instance via `parent.user(data=author)`
2. **As username:** If the API returns author as a string, it's converted to a `User` instance via `parent.user(username=author)`

**Sources:** [TikTokApi/api/sound.py:146-151](), [tests/test_integration.py:30-37]()

---

## Common Usage Patterns

### Basic Sound Information Retrieval

```python
from TikTokApi import TikTokApi

async with TikTokApi() as api:
    await api.create_sessions(ms_tokens=[ms_token], num_sessions=1, headless=True)
    
    sound = api.sound(id='7016547803243022337')
    sound_data = await sound.info()
    
    print(f"Title: {sound.title}")
    print(f"Duration: {sound.duration} seconds")
    print(f"Original: {sound.original}")
```

### Iterating Through Videos Using a Sound

```python
async with TikTokApi() as api:
    await api.create_sessions(ms_tokens=[ms_token], num_sessions=1, headless=True)
    
    sound = api.sound(id='7016547803243022337')
    
    video_count = 0
    async for video in sound.videos(count=100):
        print(f"Video ID: {video.id}")
        video_count += 1
    
    print(f"Total videos retrieved: {video_count}")
```

### Accessing Sound from Video

```python
async with TikTokApi() as api:
    await api.create_sessions(ms_tokens=[ms_token], num_sessions=1, headless=True)
    
    # Get a hashtag's videos
    async for video in api.hashtag(name='funny').videos(count=1):
        # Access the sound used in the video
        if video.sound:
            print(f"Sound ID: {video.sound.id}")
            # Can fetch more info about the sound if needed
            await video.sound.info()
            print(f"Sound Title: {video.sound.title}")
```

**Sources:** [tests/test_sound.py:10-44](), [tests/test_integration.py:21-32]()

---

## Error Handling

### Sound-Specific Exceptions

#### `SoundRemovedException`

Raised when a sound has been removed by TikTok and no longer has a valid ID.

```python
from TikTokApi.exceptions import SoundRemovedException

try:
    sound = api.sound(id='invalid_or_removed_id')
    await sound.info()
except SoundRemovedException as e:
    print(f"Sound has been removed: {e.message}")
```

**Sources:** [TikTokApi/exceptions.py:26-27]()

### Common Exceptions

| Exception | When Raised | Cause |
|-----------|-------------|-------|
| `TypeError` | During initialization or method calls | Missing required `id` parameter |
| `InvalidResponseException` | During `info()` or `videos()` calls | TikTok returned `None` or malformed response |
| `EmptyResponseException` | During API requests | TikTok returned empty response |
| `CaptchaException` | During API requests | TikTok is showing captcha (session needs refresh) |

### Error Handling Pattern

```python
from TikTokApi.exceptions import (
    InvalidResponseException,
    SoundRemovedException,
    TikTokException
)

try:
    sound = api.sound(id='7016547803243022337')
    await sound.info()
    
    async for video in sound.videos(count=50):
        # Process video
        pass
        
except SoundRemovedException as e:
    # Sound was removed from TikTok
    logger.error(f"Sound removed: {e}")
except InvalidResponseException as e:
    # API returned invalid data
    logger.error(f"Invalid response: {e}")
except TikTokException as e:
    # Generic TikTok API error
    logger.error(f"TikTok error: {e}")
```

**Sources:** [TikTokApi/exceptions.py:1-36](), [TikTokApi/api/sound.py:46-85]()

---

## Implementation Details

### Parent Reference Pattern

Like all entity classes, `Sound` uses a `ClassVar` parent reference:

```python
parent: ClassVar[TikTokApi]
```

This is set by the factory method on `TikTokApi` and allows the Sound instance to delegate all requests to the centralized request handler.

### Request Delegation

All HTTP requests go through `self.parent.make_request()`:

```python
resp = await self.parent.make_request(
    url="https://www.tiktok.com/api/music/detail/",
    params=url_params,
    headers=kwargs.get("headers"),
    session_index=kwargs.get("session_index"),
)
```

This ensures:
- Proper session management
- X-Bogus signature generation
- msToken injection
- Error handling and retry logic
- Playwright-based request execution

### String Representation

The Sound class provides a human-readable string representation:

```python
def __str__(self):
    return f"TikTokApi.sound(id='{getattr(self, 'id', None)}')"
```

This is useful for debugging and logging.

**Sources:** [TikTokApi/api/sound.py:21](), [TikTokApi/api/sound.py:70-78](), [TikTokApi/api/sound.py:175-179]()

---

# Page: Trending API

# Trending API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TikTokApi/api/hashtag.py](TikTokApi/api/hashtag.py)
- [TikTokApi/api/sound.py](TikTokApi/api/sound.py)
- [TikTokApi/api/trending.py](TikTokApi/api/trending.py)
- [TikTokApi/exceptions.py](TikTokApi/exceptions.py)
- [imgs/tikhub.png](imgs/tikhub.png)
- [tests/test_hashtag.py](tests/test_hashtag.py)
- [tests/test_trending.py](tests/test_trending.py)
- [tests/test_user.py](tests/test_user.py)

</details>



The `Trending` class provides access to TikTok's trending content from the For You Page (FYP). It retrieves videos that TikTok's recommendation algorithm has determined to be trending at the time of the request. This class consists of static methods that delegate to the parent `TikTokApi` instance for request execution.

## Overview

The `Trending` class is implemented with static methods that access trending content from TikTok's `/api/recommend/item_list/` endpoint. The class maintains a reference to the parent `TikTokApi` instance through the `parent` class variable.

**Class Diagram: Trending API Structure**
```mermaid
classDiagram
    class TikTokApi {
        +trending: Trending
        +make_request(url, params, headers, session_index)
        +video(data: dict) Video
    }
    class Trending {
        +parent: TikTokApi
        +videos(count, **kwargs)$ AsyncIterator~Video~
    }
    class Video {
        +id: str
        +as_dict: dict
    }
    
    TikTokApi --> Trending : "contains as property"
    Trending ..> TikTokApi : "uses parent for requests"
    Trending ..> Video : "yields via parent.video()"
```

Sources: [TikTokApi/api/trending.py:1-61]()
</thinking>

**Key Characteristics:**

| Property | Value |
|----------|-------|
| Class Name | `Trending` |
| Parent Reference | `parent: TikTokApi` (class variable) |
| Primary Method | `videos()` (static method) |
| API Endpoint | `/api/recommend/item_list/` |
| Request Type | Asynchronous via `make_request()` |
| Return Type | `AsyncIterator[Video]` |

Sources: [TikTokApi/api/trending.py:11-61]()

## Usage

The `Trending` API is accessed through the `trending` property of the `TikTokApi` instance. All methods are static and require a valid parent `TikTokApi` with active sessions.

### Basic Usage Pattern

**Sequence Diagram: Trending Videos Request Flow**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "TikTokApi instance"
    participant Trending as "Trending.videos()"
    participant MakeRequest as "parent.make_request()"
    participant TT as "TikTok /api/recommend/item_list/"
    
    App->>API: "async with TikTokApi()"
    App->>API: "await create_sessions()"
    App->>Trending: "api.trending.videos(count=30)"
    
    loop "while found < count"
        Trending->>MakeRequest: "url='/api/recommend/item_list/'"
        Note over Trending,MakeRequest: "params={'from_page': 'fyp', 'count': 30}"
        MakeRequest->>TT: "HTTP request with X-Bogus signing"
        TT-->>MakeRequest: "JSON response"
        MakeRequest-->>Trending: "resp dict"
        
        loop "for video in resp['itemList']"
            Trending->>API: "parent.video(data=video)"
            API-->>Trending: "Video object"
            Trending-->>App: "yield Video"
        end
        
        alt "resp['hasMore'] == False"
            Trending-->>App: "return (stop iteration)"
        end
    end
```

Sources: [TikTokApi/api/trending.py:36-61](), [tests/test_trending.py:10-24]()

### Code Example

```python
from TikTokApi import TikTokApi
import os

ms_token = os.environ.get("ms_token", None)

async def get_trending_videos():
    api = TikTokApi()
    async with api:
        # Initialize browser sessions
        await api.create_sessions(
            ms_tokens=[ms_token], 
            num_sessions=1,
            sleep_after=3,
            headless=True
        )
        
        # Retrieve trending videos from FYP
        count = 0
        async for video in api.trending.videos(count=100):
            print(f"Video ID: {video.id}")
            count += 1
            
        assert count >= 100  # Verify retrieval
```

This pattern matches the test implementation, which validates that at least the requested number of videos are returned.

Sources: [tests/test_trending.py:10-24]()

## Implementation Details

The `Trending` class is implemented with a static method pattern. It maintains no instance state and relies entirely on the parent `TikTokApi` reference for request execution and object creation.

### Class Structure

**Data Flow Diagram: Trending API Request Processing**
```mermaid
flowchart LR
    subgraph Client["Client Application"]
        AppCode["Application Code"]
    end
    
    subgraph TikTokApiPkg["TikTokApi Package"]
        API["TikTokApi instance\n(parent)"]
        Trending["Trending.videos()\nstatic method"]
        MakeReq["make_request()"]
        VideoFactory["video(data=dict)"]
    end
    
    subgraph TikTokBackend["TikTok Server"]
        Endpoint["/api/recommend/item_list/\nfrom_page=fyp"]
    end
    
    AppCode -->|"api.trending.videos()"| Trending
    Trending -->|"Trending.parent.make_request()"| MakeReq
    MakeReq -->|"HTTP with X-Bogus"| Endpoint
    Endpoint -->|"JSON: {itemList: [...], hasMore: bool}"| MakeReq
    MakeReq -->|"resp dict"| Trending
    Trending -->|"Trending.parent.video(data=item)"| VideoFactory
    VideoFactory -->|"Video object"| Trending
    Trending -->|"yield Video"| AppCode
```

Sources: [TikTokApi/api/trending.py:11-61]()

### Parent Reference Pattern

The `Trending` class uses a class variable to reference the parent `TikTokApi` instance:

```python
class Trending:
    parent: TikTokApi
```

This reference is set when the `TikTokApi` instance creates the `Trending` object. The static `videos()` method accesses this parent via `Trending.parent` to:
1. Execute `make_request()` for API calls
2. Create `Video` objects via `parent.video(data=...)`

Sources: [TikTokApi/api/trending.py:11-14]()

### Request Execution Flow

The `videos()` static method implements the following algorithm:

**Step-by-Step Execution:**

1. **Parameter Construction** ([TikTokApi/api/trending.py:38-41]()):
   ```python
   params = {
       "from_page": "fyp",  # For You Page
       "count": count,      # Number of videos to retrieve
   }
   ```

2. **API Request** ([TikTokApi/api/trending.py:43-48]()):
   - Calls `Trending.parent.make_request()` with URL `https://www.tiktok.com/api/recommend/item_list/`
   - Passes optional `headers` and `session_index` from `**kwargs`
   - Request is signed with X-Bogus parameter (handled by `make_request()`)

3. **Response Validation** ([TikTokApi/api/trending.py:50-53]()):
   - Checks if response is `None`
   - Raises `InvalidResponseException` on invalid response

4. **Video Object Creation** ([TikTokApi/api/trending.py:55-57]()):
   - Iterates through `resp.get("itemList", [])`
   - Each item is converted to a `Video` object via `Trending.parent.video(data=video)`
   - Increments `found` counter

5. **Pagination Handling** ([TikTokApi/api/trending.py:59-60]()):
   - Checks `resp.get("hasMore", False)`
   - Returns (stops iteration) if no more videos available
   - Otherwise, loop continues with next batch

Sources: [TikTokApi/api/trending.py:36-61]()

### Response Structure

The API endpoint returns JSON with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `itemList` | `list[dict]` | Array of video data dictionaries |
| `hasMore` | `bool` | Indicates if more trending videos are available |

Each item in `itemList` contains video metadata passed to the `Video` class constructor.

Sources: [TikTokApi/api/trending.py:55-60]()

## API Reference

### `Trending.videos(count=30, **kwargs)`

Static method that retrieves trending videos from TikTok's For You Page recommendation feed.

**Method Signature:**
```python
@staticmethod
async def videos(count=30, **kwargs) -> AsyncIterator[Video]
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `count` | `int` | `30` | Number of videos to retrieve from trending feed |
| `**kwargs` | `dict` | `{}` | Additional optional parameters |

**Supported `**kwargs`:**

| Key | Type | Description |
|-----|------|-------------|
| `headers` | `dict` | Custom HTTP headers to include in the request |
| `session_index` | `int` | Specific session index from the session pool to use |

**Returns:**
- `AsyncIterator[Video]`: Asynchronous iterator yielding `Video` objects representing trending videos

**Raises:**
- `InvalidResponseException`: When TikTok returns `None` or an invalid response structure

**Usage Notes:**
- Method is static but requires `Trending.parent` to be set to a valid `TikTokApi` instance
- Automatically handles pagination by checking `hasMore` in response
- Continues fetching until `count` videos retrieved or no more available
- Each video is constructed via `Trending.parent.video(data=item)`

Sources: [TikTokApi/api/trending.py:16-61]()

## Relationship with Other Components

The `Trending` class follows the same delegation pattern as other API entity classes. It relies on the parent `TikTokApi` for all request execution and object creation.

**Component Integration Diagram**
```mermaid
graph TB
    subgraph Core["Core System"]
        TikTokApi["TikTokApi\n(tiktok.py)"]
        MakeRequest["make_request()"]
        VideoFactory["video() factory"]
    end
    
    subgraph EntityAPIs["API Entity Classes"]
        Trending["Trending\n(trending.py)"]
        User["User\n(user.py)"]
        Hashtag["Hashtag\n(hashtag.py)"]
        Sound["Sound\n(sound.py)"]
        Video["Video\n(video.py)"]
    end
    
    subgraph Dependencies["Dependencies"]
        Sessions["Session Pool"]
        XBogus["X-Bogus Signing"]
    end
    
    TikTokApi --> Trending
    TikTokApi --> User
    TikTokApi --> Hashtag
    TikTokApi --> Sound
    
    Trending -.->|"parent.make_request()"| MakeRequest
    Trending -.->|"parent.video()"| VideoFactory
    VideoFactory --> Video
    
    MakeRequest --> Sessions
    MakeRequest --> XBogus
    
    Video -.->|"contains"| User
    Video -.->|"contains"| Sound
    Video -.->|"contains"| Hashtag
```

Sources: [TikTokApi/api/trending.py:1-61]()

**Dependency Summary:**

| Component | Relationship | Purpose |
|-----------|--------------|---------|
| `TikTokApi` | Parent reference via `Trending.parent` | Provides `make_request()` and factory methods |
| `Video` | Created via `parent.video(data=...)` | Yielded as result objects |
| `InvalidResponseException` | Imported and raised | Error handling for invalid responses |
| Session Pool | Used via `make_request()` | Browser automation and authentication |
| X-Bogus Signing | Applied by `make_request()` | Request security headers |

Sources: [TikTokApi/api/trending.py:1-8]()

## Testing

The `Trending` class is validated in `tests/test_trending.py` with an integration test that verifies video retrieval functionality.

### Test Implementation

The test suite includes:

**Test: `test_trending()`** ([tests/test_trending.py:9-24]()):

```python
@pytest.mark.asyncio
async def test_trending():
    api = TikTokApi()
    async with api:
        await api.create_sessions(
            ms_tokens=[ms_token],
            num_sessions=1,
            sleep_after=3,
            browser=os.getenv("TIKTOK_BROWSER", "chromium"),
            headless=headless,
        )
        count = 0
        async for video in api.trending.videos(count=100):
            count += 1
        
        assert count >= 100
```

**Test Validation:**
1. Creates `TikTokApi` instance with context manager
2. Initializes browser session with `ms_token`
3. Requests 100 trending videos via `api.trending.videos(count=100)`
4. Iterates through async generator, counting results
5. Asserts at least 100 videos were retrieved

Sources: [tests/test_trending.py:1-24]()

## Limitations

- The Trending API currently only supports retrieving videos and does not provide filtering options
- It accesses the "For You Page" recommendation feed, which may vary based on session cookies or geolocation
- The current implementation does not support pagination beyond the initial response if TikTok indicates more results are available

## Related Pages

- For information on retrieving specific videos, see [Video API](#3.2)
- For searching for specific content, see [Search API](#3.7)
- For retrieving content by hashtag, see [Hashtag API](#3.5)

---

# Page: Search API

# Search API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_integration.py](tests/test_integration.py)
- [tests/test_search.py](tests/test_search.py)
- [tests/test_sound.py](tests/test_sound.py)

</details>



## Purpose and Scope

The Search API provides methods for searching TikTok content including users, videos, sounds, hashtags, and live streams. This page documents the `Search` class and its search methods, focusing on how to perform queries and retrieve paginated results.

For information about other content retrieval methods, see:
- [User API](#3.1) - for retrieving user profile data and content
- [Video API](#3.2) - for retrieving individual video information
- [Hashtag API](#3.3) - for hashtag-specific content
- [Trending API](#3.5) - for trending content discovery

## Overview

The `Search` class is one of the API entity classes in TikTok-Api. Unlike entity classes that represent specific TikTok objects (User, Video, etc.), the Search class provides query-based content discovery capabilities. It follows the same delegation pattern as other entity classes, routing all requests through the parent `TikTokApi` instance for session management and request execution.

The Search API is accessed as a property of the main `TikTokApi` instance and provides async generator methods that yield result objects (User, Video, etc.) based on search queries.

## Accessing the Search API

### Search Instance Creation

The Search API is accessed via the `search` property on a `TikTokApi` instance. Unlike other entity classes that use factory methods, Search is available directly:

```python
api = TikTokApi()
async with api:
    await api.create_sessions(ms_tokens=[ms_token], num_sessions=1)
    # Access search through the api.search property
    async for user in api.search.users("therock", count=10):
        print(user.username)
```

**Sources:** [tests/test_search.py:1-25]()

### Architecture Pattern

```mermaid
graph TB
    TikTokApi["TikTokApi Instance"]
    SearchProp["search property"]
    SearchClass["Search Class"]
    UsersMethod["users() method"]
    VideosMethod["videos() method"]
    MakeRequest["make_request()"]
    UserObjects["User objects"]
    
    TikTokApi -->|"provides"| SearchProp
    SearchProp -->|"returns"| SearchClass
    SearchClass -->|"parent reference"| TikTokApi
    SearchClass -->|"exposes"| UsersMethod
    SearchClass -->|"exposes"| VideosMethod
    UsersMethod -->|"delegates to"| MakeRequest
    VideosMethod -->|"delegates to"| MakeRequest
    MakeRequest -->|"belongs to"| TikTokApi
    UsersMethod -->|"yields"| UserObjects
    
    style TikTokApi fill:#f9f9f9
    style SearchClass fill:#f9f9f9
```

**Sources:** [tests/test_search.py:21]()

## Search Methods

### User Search

The `users()` method searches for TikTok users matching a query string.

#### Method Signature

```python
async def users(
    search_term: str,
    count: int = 30,
    **kwargs
) -> AsyncIterator[User]
```

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `search_term` | `str` | Yes | The search query string (e.g., username, display name) |
| `count` | `int` | No | Maximum number of users to retrieve (default: 30) |
| `**kwargs` | `dict` | No | Additional parameters passed to the underlying API request |

#### Return Value

Returns an `AsyncIterator[User]` that yields `User` objects matching the search query. Each yielded User instance has its `parent` reference set to the same `TikTokApi` instance, allowing further operations on the user.

#### Basic Usage Example

```python
from TikTokApi import TikTokApi
import asyncio

async def search_users():
    api = TikTokApi()
    async with api:
        await api.create_sessions(
            ms_tokens=[ms_token],
            num_sessions=1,
            sleep_after=3,
            headless=True
        )
        
        # Search for users matching "therock"
        count = 0
        async for user in api.search.users("therock", count=10):
            print(f"Found user: {user.username}")
            count += 1
        
        print(f"Total users found: {count}")

asyncio.run(search_users())
```

**Sources:** [tests/test_search.py:10-24]()

## Request Execution Flow

The Search API follows the same request pipeline as other entity classes in TikTok-Api:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Search as "Search Instance"
    participant API as "TikTokApi Instance"
    participant Session as "Session Manager"
    participant PW as "Playwright Browser"
    participant TT as "TikTok API"
    
    App->>Search: "api.search.users('therock', count=10)"
    Search->>Search: "Initialize pagination state"
    
    loop "While results needed and hasMore"
        Search->>API: "make_request(url, params)"
        API->>Session: "Get valid session"
        Session-->>API: "Session with msToken"
        API->>PW: "generate_x_bogus(url)"
        PW-->>API: "Signed URL"
        API->>PW: "run_fetch_script(signed_url)"
        PW->>TT: "Fetch request with headers"
        TT-->>PW: "JSON response"
        PW-->>API: "Response data"
        API->>API: "Parse JSON, extract user_list"
        
        loop "For each user in batch"
            API->>API: "self.user(data=user_data)"
            API-->>Search: "User object"
            Search-->>App: "yield User"
        end
        
        Search->>Search: "Update cursor for next page"
    end
```

**Sources:** [tests/test_search.py:21-23]()

## Pagination Behavior

### Single-Page Requests

For searches requesting a small number of results (typically ≤ 10-20 items), the Search API usually completes within a single API request:

```python
# Single page request - usually completes in one API call
async for user in api.search.users("therock", count=10):
    process_user(user)
```

The test at [tests/test_search.py:10-24]() validates single-page behavior, asserting that at least 10 results are returned.

**Sources:** [tests/test_search.py:10-24]()

### Multi-Page Requests and Known Issues

For larger result sets requiring pagination across multiple pages, there is a **known issue** (see [GitHub Issue #1088](https://github.com/davidteather/TikTok-Api/issues/1088)) where multi-page searches may not function correctly.

The multi-page test is currently skipped:

```python
@pytest.mark.skip(
    reason="Known issue, see #1088 (https://github.com/davidteather/TikTok-Api/issues/1088)"
)
async def test_users_multi_page():
    # This test is skipped due to known pagination issues
    async for user in api.search.users("therock", count=50):
        # May not retrieve all 50 results
        pass
```

**Recommendation:** For production use, limit search result counts to values that can be satisfied in a single API response (≤ 20 results).

**Sources:** [tests/test_search.py:28-45]()

## Data Model Integration

Search results integrate seamlessly with the TikTok-Api object model:

```mermaid
graph LR
    SearchUsers["api.search.users()"]
    SearchVideos["api.search.videos()"]
    UserObj["User objects"]
    VideoObj["Video objects"]
    UserMethods["user.info()<br/>user.videos()<br/>user.liked()"]
    VideoMethods["video.info()<br/>video.bytes()<br/>video.comments()"]
    
    SearchUsers -->|"yields"| UserObj
    SearchVideos -->|"yields"| VideoObj
    UserObj -->|"provides access to"| UserMethods
    VideoObj -->|"provides access to"| VideoMethods
    
    style UserObj fill:#f9f9f9
    style VideoObj fill:#f9f9f9
```

Yielded objects have their `parent` reference set to the same `TikTokApi` instance, enabling chained operations:

```python
# Search for a user, then retrieve their videos
async for user in api.search.users("therock", count=1):
    # The user object maintains the parent reference
    async for video in user.videos(count=5):
        print(f"Video ID: {video.id}")
        # Can further operate on video
        info = await video.info()
```

**Sources:** [tests/test_search.py:21-23]()

## Error Handling

Search methods follow the standard TikTok-Api error handling patterns:

| Error Type | Cause | Handling |
|------------|-------|----------|
| `TikTokException` | Base exception for all TikTok-Api errors | Caught by general exception handlers |
| `PlaywrightError` | Browser session failure | Triggers automatic session recovery |
| `EmptyResponseException` | TikTok returns no data | May indicate rate limiting or detection |
| `InvalidResponseException` | Malformed API response | Indicates API changes or request issues |

For details on exception hierarchy and recovery mechanisms, see [Error Handling & Recovery](#2.5).

```python
from TikTokApi import TikTokApi
from TikTokApi.exceptions import TikTokException

async def safe_search():
    api = TikTokApi()
    try:
        async with api:
            await api.create_sessions(ms_tokens=[ms_token], num_sessions=1)
            async for user in api.search.users("therock", count=10):
                print(user.username)
    except TikTokException as e:
        print(f"Search failed: {e}")
```

## Session Requirements

The Search API requires active Playwright sessions with valid authentication, following the same requirements as other API operations:

### Minimum Configuration

```python
api = TikTokApi()
await api.create_sessions(
    ms_tokens=[ms_token],  # Required for authentication
    num_sessions=1,        # Minimum one session
    sleep_after=3,         # Recommended to avoid detection
    headless=True          # Run browsers in headless mode
)
```

### Session Pool Considerations

While a single session suffices for basic search operations, multiple sessions can improve:
- **Concurrent search queries** - Multiple searches in parallel
- **Fault tolerance** - Automatic failover if a session becomes invalid
- **Rate limit distribution** - Spread requests across multiple sessions

For session configuration details, see [Session Management & Lifecycle](#2.2) and [Authentication with msToken](#4.1).

**Sources:** [tests/test_search.py:13-19]()

## Advanced Search Patterns

### Combining Search with Filtering

```python
# Search for users and filter by follower count
async for user in api.search.users("musician", count=20):
    user_info = await user.info()
    if user_info.get('stats', {}).get('followerCount', 0) > 100000:
        print(f"Popular user: {user.username}")
```

### Collecting All Results

```python
# Collect search results into a list (use with caution on count)
users = []
async for user in api.search.users("therock", count=10):
    users.append(user)

print(f"Found {len(users)} users")
```

### Rate Limit Awareness

```python
import asyncio

# Add delays between searches to reduce rate limit risk
search_terms = ["user1", "user2", "user3"]
for term in search_terms:
    async for user in api.search.users(term, count=5):
        process_user(user)
    await asyncio.sleep(2)  # 2-second delay between searches
```

**Sources:** [tests/test_search.py:10-24]()

## Testing and Validation

The Search API test suite validates core functionality:

### Test Coverage

| Test | Purpose | Status |
|------|---------|--------|
| `test_users_single_page` | Validates single-page user search | ✅ Active |
| `test_users_multi_page` | Validates multi-page pagination | ⚠️ Skipped (Issue #1088) |

### Running Tests Locally

```bash
# Set required environment variables
export ms_token="your_ms_token_here"
export headless="True"

# Run search tests
pytest tests/test_search.py -v
```

For comprehensive testing information, see [Testing Framework](#5.1).

**Sources:** [tests/test_search.py:1-46]()

## Comparison with Other Discovery Methods

| Method | Use Case | Pagination | Customization |
|--------|----------|------------|---------------|
| `api.search.users()` | Query-based user discovery | ⚠️ Limited (Issue #1088) | Search terms |
| `api.trending.videos()` | Discover trending content | ✅ Supported | Region/language |
| `api.hashtag(name).videos()` | Content by hashtag | ✅ Supported | Count parameter |
| `api.sound(id).videos()` | Content by sound | ✅ Supported | Count parameter |

The Search API is best suited for:
- Finding specific users by username or display name
- Small result sets (≤ 20 items) that fit in a single page
- Exploratory queries where exact matches aren't required

For large-scale content discovery or guaranteed pagination, consider using other API methods like Trending or Hashtag APIs.

**Sources:** [tests/test_search.py:21](), [tests/test_integration.py:19-21]()

## Architecture Summary

```mermaid
graph TB
    subgraph "Application Layer"
        AppCode["Application Code"]
    end
    
    subgraph "TikTokApi Entity Layer"
        SearchAPI["Search API<br/>api.search"]
        UserAPI["User API"]
        VideoAPI["Video API"]
    end
    
    subgraph "Core Request Layer"
        TikTokApiCore["TikTokApi Core<br/>make_request()"]
        SessionMgr["Session Manager"]
    end
    
    subgraph "Browser Layer"
        PlaywrightSessions["Playwright Sessions"]
        XBogus["X-Bogus Signing"]
    end
    
    AppCode -->|"api.search.users()"| SearchAPI
    SearchAPI -->|"parent.make_request()"| TikTokApiCore
    SearchAPI -->|"yields"| UserAPI
    SearchAPI -->|"yields"| VideoAPI
    TikTokApiCore -->|"uses"| SessionMgr
    SessionMgr -->|"manages"| PlaywrightSessions
    PlaywrightSessions -->|"generates"| XBogus
    
    style SearchAPI fill:#f9f9f9
    style TikTokApiCore fill:#f9f9f9
```

The Search API integrates into TikTok-Api's hub-and-spoke architecture:
1. **Search class** provides high-level search methods
2. **Delegates** all requests to parent `TikTokApi` instance
3. **Session management** handled transparently
4. **Yields entity objects** (User, Video) with parent references for further operations

**Sources:** [tests/test_search.py:21]()

---

# Page: Comment API

# Comment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/api/playlist.py](TikTokApi/api/playlist.py)
- [tests/test_comments.py](tests/test_comments.py)
- [tests/test_playlist.py](tests/test_playlist.py)

</details>



This document covers the functionality for retrieving and interacting with TikTok comments through the TikTokApi library. The Comment API enables access to video comments and their associated replies, including metadata such as author information, text content, and like counts.

## Core Components

The Comment API consists of two primary components:

1. The `Comment` class - represents an individual TikTok comment
2. Comment-related methods:
   - `Video.comments()` - retrieves comments for a specific video
   - `Comment.replies()` - fetches replies to a particular comment

```mermaid
graph TD
    TikTokApi["TikTokApi Class"] -->|"provides"| Video["Video Class"]
    Video -->|"comments()"| CommentList["Video Comments"]
    CommentList -->|"yields"| Comment["Comment Class"]
    Comment -->|"replies()"| ReplyList["Comment Replies"]
    ReplyList -->|"yields"| ReplyComment["Comment Class"]
```

Sources: [TikTokApi/api/video.py:238-284](), [TikTokApi/api/comment.py:54-84]()

## Comment Class Structure

The `Comment` class encapsulates a TikTok comment with its properties and provides methods to retrieve replies.

```mermaid
classDiagram
    class Comment {
        +str id
        +User author
        +str text
        +int likes_count
        +dict as_dict
        +__init__(data dict)
        +replies(count int, cursor int) AsyncIterator~Comment~
    }
    
    Comment --> User : "has author"
    Comment *-- Comment : "has replies"
```

### Properties

| Property | Type | Description | TikTok API Field |
|----------|------|-------------|------------------|
| `id` | str | Unique identifier of the comment | `cid` |
| `author` | User | User who posted the comment | `user` object |
| `text` | str | Content of the comment | `text` |
| `likes_count` | int | Number of likes on the comment | `digg_count` |
| `as_dict` | dict | Raw JSON data from TikTok's API | - |

Sources: [TikTokApi/api/comment.py:13-53]()

## API Methods

### Video.comments()

This method retrieves comments for a specific video and yields them as `Comment` objects.

```python
async def comments(self, count=20, cursor=0, **kwargs) -> AsyncIterator[Comment]
```

Parameters:
- `count` (int): Maximum number of comments to retrieve (default: 20)
- `cursor` (int): Pagination offset, starts at 0 (default: 0)
- `**kwargs`: Optional parameters including custom headers and session_index

Example:
```python
video = api.video(id='7041997751718137094')
async for comment in video.comments(count=30):
    print(f"Comment: {comment.text}")
```

Sources: [TikTokApi/api/video.py:238-284]()

### Comment.replies()

This method retrieves replies to a specific comment and yields them as `Comment` objects.

```python
async def replies(self, count=20, cursor=0, **kwargs) -> AsyncIterator[Comment]
```

Parameters:
- `count` (int): Maximum number of replies to retrieve (default: 20)
- `cursor` (int): Pagination offset, starts at 0 (default: 0)
- `**kwargs`: Optional parameters including custom headers and session_index

Example:
```python
async for reply in comment.replies(count=10):
    print(f"Reply: {reply.text}")
```

Sources: [TikTokApi/api/comment.py:54-84]()

## Request Flow

The diagram below illustrates the flow of requests when accessing comments and replies:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Video as "Video Class"
    participant TikTokApi as "TikTokApi Class"
    participant Comment as "Comment Class"
    
    Client->>Video: "comments(count=20, cursor=0)"
    Video->>TikTokApi: "make_request('/api/comment/list/')"
    TikTokApi-->>Video: "JSON response"
    Video->>Comment: "create Comment objects"
    Video-->>Client: "yield Comment objects"
    
    Client->>Comment: "replies(count=20, cursor=0)"
    Comment->>TikTokApi: "make_request('/api/comment/list/reply/')"
    TikTokApi-->>Comment: "JSON response"
    Comment->>Comment: "create Reply Comment objects"
    Comment-->>Client: "yield Reply Comment objects"
```

Sources: [TikTokApi/api/video.py:238-284](), [TikTokApi/api/comment.py:54-84]()

## API Endpoints

The Comment API interacts with the following TikTok endpoints:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `Video.comments()` | `https://www.tiktok.com/api/comment/list/` | Retrieves comments for a video |
| `Comment.replies()` | `https://www.tiktok.com/api/comment/list/reply/` | Retrieves replies to a comment |

Sources: [TikTokApi/api/video.py:265](), [TikTokApi/api/comment.py:66]()

## Pagination Handling

Both `comments()` and `replies()` methods handle pagination internally. They use a cursor-based system where:

1. Each API request returns a batch of comments (typically 20)
2. The API also returns a cursor and a `has_more` flag
3. If there are more comments available, the methods automatically make additional requests

```mermaid
graph TD
    Start["Begin Request"] --> Request["Request with cursor=0"]
    Request --> Response["Process Response"]
    Response --> Yield["Yield Comment Objects"]
    Response --> Check{"has_more == true?"}
    Check -->|"Yes"| NextCursor["Set next cursor value"]
    NextCursor --> EnoughItems{"Reached count?"}
    EnoughItems -->|"No"| Request
    EnoughItems -->|"Yes"| End["End"]
    Check -->|"No"| End
```

Sources: [TikTokApi/api/video.py:238-284](), [TikTokApi/api/comment.py:54-84]()

## Complete Usage Example

```python
from TikTokApi import TikTokApi
import asyncio
import os

async def get_comments_example():
    ms_token = os.environ.get("ms_token", None)
    
    async with TikTokApi() as api:
        # Create a session with authentication
        await api.create_sessions(ms_tokens=[ms_token], num_sessions=1)
        
        # Get a video object
        video = api.video(id='7041997751718137094')
        
        # Get video comments
        async for comment in video.comments(count=5):
            print(f"Comment by {comment.author.username}: {comment.text}")
            print(f"Likes: {comment.likes_count}")
            
            # Get replies to this comment
            reply_count = 0
            async for reply in comment.replies(count=3):
                reply_count += 1
                print(f"  Reply by {reply.author.username}: {reply.text}")
            
            print(f"  Total replies fetched: {reply_count}")
```

## Error Handling

The Comment API can raise exceptions when it encounters issues:

| Exception | Cause |
|-----------|-------|
| `InvalidResponseException` | TikTok returns an invalid response or unexpected data structure |

Error handling example:

```python
from TikTokApi.exceptions import InvalidResponseException

try:
    async for comment in video.comments(count=30):
        # Process comment
except InvalidResponseException as e:
    print(f"Error fetching comments: {e}")
```

Sources: [TikTokApi/api/video.py:271-274](), [TikTokApi/api/comment.py:72-75]()

## Data Model Integration

The Comment API integrates with other parts of the TikTokApi system as shown below:

```mermaid
classDiagram
    class TikTokApi {
        +video(id, url, data)
        +comment(data)
        +user(user_id, username, data)
    }
    
    class Video {
        +id
        +comments() AsyncIterator~Comment~
    }
    
    class Comment {
        +id
        +text
        +likes_count
        +author User
        +replies() AsyncIterator~Comment~
    }
    
    class User {
        +user_id
        +username
        +sec_uid
    }
    
    TikTokApi --> Video : "provides"
    TikTokApi --> Comment : "provides"
    TikTokApi --> User : "provides"
    Video --> Comment : "has comments"
    Comment --> User : "has author"
    Comment --> Comment : "has replies"
```

Sources: [TikTokApi/api/video.py:238-284](), [TikTokApi/api/comment.py:13-92]()

## Limitations

- Rate limiting: TikTok may limit the rate at which you can fetch comments
- Authentication: An `ms_token` is typically required to access comment data
- API changes: TikTok's internal API structure may change, affecting this functionality
- Privacy settings: Some videos or comments may not be accessible due to privacy settings

---

# Page: Playlist API

# Playlist API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/api/playlist.py](TikTokApi/api/playlist.py)
- [tests/test_comments.py](tests/test_comments.py)
- [tests/test_playlist.py](tests/test_playlist.py)

</details>



This document covers the `Playlist` class, which provides an interface for retrieving TikTok playlist metadata and videos. Playlists are collections of videos curated by TikTok users. The `Playlist` class follows the standard entity pattern used throughout the TikTok-Api library, delegating all HTTP requests to the parent `TikTokApi` instance. For information about the user who created a playlist, see [User API](#3.1). For details on the videos within playlists, see [Video API](#3.2).

---

## Class Structure

The `Playlist` class is located in [TikTokApi/api/playlist.py:11-168]() and follows the entity pattern used by all API endpoint classes in this library. It maintains a class-level reference to the parent `TikTokApi` instance and provides methods for retrieving playlist information and iterating through playlist videos.

```mermaid
classDiagram
    class Playlist {
        +ClassVar~TikTokApi~ parent
        +Optional~str~ id
        +Optional~str~ name
        +Optional~int~ video_count
        +Optional~User~ creator
        +Optional~str~ cover_url
        +dict as_dict
        +__init__(id, data)
        +async info(**kwargs) dict
        +async videos(count, cursor, **kwargs) AsyncIterator~Video~
        -__extract_from_data()
    }
    
    class TikTokApi {
        +playlist(id, data) Playlist
        +make_request(url, params, headers, session_index)
        +video(data) Video
        +user(data) User
    }
    
    class Video {
        +id
        +as_dict
    }
    
    class User {
        +username
        +as_dict
    }
    
    Playlist --> TikTokApi : "parent (ClassVar)"
    Playlist --> User : "creator"
    Playlist ..> Video : "yields via videos()"
    TikTokApi --> Playlist : "creates via factory"
    TikTokApi --> Video : "creates via factory"
    TikTokApi --> User : "creates via factory"
```

**Sources:** [TikTokApi/api/playlist.py:11-168]()

---

## Initialization

The `Playlist` class can be instantiated in two ways: by providing a playlist `id`, or by providing pre-fetched `data`. At least one of these parameters must be provided, otherwise the class raises a `TypeError`.

### Initialization Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | `Optional[str]` | Conditional* | The TikTok playlist ID |
| `data` | `Optional[dict]` | Conditional* | Pre-fetched playlist data from TikTok API |

\* At least one of `id` or `data['id']` must be provided.

The initialization logic is defined in [TikTokApi/api/playlist.py:36-53]():

```mermaid
graph TD
    A["__init__(id=None, data=None)"] --> B{"id is None AND<br/>data.get('id') is None?"}
    B -->|"Yes"| C["Raise TypeError"]
    B -->|"No"| D["Set self.id = id"]
    D --> E{"data is not None?"}
    E -->|"Yes"| F["Set self.as_dict = data"]
    F --> G["Call __extract_from_data()"]
    E -->|"No"| H["Initialization complete"]
    G --> H
```

**Sources:** [TikTokApi/api/playlist.py:36-53]()

### Factory Method Pattern

The recommended way to create `Playlist` instances is through the parent `TikTokApi.playlist()` factory method, which ensures the `parent` reference is properly set:

```python
# From TikTokApi instance
playlist = api.playlist(id='7281443725770476321')
```

**Sources:** [TikTokApi/api/playlist.py:11-20](), [tests/test_playlist.py:20]()

---

## Attributes

After calling `info()` or when initialized with `data`, the `Playlist` instance populates the following attributes:

| Attribute | Type | Description | Example |
|-----------|------|-------------|---------|
| `id` | `Optional[str]` | Unique playlist identifier | `"7281443725770476321"` |
| `name` | `Optional[str]` | Display name of the playlist | `"Doctor Who"` |
| `video_count` | `Optional[int]` | Number of videos in the playlist | `45` |
| `creator` | `Optional[User]` | User who created the playlist | `User(username='bbc')` |
| `cover_url` | `Optional[str]` | URL to the playlist cover image | `"https://..."` |
| `as_dict` | `dict` | Raw response data from TikTok | Full API response |

The attribute extraction logic is handled by `__extract_from_data()` in [TikTokApi/api/playlist.py:144-160](), which normalizes data from different API response formats.

**Sources:** [TikTokApi/api/playlist.py:23-34](), [TikTokApi/api/playlist.py:144-160]()

---

## Methods

### info()

The `info()` method retrieves complete metadata for the playlist from TikTok's API endpoint.

**Signature:**
```python
async def info(self, **kwargs) -> dict
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `ms_token` | `str` (via kwargs) | Optional msToken for authentication |
| `headers` | `dict` (via kwargs) | Optional custom headers |
| `session_index` | `int` (via kwargs) | Optional specific session to use |

**Returns:** `dict` - Complete API response containing playlist metadata

**Raises:** `InvalidResponseException` - If TikTok returns an invalid or unexpected response

**API Endpoint:** `https://www.tiktok.com/api/mix/detail/`

**Request Flow:**

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant PL as "Playlist Instance"
    participant API as "TikTokApi.parent"
    participant TT as "TikTok API"
    
    Client->>PL: "await playlist.info()"
    PL->>PL: "Check self.id exists"
    alt "id is None"
        PL-->>Client: "Raise TypeError"
    end
    
    PL->>PL: "Build url_params<br/>{mixId: id, msToken: ...}"
    PL->>API: "parent.make_request(url, params, headers)"
    API->>API: "Session management & X-Bogus signing"
    API->>TT: "GET /api/mix/detail/?mixId=..."
    TT-->>API: "JSON response with mixInfo"
    API-->>PL: "Response dict"
    
    alt "resp is None"
        PL-->>Client: "Raise InvalidResponseException"
    end
    
    PL->>PL: "self.as_dict = resp['mixInfo']"
    PL->>PL: "__extract_from_data()"
    PL->>PL: "Populate id, name, video_count,<br/>creator, cover_url"
    PL-->>Client: "Return full response dict"
```

**Sources:** [TikTokApi/api/playlist.py:55-94]()

**Example Usage:**

```python
# From tests/test_playlist.py
playlist = api.playlist(id='7281443725770476321')
await playlist.info()

print(playlist.name)          # "Doctor Who"
print(playlist.video_count)   # 45
print(playlist.creator.username)  # "bbc"
```

**Sources:** [tests/test_playlist.py:14-28]()

---

### videos()

The `videos()` method returns an async iterator that yields `Video` objects from the playlist. It handles pagination automatically using TikTok's cursor-based pagination system.

**Signature:**
```python
async def videos(self, count=30, cursor=0, **kwargs) -> AsyncIterator[Video]
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `count` | `int` | `30` | Maximum number of videos to retrieve |
| `cursor` | `int` | `0` | Starting cursor position for pagination |
| `headers` | `dict` (via kwargs) | `None` | Optional custom headers |
| `session_index` | `int` (via kwargs) | `None` | Optional specific session to use |

**Yields:** `Video` - Video objects from the playlist

**Raises:** `InvalidResponseException` - If TikTok returns an invalid response

**API Endpoint:** `https://www.tiktok.com/api/mix/item_list/`

**Pagination Logic:**

```mermaid
flowchart TD
    A["videos(count=30, cursor=0)"] --> B{"self.id exists?"}
    B -->|"No"| C["await self.info()"]
    C --> D["Initialize found = 0"]
    B -->|"Yes"| D
    
    D --> E{"found < count?"}
    E -->|"No"| Z["Return (end iteration)"]
    
    E -->|"Yes"| F["Build params:<br/>{mixId: id, count: min(count, 30), cursor}"]
    F --> G["parent.make_request(url, params)"]
    G --> H{"resp is None?"}
    H -->|"Yes"| I["Raise InvalidResponseException"]
    H -->|"No"| J["Loop through resp['itemList']"]
    
    J --> K["yield parent.video(data=item)"]
    K --> L["found += 1"]
    L --> M{"More items in<br/>current batch?"}
    M -->|"Yes"| K
    
    M -->|"No"| N{"resp.get('hasMore') == True?"}
    N -->|"No"| Z
    N -->|"Yes"| O["cursor = resp.get('cursor')"]
    O --> E
```

**Sources:** [TikTokApi/api/playlist.py:96-142]()

**Key Implementation Details:**

1. **Lazy ID Fetch:** If `self.id` is not set when `videos()` is called, it automatically calls `info()` to retrieve the playlist ID [TikTokApi/api/playlist.py:111-113]()

2. **Batch Size:** Each API request fetches a maximum of 30 videos, regardless of the requested `count` [TikTokApi/api/playlist.py:119]()

3. **Cursor Pagination:** The API returns a `cursor` value for the next page and a `hasMore` boolean flag [TikTokApi/api/playlist.py:139-142]()

4. **Video Factory:** Each video in the response is converted to a `Video` object using `parent.video(data=item)` [TikTokApi/api/playlist.py:136]()

**Example Usage:**

```python
# From tests/test_playlist.py
playlist = api.playlist(id='7281443725770476321')

count = 0
async for video in playlist.videos(count=30):
    print(f"Video ID: {video.id}")
    count += 1

print(f"Retrieved {count} videos")  # Should be >= 30
```

**Sources:** [tests/test_playlist.py:32-44]()

---

## Data Extraction

The `__extract_from_data()` private method normalizes data from different API response formats and populates the instance attributes. This method is called automatically by both `__init__()` (when `data` is provided) and `info()`.

**Data Normalization:**

```mermaid
graph TB
    A["__extract_from_data()"] --> B["data = self.as_dict"]
    B --> C{"'mixInfo' in keys?"}
    C -->|"Yes"| D["data = data['mixInfo']<br/>(unwrap nested structure)"]
    C -->|"No"| E["Use data as-is"]
    D --> F["Extract attributes"]
    E --> F
    
    F --> G["self.id = data.get('id') or data.get('mixId')"]
    F --> H["self.name = data.get('name') or data.get('mixName')"]
    F --> I["self.video_count = data.get('videoCount')"]
    F --> J["self.creator = parent.user(data=data.get('creator'))"]
    F --> K["self.cover_url = data.get('cover')"]
    
    G --> L{"Any attribute is None?"}
    H --> L
    I --> L
    J --> L
    K --> L
    
    L -->|"Yes"| M["parent.logger.error()<br/>(log warning)"]
    L -->|"No"| N["Extraction complete"]
    M --> N
```

**Sources:** [TikTokApi/api/playlist.py:144-160]()

**Field Mapping:**

The method handles different API response formats by trying multiple field names:

| Attribute | Primary Field | Fallback Field |
|-----------|--------------|----------------|
| `id` | `"id"` | `"mixId"` |
| `name` | `"name"` | `"mixName"` |
| `video_count` | `"videoCount"` | N/A |
| `creator` | `"creator"` (converted to User) | N/A |
| `cover_url` | `"cover"` | N/A |

**Sources:** [TikTokApi/api/playlist.py:151-155]()

---

## Request Parameters

Both `info()` and `videos()` methods accept additional keyword arguments that control request behavior:

| Parameter | Type | Used By | Description |
|-----------|------|---------|-------------|
| `ms_token` | `str` | Both | Authentication token passed to TikTok API |
| `headers` | `dict` | Both | Custom HTTP headers merged with session headers |
| `session_index` | `int` | Both | Specific session pool index to use for the request |

These parameters are passed through to `TikTokApi.make_request()` for processing. For details on how these parameters affect request execution, see [Request Pipeline & X-Bogus Signing](#2.4).

**Sources:** [TikTokApi/api/playlist.py:77-86](), [TikTokApi/api/playlist.py:123-128]()

---

## Error Handling

The `Playlist` class raises two types of exceptions:

### TypeError

Raised during initialization if neither `id` nor `data['id']` is provided:

```python
# From playlist.py:46-47
if id is None and data.get("id") is None:
    raise TypeError("You must provide id parameter.")
```

Also raised by `info()` if the playlist ID is not available:

```python
# From playlist.py:73-75
if not id:
    raise TypeError(
        "You must provide the playlist id when creating this class to use this method."
    )
```

**Sources:** [TikTokApi/api/playlist.py:46-47](), [TikTokApi/api/playlist.py:71-75]()

### InvalidResponseException

Raised when TikTok returns `None` or an unexpected response structure. This exception is defined in the exceptions module (see [Error Handling & Recovery](#2.5)).

```python
# From playlist.py:89-90, 130-133
if resp is None:
    raise InvalidResponseException(resp, "TikTok returned an invalid response.")
```

**Sources:** [TikTokApi/api/playlist.py:89-90](), [TikTokApi/api/playlist.py:130-133]()

---

## Relationship to Other Entities

The `Playlist` class has compositional relationships with other entity classes:

```mermaid
graph LR
    PL["Playlist"] --> U["User<br/>(creator)"]
    PL --> V1["Video"]
    PL --> V2["Video"]
    PL --> V3["Video"]
    PL --> VN["Video<br/>(... more)"]
    
    V1 --> VA["Video.author<br/>(User)"]
    V1 --> VS["Video.sound<br/>(Sound)"]
    
    U -.-> TT["TikTokApi.parent"]
    V1 -.-> TT
    V2 -.-> TT
    V3 -.-> TT
    VN -.-> TT
    PL -.-> TT
```

1. **Creator Relationship:** Each playlist has a `creator` attribute that is a `User` object created via `parent.user(data=...)` [TikTokApi/api/playlist.py:154]()

2. **Video Relationship:** The `videos()` method yields `Video` objects created via `parent.video(data=...)` [TikTokApi/api/playlist.py:136]()

3. **Parent Reference:** All entity objects maintain a reference to the parent `TikTokApi` instance via the `parent` class variable [TikTokApi/api/playlist.py:21]()

**Sources:** [TikTokApi/api/playlist.py:21](), [TikTokApi/api/playlist.py:136](), [TikTokApi/api/playlist.py:154]()

---

## String Representation

The `Playlist` class provides string representation through `__str__()` and `__repr__()` methods:

```python
# Example output
str(playlist)  # "TikTokApi.playlist(id='7281443725770476321'')"
```

Note: There is a minor formatting inconsistency in the code with an extra quote mark at [TikTokApi/api/playlist.py:167]().

**Sources:** [TikTokApi/api/playlist.py:162-167]()

---

## Complete Usage Example

Here is a complete example demonstrating typical `Playlist` usage patterns:

```python
from TikTokApi import TikTokApi
import asyncio

async def main():
    api = TikTokApi()
    
    async with api:
        # Initialize sessions
        await api.create_sessions(
            ms_tokens=[your_ms_token],
            num_sessions=1,
            sleep_after=3,
            headless=True
        )
        
        # Create playlist instance
        playlist = api.playlist(id='7281443725770476321')
        
        # Fetch playlist metadata
        info = await playlist.info()
        print(f"Playlist: {playlist.name}")
        print(f"Creator: {playlist.creator.username}")
        print(f"Videos: {playlist.video_count}")
        print(f"Cover: {playlist.cover_url}")
        
        # Iterate through videos
        video_count = 0
        async for video in playlist.videos(count=50):
            print(f"Video {video_count + 1}: {video.id}")
            video_count += 1
            
        print(f"Total videos retrieved: {video_count}")

if __name__ == "__main__":
    asyncio.run(main())
```

**Sources:** [tests/test_playlist.py:14-44]()

---

## API Endpoints Reference

| Method | Endpoint | Parameters | Response Structure |
|--------|----------|------------|-------------------|
| `info()` | `/api/mix/detail/` | `mixId`, `msToken` | `{mixInfo: {...}}` |
| `videos()` | `/api/mix/item_list/` | `mixId`, `count`, `cursor` | `{itemList: [...], hasMore, cursor}` |

**Sources:** [TikTokApi/api/playlist.py:83](), [TikTokApi/api/playlist.py:124]()

---

# Page: Advanced Usage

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

# Page: Authentication with msToken

# Authentication with msToken

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)
- [tests/test_hashtag.py](tests/test_hashtag.py)
- [tests/test_trending.py](tests/test_trending.py)
- [tests/test_user.py](tests/test_user.py)

</details>



## Purpose and Scope

This document explains the `msToken` cookie-based authentication mechanism used by the TikTok-Api library. It covers what `msToken` is, why it is critical for successful API requests, how to manually obtain it from browser cookies, and how to provide it to the session creation process. For information about proxy configuration and other anti-detection measures, see [Proxy Configuration](#4.2). For session lifecycle management, see [Session Management & Lifecycle](#2.2).

---

## What is msToken?

The `msToken` is a session authentication cookie that TikTok.com sets in web browsers when users visit the site. TikTok's API endpoints require this token in request parameters to verify that requests originate from legitimate browser sessions rather than automated bots. The token is a string value that changes periodically and is tied to browser session state.

In the TikTok-Api library, `msToken` is stored as a field in the `TikTokPlaywrightSession` dataclass and is automatically included in all API requests made through that session.

**Sources:** [TikTokApi/tiktok.py:44-56](), [TikTokApi/tiktok.py:850-863]()

---

## Why msToken is Required

TikTok's API endpoints validate the presence and authenticity of the `msToken` parameter in request URLs. Without a valid `msToken`, API requests will fail with empty responses or error status codes, typically manifesting as `EmptyResponseException` errors. The token serves as one of several anti-bot measures TikTok employs, alongside X-Bogus signing and browser fingerprinting.

```mermaid
graph LR
    Request["API Request"] --> CheckToken{"msToken<br/>present?"}
    CheckToken -->|No| Reject["TikTok rejects<br/>EmptyResponseException"]
    CheckToken -->|Yes| Validate{"msToken<br/>valid?"}
    Validate -->|No| Reject
    Validate -->|Yes| Success["Request succeeds<br/>Returns data"]
```

**Sources:** [TikTokApi/tiktok.py:850-863](), [README.md:102-103]()

---

## Obtaining msToken from Browser

The most reliable method for obtaining a valid `msToken` is to manually extract it from browser cookies after visiting TikTok.com. Follow these steps:

### Manual Extraction Process

| Step | Action | Details |
|------|--------|---------|
| 1 | Open browser | Use Chrome, Firefox, or any modern browser |
| 2 | Navigate to TikTok | Visit `https://www.tiktok.com` |
| 3 | Open Developer Tools | Press `F12` or `Ctrl+Shift+I` (Windows/Linux) / `Cmd+Option+I` (Mac) |
| 4 | Navigate to Application/Storage tab | Location varies by browser (Chrome: Application, Firefox: Storage) |
| 5 | Expand Cookies section | Find cookies for `https://www.tiktok.com` |
| 6 | Locate msToken cookie | Look for cookie named `msToken` |
| 7 | Copy the value | Copy the entire value string (typically 100+ characters) |

### Storage and Usage

Once extracted, store the `msToken` securely:

```python
# Store in environment variable (recommended)
export ms_token="your_mstoken_value_here"

# Or in code (less secure)
ms_token = "your_mstoken_value_here"
```

**Sources:** [README.md:120](), [tests/test_user.py:9]()

---

## Providing msToken to Sessions

The `ms_tokens` parameter in the `create_sessions()` method accepts a list of `msToken` strings. The library randomly selects from this list when creating each session, allowing for token rotation across multiple sessions.

### Configuration Pattern

```mermaid
flowchart TD
    User["User Code"] -->|"create_sessions(ms_tokens=[token1, token2])"| CreateSessions["TikTokApi.create_sessions()"]
    CreateSessions -->|"for each session"| CreateSession["__create_session()"]
    CreateSession -->|"random_choice(ms_tokens)"| SelectToken["Select random msToken"]
    SelectToken -->|"cookies['msToken'] = ms_token"| AddCookie["Add to browser cookies"]
    AddCookie -->|"context.add_cookies()"| Session["TikTokPlaywrightSession<br/>with ms_token field"]
```

### Code Example

From the test files, the standard pattern is:

```python
import os
from TikTokApi import TikTokApi

ms_token = os.environ.get("ms_token", None)

async with TikTokApi() as api:
    await api.create_sessions(
        ms_tokens=[ms_token],  # Pass as list
        num_sessions=1,
        sleep_after=3
    )
    # Sessions now have msToken configured
```

**Multiple tokens** can be provided for rotation:

```python
ms_tokens = [
    "token_from_browser_1",
    "token_from_browser_2",
    "token_from_browser_3"
]

await api.create_sessions(
    ms_tokens=ms_tokens,
    num_sessions=5  # Each session gets random token
)
```

**Sources:** [TikTokApi/tiktok.py:429-453](), [TikTokApi/tiktok.py:312-332](), [tests/test_user.py:14-23](), [README.md:122-124]()

---

## Automatic msToken Extraction

If `ms_tokens` is not provided or is `None`, the library attempts to automatically extract `msToken` from browser cookies after navigating to TikTok.com. This mechanism is **not guaranteed to work** and often fails due to TikTok's bot detection.

### Automatic Extraction Flow

```mermaid
sequenceDiagram
    participant CreateSession as __create_session()
    participant Browser as Playwright Browser
    participant Cookies as Cookie Store
    participant Session as TikTokPlaywrightSession
    
    CreateSession->>CreateSession: Check if ms_token provided
    alt ms_token provided
        CreateSession->>Browser: Add msToken to cookies
        CreateSession->>Session: Set ms_token field
    else ms_token is None
        CreateSession->>Browser: Navigate to tiktok.com
        CreateSession->>CreateSession: Sleep sleep_after seconds
        CreateSession->>Browser: get_session_cookies()
        Browser->>Cookies: Extract all cookies
        Cookies-->>CreateSession: Return cookie dict
        CreateSession->>CreateSession: ms_token = cookies.get("msToken")
        alt msToken found
            CreateSession->>Session: Set ms_token field
        else msToken not found
            CreateSession->>CreateSession: Log warning
            CreateSession->>Session: ms_token = None
        end
    end
```

### Implementation Details

The automatic extraction logic is in [TikTokApi/tiktok.py:400-410]():

```python
if ms_token is None:
    await asyncio.sleep(sleep_after)  # Wait for msToken generation
    cookies = await self.get_session_cookies(session)
    ms_token = cookies.get("msToken")
    session.ms_token = ms_token
    if ms_token is None:
        self.logger.info(
            f"Failed to get msToken on session index {len(self.sessions)}, "
            "you should consider specifying ms_tokens"
        )
```

The `sleep_after` parameter (default: 1 second) controls how long to wait for TikTok to generate the cookie. However, this approach frequently fails because:

1. TikTok may not set `msToken` immediately
2. Bot detection may prevent cookie generation
3. The cookie may require user interaction to generate

**Sources:** [TikTokApi/tiktok.py:400-410](), [TikTokApi/tiktok.py:470]()

---

## msToken in the Request Pipeline

Once sessions are created with `msToken`, the token is automatically included in all API requests. The `make_request()` method handles `msToken` injection through a fallback chain.

### Request Parameter Injection

```mermaid
flowchart TD
    MakeRequest["make_request(url, params)"] --> CheckParam{"params contains<br/>msToken?"}
    CheckParam -->|Yes| UseProvided["Use provided msToken"]
    CheckParam -->|No| CheckSession{"session.ms_token<br/>exists?"}
    CheckSession -->|Yes| UseSession["params['msToken'] = session.ms_token"]
    CheckSession -->|No| ReadCookies["Read from session cookies"]
    ReadCookies --> CheckCookie{"msToken in<br/>cookies?"}
    CheckCookie -->|Yes| UseCookie["params['msToken'] = cookie value"]
    CheckCookie -->|No| LogWarning["Log warning<br/>Request likely to fail"]
    UseProvided --> EncodeURL["Encode URL with params"]
    UseSession --> EncodeURL
    UseCookie --> EncodeURL
    LogWarning --> EncodeURL
    EncodeURL --> SignURL["Sign with X-Bogus"]
    SignURL --> Fetch["Execute fetch request"]
```

### Implementation

The msToken injection logic is in [TikTokApi/tiktok.py:850-863]():

```python
# get msToken
if params.get("msToken") is None:
    # try to get msToken from session
    if session.ms_token is not None:
        params["msToken"] = session.ms_token
    else:
        # we'll try to read it from cookies
        cookies = await self.get_session_cookies(session)
        ms_token = cookies.get("msToken")
        if ms_token is None:
            self.logger.warn(
                "Failed to get msToken from cookies, trying to make the request anyway "
                "(probably will fail)"
            )
        params["msToken"] = ms_token
```

The `msToken` is added to the URL query parameters alongside other required parameters like `device_id`, `browser_language`, etc., before X-Bogus signing occurs.

**Sources:** [TikTokApi/tiktok.py:850-863](), [TikTokApi/tiktok.py:865-866]()

---

## msToken Storage in Session Dataclass

The `TikTokPlaywrightSession` dataclass stores the `msToken` as an instance field:

| Field | Type | Purpose |
|-------|------|---------|
| `context` | `Any` | Playwright browser context |
| `page` | `Any` | Playwright page object |
| `proxy` | `str` | Proxy configuration (optional) |
| `params` | `dict` | Session-specific request parameters |
| `headers` | `dict` | Session-specific request headers |
| **`ms_token`** | **`str`** | **Session authentication token** |
| `base_url` | `str` | Base URL for requests (default: https://www.tiktok.com) |
| `is_valid` | `bool` | Session validity flag |

The `ms_token` field is set during session creation (line 393) and persists for the lifetime of the session, unless the session is invalidated.

**Sources:** [TikTokApi/tiktok.py:44-56](), [TikTokApi/tiktok.py:390-398]()

---

## Troubleshooting

### Common Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| **Missing msToken** | `EmptyResponseException`, requests fail | Manually extract from browser and provide via `ms_tokens` parameter |
| **Expired msToken** | Requests initially work, then fail after hours/days | Extract fresh token from browser; tokens expire periodically |
| **Auto-extraction fails** | Warning: "Failed to get msToken on session index X" | Do not rely on auto-extraction; always provide `ms_tokens` explicitly |
| **Wrong token format** | Requests fail immediately | Verify entire cookie value was copied; msToken is typically 100+ characters |

### Validation Steps

To verify your `msToken` is working:

1. **Create session with token:**
   ```python
   await api.create_sessions(ms_tokens=[your_token], num_sessions=1)
   ```

2. **Make a simple request:**
   ```python
   async for video in api.trending.videos(count=1):
       print(video.id)  # Should print video ID without errors
       break
   ```

3. **Check logs:** Enable debug logging to see token usage:
   ```python
   api = TikTokApi(logging_level=logging.DEBUG)
   ```

### Best Practices

- **Always provide `ms_tokens` explicitly** rather than relying on automatic extraction
- **Store tokens in environment variables** to avoid hardcoding secrets
- **Extract fresh tokens** if you encounter authentication errors
- **Use multiple tokens** for session rotation to distribute load
- **Monitor token expiration** and refresh periodically (tokens typically last days to weeks)

**Sources:** [TikTokApi/tiktok.py:400-410](), [TikTokApi/tiktok.py:860-862](), [README.md:102-103]()

---

# Page: Proxy Configuration

# Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



This document covers proxy setup and configuration for the TikTokApi library. Proxies are essential for avoiding TikTok's bot detection systems when making multiple requests or scraping at scale. The library provides two proxy configuration methods: a deprecated manual list approach and the recommended `ProxyProvider` system with intelligent rotation algorithms.

For information about session management and lifecycle, see [Session Management & Lifecycle](#2.2). For authentication requirements, see [Authentication with msToken](#4.1).

---

## Overview and Purpose

TikTok employs sophisticated bot detection mechanisms that monitor request patterns, IP addresses, and browser fingerprints. When scraping TikTok data without proxies, users frequently encounter `EmptyResponseException` errors, indicating that TikTok has identified the client as a bot and is blocking requests.

Proxies serve two critical functions:
1. **IP Rotation**: Distribute requests across multiple IP addresses to avoid rate limiting and detection
2. **Geographic Diversity**: Access region-specific content and reduce fingerprinting correlation

The TikTokApi library integrates with the `proxyproviders` library (version >=0.2.1,<0.3.0) to provide flexible proxy management with multiple rotation algorithms.

**Sources:** [TikTokApi/tiktok.py:22-24](), [setup.py:25](), [README.md:102-103]()

---

## Proxy Configuration Methods

### Deprecated: Manual Proxy List

The original `proxies` parameter accepted a list of proxy dictionaries and randomly selected one for each session. This approach is now deprecated and will be removed in future versions.

```python
# DEPRECATED - Do not use
proxies = [
    {"server": "http://proxy1.example.com:8080"},
    {"server": "http://proxy2.example.com:8080"}
]
await api.create_sessions(num_sessions=5, proxies=proxies)
```

**Limitations:**
- Simple random selection with no rotation strategy control
- No support for proxy health monitoring
- Cannot handle different proxy formats automatically
- Error when combined with `proxy_provider` parameter

**Sources:** [TikTokApi/tiktok.py:434](), [TikTokApi/tiktok.py:464](), [TikTokApi/tiktok.py:508-512]()

### Recommended: ProxyProvider System

The `proxy_provider` parameter accepts a `ProxyProvider` instance from the `proxyproviders` library, enabling sophisticated proxy management with multiple rotation algorithms.

```python
from proxyproviders import ProxyProvider
from proxyproviders.algorithms import RoundRobin

# Create proxy provider
provider = ProxyProvider.from_file("proxies.txt")

# Configure with algorithm
await api.create_sessions(
    num_sessions=5,
    proxy_provider=provider,
    proxy_algorithm=RoundRobin()
)
```

**Advantages:**
- Multiple rotation algorithms (RoundRobin, Random, First, custom)
- Automatic format conversion for Playwright compatibility
- Extensible architecture for custom proxy selection logic
- Better separation of concerns

**Sources:** [TikTokApi/tiktok.py:22-24](), [TikTokApi/tiktok.py:466-469](), [TikTokApi/tiktok.py:505-506]()

---

## ProxyProvider Configuration

### Basic ProxyProvider Setup

The `ProxyProvider` class from the `proxyproviders` library manages a pool of proxy servers. During session creation, the library retrieves proxies using the configured algorithm and formats them for Playwright.

#### Proxy Assignment Flow

```mermaid
sequenceDiagram
    participant CS as "create_sessions()"
    participant LOOP as "Session Creation Loop"
    participant CS_FUNC as "__create_session()"
    participant PP as "_proxy_provider"
    participant ALG as "_proxy_algorithm"
    participant PW as "Playwright Browser"
    
    CS->>CS: "Set _proxy_provider = proxy_provider"
    CS->>CS: "Set _proxy_algorithm = proxy_algorithm"
    CS->>LOOP: "Create num_sessions sessions"
    
    loop "For each session"
        LOOP->>CS_FUNC: "__create_session()"
        
        alt "proxy_provider is not None"
            CS_FUNC->>PP: "get_proxy(algorithm)"
            PP->>ALG: "Select proxy using algorithm"
            ALG-->>PP: "Return proxy object"
            PP->>PP: "format(ProxyFormat.PLAYWRIGHT)"
            PP-->>CS_FUNC: "Playwright-compatible proxy dict"
        else "proxy_provider is None"
            CS_FUNC->>CS_FUNC: "Use deprecated proxies list"
            CS_FUNC->>CS_FUNC: "random_choice(proxies)"
        end
        
        CS_FUNC->>PW: "browser.new_context(proxy=proxy)"
        PW-->>CS_FUNC: "Browser context with proxy"
    end
```

**Sources:** [TikTokApi/tiktok.py:334-336](), [TikTokApi/tiktok.py:505-506](), [TikTokApi/tiktok.py:549-551]()

### Available Algorithms

The `proxy_algorithm` parameter controls how proxies are selected from the provider's pool. If not specified, the default algorithm is used.

| Algorithm | Selection Strategy | Use Case |
|-----------|-------------------|----------|
| `RoundRobin` | Cycles through proxies sequentially | Even distribution across all proxies |
| `Random` | Randomly selects a proxy on each call | Unpredictable patterns to avoid detection |
| `First` | Always uses the first proxy | Testing or single preferred proxy |
| Custom | Implement `Algorithm` interface | Advanced selection logic (e.g., health-based) |

#### Algorithm Comparison Diagram

```mermaid
graph TB
    subgraph "ProxyProvider Pool"
        P1["Proxy 1"]
        P2["Proxy 2"]
        P3["Proxy 3"]
        P4["Proxy 4"]
    end
    
    subgraph "RoundRobin Algorithm"
        RR1["Session 1"] --> P1
        RR2["Session 2"] --> P2
        RR3["Session 3"] --> P3
        RR4["Session 4"] --> P4
        RR5["Session 5"] --> P1
    end
    
    subgraph "Random Algorithm"
        R1["Session 1"] --> P3
        R2["Session 2"] --> P1
        R3["Session 3"] --> P3
        R4["Session 4"] --> P2
        R5["Session 5"] --> P4
    end
    
    subgraph "First Algorithm"
        F1["Session 1"] --> P1
        F2["Session 2"] --> P1
        F3["Session 3"] --> P1
        F4["Session 4"] --> P1
        F5["Session 5"] --> P1
    end
```

**Sources:** [TikTokApi/tiktok.py:468-469]()

### ProxyProvider Instantiation Examples

```python
from proxyproviders import ProxyProvider
from proxyproviders.algorithms import RoundRobin, Random, First

# From file (one proxy per line)
provider = ProxyProvider.from_file("proxies.txt")

# From list of proxy strings
proxy_list = [
    "http://user:pass@proxy1.example.com:8080",
    "http://user:pass@proxy2.example.com:8080"
]
provider = ProxyProvider(proxy_list)

# Usage with different algorithms
await api.create_sessions(
    num_sessions=10,
    proxy_provider=provider,
    proxy_algorithm=RoundRobin()  # Sequential rotation
)

await api.create_sessions(
    num_sessions=10,
    proxy_provider=provider,
    proxy_algorithm=Random()  # Random selection
)
```

For complete ProxyProvider documentation, refer to https://davidteather.github.io/proxyproviders/

**Sources:** [TikTokApi/tiktok.py:466-467](), [README.md:54]()

---

## Implementation Details

### Proxy Assignment in Session Creation

The `__create_session()` method handles proxy assignment during session initialization. The implementation checks if `_proxy_provider` is set and retrieves a proxy using the configured algorithm.

#### Key Code Flow

1. **Proxy Retrieval** [TikTokApi/tiktok.py:334-336]():
   ```python
   if self._proxy_provider is not None:
       proxy_obj = self._proxy_provider.get_proxy(self._proxy_algorithm)
       proxy = proxy_obj.format(ProxyFormat.PLAYWRIGHT)
   ```

2. **Browser Context Creation** [TikTokApi/tiktok.py:341]():
   ```python
   context = await self.browser.new_context(proxy=proxy, **context_options)
   ```

3. **Session Storage** [TikTokApi/tiktok.py:390-398]():
   ```python
   session = TikTokPlaywrightSession(
       context,
       page,
       ms_token=ms_token,
       proxy=proxy,  # Stored for reference
       headers=request_headers,
       base_url=url,
       is_valid=True,
   )
   ```

### ProxyFormat Conversion

The `ProxyFormat.PLAYWRIGHT` constant ensures proxies are formatted according to Playwright's requirements. Playwright expects proxy dictionaries with the following structure:

```python
{
    "server": "http://proxy.example.com:8080",
    "username": "user",  # Optional
    "password": "pass"   # Optional
}
```

The `proxyproviders` library handles conversion from various input formats to this structure automatically.

**Sources:** [TikTokApi/tiktok.py:334-336](), [TikTokApi/tiktok.py:11-20]()

### Backward Compatibility

The implementation maintains backward compatibility with the deprecated `proxies` parameter while preventing conflicting configuration:

```mermaid
graph TD
    START["create_sessions() called"]
    CHECK{"Both proxies AND<br/>proxy_provider set?"}
    ERROR["Raise ValueError:<br/>'Cannot use both parameters'"]
    PROVIDER_CHECK{"proxy_provider<br/>is not None?"}
    USE_PROVIDER["Use ProxyProvider.get_proxy()<br/>with algorithm"]
    USE_LEGACY["Use random_choice(proxies)<br/>deprecated method"]
    NONE["No proxy configured"]
    
    START --> CHECK
    CHECK -->|Yes| ERROR
    CHECK -->|No| PROVIDER_CHECK
    PROVIDER_CHECK -->|Yes| USE_PROVIDER
    PROVIDER_CHECK -->|No| USE_LEGACY
    USE_LEGACY -->|proxies is None| NONE
```

**Sources:** [TikTokApi/tiktok.py:508-512](), [TikTokApi/tiktok.py:550-551]()

---

## Best Practices

### Proxy Type Selection

Different proxy types offer varying levels of detection avoidance:

| Proxy Type | Detection Risk | Cost | Recommended For |
|------------|---------------|------|-----------------|
| **Datacenter** | High - easily fingerprinted | Low | Testing, small-scale scraping |
| **Residential** | Low - appear as real users | High | Production, high-volume scraping |
| **Mobile** | Very Low - highest legitimacy | Very High | Critical operations, account actions |

TikTok's anti-bot systems are particularly aggressive. For production use, residential or mobile proxies are strongly recommended.

**Sources:** [README.md:103]()

### Rotation Strategies

#### Strategy 1: Per-Session Proxy Assignment (Recommended)

Assign a unique proxy to each session using `RoundRobin` or `Random` algorithms. This provides the best balance of proxy utilization and detection avoidance.

```python
from proxyproviders import ProxyProvider
from proxyproviders.algorithms import RoundRobin

provider = ProxyProvider.from_file("proxies.txt")

# Each of 10 sessions gets a different proxy
await api.create_sessions(
    num_sessions=10,
    proxy_provider=provider,
    proxy_algorithm=RoundRobin()
)
```

**Advantages:**
- Even proxy utilization
- Reduced correlation between sessions
- Natural request distribution

#### Strategy 2: Random Selection for Unpredictability

Use `Random` algorithm when detection systems monitor for sequential patterns:

```python
from proxyproviders.algorithms import Random

await api.create_sessions(
    num_sessions=10,
    proxy_provider=provider,
    proxy_algorithm=Random()
)
```

**Advantages:**
- Breaks sequential patterns
- Harder to detect rotation logic
- Good for adversarial scenarios

#### Strategy 3: Session Recovery Considerations

When `enable_session_recovery=True` (default), failed sessions may be recreated. Ensure your proxy pool is large enough to handle session recreation without exhausting proxies.

```python
# Proxy pool should be >= num_sessions for RoundRobin
# More proxies = better for Random algorithm
await api.create_sessions(
    num_sessions=5,
    proxy_provider=provider,  # Should have >= 5 proxies
    enable_session_recovery=True
)
```

**Sources:** [TikTokApi/tiktok.py:450](), [TikTokApi/tiktok.py:481]()

### Configuration Examples

#### Example 1: Basic Proxy Setup

```python
from TikTokApi import TikTokApi
from proxyproviders import ProxyProvider
from proxyproviders.algorithms import RoundRobin
import asyncio

async def basic_proxy_setup():
    # Load proxies from file
    provider = ProxyProvider.from_file("proxies.txt")
    
    async with TikTokApi() as api:
        await api.create_sessions(
            num_sessions=5,
            proxy_provider=provider,
            proxy_algorithm=RoundRobin(),
            ms_tokens=[ms_token1, ms_token2, ms_token3]
        )
        
        # Use API as normal
        async for video in api.trending.videos(count=30):
            print(video.id)

asyncio.run(basic_proxy_setup())
```

#### Example 2: High-Volume Scraping with Random Rotation

```python
from proxyproviders.algorithms import Random

async def high_volume_scraping():
    # Large proxy pool for Random algorithm
    provider = ProxyProvider.from_file("residential_proxies.txt")
    
    async with TikTokApi() as api:
        await api.create_sessions(
            num_sessions=20,
            proxy_provider=provider,
            proxy_algorithm=Random(),
            headless=True,
            enable_session_recovery=True,
            allow_partial_sessions=True,
            min_sessions=10  # At least 10 sessions must succeed
        )
        
        # Scrape large datasets
        user = api.user(username="tiktok")
        async for video in user.videos(count=1000):
            print(video.id)

asyncio.run(high_volume_scraping())
```

**Sources:** [TikTokApi/tiktok.py:466-469](), [TikTokApi/tiktok.py:482-483]()

### Avoiding Detection

Combine proxy configuration with other anti-detection measures:

1. **Use msToken**: Always provide valid msTokens from real browser sessions [see Authentication with msToken](#4.1)
2. **Vary Session Parameters**: Different user agents, screen sizes, timezones across sessions [TikTokApi/tiktok.py:138-181]()
3. **Enable Stealth**: The library applies `stealth_async()` by default [TikTokApi/tiktok.py:354]()
4. **Headless Mode**: Consider `headless=False` for more realistic behavior when detection is high
5. **Sleep After Creation**: Use `sleep_after` parameter to allow msToken generation [TikTokApi/tiktok.py:470]()

```python
await api.create_sessions(
    num_sessions=5,
    proxy_provider=provider,
    proxy_algorithm=Random(),
    ms_tokens=ms_token_list,  # Critical
    headless=False,           # More realistic
    sleep_after=3,            # Allow msToken generation
    suppress_resource_load_types=["image", "media"]  # Faster sessions
)
```

**Sources:** [TikTokApi/tiktok.py:429-503](), [README.md:102-103]()

---

## Session-Proxy Relationship

### Per-Session Proxy Assignment

Each `TikTokPlaywrightSession` object stores its assigned proxy in the `proxy` attribute. Proxies are assigned once during session creation and remain fixed for the session's lifetime.

```mermaid
classDiagram
    class TikTokApi {
        -_proxy_provider: ProxyProvider
        -_proxy_algorithm: Algorithm
        -sessions: list[TikTokPlaywrightSession]
        +create_sessions()
        -__create_session()
    }
    
    class TikTokPlaywrightSession {
        +context: BrowserContext
        +page: Page
        +proxy: str
        +ms_token: str
        +params: dict
        +headers: dict
        +is_valid: bool
    }
    
    class ProxyProvider {
        +get_proxy(algorithm)
    }
    
    class Algorithm {
        <<interface>>
        +select(proxies)
    }
    
    TikTokApi "1" --> "0..1" ProxyProvider: "_proxy_provider"
    TikTokApi "1" --> "0..1" Algorithm: "_proxy_algorithm"
    TikTokApi "1" --> "*" TikTokPlaywrightSession: "sessions"
    TikTokPlaywrightSession --> "1" BrowserContext: "context"
    ProxyProvider --> Algorithm: "uses for selection"
```

**Key Points:**
- Proxies are immutable per session - they don't rotate during session lifetime
- To use a different proxy, create a new session or trigger session recovery
- Session recovery creates new sessions with newly-selected proxies via the algorithm

**Sources:** [TikTokApi/tiktok.py:44-56](), [TikTokApi/tiktok.py:334-336](), [TikTokApi/tiktok.py:390-398]()

### Proxy in Session Recovery

When sessions become invalid and `enable_session_recovery=True`, the `_recover_sessions()` method removes dead sessions. New sessions created through subsequent `create_sessions()` calls will obtain fresh proxy assignments from the provider.

```python
# Initial session creation
await api.create_sessions(num_sessions=5, proxy_provider=provider)

# If sessions die, recovery removes them
# Manual recreation gets new proxy assignments
await api.create_sessions(num_sessions=2, proxy_provider=provider)
```

**Note:** The current implementation of `_recover_sessions()` does not automatically create new sessions—it only cleans up invalid ones. Users must manually call `create_sessions()` again to add sessions with fresh proxy assignments.

**Sources:** [TikTokApi/tiktok.py:290-310](), [TikTokApi/tiktok.py:450]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ValueError: Cannot use both 'proxies' and 'proxy_provider'` | Both parameters provided | Use only `proxy_provider` (recommended) |
| `EmptyResponseException` despite proxies | Low-quality datacenter proxies | Switch to residential proxies |
| Sessions failing during creation | Proxy authentication failed | Verify proxy credentials and format |
| All sessions using same IP | Algorithm not set or First algorithm | Explicitly set `proxy_algorithm=RoundRobin()` |

### Debugging Proxy Assignment

Enable debug logging to verify proxy selection:

```python
import logging

api = TikTokApi(logging_level=logging.DEBUG)
await api.create_sessions(
    num_sessions=5,
    proxy_provider=provider,
    proxy_algorithm=RoundRobin()
)

# Check assigned proxies
for i, session in enumerate(api.sessions):
    print(f"Session {i}: {session.proxy}")
```

**Sources:** [TikTokApi/tiktok.py:77-95](), [TikTokApi/tiktok.py:109-118]()

---

## Migration Guide

### Migrating from Deprecated `proxies` Parameter

**Old Code:**
```python
proxies = [
    {"server": "http://proxy1.example.com:8080"},
    {"server": "http://proxy2.example.com:8080"}
]

await api.create_sessions(
    num_sessions=5,
    proxies=proxies
)
```

**New Code:**
```python
from proxyproviders import ProxyProvider
from proxyproviders.algorithms import RoundRobin

# Convert proxy list to provider
proxy_urls = [
    "http://proxy1.example.com:8080",
    "http://proxy2.example.com:8080"
]
provider = ProxyProvider(proxy_urls)

await api.create_sessions(
    num_sessions=5,
    proxy_provider=provider,
    proxy_algorithm=RoundRobin()
)
```

The migration provides:
- Explicit control over rotation algorithm
- Better separation of proxy management logic
- Support for additional proxy formats and sources
- Extensibility for custom selection strategies

**Sources:** [TikTokApi/tiktok.py:434](), [TikTokApi/tiktok.py:464-469](), [TikTokApi/tiktok.py:508-512]()

---

# Page: Asynchronous Programming Patterns

# Asynchronous Programming Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TikTokApi/api/user.py](TikTokApi/api/user.py)
- [TikTokApi/api/video.py](TikTokApi/api/video.py)
- [TikTokApi/helpers.py](TikTokApi/helpers.py)
- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [examples/user_example.py](examples/user_example.py)
- [examples/video_example.py](examples/video_example.py)
- [setup.py](setup.py)
- [tests/test_video.py](tests/test_video.py)

</details>



## Purpose and Scope

This document explains the asynchronous programming patterns used throughout the TikTok-Api library. It covers the async/await model, context managers, async iterators for pagination, concurrent operations, and proper resource management. This is essential reading for anyone using the library, as nearly all operations are asynchronous due to the underlying Playwright browser automation.

For information about session lifecycle and management, see [Session Management & Lifecycle](#2.2). For details on the Playwright integration that necessitates async patterns, see [Browser Automation with Playwright](#2.3).

---

## Why Asynchronous Programming is Required

The TikTok-Api library is built entirely on asynchronous primitives for three critical reasons:

| Reason | Explanation | Impact |
|--------|-------------|--------|
| **Playwright is Async-Only** | Playwright's Python API only provides async methods for browser control | All browser operations must use `async/await` |
| **Multiple Concurrent Sessions** | The library manages a pool of browser sessions that can operate in parallel | Enables efficient concurrent requests and session recovery |
| **I/O-Bound Operations** | Browser navigation, JavaScript execution, and HTTP requests are I/O-bound | Async allows other operations to proceed during waiting periods |

The library imports and depends on `playwright.async_api` rather than any synchronous alternative [TikTokApi/tiktok.py:11-20](). This architectural decision cascades through the entire codebase, making all public methods asynchronous.

**Sources:** [TikTokApi/tiktok.py:11-20](), [setup.py:21-26]()

---

## Context Manager Pattern (`async with`)

### Basic Usage

The `TikTokApi` class implements the asynchronous context manager protocol, allowing proper resource initialization and cleanup:

```python
async with TikTokApi() as api:
    await api.create_sessions(num_sessions=5, ms_tokens=[token])
    # Use the API
# Resources automatically cleaned up here
```

### Context Manager Lifecycle

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "TikTokApi Instance"
    participant Sessions as "Sessions Pool"
    participant Browser as "Playwright Browser"

    User->>API: async with TikTokApi() as api
    API->>API: __aenter__()
    API-->>User: Return self
    
    User->>API: await create_sessions()
    API->>Browser: Launch playwright browser
    API->>Sessions: Create session pool
    Browser-->>Sessions: Browser contexts & pages
    
    User->>API: Use API methods
    API->>Sessions: Execute requests
    
    User->>API: Exit context manager
    API->>API: __aexit__()
    API->>Sessions: close_sessions()
    Sessions->>Browser: Close all pages
    Sessions->>Browser: Close all contexts
    API->>Browser: browser.close()
    API->>Browser: playwright.stop()
    API-->>User: Context exited
```

### Implementation Details

The context manager methods ensure proper resource lifecycle:

```python
async def __aenter__(self):
    return self

async def __aexit__(self, exc_type, exc_val, exc_tb):
    await self.close_sessions()
```

The `close_sessions()` method performs comprehensive cleanup [TikTokApi/tiktok.py:612-650]():
- Closes all session pages
- Closes all browser contexts
- Closes the browser instance
- Stops the Playwright runtime

**Sources:** [TikTokApi/tiktok.py:932-943](), [TikTokApi/tiktok.py:612-650](), [examples/user_example.py:10-31]()

---

## AsyncIterator Pattern for Pagination

### Overview

All paginated API methods return `AsyncIterator` objects that yield results incrementally using the `async for` syntax. This pattern enables efficient streaming of large datasets without loading everything into memory.

### AsyncIterator Execution Flow

```mermaid
flowchart TD
    Start["User: async for video in user.videos(count=100)"]
    Start --> CheckFound{"found < count?"}
    CheckFound -->|No| Return["Return (stop iteration)"]
    CheckFound -->|Yes| MakeRequest["await parent.make_request()"]
    MakeRequest --> ParseResponse["Parse response JSON"]
    ParseResponse --> GetItems["Extract itemList from response"]
    GetItems --> LoopItems{"For each item in itemList"}
    LoopItems --> CreateVideo["Create Video object from item data"]
    CreateVideo --> YieldVideo["yield video"]
    YieldVideo --> IncrementFound["found += 1"]
    IncrementFound --> CheckHasMore{"response.hasMore?"}
    CheckHasMore -->|Yes| UpdateCursor["cursor = response.cursor"]
    CheckHasMore -->|No| Return
    UpdateCursor --> CheckFound
    
    YieldVideo -.->|Control returns to| UserCode["User code processes video"]
    UserCode -.->|Next iteration| IncrementFound
```

### Implementation Example

The `User.videos()` method demonstrates the canonical AsyncIterator pattern [TikTokApi/api/user.py:141-192]():

```python
async def videos(self, count=30, cursor=0, **kwargs) -> AsyncIterator[Video]:
    found = 0
    while found < count:
        params = {
            "secUid": self.sec_uid,
            "count": 35,
            "cursor": cursor,
        }
        
        resp = await self.parent.make_request(
            url="https://www.tiktok.com/api/post/item_list/",
            params=params,
            ...
        )
        
        for video in resp.get("itemList", []):
            yield self.parent.video(data=video)  # Yields control back to caller
            found += 1
        
        if not resp.get("hasMore", False):
            return
        
        cursor = resp.get("cursor")  # Pagination cursor
```

### Key Characteristics

| Pattern Element | Purpose | Code Location |
|----------------|---------|---------------|
| `AsyncIterator[Type]` return type | Declares method returns async iterator | [TikTokApi/api/user.py:141]() |
| `yield` statement | Returns individual items lazily | [TikTokApi/api/user.py:186]() |
| `found` counter | Tracks total yielded items | [TikTokApi/api/user.py:165]() |
| `cursor` parameter | Enables pagination continuity | [TikTokApi/api/user.py:192]() |
| `hasMore` check | Stops iteration when no more data | [TikTokApi/api/user.py:189]() |

### Usage Pattern

Users consume AsyncIterators with `async for`:

```python
async for video in user.videos(count=100):
    # Process video immediately
    print(video.id, video.stats)
    # Next video fetched on next iteration
```

This pattern appears consistently across all paginated methods:
- `User.videos()`, `User.liked()`, `User.playlists()` [TikTokApi/api/user.py:141-192]()
- `Video.comments()`, `Video.related_videos()` [TikTokApi/api/video.py:257-346]()
- `Hashtag.videos()`, `Sound.videos()`, `Trending.videos()`

**Sources:** [TikTokApi/api/user.py:141-192](), [TikTokApi/api/video.py:257-302](), [examples/user_example.py:22-24]()

---

## Concurrent Operations with asyncio.gather()

### Concurrent Session Creation

The library uses `asyncio.gather()` to create multiple browser sessions in parallel, significantly reducing initialization time [TikTokApi/tiktok.py:544-610]():

```mermaid
sequenceDiagram
    participant API as "TikTokApi"
    participant Gather as "asyncio.gather()"
    participant S1 as "Session 1"
    participant S2 as "Session 2"
    participant S3 as "Session 3"
    participant SN as "Session N"

    API->>Gather: Launch concurrent tasks
    
    par Parallel Session Creation
        Gather->>S1: __create_session()
        S1->>S1: Launch browser context
        S1->>S1: Navigate to TikTok
        S1->>S1: Apply stealth measures
        S1->>S1: Extract msToken
        
        Gather->>S2: __create_session()
        S2->>S2: Launch browser context
        S2->>S2: Navigate to TikTok
        S2->>S2: Apply stealth measures
        S2->>S2: Extract msToken
        
        Gather->>S3: __create_session()
        S3->>S3: Launch browser context
        S3->>S3: Navigate to TikTok
        S3->>S3: Apply stealth measures
        S3->>S3: Extract msToken
        
        Gather->>SN: __create_session()
        SN->>SN: Launch browser context
        SN->>SN: Navigate to TikTok
        SN->>SN: Apply stealth measures
        SN->>SN: Extract msToken
    end
    
    S1-->>Gather: Session ready
    S2-->>Gather: Session ready
    S3-->>Gather: Session ready
    SN-->>Gather: Session ready
    
    Gather-->>API: All sessions created
```

### Implementation with Error Handling

The `create_sessions()` method demonstrates two concurrent execution patterns [TikTokApi/tiktok.py:544-610]():

**Pattern 1: Fail-Fast (Default)**
```python
await asyncio.gather(
    *(
        self.__create_session(...)
        for _ in range(num_sessions)
    )
)
# Raises immediately if any session fails
```

**Pattern 2: Partial Success (Optional)**
```python
results = await asyncio.gather(
    *(
        self.__create_session(...)
        for _ in range(num_sessions)
    ),
    return_exceptions=True  # Captures exceptions instead of raising
)

# Count successes and failures
failed_count = sum(1 for r in results if isinstance(r, Exception))
success_count = len(self.sessions)
```

### Concurrency Configuration

| Parameter | Purpose | Default | Location |
|-----------|---------|---------|----------|
| `num_sessions` | Number of concurrent sessions to create | 5 | [TikTokApi/tiktok.py:431]() |
| `allow_partial_sessions` | Allow some session creation failures | False | [TikTokApi/tiktok.py:451]() |
| `min_sessions` | Minimum required sessions if partial allowed | 1 | [TikTokApi/tiktok.py:452]() |

**Sources:** [TikTokApi/tiktok.py:544-610](), [TikTokApi/tiktok.py:429-453]()

---

## Resource Management and Cleanup

### Resource Lifecycle with asyncio.Lock

The library uses an `asyncio.Lock` to prevent concurrent session creation/recovery operations from interfering with each other [TikTokApi/tiktok.py:87]():

```mermaid
flowchart TD
    Create1["Thread 1: create_sessions()"] --> AcquireLock1{"Try acquire lock"}
    Create2["Thread 2: _recover_sessions()"] --> AcquireLock2{"Try acquire lock"}
    
    AcquireLock1 -->|Lock acquired| CreateSessions["Create N sessions"]
    AcquireLock2 -->|Lock held by Thread 1| Wait["Wait for lock"]
    
    CreateSessions --> ReleaseLock["Release lock"]
    ReleaseLock --> AcquireLock2
    AcquireLock2 -->|Lock acquired| RecoverSessions["Clean up dead sessions"]
    RecoverSessions --> ReleaseLock2["Release lock"]
    
    style Wait fill:#ffcccc
```

### Cleanup Methods and Their Responsibilities

```mermaid
graph TB
    subgraph "close_sessions()"
        CloseAll["Close All Resources"]
        CloseAll --> CloseSessions["For each session:"]
        CloseSessions --> ClosePage["session.page.close()"]
        ClosePage --> CloseContext["session.context.close()"]
        CloseContext --> ClearList["sessions.clear()"]
        ClearList --> CloseBrowser["browser.close()"]
        CloseBrowser --> StopPW["playwright.stop()"]
        StopPW --> SetFlag["_cleanup_called = True"]
    end
    
    subgraph "_mark_session_invalid()"
        MarkInvalid["Mark Session Invalid"]
        MarkInvalid --> SetIsValid["session.is_valid = False"]
        SetIsValid --> TryClosePage["Try close page"]
        TryClosePage --> TryCloseContext["Try close context"]
        TryCloseContext --> CheckAutoCleanup{"_auto_cleanup_dead_sessions?"}
        CheckAutoCleanup -->|Yes| RemoveFromPool["Remove from sessions list"]
        CheckAutoCleanup -->|No| KeepInPool["Keep in pool (marked invalid)"]
    end
    
    subgraph "_recover_sessions()"
        Recover["Recover Sessions"]
        Recover --> AcquireLock["async with _session_creation_lock:"]
        AcquireLock --> FilterValid["Filter out invalid sessions"]
        FilterValid --> LogRemoval["Log removed count"]
    end
```

### Cleanup Triggers

| Trigger | Method Called | Cleanup Scope | Code Location |
|---------|---------------|---------------|---------------|
| Context manager exit | `__aexit__()` → `close_sessions()` | All resources | [TikTokApi/tiktok.py:932-943]() |
| Manual cleanup | `close_sessions()` | All resources | [TikTokApi/tiktok.py:612-650]() |
| Session failure | `_mark_session_invalid()` | Single session | [TikTokApi/tiktok.py:206-237]() |
| Recovery operation | `_recover_sessions()` | Dead sessions only | [TikTokApi/tiktok.py:290-310]() |
| Object destruction | `__del__()` | Warning logged | [TikTokApi/tiktok.py:120-136]() |

### Destructor Safety Net

The `__del__()` method provides a safety net that logs warnings if cleanup wasn't called explicitly [TikTokApi/tiktok.py:120-136]():

```python
def __del__(self):
    if not self._cleanup_called:
        if self.sessions or self.browser or self.playwright:
            self.logger.warning(
                "TikTokApi object is being destroyed but cleanup was not called. "
                "Please use 'async with TikTokApi()' or call 'await api.close_sessions()' "
                "explicitly to avoid resource leaks."
            )
```

**Sources:** [TikTokApi/tiktok.py:87](), [TikTokApi/tiktok.py:120-136](), [TikTokApi/tiktok.py:206-237](), [TikTokApi/tiktok.py:290-310](), [TikTokApi/tiktok.py:612-650]()

---

## Common Async Patterns in Practice

### Pattern 1: Entry Point with asyncio.run()

All example scripts use `asyncio.run()` as the entry point to execute async code from synchronous contexts [examples/user_example.py:30-31]():

```python
if __name__ == "__main__":
    asyncio.run(user_example())
```

### Pattern 2: Chained Async Operations

Methods commonly await multiple async operations in sequence:

```python
async def info(self, **kwargs) -> dict:
    # Await API request
    resp = await self.parent.make_request(
        url="https://www.tiktok.com/api/user/detail/",
        params=url_params,
        ...
    )
    
    # Extract data
    self.__extract_from_data()
    
    return resp
```

### Pattern 3: Conditional Async Initialization

Entity methods may need to fetch data before performing operations:

```python
async def videos(self, count=30, cursor=0, **kwargs) -> AsyncIterator[Video]:
    sec_uid = getattr(self, "sec_uid", None)
    if sec_uid is None or sec_uid == "":
        await self.info(**kwargs)  # Fetch missing data asynchronously
    
    # Continue with videos fetching...
```

This pattern appears in:
- `User.videos()` [TikTokApi/api/user.py:161-163]()
- `User.liked()` [TikTokApi/api/user.py:216-218]()
- `User.playlists()` [TikTokApi/api/user.py:108-110]()

### Pattern 4: Retry Logic with Exponential Backoff

The `make_request()` method demonstrates async retry patterns [TikTokApi/tiktok.py:868-920]():

```python
retry_count = 0
while retry_count < retries:
    retry_count += 1
    try:
        result = await self.run_fetch_script(...)
        return data
    except json.decoder.JSONDecodeError:
        if exponential_backoff:
            await asyncio.sleep(2**retry_count)  # 2, 4, 8 seconds
        else:
            await asyncio.sleep(1)
```

### Complete Usage Example

```mermaid
sequenceDiagram
    participant Main as "if __name__ == '__main__'"
    participant AsyncIO as "asyncio.run()"
    participant UserCode as "trending_videos()"
    participant API as "TikTokApi"
    participant Trending as "Trending"
    
    Main->>AsyncIO: asyncio.run(trending_videos())
    AsyncIO->>UserCode: Execute async function
    
    UserCode->>API: async with TikTokApi() as api
    API->>API: __aenter__()
    API-->>UserCode: api instance
    
    UserCode->>API: await api.create_sessions()
    API->>API: asyncio.gather() - concurrent session creation
    API-->>UserCode: Sessions ready
    
    UserCode->>Trending: async for video in api.trending.videos(count=30)
    loop Until count reached
        Trending->>API: await parent.make_request()
        API-->>Trending: Response data
        Trending->>Trending: yield Video object
        Trending-->>UserCode: video
        UserCode->>UserCode: Process video
    end
    
    UserCode->>API: Exit context manager
    API->>API: __aexit__()
    API->>API: await close_sessions()
    API-->>UserCode: Cleanup complete
    
    UserCode-->>AsyncIO: Function complete
    AsyncIO-->>Main: Program exit
```

**Sources:** [examples/user_example.py:10-31](), [examples/video_example.py:10-34](), [TikTokApi/api/user.py:141-192](), [TikTokApi/tiktok.py:810-920]()

---

## Error Handling in Async Contexts

### Session Recovery on Playwright Errors

The library automatically handles session failures during async operations [TikTokApi/tiktok.py:902-920]():

```python
try:
    result = await self.run_fetch_script(signed_url, headers=headers, session_index=i)
except PlaywrightError as e:
    # Session died during request
    self.logger.error(f"Playwright error during request: {e}")
    await self._mark_session_invalid(session)
    
    if retry_count < retries:
        # Get a new valid session for the retry
        try:
            i, session = await self._get_valid_session_index(**kwargs)
        except Exception as session_error:
            self.logger.error(f"Failed to get valid session: {session_error}")
            raise
    else:
        raise
```

### Exception Propagation Pattern

```mermaid
flowchart TD
    UserCall["User: await video.info()"] --> EntityMethod["Video.info()"]
    EntityMethod --> MakeRequest["await parent.make_request()"]
    MakeRequest --> RunFetch["await run_fetch_script()"]
    
    RunFetch --> EvalJS["await session.page.evaluate()"]
    
    EvalJS -->|Success| ReturnData["Return data"]
    ReturnData --> EntityMethod
    EntityMethod --> UserCall
    
    EvalJS -->|PlaywrightError| CatchError["Catch PlaywrightError"]
    CatchError --> MarkInvalid["await _mark_session_invalid()"]
    MarkInvalid --> CheckRetries{"retries remaining?"}
    
    CheckRetries -->|Yes| GetNewSession["await _get_valid_session_index()"]
    GetNewSession --> RunFetch
    
    CheckRetries -->|No| RaiseException["Raise exception"]
    RaiseException -.->|Propagates to| EntityMethod
    EntityMethod -.->|Propagates to| UserCall
```

### Common Exception Types

| Exception Type | Async Context | Handling Strategy | Location |
|----------------|---------------|-------------------|----------|
| `PlaywrightError` | Session operations fail | Mark session invalid, retry with new session | [TikTokApi/tiktok.py:902]() |
| `TimeoutError` | Page loading timeout | Retry navigation to different URLs | [TikTokApi/tiktok.py:756]() |
| `InvalidResponseException` | Bad API response | Propagate to user code | [TikTokApi/api/video.py:291]() |
| `EmptyResponseException` | TikTok detects bot | Propagate to user code | [TikTokApi/tiktok.py:880]() |

### User-Level Error Handling

Users should wrap async operations in try-except blocks:

```python
async with TikTokApi() as api:
    await api.create_sessions(num_sessions=5, ms_tokens=[token])
    
    try:
        async for video in api.trending.videos(count=30):
            print(video.id)
    except EmptyResponseException:
        print("TikTok detected bot behavior - consider using proxies")
    except InvalidResponseException as e:
        print(f"Invalid response: {e}")
```

**Sources:** [TikTokApi/tiktok.py:729-785](), [TikTokApi/tiktok.py:810-920](), [TikTokApi/exceptions.py](), [TikTokApi/api/video.py:78-178]()

---

## Best Practices

### DO: Use Context Managers

✅ **Correct:**
```python
async with TikTokApi() as api:
    await api.create_sessions(num_sessions=5)
    # Use API
# Automatic cleanup
```

❌ **Incorrect:**
```python
api = TikTokApi()
await api.create_sessions(num_sessions=5)
# Use API
# Resource leak - cleanup never called!
```

### DO: Consume AsyncIterators with async for

✅ **Correct:**
```python
async for video in user.videos(count=100):
    process(video)
```

❌ **Incorrect:**
```python
videos = user.videos(count=100)  # Returns AsyncIterator, not list
for video in videos:  # Will fail - not iterable
    process(video)
```

### DO: Await All Async Methods

✅ **Correct:**
```python
user_data = await user.info()
video_bytes = await video.bytes()
```

❌ **Incorrect:**
```python
user_data = user.info()  # Returns coroutine, not data
video_bytes = video.bytes()  # Returns coroutine, not bytes
```

### DO: Use asyncio.run() for Entry Point

✅ **Correct:**
```python
if __name__ == "__main__":
    asyncio.run(main())
```

❌ **Incorrect:**
```python
if __name__ == "__main__":
    main()  # Will fail - returns unawaited coroutine
```

### Async Pattern Summary Table

| Pattern | Purpose | Code Symbol | Usage Frequency |
|---------|---------|-------------|-----------------|
| `async with` | Resource management | `TikTokApi.__aenter__()` | Every API usage |
| `async for` | Iterate paginated results | `AsyncIterator[Type]` | All list endpoints |
| `await` | Execute async method | All API methods | Every operation |
| `asyncio.gather()` | Concurrent operations | `create_sessions()` | Session initialization |
| `asyncio.Lock()` | Prevent race conditions | `_session_creation_lock` | Session management |
| `asyncio.run()` | Entry point | Main function | Script entry |
| `asyncio.sleep()` | Async delay | Retry backoff | Error recovery |

**Sources:** [TikTokApi/tiktok.py:932-943](), [examples/user_example.py:10-31](), [examples/video_example.py:10-34](), [README.md:115-131]()

---

# Page: Custom Session Factories & Advanced Configuration

# Custom Session Factories & Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TikTokApi/tiktok.py](TikTokApi/tiktok.py)
- [setup.py](setup.py)

</details>



This document covers advanced customization and monitoring capabilities for TikTokApi sessions. It explains how to inject custom initialization logic using factory functions, configure session lifecycle behavior, and monitor resource usage.

For basic session creation and authentication, see [Authentication with msToken](#4.1). For proxy configuration, see [Proxy Configuration](#4.2).

---

## Overview

The `TikTokApi` class provides two primary extension points for customizing session initialization:

1. **`page_factory`** - Custom function for creating and configuring Playwright `Page` instances
2. **`browser_context_factory`** - Custom function for creating Playwright `BrowserContext` instances

These factories enable advanced use cases such as:
- Custom login flows before session creation
- CAPTCHA solving integration
- Additional stealth measures beyond the built-in `stealth_async` 
- Cookie injection from external sources
- Custom page initialization sequences

Additionally, the system provides resource monitoring and configuration options for controlling session lifecycle behavior.

**Sources:** [TikTokApi/tiktok.py:478-502]()

---

## Custom Page Factory

### Purpose and Signature

The `page_factory` parameter allows injection of custom logic during page creation within an existing browser context. This is useful when you need to customize page-level settings or perform actions on the page before the session is fully initialized.

**Function Signature:**
```python
Callable[[BrowserContext], Awaitable[Page]]
```

The factory receives a Playwright `BrowserContext` and must return a configured `Page` object asynchronously.

### Execution Flow with Page Factory

```mermaid
sequenceDiagram
    participant API as TikTokApi
    participant CREATE as __create_session()
    participant FACTORY as page_factory
    participant CTX as BrowserContext
    participant PAGE as Page
    participant STEALTH as stealth_async

    API->>CREATE: create_sessions(page_factory=...)
    CREATE->>CTX: browser.new_context(proxy=...)
    CREATE->>CREATE: Add cookies to context
    
    alt page_factory provided
        CREATE->>FACTORY: await page_factory(context)
        FACTORY->>CTX: context.new_page()
        FACTORY->>PAGE: Custom initialization
        FACTORY->>PAGE: Custom navigation
        FACTORY-->>CREATE: return configured Page
    else No page_factory
        CREATE->>CTX: context.new_page()
        CREATE->>STEALTH: stealth_async(page)
        CREATE->>PAGE: page.goto(url)
    end
    
    CREATE->>PAGE: Simulate mouse movements
    CREATE->>CREATE: Extract msToken from cookies
    CREATE->>API: Append to sessions list
```

### Implementation Details

When `page_factory` is provided, the default initialization sequence is bypassed:

| Default Behavior (No Factory) | With page_factory |
|------------------------------|-------------------|
| `context.new_page()` called | Factory creates page |
| `stealth_async(page)` applied automatically | Factory must apply stealth if needed |
| `page.goto(url)` navigates to starting_url | Factory controls navigation |

**Code Reference:** [TikTokApi/tiktok.py:350-355]()

```python
if page_factory:
    page = await page_factory(context)
else:
    page = await context.new_page()
    await stealth_async(page)
    _ = await page.goto(url)
```

### Example Use Case

A typical `page_factory` implementation might:
1. Create a new page from the context
2. Apply stealth measures
3. Navigate to a login page
4. Perform authentication
5. Navigate to TikTok
6. Return the authenticated page

**Sources:** [TikTokApi/tiktok.py:322](), [TikTokApi/tiktok.py:350-355](), [TikTokApi/tiktok.py:478-502]()

---

## Custom Browser Context Factory

### Purpose and Signature

The `browser_context_factory` parameter enables complete control over browser context creation, including browser type selection and launch parameters. When provided, this factory replaces the entire browser initialization logic.

**Function Signature:**
```python
Callable[[Playwright], Awaitable[BrowserContext]]
```

The factory receives the Playwright instance and must return a fully initialized `BrowserContext`.

### Execution Flow with Browser Context Factory

```mermaid
flowchart TB
    START["create_sessions() called"]
    CHECK_FACTORY{"browser_context_factory<br/>provided?"}
    CUSTOM["self.browser = await<br/>browser_context_factory(playwright)"]
    DEFAULT_BRANCH{"browser parameter"}
    CHROMIUM["playwright.chromium.launch(<br/>headless, args, proxy)"]
    FIREFOX["playwright.firefox.launch(<br/>headless, args, proxy)"]
    WEBKIT["playwright.webkit.launch(<br/>headless, args, proxy)"]
    STORE["Store in self.browser"]
    CREATE["__create_session() loops"]
    
    START --> CHECK_FACTORY
    CHECK_FACTORY -->|Yes| CUSTOM
    CHECK_FACTORY -->|No| DEFAULT_BRANCH
    DEFAULT_BRANCH -->|chromium| CHROMIUM
    DEFAULT_BRANCH -->|firefox| FIREFOX
    DEFAULT_BRANCH -->|webkit| WEBKIT
    CUSTOM --> STORE
    CHROMIUM --> STORE
    FIREFOX --> STORE
    WEBKIT --> STORE
    STORE --> CREATE
    
    style CUSTOM fill:#f9f9f9
    style CHROMIUM fill:#f9f9f9
    style FIREFOX fill:#f9f9f9
    style WEBKIT fill:#f9f9f9
```

### Implementation Details

When `browser_context_factory` is provided:

- The `browser` parameter (`chromium`, `firefox`, `webkit`) is **ignored**
- The factory has full control over browser selection and launch arguments
- The returned context is stored in `self.browser` 
- Individual sessions are still created via `__create_session()`, but use the factory-provided context

**Code Reference:** [TikTokApi/tiktok.py:338-341](), [TikTokApi/tiktok.py:515-542]()

```python
if browser_context_factory is not None:
    self.browser = await browser_context_factory(self.playwright)
elif browser == "chromium":
    # ... default chromium launch
elif browser == "firefox":
    # ... default firefox launch
# etc.
```

### Factory Behavior in Session Creation

Within `__create_session()`, the context factory affects context handling:

```python
if browser_context_factory is not None:
    context = self.browser  # Use factory-provided context directly
else:
    context = await self.browser.new_context(proxy=proxy, **context_options)
```

**Code Reference:** [TikTokApi/tiktok.py:338-341]()

**Sources:** [TikTokApi/tiktok.py:323-325](), [TikTokApi/tiktok.py:338-341](), [TikTokApi/tiktok.py:446-448](), [TikTokApi/tiktok.py:515-542]()

---

## Factory Parameter Interaction Matrix

The two factory parameters can be combined in various ways:

| browser_context_factory | page_factory | Behavior |
|------------------------|--------------|----------|
| None | None | Default: Browser launched per `browser` param, contexts created per session, stealth applied, auto-navigation |
| None | Provided | Default browser, custom page creation and initialization |
| Provided | None | Custom browser/context, default page creation with stealth |
| Provided | Provided | Fully custom: Both browser context and page initialization controlled by factories |

**Sources:** [TikTokApi/tiktok.py:338-355]()

---

## Advanced Configuration Options

### Session Lifecycle Configuration

The `create_sessions()` method exposes several parameters for controlling session behavior:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `enable_session_recovery` | `bool` | `True` | Enable automatic session recovery on failures |
| `allow_partial_sessions` | `bool` | `False` | Succeed even if some sessions fail to create |
| `min_sessions` | `int \| None` | `None` | Minimum sessions required when `allow_partial_sessions=True` |
| `timeout` | `int` | `30000` | Page navigation timeout in milliseconds |
| `sleep_after` | `int` | `1` | Seconds to sleep after session creation for msToken generation |

**Code Reference:** [TikTokApi/tiktok.py:450-452](), [TikTokApi/tiktok.py:449](), [TikTokApi/tiktok.py:470]()

### Internal Configuration Flags

The `TikTokApi` instance maintains internal state flags that control runtime behavior:

```mermaid
graph TB
    subgraph "TikTokApi Instance State"
        RECOVERY["_session_recovery_enabled<br/>(bool)"]
        AUTO_CLEAN["_auto_cleanup_dead_sessions<br/>(bool)"]
        CLEANUP["_cleanup_called<br/>(bool)"]
        LOCK["_session_creation_lock<br/>(asyncio.Lock)"]
    end
    
    subgraph "Controlled By"
        PARAM1["enable_session_recovery<br/>parameter"]
        PARAM2["Hardcoded True<br/>in __init__"]
        PARAM3["Set by close_sessions()"]
        PARAM4["Created in __init__"]
    end
    
    PARAM1 -->|Sets| RECOVERY
    PARAM2 -->|Sets| AUTO_CLEAN
    PARAM3 -->|Sets| CLEANUP
    PARAM4 -->|Creates| LOCK
    
    RECOVERY -.->|Controls| RECOVER_FLOW["_recover_sessions()<br/>invocation"]
    AUTO_CLEAN -.->|Controls| REMOVE_FLOW["Automatic removal<br/>from sessions list"]
    CLEANUP -.->|Tracks| LEAK_WARN["Destructor leak<br/>warning"]
    LOCK -.->|Prevents| RACE["Concurrent session<br/>creation races"]
```

**Sources:** [TikTokApi/tiktok.py:86-91](), [TikTokApi/tiktok.py:504]()

### Partial Session Creation

When `allow_partial_sessions=True`, the system uses `asyncio.gather(return_exceptions=True)` to continue even if some sessions fail:

```mermaid
flowchart TD
    START["create_sessions(<br/>allow_partial_sessions=True)"]
    GATHER["asyncio.gather(*tasks,<br/>return_exceptions=True)"]
    COUNT["Count successes<br/>and failures"]
    CHECK{"success_count >=<br/>min_sessions?"}
    WARN["Log warning about<br/>partial success"]
    ERROR["Raise Exception with<br/>error details"]
    SUCCESS["Return successfully<br/>with partial sessions"]
    
    START --> GATHER
    GATHER --> COUNT
    COUNT --> CHECK
    CHECK -->|No| ERROR
    CHECK -->|Yes, but failures| WARN
    CHECK -->|Yes, no failures| SUCCESS
    WARN --> SUCCESS
```

**Code Reference:** [TikTokApi/tiktok.py:546-590]()

**Sources:** [TikTokApi/tiktok.py:450-452](), [TikTokApi/tiktok.py:546-590]()

---

## Resource Monitoring

### get_resource_stats Method

The `get_resource_stats()` method provides a synchronous snapshot of current resource usage without actively validating sessions.

**Method Signature:**
```python
def get_resource_stats(self) -> dict
```

**Return Value Structure:**
```python
{
    "total_sessions": int,        # Total sessions in pool
    "valid_sessions": int,        # Sessions marked as valid
    "invalid_sessions": int,      # Sessions marked as invalid
    "has_browser": bool,          # Browser instance exists
    "has_playwright": bool,       # Playwright instance exists
    "cleanup_called": bool,       # close_sessions() was called
    "auto_cleanup_enabled": bool, # Auto-cleanup flag state
    "recovery_enabled": bool      # Session recovery flag state
}
```

**Implementation:**
```python
valid_sessions = sum(1 for s in self.sessions if s.is_valid)
invalid_sessions = len(self.sessions) - valid_sessions
```

**Code Reference:** [TikTokApi/tiktok.py:957-978]()

### health_check Method

The `health_check()` method performs active validation of all sessions and returns detailed health information.

**Method Signature:**
```python
async def health_check(self) -> dict
```

**Execution Flow:**

```mermaid
sequenceDiagram
    participant CALLER as Caller
    participant HC as health_check()
    participant GRS as get_resource_stats()
    participant VALIDATE as _is_session_valid()
    participant SESSIONS as sessions list
    
    CALLER->>HC: await health_check()
    HC->>GRS: get_resource_stats()
    GRS-->>HC: Base stats dict
    
    loop For each session
        HC->>VALIDATE: _is_session_valid(session)
        VALIDATE->>SESSIONS: Check page.url
        VALIDATE-->>HC: True/False
        HC->>HC: Append to session_health list
    end
    
    HC->>HC: Count healthy_sessions
    
    alt invalid_sessions > 0 AND NOT auto_cleanup
        HC->>HC: Add leak warning
    end
    
    HC-->>CALLER: Complete health dict
```

**Return Value Structure:**
```python
{
    # All fields from get_resource_stats(), plus:
    "session_details": [
        {
            "index": int,        # Session index in pool
            "valid": bool,       # Actually validated
            "marked_valid": bool # session.is_valid flag
        },
        # ... one per session
    ],
    "healthy_sessions": int,  # Count of actually valid sessions
    "warning": str           # Optional leak warning
}
```

**Code Reference:** [TikTokApi/tiktok.py:980-1013]()

### Monitoring Usage Example

```mermaid
graph LR
    STATS["Quick Stats<br/>get_resource_stats()"]
    HEALTH["Full Health Check<br/>health_check()"]
    DECISION{"Need active<br/>validation?"}
    
    DECISION -->|No| STATS
    DECISION -->|Yes| HEALTH
    
    STATS -.->|"Fast, synchronous<br/>No I/O"| USE1["Periodic logging"]
    HEALTH -.->|"Async, validates pages<br/>I/O intensive"| USE2["Pre-request checks<br/>Debugging sessions"]
```

**Sources:** [TikTokApi/tiktok.py:957-1013]()

---

## Session Recovery and Cleanup

### Automatic Recovery Mechanism

When `enable_session_recovery=True` (default), the `_get_valid_session_index()` method automatically triggers recovery if no valid sessions are found.

**Recovery Flow:**

```mermaid
stateDiagram-v2
    [*] --> GetValidSession: Request for session
    
    GetValidSession --> CheckRequested: session_index specified?
    CheckRequested --> ValidateSpecific: Yes
    CheckRequested --> FindAny: No
    
    ValidateSpecific --> CheckValid: _is_session_valid(i)
    CheckValid --> ReturnSession: Valid
    CheckValid --> AttemptRecovery: Invalid
    
    FindAny --> IterateSessions: Loop all sessions
    IterateSessions --> FoundValid: Valid session found
    IterateSessions --> AttemptRecovery: No valid sessions
    
    FoundValid --> ReturnSession
    
    state AttemptRecovery {
        [*] --> CheckEnabled: Recovery enabled?
        CheckEnabled --> RecoverSessions: Yes (attempts < 3)
        CheckEnabled --> RaiseError: No / Max attempts
        
        RecoverSessions --> CleanupDead: _recover_sessions()
        CleanupDead --> RemoveInvalid: Filter invalid sessions
        RemoveInvalid --> [*]
    }
    
    AttemptRecovery --> GetValidSession: Retry
    ReturnSession --> [*]
    RaiseError --> [*]: Exception raised
```

**Code Reference:** [TikTokApi/tiktok.py:239-288]()

### Auto-Cleanup of Dead Sessions

The `_auto_cleanup_dead_sessions` flag controls whether invalid sessions are immediately removed from the pool when marked invalid.

**Cleanup Behavior:**

| Flag Value | Behavior | Use Case |
|------------|----------|----------|
| `True` (default) | Invalid sessions immediately removed from `sessions` list | Production: Prevents memory leaks from accumulating dead sessions |
| `False` | Invalid sessions remain in list with `is_valid=False` | Debugging: Inspect dead sessions, manual cleanup |

**Code Reference:** [TikTokApi/tiktok.py:228-237]()

**Sources:** [TikTokApi/tiktok.py:89](), [TikTokApi/tiktok.py:206-237](), [TikTokApi/tiktok.py:239-288](), [TikTokApi/tiktok.py:290-310]()

---

## Complete Configuration Reference

### create_sessions Parameters

All parameters available in the `create_sessions()` method:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_sessions` | `int` | `5` | Number of sessions to create |
| `headless` | `bool` | `True` | Run browser in headless mode |
| `ms_tokens` | `list[str] \| None` | `None` | Pre-obtained msTokens for authentication |
| `proxies` | `list[dict \| ProxySettings] \| None` | `None` | **DEPRECATED** - Use `proxy_provider` instead |
| `proxy_provider` | `ProxyProvider \| None` | `None` | Smart proxy rotation provider |
| `proxy_algorithm` | `Algorithm \| None` | `None` | Proxy selection algorithm (RoundRobin, Random, etc.) |
| `sleep_after` | `int` | `1` | Seconds to wait for msToken generation |
| `starting_url` | `str` | `"https://www.tiktok.com"` | Initial URL for sessions |
| `context_options` | `dict[str, Any]` | `{}` | Additional Playwright context options |
| `override_browser_args` | `list[str] \| None` | `None` | Browser launch arguments override |
| `cookies` | `list[dict[str, Any]] \| None` | `None` | Cookies to inject into sessions |
| `suppress_resource_load_types` | `list[str] \| None` | `None` | Resource types to block (stylesheet, image, etc.) |
| `browser` | `str` | `"chromium"` | Browser type: chromium, firefox, webkit |
| `executable_path` | `str \| None` | `None` | Path to browser executable |
| `page_factory` | `Callable \| None` | `None` | Custom page initialization function |
| `browser_context_factory` | `Callable \| None` | `None` | Custom browser context creation function |
| `timeout` | `int` | `30000` | Navigation timeout in milliseconds |
| `enable_session_recovery` | `bool` | `True` | Enable automatic session recovery |
| `allow_partial_sessions` | `bool` | `False` | Allow partial session creation success |
| `min_sessions` | `int \| None` | `None` | Minimum sessions when partial allowed |

**Sources:** [TikTokApi/tiktok.py:429-453]()

---

## Summary

This page documented the advanced customization capabilities of TikTokApi:

1. **`page_factory`** enables custom page initialization logic while using standard browser contexts
2. **`browser_context_factory`** provides complete control over browser and context creation
3. **Resource monitoring** via `get_resource_stats()` and `health_check()` enables production monitoring
4. **Session recovery** and **auto-cleanup** configurations control lifecycle management
5. **Partial session creation** allows graceful degradation when some sessions fail

For examples of custom launchers including login flows and CAPTCHA solving, refer to the test implementation at `tests/test_custom_launchers.py` as mentioned in the docstring.

**Sources:** [TikTokApi/tiktok.py:478-502](), [TikTokApi/tiktok.py:429-610](), [TikTokApi/tiktok.py:957-1013]()

---

# Page: Development & Contribution

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package-test.yml](.github/workflows/package-test.yml)
- [.sphinx/conf.py](.sphinx/conf.py)
- [CITATION.cff](CITATION.cff)
- [requirements.txt](requirements.txt)

</details>



This guide provides technical information for developers who want to contribute to the TikTok-Api project. It covers the development environment setup, contribution workflow, and an overview of the project's quality assurance infrastructure.

The following subsections provide detailed information on specific aspects of the development process:
- **5.1 Testing Framework** - Test suite structure, pytest configuration, and running tests
- **5.2 CI/CD Pipeline** - GitHub Actions workflow and automated testing
- **5.3 Documentation System** - Sphinx configuration and documentation generation
- **5.4 Issue Templates & Contributing Guidelines** - Bug reporting and feature request procedures

## Development Environment Setup

### Prerequisites

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | ≥3.9 | Core runtime |
| Git | Any | Version control |
| Playwright | ≥1.36.0 | Browser automation |

### Local Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/davidteather/TikTok-Api.git
cd TikTok-Api
pip install -r requirements.txt
pip install pytest pytest-asyncio
python -m playwright install
```

### Dependency Matrix

The project's runtime dependencies are constrained in `requirements.txt`:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `requests` | >=2.31.0,<3.0 | Synchronous HTTP requests |
| `playwright` | >=1.36.0,<2.0 | Browser automation for TikTok interaction |
| `httpx` | >=0.27.0,<1.0 | Asynchronous HTTP client |
| `proxyproviders` | >=0.2.1,<0.3.0 | Proxy configuration and rotation |

Additional development dependencies include `pytest` and `pytest-asyncio` for test execution.

Sources: [requirements.txt:1-4]()

## Repository Structure

### Directory Organization

The TikTok-Api repository follows a standard Python package layout:

```mermaid
graph TB
    Root["TikTok-Api/"] --> SrcDir["TikTokApi/"]
    Root --> TestDir["tests/"]
    Root --> DocsDir[".sphinx/"]
    Root --> GithubDir[".github/"]
    Root --> ConfigFiles["Configuration Files"]
    
    SrcDir --> CoreModule["tiktok.py<br/>(TikTokApi class)"]
    SrcDir --> ApiEntities["api/ directory"]
    
    ApiEntities --> UserPy["user.py<br/>(User class)"]
    ApiEntities --> VideoPy["video.py<br/>(Video class)"]
    ApiEntities --> SoundPy["sound.py<br/>(Sound class)"]
    ApiEntities --> HashtagPy["hashtag.py<br/>(Hashtag class)"]
    ApiEntities --> CommentPy["comment.py<br/>(Comment class)"]
    ApiEntities --> TrendingPy["trending.py<br/>(Trending class)"]
    ApiEntities --> SearchPy["search.py<br/>(Search class)"]
    ApiEntities --> PlaylistPy["playlist.py<br/>(Playlist class)"]
    
    TestDir --> UnitTests["test_user.py<br/>test_video.py<br/>etc."]
    TestDir --> IntegrationTests["test_integration.py"]
    
    DocsDir --> SphinxConf["conf.py"]
    
    GithubDir --> Workflows["workflows/"]
    Workflows --> PackageTest["package-test.yml"]
    
    ConfigFiles --> Requirements["requirements.txt"]
    ConfigFiles --> Citation["CITATION.cff"]
```

Sources: [requirements.txt:1-4](), [.github/workflows/package-test.yml:1-40](), [.sphinx/conf.py:1-46](), [CITATION.cff:1-10]()

### Development Infrastructure Components

The development and quality assurance infrastructure consists of four main systems:

| System | Key Files | Purpose |
|--------|-----------|---------|
| Testing Framework | `tests/test_*.py`, `pytest.ini` | Validates functionality via unit and integration tests |
| CI/CD Pipeline | `.github/workflows/package-test.yml` | Automates testing on push and pull requests |
| Documentation | `.sphinx/conf.py`, Sphinx source files | Generates API documentation |
| Project Metadata | `CITATION.cff`, `setup.py` | Academic attribution and package distribution |

These systems ensure code quality, enable proper attribution, and provide user guidance. See sections 5.1-5.4 for detailed documentation of each system.

## Contribution Workflow

### Fork and Clone Process

1. Fork the repository at `https://github.com/davidteather/TikTok-Api`
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/TikTok-Api.git`
3. Install dependencies as described in **Development Environment Setup**
4. Create a feature branch: `git checkout -b feature/your-feature-name`

### Development Cycle

#### Contribution Process Flow

```mermaid
graph TB
    Fork["Fork Repository<br/>on GitHub"] --> Clone["Clone Fork Locally<br/>git clone"]
    Clone --> Branch["Create Feature Branch<br/>git checkout -b feature/name"]
    Branch --> Code["Make Code Changes"]
    Code --> LocalTest["Run Local Tests<br/>pytest tests"]
    
    LocalTest --> TestPass{Tests Pass?}
    TestPass -->|No| Fix["Fix Issues"]
    Fix --> Code
    
    TestPass -->|Yes| Commit["Commit Changes<br/>git commit"]
    Commit --> Push["Push to Fork<br/>git push origin feature/name"]
    Push --> PR["Create Pull Request<br/>to main repository"]
    
    PR --> CITrigger["GitHub Actions Triggers<br/>package-test.yml"]
    CITrigger --> CIRun["Run Test Matrix<br/>macOS + Python 3.9, 3.11"]
    
    CIRun --> CIPass{CI Tests Pass?}
    CIPass -->|No| FixCI["Address CI Failures"]
    FixCI --> Code
    
    CIPass -->|Yes| Review["Code Review"]
    Review --> Merge["Merge to Main"]
```

Sources: [.github/workflows/package-test.yml:1-40]()

### Pre-Commit Validation

Before pushing changes, verify they pass tests locally:

```bash
# Run all tests
pytest tests

# Run specific test file
pytest tests/test_user.py

# Run with verbose output
pytest tests -v
```

Test execution requires `pytest` and `pytest-asyncio`. See section 5.1 for detailed testing documentation.

## Quality Assurance Infrastructure

### Automated Testing via GitHub Actions

The project uses GitHub Actions for automated testing on every push and pull request. The workflow is defined in `.github/workflows/package-test.yml`.

#### CI/CD Pipeline Execution Flow

```mermaid
graph TB
    Trigger["Push to main/PR"] --> Workflow["package-test.yml<br/>Workflow Start"]
    Workflow --> JobDef["Job: Unit-Tests<br/>timeout: 30 minutes"]
    
    JobDef --> Matrix["Test Matrix Strategy<br/>fail-fast: false"]
    Matrix --> OS["os: macos-latest"]
    Matrix --> Python["python-version:<br/>['3.9', '3.11']"]
    
    JobDef --> Steps["Execution Steps"]
    Steps --> S1["actions/checkout@v2<br/>Clone repository"]
    Steps --> S2["microsoft/playwright-github-action@v1<br/>Playwright environment setup"]
    Steps --> S3["actions/setup-python@v2<br/>Install Python version"]
    Steps --> S4["Install Dependencies<br/>pip install -r requirements.txt<br/>pytest pytest-asyncio"]
    Steps --> S5["python -m playwright install<br/>Install browser binaries"]
    Steps --> S6["pytest tests<br/>Execute test suite<br/>with ms_token secret"]
    
    S6 --> Result{All Tests Pass?}
    Result -->|Yes| Success["CI Success<br/>Ready for merge"]
    Result -->|No| Failure["CI Failure<br/>Requires fixes"]
```

The workflow executes across a matrix of environments (macOS with Python 3.9 and 3.11) and requires the `ms_token` secret for authenticated testing.

Sources: [.github/workflows/package-test.yml:1-40]()

### Documentation Generation

Documentation is generated using Sphinx with the following configuration:

| Configuration | Value | File Reference |
|--------------|-------|----------------|
| Project Name | `TikTokAPI` | [.sphinx/conf.py:16]() |
| Version | `v7.2.1` | [.sphinx/conf.py:19]() |
| Theme | `sphinx_rtd_theme` | [.sphinx/conf.py:42]() |
| Extensions | `autodoc`, `napoleon`, `myst_parser` | [.sphinx/conf.py:24-31]() |

The documentation system uses:
- **sphinx.ext.autodoc** - Auto-generate API documentation from docstrings
- **sphinx.ext.napoleon** - Parse Google-style docstrings
- **myst_parser** - Support Markdown source files alongside RST

Sources: [.sphinx/conf.py:1-46]()

### Academic Attribution

The project includes citation metadata in `CITATION.cff` for academic attribution:

| Field | Value |
|-------|-------|
| Author | David Teather (ORCID: 0000-0002-9467-4676) |
| Project | TikTokAPI |
| Version | 7.2.1 |
| URL | https://github.com/davidteather/tiktok-api |

Sources: [CITATION.cff:1-10]()

## Best Practices for Contributors

### Code Quality Standards

When contributing code, ensure:

1. **Type Consistency** - Maintain existing type patterns (async/await, ClassVar usage)
2. **Docstring Format** - Use Google-style docstrings for Sphinx autodoc compatibility
3. **Error Handling** - Use appropriate exceptions from the `TikTokException` hierarchy
4. **Test Coverage** - Add tests for new functionality in the appropriate `tests/test_*.py` file

### Documentation Requirements

All code contributions should include:

1. **Inline Comments** - For complex logic or non-obvious implementations
2. **Method Docstrings** - Following Google style format with Args, Returns, Raises sections
3. **Example Updates** - If modifying API behavior, update README.md examples
4. **Wiki Updates** - For new features, update relevant wiki sections

### Testing Requirements

Before submitting a pull request:

1. Run local tests: `pytest tests`
2. Verify tests pass on your Python version
3. Add new tests for new functionality
4. Ensure test coverage for edge cases

See section 5.1 for detailed testing framework documentation.

## Summary

This guide provides an overview of the development process for the TikTok-Api project. For more detailed information, refer to the specific wiki pages:

- [Testing Framework](#5.1) - Details on testing structure and practices
- [Documentation System](#5.2) - Guidelines for maintaining documentation
- [Contributing Guidelines](#5.3) - Comprehensive contribution guidelines

Following these guidelines will help ensure your contributions are successfully integrated into the project.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package-test.yml](.github/workflows/package-test.yml)
- [requirements.txt](requirements.txt)
- [tests/test_hashtag.py](tests/test_hashtag.py)
- [tests/test_integration.py](tests/test_integration.py)
- [tests/test_search.py](tests/test_search.py)
- [tests/test_sound.py](tests/test_sound.py)
- [tests/test_trending.py](tests/test_trending.py)
- [tests/test_user.py](tests/test_user.py)

</details>



The TikTok-Api project uses pytest with pytest-asyncio for asynchronous testing. Tests validate API functionality by making real requests to TikTok.com through Playwright browser sessions. This document covers test suite structure, execution patterns, environment configuration, and CI/CD integration.

## Framework Architecture

The test suite uses `pytest` as the test runner with `pytest-asyncio` plugin to support asynchronous test functions. Tests are organized by API entity, with each test file focusing on specific components of the TikTokApi class.

**Test Suite Organization**

```mermaid
graph TB
    subgraph "Test Discovery"
        pytest["pytest\n(test runner)"]
        asyncio["pytest-asyncio\n(async support)"]
    end
    
    subgraph "tests/ Directory"
        test_user["test_user.py\ntest_user_info()\ntest_user_videos()\ntest_user_likes()\ntest_user_playlists()"]
        test_trending["test_trending.py\ntest_trending()"]
        test_hashtag["test_hashtag.py\ntest_hashtag_videos()\ntest_hashtag_info()\ntest_non_latin1()"]
        test_sound["test_sound.py\ntest_sound_videos()\ntest_sound_info()"]
        test_search["test_search.py\ntest_users_single_page()"]
        test_integration["test_integration.py\ntest_hashtag_videos()"]
    end
    
    subgraph "TikTokApi Module"
        TikTokApi_class["TikTokApi"]
        User_class["User"]
        Video_class["Video"]
        Hashtag_class["Hashtag"]
        Sound_class["Sound"]
        Trending_class["Trending"]
        Search_class["Search"]
    end
    
    pytest --> test_user
    pytest --> test_trending
    pytest --> test_hashtag
    pytest --> test_sound
    pytest --> test_search
    pytest --> test_integration
    
    test_user --> TikTokApi_class
    test_user --> User_class
    test_trending --> TikTokApi_class
    test_trending --> Trending_class
    test_hashtag --> TikTokApi_class
    test_hashtag --> Hashtag_class
    test_sound --> TikTokApi_class
    test_sound --> Sound_class
    test_search --> TikTokApi_class
    test_search --> Search_class
    test_integration --> User_class
    test_integration --> Video_class
    test_integration --> Hashtag_class
    test_integration --> Sound_class
```

Sources: [tests/test_user.py:1-93](), [tests/test_trending.py:1-25](), [tests/test_hashtag.py:1-82](), [tests/test_sound.py:1-45](), [tests/test_search.py:1-46](), [tests/test_integration.py:1-40]()

## Test File Organization

Each test file validates a specific API entity class and its methods:

| Test File | Test Functions | API Methods Tested | Line References |
|-----------|----------------|-------------------|-----------------|
| `test_user.py` | `test_user_info()`<br>`test_user_videos()`<br>`test_user_likes()`<br>`test_user_playlists()` | `TikTokApi.user()`<br>`User.info()`<br>`User.videos()`<br>`User.liked()`<br>`User.playlists()` | [tests/test_user.py:14-30]()<br>[tests/test_user.py:33-49]()<br>[tests/test_user.py:53-72]()<br>[tests/test_user.py:76-92]() |
| `test_trending.py` | `test_trending()` | `TikTokApi.trending.videos()` | [tests/test_trending.py:10-24]() |
| `test_hashtag.py` | `test_hashtag_videos()`<br>`test_hashtag_videos_multi_page()`<br>`test_hashtag_info()`<br>`test_non_latin1()` | `TikTokApi.hashtag()`<br>`Hashtag.videos()`<br>`Hashtag.info()` | [tests/test_hashtag.py:11-26]()<br>[tests/test_hashtag.py:30-45]()<br>[tests/test_hashtag.py:49-63]()<br>[tests/test_hashtag.py:67-81]() |
| `test_sound.py` | `test_sound_videos()`<br>`test_sound_info()` | `TikTokApi.sound()`<br>`Sound.videos()`<br>`Sound.info()` | [tests/test_sound.py:11-26]()<br>[tests/test_sound.py:30-44]() |
| `test_search.py` | `test_users_single_page()`<br>`test_users_multi_page()` (skipped) | `TikTokApi.search.users()` | [tests/test_search.py:10-24]()<br>[tests/test_search.py:28-45]() |
| `test_integration.py` | `test_hashtag_videos()` | Cross-entity validation:<br>`Video.hashtags`<br>`Video.sound`<br>`Video.author` | [tests/test_integration.py:10-39]() |

Sources: [tests/test_user.py:1-93](), [tests/test_trending.py:1-25](), [tests/test_hashtag.py:1-82](), [tests/test_sound.py:1-45](), [tests/test_search.py:1-46](), [tests/test_integration.py:1-40]()

## Standard Test Pattern

All test functions follow a consistent structure that leverages pytest-asyncio and the TikTokApi context manager:

**Test Function Lifecycle**

```mermaid
sequenceDiagram
    participant pytest as "pytest Runner"
    participant test_func as "@pytest.mark.asyncio<br/>async def test_*()"
    participant api as "TikTokApi()"
    participant sessions as "create_sessions()"
    participant entity as "User/Video/Hashtag/etc"
    
    pytest->>test_func: "Execute test"
    test_func->>api: "api = TikTokApi()"
    test_func->>api: "async with api:"
    api->>api: "__aenter__()"
    test_func->>sessions: "await api.create_sessions(<br/>ms_tokens=[ms_token],<br/>num_sessions=1,<br/>sleep_after=3,<br/>browser='chromium',<br/>headless=True)"
    sessions-->>test_func: "Sessions ready"
    test_func->>entity: "user = api.user(username='charlidamelio')"
    entity-->>test_func: "User object"
    test_func->>entity: "await user.info()"
    entity-->>test_func: "Data populated"
    test_func->>test_func: "assert user.username == 'charlidamelio'"
    test_func->>api: "Exit async with block"
    api->>api: "__aexit__()"
    api->>sessions: "Close sessions"
```

**Code Structure Template**

Every test follows this pattern from [tests/test_user.py:14-29]():

1. `@pytest.mark.asyncio` decorator enables async test execution
2. `api = TikTokApi()` instantiates the main API class
3. `async with api:` enters context manager for automatic cleanup
4. `await api.create_sessions(ms_tokens=[ms_token], num_sessions=1, ...)` initializes Playwright browser sessions
5. Call entity methods (`api.user()`, `user.info()`, `user.videos()`, etc.)
6. Assert expected results
7. Automatic cleanup on context exit

Sources: [tests/test_user.py:14-29](), [tests/test_trending.py:10-24](), [tests/test_hashtag.py:11-26]()

## Environment Variables and Configuration

Tests rely on three environment variables for configuration:

| Variable | Default | Purpose | Code Reference |
|----------|---------|---------|----------------|
| `ms_token` | `None` | TikTok authentication token extracted from browser cookies | [tests/test_user.py:9]() |
| `headless` | `"True"` | Run browsers in headless mode (`"True"`) or visible mode (`"False"`) | [tests/test_user.py:10]() |
| `TIKTOK_BROWSER` | `"chromium"` | Browser engine to use: `"chromium"`, `"firefox"`, or `"webkit"` | [tests/test_user.py:21]() |

**Environment Variable Flow**

```mermaid
graph LR
    subgraph "Environment Sources"
        local["Local Shell<br/>export ms_token=..."]
        ci["GitHub Actions<br/>secrets.ms_token"]
    end
    
    subgraph "Test Runtime"
        env_ms_token["os.environ.get('ms_token', None)"]
        env_headless["os.environ.get('headless', 'True')"]
        env_browser["os.getenv('TIKTOK_BROWSER', 'chromium')"]
    end
    
    subgraph "Session Creation"
        create_sessions["api.create_sessions(<br/>ms_tokens=[ms_token],<br/>browser=browser,<br/>headless=headless)"]
    end
    
    local --> env_ms_token
    ci --> env_ms_token
    local --> env_headless
    local --> env_browser
    
    env_ms_token --> create_sessions
    env_headless --> create_sessions
    env_browser --> create_sessions
```

The `ms_token` is critical for authentication. In local development, it must be manually set. In CI/CD, it's provided via GitHub Secrets ([.github/workflows/package-test.yml:38]()).

Sources: [tests/test_user.py:9-10](), [tests/test_user.py:21-22](), [.github/workflows/package-test.yml:37-39]()

## Common Test Patterns

### Testing Asynchronous Generators

Entity methods like `User.videos()`, `Hashtag.videos()`, and `Trending.videos()` return async generators. Tests iterate with `async for` and count results:

```python
# From test_trending.py
count = 0
async for video in api.trending.videos(count=100):
    count += 1
assert count >= 100
```

This pattern appears in [tests/test_trending.py:20-24](), [tests/test_user.py:45-49](), [tests/test_hashtag.py:22-26]().

### Testing `info()` Methods

Entity `info()` methods populate object attributes by fetching metadata. Tests call `info()` then assert attribute values:

```python
# From test_user.py
user = api.user(username=username)
await user.info()
assert user.username == username
assert user.user_id == user_id
assert user.sec_uid == sec_uid
```

This pattern validates data retrieval and parsing ([tests/test_user.py:24-29](), [tests/test_hashtag.py:59-63](), [tests/test_sound.py:40-44]()).

### Testing Cross-Entity Relationships

Integration tests validate that entity objects contain correct nested entities. The `test_hashtag_videos()` integration test verifies:

- Videos contain hashtag objects matching the search query
- Videos have populated `sound` objects with IDs
- Videos have populated `author` objects with `user_id` and `sec_uid`

From [tests/test_integration.py:21-38]():

```python
async for video in api.hashtag(name=tag_name).videos(count=1):
    # Verify hashtag relationship
    tag_included = False
    for tag in video.hashtags:
        if tag.name == tag_name:
            tag_included = True
    assert tag_included
    
    # Verify sound relationship
    assert video.sound is not None
    assert video.sound.id is not None
    
    # Verify author relationship
    assert video.author is not None
    assert video.author.user_id is not None
    assert video.author.sec_uid is not None
```

### Testing with Non-Latin Characters

Tests include Unicode handling validation. The `test_non_latin1()` function verifies Cyrillic hashtag names work correctly:

```python
# From test_hashtag.py
tag = api.hashtag(name="селфи")
await tag.info()
assert tag.name == "селфи"
assert tag.id == "4385126"
```

This ensures URL encoding and response parsing handle non-ASCII characters ([tests/test_hashtag.py:67-81]()).

Sources: [tests/test_trending.py:20-24](), [tests/test_user.py:24-29](), [tests/test_user.py:45-49](), [tests/test_integration.py:21-38](), [tests/test_hashtag.py:67-81]()

## Running Tests Locally

### Prerequisites

- Python 3.9 or later
- Valid `ms_token` from TikTok browser cookies (see page [4.1]() for extraction)

### Installation Steps

Install core dependencies from [requirements.txt:1-4]():

```bash
pip install -r requirements.txt
```

This installs:
- `requests>=2.31.0,<3.0`
- `playwright>=1.36.0,<2.0`
- `httpx>=0.27.0,<1.0`
- `proxyproviders>=0.2.1,<0.3.0`

Install test dependencies:

```bash
pip install pytest pytest-asyncio
```

Install Playwright browsers:

```bash
python -m playwright install
```

This downloads Chromium, Firefox, and WebKit browser binaries required for Playwright automation.

### Environment Configuration

Set required environment variables:

```bash
# Required: TikTok authentication token
export ms_token="your_ms_token_here"

# Optional: Run with visible browser (default: True/headless)
export headless="False"

# Optional: Select browser engine (default: chromium)
export TIKTOK_BROWSER="firefox"  # or "webkit"
```

### Execution Commands

```bash
# Run all tests in tests/ directory
pytest tests

# Run specific test file
pytest tests/test_user.py

# Run specific test function
pytest tests/test_user.py::test_user_info

# Run with verbose output
pytest tests -v

# Run with captured output displayed
pytest tests -s
```

Sources: [requirements.txt:1-4](), [.github/workflows/package-test.yml:29-34](), [tests/test_user.py:9-10]()

## CI/CD Pipeline

### GitHub Actions Workflow

The workflow file [.github/workflows/package-test.yml:1-40]() defines automated testing triggered by:

- Pushes to `main` branch
- Pull requests targeting `main`, `nightly`, or `releases/*` branches

**Workflow Execution Flow**

```mermaid
graph TB
    subgraph "Trigger Events"
        push["git push to main"]
        pr["Pull Request<br/>(main/nightly/releases/*)"]
    end
    
    subgraph "Job: Unit-Tests"
        strategy["Strategy Matrix<br/>os: macos-latest<br/>python-version: [3.9, 3.11]<br/>timeout: 30 minutes"]
        
        step1["actions/checkout@v2<br/>Clone repository"]
        step2["microsoft/playwright-github-action@v1<br/>Setup Playwright dependencies"]
        step3["actions/setup-python@v2<br/>Install Python ${{matrix.python-version}}"]
        step4["Setup dependencies<br/>pip install -r requirements.txt<br/>pip install pytest pytest-asyncio<br/>python -m playwright install"]
        step5["Run Tests<br/>pytest tests<br/>env: ms_token=${{secrets.ms_token}}"]
    end
    
    push --> strategy
    pr --> strategy
    strategy --> step1
    step1 --> step2
    step2 --> step3
    step3 --> step4
    step4 --> step5
```

### Test Matrix Configuration

The workflow runs tests across a matrix defined in [.github/workflows/package-test.yml:14-20]():

| Matrix Dimension | Values | Purpose |
|------------------|--------|---------|
| `os` | `macos-latest` | Operating system for test execution |
| `python-version` | `["3.9", "3.11"]` | Python versions to test compatibility |

This creates 2 parallel jobs (macOS with Python 3.9 and macOS with Python 3.11).

### Secrets Management

The `ms_token` is injected as an environment variable from GitHub repository secrets ([.github/workflows/package-test.yml:37-39]()):

```yaml
- name: Run Tests
  env:
    ms_token: ${{ secrets.ms_token }}
  run: pytest tests
```

Repository maintainers configure this in Settings → Secrets → Actions → `ms_token`.

### Timeout Protection

The job has a 30-minute timeout ([.github/workflows/package-test.yml:14]()) to prevent hung browser sessions from consuming CI resources indefinitely.

Sources: [.github/workflows/package-test.yml:1-40]()

## Guidelines for Writing New Tests

### Test File Placement

- Add tests for existing entities to the corresponding `test_<entity>.py` file
- Create new test files for new API entity classes
- Place all test files in the `tests/` directory for automatic pytest discovery

### Required Imports and Configuration

Every test file should include:

```python
from TikTokApi import TikTokApi
import os
import pytest

ms_token = os.environ.get("ms_token", None)
headless = os.environ.get("headless", "True").lower() == "true"
```

This pattern appears in [tests/test_user.py:1-10](), [tests/test_trending.py:1-6](), [tests/test_sound.py:1-7]().

### Test Function Requirements

1. **Async decorator**: All test functions must use `@pytest.mark.asyncio` ([tests/test_user.py:13]())
2. **Function naming**: Follow `test_<entity>_<method>()` convention (e.g., `test_user_videos`, `test_sound_info`)
3. **Context manager**: Always use `async with api:` for automatic cleanup
4. **Session creation**: Call `create_sessions()` with standard parameters:
   - `ms_tokens=[ms_token]`
   - `num_sessions=1` (single session sufficient for most tests)
   - `sleep_after=3` (delay after session creation)
   - `browser=os.getenv("TIKTOK_BROWSER", "chromium")`
   - `headless=headless`

### Assertion Best Practices

- Use `>=` for count assertions to account for TikTok data variability: `assert count >= 30`
- Verify exact values for known test data (user IDs, sound IDs, etc.)
- Test cross-entity relationships in integration tests
- Include assertions for both data presence and correctness

### Example: Adding a New Test

```python
@pytest.mark.asyncio
async def test_video_info():
    api = TikTokApi()
    async with api:
        await api.create_sessions(
            ms_tokens=[ms_token],
            num_sessions=1,
            sleep_after=3,
            browser=os.getenv("TIKTOK_BROWSER", "chromium"),
            headless=headless,
        )
        video = api.video(id="7016547803243022337")
        await video.info()
        assert video.id == "7016547803243022337"
        assert video.author is not None
```

Sources: [tests/test_user.py:1-29](), [tests/test_sound.py:1-44]()

## Common Testing Patterns

### Testing Asynchronous Iterators

Many TikTokApi methods return asynchronous iterators that yield results. Test these by iterating through the results and counting them:

```python
count = 0
async for video in api.trending.videos(count=100):
    count += 1
assert count >= 100
```

Sources: [tests/test_trending.py:9-18]()

### Testing Object Properties

After retrieving objects, test that their properties have the expected values:

```python
await user.info()
assert user.username == username
assert user.user_id == user_id
assert user.sec_uid == sec_uid
```

Sources: [tests/test_user.py:19-23]()

### Testing with Different Browsers

Tests can run with different browsers by setting the `TIKTOK_BROWSER` environment variable, defaulting to "chromium":

```python
await api.create_sessions(ms_tokens=[ms_token], num_sessions=1, browser=os.getenv("TIKTOK_BROWSER", "chromium"))
```

Sources: [tests/test_user.py:17]()

### Headless vs. Non-Headless Testing

Tests can run in headless mode (no visible browser) or non-headless mode by setting the `headless` environment variable:

```python
headless = os.environ.get("headless", "True").lower() == "true"
await api.create_sessions(ms_tokens=[ms_token], num_sessions=1, headless=headless)
```

Sources: [tests/test_user.py:10](), [tests/test_user.py:17]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package-test.yml](.github/workflows/package-test.yml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for the TikTok-Api project. The pipeline is implemented using GitHub Actions and is responsible for automated testing across multiple Python versions and operating systems. This includes dependency installation, Playwright browser setup, and test execution with authenticated sessions.

For information about the actual test suite structure and organization, see [Testing Framework](#5.1). For details on documentation generation, see [Documentation System](#5.3).

---

## Workflow Overview

The TikTok-Api CI/CD pipeline is defined in a single GitHub Actions workflow file that executes unit and integration tests. The workflow is optimized for testing browser automation functionality across multiple Python versions.

### Workflow Structure

```mermaid
graph TB
    subgraph "GitHub Events"
        PUSH["Push to main"]
        PR["Pull Request<br/>main/nightly/releases/*"]
    end
    
    subgraph "Workflow: TikTokApi CI"
        JOB["Job: Unit-Tests<br/>timeout: 30 minutes"]
    end
    
    subgraph "Test Matrix Expansion"
        MAC_39["Runner: macos-latest<br/>Python: 3.9"]
        MAC_311["Runner: macos-latest<br/>Python: 3.11"]
    end
    
    subgraph "Execution Steps"
        CHECKOUT["actions/checkout@v2<br/>Clone repository"]
        PW_ACTION["playwright-github-action@v1<br/>Prepare Playwright env"]
        PYTHON["setup-python@v2<br/>Install Python version"]
        DEPS["Install Dependencies<br/>pip install requirements"]
        PW_INSTALL["playwright install<br/>Download browsers"]
        TEST["pytest tests<br/>Execute test suite"]
    end
    
    PUSH --> JOB
    PR --> JOB
    
    JOB --> MAC_39
    JOB --> MAC_311
    
    MAC_39 --> CHECKOUT
    MAC_311 --> CHECKOUT
    
    CHECKOUT --> PW_ACTION
    PW_ACTION --> PYTHON
    PYTHON --> DEPS
    DEPS --> PW_INSTALL
    PW_INSTALL --> TEST
```

**Sources:** [.github/workflows/package-test.yml:1-40]()

---

## Trigger Configuration

The workflow is configured to execute on two types of GitHub events:

| Event Type | Branch Pattern | Purpose |
|------------|----------------|---------|
| `push` | `main` | Validate changes merged to main branch |
| `pull_request` | `main`, `nightly`, `releases/*` | Validate proposed changes before merge |

This configuration ensures that all code changes are tested before integration, and that the main branch maintains a passing test state at all times.

```yaml
on:
  push:
    branches:
      - main
  pull_request:
    branches:
      - main
      - nightly
      - "releases/*"
```

**Sources:** [.github/workflows/package-test.yml:2-10]()

---

## Test Matrix Strategy

The pipeline uses GitHub Actions matrix strategy to execute tests across multiple configurations simultaneously. The `fail-fast: false` setting ensures that all matrix combinations run to completion even if one fails, providing comprehensive test results.

### Matrix Configuration

| Matrix Dimension | Values | Rationale |
|------------------|--------|-----------|
| `os` | `macos-latest` | macOS provides stable Playwright browser execution |
| `python-version` | `"3.9"`, `"3.11"` | Tests compatibility with oldest and newest supported Python versions |

The matrix generates **2 parallel jobs** (1 OS × 2 Python versions).

```mermaid
graph LR
    subgraph "Matrix Definition"
        STRATEGY["strategy:<br/>fail-fast: false"]
        OS["os: macos-latest"]
        PY["python-version:<br/>3.9, 3.11"]
    end
    
    subgraph "Expanded Jobs"
        JOB1["Job 1<br/>macos-latest + Python 3.9"]
        JOB2["Job 2<br/>macos-latest + Python 3.11"]
    end
    
    STRATEGY --> JOB1
    STRATEGY --> JOB2
    OS --> JOB1
    OS --> JOB2
    PY --> JOB1
    PY --> JOB2
```

### Timeout Configuration

Each job has a 30-minute timeout limit ([.github/workflows/package-test.yml:14]()), which provides sufficient time for:
- Playwright browser downloads (~5 minutes)
- Test suite execution (~10-15 minutes)
- Network latency and retry mechanisms

**Sources:** [.github/workflows/package-test.yml:13-20]()

---

## Build Steps and Dependencies

The workflow executes a series of steps to prepare the test environment. Each step is idempotent and uses caching where available through GitHub Actions.

### Step Sequence

```mermaid
sequenceDiagram
    participant Runner as GitHub Runner
    participant Repo as Repository
    participant PyPI as PyPI Registry
    participant MS as Microsoft CDN
    
    Runner->>Repo: actions/checkout@v2
    Note over Runner: Clone repository at commit SHA
    
    Runner->>Runner: playwright-github-action@v1
    Note over Runner: Set environment variables<br/>for Playwright
    
    Runner->>Runner: setup-python@v2
    Note over Runner: Install Python from matrix version
    
    Runner->>PyPI: pip install --upgrade pip
    Runner->>PyPI: pip install -r requirements.txt
    Note over Runner: Install: requests, playwright,<br/>httpx, proxyproviders
    
    Runner->>PyPI: pip install pytest
    Runner->>PyPI: pip install pytest-asyncio
    
    Runner->>MS: python -m playwright install
    Note over MS: Download Chromium, Firefox,<br/>WebKit browser binaries
    MS-->>Runner: Browser binaries (~300MB)
```

### Dependency Installation

The workflow installs dependencies in this order:

1. **Core package manager upgrade:**
   ```bash
   python -m pip install --upgrade pip
   ```
   [.github/workflows/package-test.yml:30]()

2. **Project dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   [.github/workflows/package-test.yml:31]()
   
   This installs the four core dependencies:
   - `requests>=2.31.0,<3.0` - HTTP client for synchronous operations
   - `playwright>=1.36.0,<2.0` - Browser automation framework
   - `httpx>=0.27.0,<1.0` - Async HTTP client
   - `proxyproviders>=0.2.1,<0.3.0` - Proxy rotation utilities

3. **Testing frameworks:**
   ```bash
   pip install pytest
   pip install pytest-asyncio
   ```
   [.github/workflows/package-test.yml:32-33]()

**Sources:** [.github/workflows/package-test.yml:28-34](), [requirements.txt:1-4]()

---

## Playwright Installation

Playwright browser installation is a critical step that downloads browser binaries required for test execution. The workflow uses two mechanisms to prepare the Playwright environment:

### Step 1: Playwright GitHub Action

The `microsoft/playwright-github-action@v1` action ([.github/workflows/package-test.yml:23]()) prepares the environment by:
- Setting environment variables for browser binary paths
- Configuring system dependencies for browser execution
- Optimizing cache usage for browser downloads

### Step 2: Browser Binary Installation

The command `python -m playwright install` ([.github/workflows/package-test.yml:34]()) downloads browser binaries:

| Browser | Size (Approx.) | Purpose |
|---------|----------------|---------|
| Chromium | ~150MB | Primary browser for TikTok automation |
| Firefox | ~80MB | Fallback browser option |
| WebKit | ~70MB | Additional compatibility testing |

### Installation Flow

```mermaid
graph TB
    subgraph "Playwright Action"
        ENV["Set environment variables<br/>PLAYWRIGHT_BROWSERS_PATH"]
        CACHE["Check GitHub cache<br/>for browser binaries"]
    end
    
    subgraph "playwright install"
        CHECK["Check if browsers exist<br/>in PLAYWRIGHT_BROWSERS_PATH"]
        DOWNLOAD["Download missing browsers<br/>from Microsoft CDN"]
        EXTRACT["Extract and set permissions<br/>for browser executables"]
    end
    
    subgraph "Test Execution"
        LAUNCH["playwright.chromium.launch()<br/>in test suite"]
    end
    
    ENV --> CACHE
    CACHE --> CHECK
    CHECK --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> LAUNCH
```

The installation is cached by GitHub Actions, reducing subsequent workflow run times from ~5 minutes to ~30 seconds.

**Sources:** [.github/workflows/package-test.yml:23](), [.github/workflows/package-test.yml:34]()

---

## Test Execution

The final step in the workflow executes the test suite using pytest with the ms_token secret injected as an environment variable.

### Test Command

```bash
pytest tests
```

This command:
- Discovers all test files matching `test_*.py` in the `tests/` directory
- Executes tests in parallel where possible (pytest-xdist plugin if enabled)
- Uses pytest-asyncio to handle async test functions
- Generates test output in the GitHub Actions log

### Environment Variables

The workflow provides the `ms_token` secret to test execution:

```yaml
env:
  ms_token: ${{ secrets.ms_token }}
```

This environment variable is accessed by tests that create authenticated TikTok sessions. The token is required for:
- Creating valid `TikTokPlaywrightSession` instances
- Authenticating API requests to TikTok
- Avoiding rate limiting and bot detection

### Test Execution Flow

```mermaid
graph TB
    subgraph "pytest Initialization"
        DISCOVER["Test Discovery<br/>tests/test_*.py"]
        COLLECT["Test Collection<br/>pytest-asyncio decorators"]
    end
    
    subgraph "Test Execution"
        SETUP["Test Setup<br/>Create TikTokApi instance"]
        SESSION["create_sessions()<br/>using ms_token env var"]
        RUN["Execute Test Functions<br/>assert statements"]
        TEARDOWN["Teardown<br/>close_sessions()"]
    end
    
    subgraph "Result Reporting"
        PASS["PASSED tests<br/>green checkmark"]
        FAIL["FAILED tests<br/>red X with traceback"]
        SUMMARY["Test Summary<br/>X passed, Y failed"]
    end
    
    DISCOVER --> COLLECT
    COLLECT --> SETUP
    SETUP --> SESSION
    SESSION --> RUN
    RUN --> TEARDOWN
    
    TEARDOWN --> PASS
    TEARDOWN --> FAIL
    PASS --> SUMMARY
    FAIL --> SUMMARY
```

**Sources:** [.github/workflows/package-test.yml:36-39]()

---

## Secrets Management

The workflow uses GitHub Secrets to securely store and inject sensitive credentials required for test execution.

### Configured Secrets

| Secret Name | Purpose | Usage |
|-------------|---------|-------|
| `ms_token` | TikTok authentication token | Injected as `${{ secrets.ms_token }}` environment variable |

### Secret Injection

The secret is injected into the test execution environment using the `env:` key in the workflow step:

```yaml
- name: Run Tests
  env:
    ms_token: ${{ secrets.ms_token }}
  run: pytest tests
```

This makes the token available to test code via `os.environ['ms_token']`.

### Security Considerations

- Secrets are **not exposed** in pull requests from forked repositories
- Secret values are **masked** in GitHub Actions logs (displayed as `***`)
- Tests requiring authentication will **skip or fail** when running on forks without the secret

### Secret Acquisition

The `ms_token` value must be obtained manually by:
1. Opening a browser with DevTools
2. Navigating to `tiktok.com`
3. Inspecting cookies to find the `msToken` value
4. Adding the value to repository secrets at Settings → Secrets → Actions

**Sources:** [.github/workflows/package-test.yml:37-38]()

---

## Failure Handling and Debugging

The workflow provides comprehensive failure reporting through GitHub Actions' native interface.

### Failure Scenarios

| Scenario | Behavior | Exit Code |
|----------|----------|-----------|
| Dependency installation fails | Job fails immediately | Non-zero |
| Playwright install fails | Job fails before tests | Non-zero |
| One or more tests fail | Job fails with test report | Non-zero |
| Timeout (30 min) exceeded | Job cancelled by GitHub | N/A |
| Matrix job fails | Other matrix jobs continue (`fail-fast: false`) | N/A |

### Test Failure Output

When tests fail, pytest generates detailed output including:
- Failing test file and function name
- Line number of the assertion failure
- Expected vs. actual values
- Full stack trace
- Captured stdout/stderr logs

### Debugging Failed Workflows

To debug a failed workflow run:

1. **View job logs:** Click on the failed job in the Actions tab
2. **Expand step logs:** Click "Run Tests" to see pytest output
3. **Examine test failures:** Search for `FAILED` in the log
4. **Check Playwright errors:** Look for `playwright._impl._api_types.Error` exceptions
5. **Verify secret availability:** Check if `ms_token` was properly injected

### Common Failure Patterns

```mermaid
graph TB
    FAIL["Test Failure"]
    
    FAIL --> NET["Network Error:<br/>TimeoutError, ConnectError"]
    FAIL --> AUTH["Authentication Error:<br/>Invalid ms_token"]
    FAIL --> BLOCK["TikTok Blocking:<br/>CaptchaException"]
    FAIL --> SESSION["Session Error:<br/>PlaywrightError"]
    
    NET --> RETRY["Retry mechanism<br/>in make_request()"]
    AUTH --> SECRET["Check GitHub Secret<br/>ms_token value"]
    BLOCK --> PROXY["Consider proxy usage<br/>or rate limiting"]
    SESSION --> PW["Check Playwright<br/>installation and version"]
```

**Sources:** [.github/workflows/package-test.yml:14](), [.github/workflows/package-test.yml:16-18]()

---

## Workflow Optimization

The current workflow employs several optimization strategies to reduce execution time and resource usage:

### Parallelization

The matrix strategy executes **2 jobs concurrently**, reducing total wall-clock time by approximately 50% compared to sequential execution.

### Caching

GitHub Actions automatically caches:
- Python dependencies installed via `pip` (action cache)
- Playwright browser binaries (action cache)
- Git repository data between workflow runs

### Operating System Selection

The workflow uses `macos-latest` exclusively ([.github/workflows/package-test.yml:19]()). macOS runners provide:
- Stable Playwright browser execution with full GUI support
- Better performance for WebKit browser testing (native platform)
- Consistent test results compared to Linux headless environments

**Note:** While this ensures high-quality test execution, it limits cross-platform verification. Future enhancements may include a `ubuntu-latest` matrix entry for Linux validation.

**Sources:** [.github/workflows/package-test.yml:19-20]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sphinx/TikTokApi.api.rst](.sphinx/TikTokApi.api.rst)
- [.sphinx/TikTokApi.rst](.sphinx/TikTokApi.rst)
- [.sphinx/conf.py](.sphinx/conf.py)
- [.sphinx/index.rst](.sphinx/index.rst)
- [CITATION.cff](CITATION.cff)

</details>



This document describes the documentation infrastructure for the TikTok-Api project, explaining how documentation is maintained, generated, and published. For guidelines on contributing to the project, see [Contributing Guidelines](#5.3).

## Overview

The TikTok-Api project uses Sphinx as its documentation generator, with support for both reStructuredText (`.rst`) files and Markdown (`.md`) files. The documentation system automatically extracts API documentation from docstrings in the code and combines it with manually written guide content.

Sources: [.sphinx/conf.py:1-46]()

## Documentation Architecture

The documentation system consists of several interconnected components that translate source code documentation into user-facing documentation.

```mermaid
graph TD
    subgraph "Source Code Documentation"
        PythonCode["Python Source Code"] --> Docstrings["Google-style Docstrings"]
    end

    subgraph "Documentation Source Files"
        RSTFiles["RST Files (.rst)"]
        MDFiles["Markdown Files (.md)"]
        ReadmeFile["README.md"]
    end

    subgraph "Documentation Build System"
        SphinxConf["Sphinx Configuration"]
        Extensions["Sphinx Extensions"]
    end

    subgraph "Output Formats"
        HTMLDocs["HTML Documentation"]
        GithubPages["GitHub Pages Site"]
    end

    Docstrings --> Autodoc["sphinx.ext.autodoc"]
    RSTFiles --> SphinxBuild["Sphinx Build Process"]
    MDFiles --> MystParser["myst_parser Extension"]
    ReadmeFile --> MystParser
    
    Autodoc --> SphinxBuild
    MystParser --> SphinxBuild
    SphinxConf --> SphinxBuild
    Extensions --> SphinxBuild
    
    SphinxBuild --> HTMLDocs
    HTMLDocs --> GithubPages
```

Sources: [.sphinx/conf.py:24-31](), [.sphinx/conf.py:45-46]()

## Documentation Source Structure

The documentation source is organized in a hierarchical structure that maps to the Python modules and their functionality.

```mermaid
graph TD
    subgraph ".sphinx Directory"
        IndexRST["index.rst: Main Entry Point"]
        TikTokApiRST["TikTokApi.rst: Main Package"]
        TikTokApiApiRST["TikTokApi.api.rst: API Entities"]
        ConfPy["conf.py: Sphinx Configuration"]
        
        subgraph "API Entity Documentation"
            CommentRST["api/comment.rst"]
            UserRST["api/user.rst"]
            TrendingRST["api/trending.rst"]
            SearchRST["api/search.rst"]
            HashtagRST["api/hashtag.rst"]
            SoundRST["api/sound.rst"]
            VideoRST["api/video.rst"]
        end
    end
    
    IndexRST --> TikTokApiRST
    IndexRST --> TikTokApiApiRST
    TikTokApiApiRST --> CommentRST
    TikTokApiApiRST --> UserRST
    TikTokApiApiRST --> TrendingRST
    TikTokApiApiRST --> SearchRST
    TikTokApiApiRST --> HashtagRST
    TikTokApiApiRST --> SoundRST
    TikTokApiApiRST --> VideoRST
```

Sources: [.sphinx/index.rst:1-23](), [.sphinx/TikTokApi.rst:1-38](), [.sphinx/TikTokApi.api.rst:1-40]()

## Configuration

The Sphinx documentation system is configured through the `conf.py` file, which defines project metadata, extensions, and output options.

### Key Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `project` | "TikTokAPI" | Project name displayed in the documentation |
| `author` | "David Teather" | Author name displayed in the documentation |
| `release` | "v7.1.0" | Current version of the project |
| `html_theme` | "sphinx_rtd_theme" | ReadTheDocs theme for HTML output |
| `html_baseurl` | "https://davidteather.github.io/TikTok-Api/" | Base URL for generated documentation |
| `source_suffix` | {".rst": "restructuredtext", ".md": "markdown"} | File extensions and their processors |

Sources: [.sphinx/conf.py:16-19](), [.sphinx/conf.py:42-45]()

### Sphinx Extensions

The documentation system uses several Sphinx extensions to enhance functionality:

| Extension | Purpose |
|-----------|---------|
| `sphinx.ext.autodoc` | Automatically extracts documentation from docstrings |
| `sphinx.ext.viewcode` | Adds links to view the source code |
| `sphinx.ext.todo` | Supports TODO notes in documentation |
| `sphinx.ext.githubpages` | Support for publishing to GitHub Pages |
| `sphinx.ext.napoleon` | Supports Google-style docstrings |
| `myst_parser` | Adds support for Markdown files |

Sources: [.sphinx/conf.py:24-31]()

## Documentation Generation Process

The documentation is built through a series of transformations from source code and documentation files to the final HTML output.

```mermaid
sequenceDiagram
    participant SC as "Source Code (.py)"
    participant DS as "Docstrings"
    participant RF as "RST Files (.rst)"
    participant MF as "Markdown Files (.md)"
    participant SD as "Sphinx Build"
    participant HO as "HTML Output"
    participant GP as "GitHub Pages"
    
    SC->>DS: Contains
    RF->>SD: Processed by Sphinx
    MF->>SD: Processed by myst_parser
    DS->>SD: Extracted by autodoc
    SD->>HO: Generates
    HO->>GP: Published to
```

Sources: [.sphinx/conf.py:24-31](), [.sphinx/conf.py:42-45]()

## Writing Documentation

### Docstring Style

The project uses Google-style docstrings as indicated by the `napoleon_google_docstring = True` setting in the Sphinx configuration. This means docstrings should follow this format:

```python
def function(param1, param2):
    """Short description of function.
    
    Longer description of function.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ExceptionType: When and why this exception is raised
    """
    pass
```

Sources: [.sphinx/conf.py:36]()

### Documentation Directory Structure

The documentation source files are organized in the `.sphinx` directory with the following structure:

```
.sphinx/
├── conf.py                  # Sphinx configuration
├── index.rst                # Main index page
├── TikTokApi.rst            # Main API documentation
├── TikTokApi.api.rst        # API entity documentation
└── api/                     # Individual entity documentation
    ├── comment.rst
    ├── user.rst
    ├── trending.rst
    ├── search.rst
    ├── hashtag.rst
    ├── sound.rst
    └── video.rst
```

Sources: [.sphinx/index.rst:1-23](), [.sphinx/TikTokApi.rst:1-38](), [.sphinx/TikTokApi.api.rst:1-40]()

## API Documentation Organization

The API documentation is organized according to the structure of the code, with separate documentation for each main entity in the TikTok API.

```mermaid
classDiagram
    class TikTokApi {
        Main Entry Point
    }
    
    class APIEntities {
        Entity Wrappers
    }
    
    class User {
        user methods
    }
    
    class Video {
        video methods
    }
    
    class Comment {
        comment methods
    }
    
    class Sound {
        sound methods
    }
    
    class Hashtag {
        hashtag methods
    }
    
    class Search {
        search methods
    }
    
    class Trending {
        trending methods
    }
    
    TikTokApi --> APIEntities
    APIEntities --> User
    APIEntities --> Video
    APIEntities --> Comment
    APIEntities --> Sound
    APIEntities --> Hashtag
    APIEntities --> Search
    APIEntities --> Trending
```

Sources: [.sphinx/TikTokApi.api.rst:1-40]()

## Documentation Maintenance

To maintain and extend the documentation:

1. **Update docstrings**: Ensure all new code includes proper Google-style docstrings
2. **Add new `.rst` files**: When adding new modules or significant components
3. **Update existing `.rst` files**: When changing the structure or functionality of existing components
4. **Update `index.rst`**: When adding new top-level documentation sections
5. **Check cross-references**: Ensure links between documentation pages work correctly

## Building Documentation Locally

To build the documentation locally:

1. Install Sphinx and required extensions:
   ```
   pip install sphinx sphinx_rtd_theme myst-parser
   ```

2. Navigate to the `.sphinx` directory:
   ```
   cd .sphinx
   ```

3. Build the HTML documentation:
   ```
   sphinx-build -b html . _build/html
   ```

4. View the generated documentation by opening `_build/html/index.html` in a web browser

## Publishing Documentation

The documentation is published to GitHub Pages, as indicated by the `html_baseurl` setting in the Sphinx configuration. The published documentation is available at https://davidteather.github.io/TikTok-Api/.

Sources: [.sphinx/conf.py:43]()

## Citation Information

The project includes citation information in the `CITATION.cff` file, which follows the Citation File Format standard and provides metadata for citing the project in academic work.

Sources: [CITATION.cff:1-10]()

---

# Page: Issue Templates & Contributing Guidelines

# Issue Templates & Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/installation-help.md](.github/ISSUE_TEMPLATE/installation-help.md)
- [TikTokApi/api/__init__.py](TikTokApi/api/__init__.py)

</details>



This document outlines how to contribute to the TikTok-Api project through GitHub issue templates and code contributions. The project provides three structured issue templates to streamline bug reports, installation help requests, and feature requests. For information about the testing framework, see [Testing Framework](#5.1), CI/CD pipeline see [CI/CD Pipeline](#5.2), and documentation guidelines see [Documentation System](#5.3).

## Issue Template System Overview

The TikTok-Api project uses GitHub issue templates located in [.github/ISSUE_TEMPLATE/]() to standardize community contributions. Three templates are provided, each with specific labels and title formats:

| Template File | Label | Title Format | Purpose |
|---------------|-------|--------------|---------|
| `bug_report.md` | `bug` | `[BUG] - Your Error Here` | Report unexpected behavior or errors |
| `installation-help.md` | `installation_help` | `[INSTALLATION] - Your error here` | Get assistance with setup issues |
| `feature_request.md` | `feature_request` | `[FEATURE_REQUEST] - What you want here` | Propose new functionality |

**Issue Template to GitHub Integration**

```mermaid
flowchart TD
    A["User Creates Issue"] --> B{"Select Template Type"}
    B -->|"Bug"| C[".github/ISSUE_TEMPLATE/bug_report.md"]
    B -->|"Installation"| D[".github/ISSUE_TEMPLATE/installation-help.md"]
    B -->|"Feature"| E[".github/ISSUE_TEMPLATE/feature_request.md"]
    
    C --> F["GitHub Pre-fills Form"]
    D --> F
    E --> F
    
    F --> G["User Completes Template"]
    G --> H["Issue Created with Label"]
    
    C -.->|"Sets label=bug"| H
    D -.->|"Sets label=installation_help"| H
    E -.->|"Sets label=feature_request"| H
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-8](), [.github/ISSUE_TEMPLATE/installation-help.md:1-9](), [.github/ISSUE_TEMPLATE/feature_request.md:1-8]()

## Bug Report Template

The bug report template ([.github/ISSUE_TEMPLATE/bug_report.md]()) is the primary mechanism for reporting unexpected behavior. The template enforces structured reporting to facilitate debugging.

### Required Template Fields

The template ([.github/ISSUE_TEMPLATE/bug_report.md:11-50]()) includes the following sections:

| Section | Purpose | Required Information |
|---------|---------|---------------------|
| **Describe the bug** | Clear description of unexpected behavior | Concise summary of the issue |
| **The buggy code** | Minimal reproducible example | Smallest code sample that reproduces the issue |
| **Expected behavior** | What should happen instead | Description of correct behavior |
| **Error Trace** | Stack trace if exception thrown | Full error output |
| **Desktop** | Environment information | OS, TikTokApi version |

### Critical Requirement: Logging Level

The template **mandates** setting `logging_level=logging.INFO` before reporting ([.github/ISSUE_TEMPLATE/bug_report.md:22-27]()):

```python
import logging
TikTokApi(logging_level=logging.INFO)  # SETS LOGGING_LEVEL TO INFO
```

This enables diagnostic output that helps maintainers identify session failures, Playwright errors, and request/response details.

**Bug Reporting Workflow**

```mermaid
flowchart TD
    A["Encounter Unexpected Behavior"] --> B["Search Existing Issues"]
    B -->|"Found"| C["Comment on Existing Issue"]
    B -->|"Not Found"| D["Prepare Minimal Example"]
    
    D --> E["Add logging.INFO"]
    E --> F["Run Code & Capture Output"]
    F --> G["Select Bug Report Template"]
    
    G --> H["Fill: Describe the bug"]
    H --> I["Fill: The buggy code"]
    I --> J["Fill: Expected behavior"]
    J --> K["Fill: Error Trace"]
    K --> L["Fill: Desktop info"]
    
    L --> M["Submit Issue with label=bug"]
```

### Version Check Requirement

The template requires users to verify they are using the latest version ([.github/ISSUE_TEMPLATE/bug_report.md:46]()): "if out of date upgrade before posting an issue". This prevents duplicate reports for already-fixed issues.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-51]()

## Feature Request Template

The feature request template ([.github/ISSUE_TEMPLATE/feature_request.md]()) enables users to propose new functionality for the TikTok-Api library.

### Template Structure

The template ([.github/ISSUE_TEMPLATE/feature_request.md:10-20]()) follows a problem-solution format:

| Section | Purpose | Guidelines |
|---------|---------|-----------|
| **Is your feature request related to a problem?** | Establish motivation | Describe the pain point, e.g., "I'm always frustrated when [...]" |
| **Describe the solution you'd like** | Propose implementation | Clear description of desired behavior |
| **Describe alternatives you've considered** | Show due diligence | Alternative approaches or workarounds |
| **Additional context** | Supporting information | Screenshots, examples, or use cases |

### Effective Feature Requests

Well-formed feature requests should:
- Address a concrete use case applicable to the broader user base
- Consider implementation feasibility within the Playwright-based architecture
- Not duplicate existing functionality in the API entity classes (`User`, `Video`, `Hashtag`, etc.)
- Align with TikTok's public API capabilities

**Feature Request Decision Flow**

```mermaid
flowchart TD
    A["Identify Need for New Functionality"] --> B["Check Existing API Entity Classes"]
    B -->|"User, Video, Hashtag, Sound, etc."| C{"Already Supported?"}
    
    C -->|"Yes"| D["Use Existing API"]
    C -->|"No"| E["Search GitHub Issues"]
    
    E -->|"Duplicate Found"| F["Comment on Existing Issue"]
    E -->|"Novel Request"| G["Create Feature Request Issue"]
    
    G --> H["Fill: Problem Description"]
    H --> I["Fill: Proposed Solution"]
    I --> J["Fill: Alternatives Considered"]
    J --> K["Fill: Additional Context"]
    
    K --> L["Submit Issue with label=feature_request"]
    L --> M["Community Discussion"]
    M --> N["Maintainer Evaluation"]
    N -->|"Accepted"| O["Implementation or PR Welcome"]
    N -->|"Declined"| P["Issue Closed with Explanation"]
```

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:1-21]()

## Installation Help Template

The installation help template ([.github/ISSUE_TEMPLATE/installation-help.md]()) is specifically for first-time setup issues. It directs users to existing resources before creating a new issue.

### Pre-Issue Checklist

The template ([.github/ISSUE_TEMPLATE/installation-help.md:11-12]()) requires users to:

1. **Check closed issues** - Many installation problems are already solved
2. **Join Discord** - Community provides instant support at `https://discord.gg/yyPhbfma6f`

### Template Structure

| Section | Required Information |
|---------|---------------------|
| **Describe the error** | Error trace from installation attempt |
| **The buggy code** | Code throwing errors or producing unexpected results |
| **Error Trace** | Full stack trace if available |
| **Desktop** | OS and TikTokApi version |
| **Additional context** | What has already been tried |

### Common Installation Issues

The template emphasizes checking closed issues ([.github/ISSUE_TEMPLATE/installation-help.md:35]()) because common problems include:
- Playwright browser installation failures (`playwright install`)
- Missing system dependencies
- Python version compatibility
- Proxy configuration errors

**Installation Help Workflow**

```mermaid
flowchart TD
    A["Installation Fails"] --> B["Check Closed Issues on GitHub"]
    B -->|"Solution Found"| C["Apply Fix"]
    B -->|"Not Found"| D["Join Discord for Quick Help"]
    
    D -->|"Still Unresolved"| E["Create Issue with installation_help Template"]
    
    E --> F["Fill: Describe the error"]
    F --> G["Fill: The buggy code"]
    G --> H["Fill: Error Trace"]
    H --> I["Fill: Desktop - OS & Version"]
    I --> J["Fill: Additional context - What You Tried"]
    
    J --> K["Submit Issue with label=installation_help"]
```

Sources: [.github/ISSUE_TEMPLATE/installation-help.md:1-36]()

## Contributing Code

Code contributions must follow the project's testing and documentation standards. All changes should be submitted via pull requests after proper validation.

### Development Environment Setup

1. **Fork the repository** at `https://github.com/davidteather/TikTok-Api`
2. **Clone your fork** locally
3. **Install dependencies**:
   ```bash
   pip install -e .  # Install in editable mode
   playwright install  # Install browser automation drivers
   ```
4. **Create a feature branch** from `main`

### Code Contribution Requirements

| Requirement | Details |
|-------------|---------|
| **Tests** | Add tests to `tests/` directory (see [Testing Framework](#5.1)) |
| **Documentation** | Update docstrings and Sphinx docs (see [Documentation System](#5.3)) |
| **Style** | Follow existing patterns in `TikTokApi/`, `TikTokApi/api/` |
| **Type Hints** | Use `ClassVar`, `Optional`, `AsyncIterator` where appropriate |
| **Python Version** | Ensure compatibility with Python 3.9+ |

### Coding Standards

When modifying core components:

- **TikTokApi class** ([TikTokApi/tiktok.py]()): Maintain backward compatibility for public methods like `create_sessions()`, `user()`, `video()`, etc.
- **API Entity classes** ([TikTokApi/api/]()): Follow the `parent: ClassVar[TikTokApi]` pattern for delegation
- **Async patterns**: Use `async def` and `AsyncIterator` for paginated methods (`videos()`, `comments()`, etc.)
- **Error handling**: Raise appropriate exceptions from the `TikTokException` hierarchy

**Code Contribution Workflow**

```mermaid
flowchart TD
    A["Identify Issue or Feature"] --> B["Fork Repository on GitHub"]
    B --> C["Clone Fork Locally"]
    C --> D["Create Feature Branch"]
    
    D --> E["Implement Changes in TikTokApi/ or TikTokApi/api/"]
    E --> F["Add Tests to tests/"]
    
    F --> G["Run Test Suite Locally"]
    G -->|"pytest tests/"| H{"Tests Pass?"}
    
    H -->|"No"| E
    H -->|"Yes"| I["Update Docstrings & Documentation"]
    
    I --> J["Commit Changes"]
    J --> K["Push to Fork"]
    K --> L["Create Pull Request"]
    
    L --> M["GitHub Actions CI/CD Runs"]
    M --> N{"CI Passes?"}
    
    N -->|"No"| O["Fix Issues"]
    O --> J
    N -->|"Yes"| P["Maintainer Code Review"]
    
    P --> Q{"Changes Requested?"}
    Q -->|"Yes"| E
    Q -->|"No"| R["PR Merged to main"]
```

Sources: [TikTokApi/tiktok.py](), [TikTokApi/api/](), [tests/]()

## Pull Request Guidelines

Pull requests undergo automated testing via GitHub Actions (see [CI/CD Pipeline](#5.2)) before maintainer review.

### PR Submission Checklist

- [ ] **Descriptive title** summarizing the change
- [ ] **Reference related issue** using `Fixes #123` or `Closes #456`
- [ ] **Test coverage** added/updated in `tests/`
- [ ] **Docstrings updated** for modified functions/classes
- [ ] **CI passes** - all tests in GitHub Actions workflow must succeed
- [ ] **No breaking changes** unless discussed in related issue

### PR Review Process

```mermaid
flowchart TD
    A["Create PR"] --> B["GitHub Actions Triggered"]
    B --> C["Run package-test.yml Workflow"]
    
    C --> D["Test Matrix: macOS + Python 3.9/3.11"]
    D --> E{"All Tests Pass?"}
    
    E -->|"No"| F["Fix Failing Tests"]
    F --> G["Push New Commits"]
    G --> C
    
    E -->|"Yes"| H["Maintainer Code Review"]
    H --> I{"Feedback Required?"}
    
    I -->|"Yes"| J["Address Review Comments"]
    J --> G
    
    I -->|"No - Approved"| K["Maintainer Merges PR"]
    K --> L["Changes Live in main Branch"]
```

### Common Review Feedback

- **Insufficient tests**: Add test cases covering edge cases, error conditions
- **Missing docstrings**: Document parameters, return types, exceptions
- **Breaking changes**: Maintain backward compatibility or add deprecation warnings
- **Style inconsistencies**: Match existing code patterns in `TikTokApi/` and `TikTokApi/api/`

Sources: [.github/workflows/package-test.yml]()

## Testing Requirements

All code contributions **must** include test coverage. The project uses `pytest` with async support via `pytest-asyncio`.

### Test File Organization

| Test File | Coverage Area | Example Tests |
|-----------|---------------|---------------|
| `tests/test_user.py` | `User` API entity | `test_user_data()`, `test_user_videos()` |
| `tests/test_video.py` | `Video` API entity | `test_video_download()`, `test_video_info()` |
| `tests/test_hashtag.py` | `Hashtag` API entity | `test_hashtag_videos()` |
| `tests/test_search.py` | `Search` functionality | Search-related tests |
| `tests/test_sound.py` | `Sound` API entity | Sound-related tests |
| `tests/test_integration.py` | Cross-entity workflows | Integration tests |

### Running Tests Locally

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_user.py

# Run with verbose output
pytest -v tests/
```

### Test Requirements for PRs

1. **Add tests** for any new methods or classes
2. **Update tests** if modifying existing behavior
3. **Verify CI passes** - GitHub Actions runs tests on macOS with Python 3.9 and 3.11

For comprehensive testing details, see [Testing Framework](#5.1).

Sources: [tests/test_user.py](), [tests/test_video.py](), [tests/test_hashtag.py](), [tests/test_integration.py]()

## Documentation Standards

The TikTok-Api project uses Sphinx with autodoc for API documentation generation from docstrings.

### Docstring Format

Use Google-style docstrings parsed by the `sphinx.ext.napoleon` extension:

```python
async def example_method(self, param1: str, param2: int = 10) -> dict:
    """Brief description of method.
    
    Longer description explaining behavior, if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2 (default: 10)
        
    Returns:
        Dictionary containing response data
        
    Raises:
        TikTokException: If request fails
    """
```

### Documentation Update Requirements

| Change Type | Documentation Action |
|-------------|---------------------|
| New public method | Add complete docstring with Args/Returns/Raises |
| Modified behavior | Update existing docstring |
| New API entity class | Add class-level docstring and method docstrings |
| Significant feature | Update README.md with usage examples |

For comprehensive documentation guidelines, see [Documentation System](#5.3).

Sources: [docs/conf.py]()

## License and Attribution

The TikTok-Api project is licensed under the **MIT License**. By contributing to the project, you agree to license your contributions under the same terms.

### Contribution Agreement

All submitted code, documentation, and other materials become part of the project under the MIT License. Contributors retain copyright to their work but grant the project rights to use, modify, and distribute contributions.

### Summary Table

| Contribution Type | Required Components | Template/Guidelines |
|-------------------|---------------------|---------------------|
| **Bug Report** | Description, Minimal Example, Expected Behavior, Error Trace, System Info, Logging Level=INFO | [.github/ISSUE_TEMPLATE/bug_report.md]() |
| **Installation Help** | Error Details, Code, System Info, What You've Tried, Check Closed Issues First | [.github/ISSUE_TEMPLATE/installation-help.md]() |
| **Feature Request** | Problem Description, Proposed Solution, Alternatives, Additional Context | [.github/ISSUE_TEMPLATE/feature_request.md]() |
| **Code Contribution** | Tests in `tests/`, Docstrings, CI Passing, Code Review | Pull Request Guidelines |

Sources: [LICENSE](), [LICENSE.txt]()

## Communication Channels

The project maintains the following communication channels:

1. **GitHub Issues**: For bug reports, feature requests, and public discussions
2. **Discord**: For community support and quick questions
3. **Pull Request Comments**: For code review discussions

When seeking help, please use the appropriate channel based on the nature of your question or issue.

Sources: `.github/ISSUE_TEMPLATE/installation-help.md`