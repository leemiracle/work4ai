<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 4 Email Scanning System · fetched 2026-11-19 -->

# Email Scanning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/core/email_orchestrator.py](user_scanner/core/email_orchestrator.py)
- [user_scanner/core/helpers.py](user_scanner/core/helpers.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This document covers the email OSINT capabilities of user-scanner, including the orchestration layer, module structure, validation patterns, and platform categories. The email scanning system determines whether a given email address is registered on various platforms by querying password reset endpoints, signup forms, or dedicated APIs.

For username availability checking, see [Username Scanning System](#5). For detailed examples of specific email validators, see [Notable Email Modules](#4.3). For information on validation patterns and flows, see [Email Validation Patterns](#4.1).

---

## Overview

The email scanning system checks if an email address is registered on platforms by interacting with publicly accessible endpoints. The system returns one of two primary statuses:
- **Registered** - Email is associated with an account
- **Not Registered** - Email is not found in the platform's system

Email modules are located under [user_scanner/email_scan/]() and organized into categories. Each module implements a `validate_<platform_name>` function that accepts an email string and returns a `Result` object.

The email orchestrator [user_scanner/core/email_orchestrator.py]() manages concurrent execution across multiple platforms, with a semaphore limiting concurrent requests to 15 [user_scanner/core/email_orchestrator.py:12]().

**Sources**: [README.md:15-24](), [user_scanner/core/email_orchestrator.py:1-79]()

---

## System Architecture

The email scanning system follows a three-layer architecture: orchestration, module execution, and result aggregation.

### Email Scanning Flow

```mermaid
graph TD
    INPUT["Email Input<br/>(single or bulk)"]
    ORCHESTRATOR["email_orchestrator.py<br/>run_email_*_batch()"]
    SEMAPHORE["asyncio.Semaphore<br/>MAX_CONCURRENT_REQUESTS=15"]
    
    subgraph "Module Execution Layer"
        WORKER["_async_worker()<br/>executes validate_* functions"]
        MODULE1["validate_github()<br/>email_scan/dev/github.py"]
        MODULE2["validate_instagram()<br/>email_scan/social/instagram.py"]
        MODULE3["validate_mastodon()<br/>email_scan/social/mastodon.py"]
        MODULEN["validate_*()<br/>50+ email modules"]
    end
    
    subgraph "Validation Execution"
        HTTP["httpx.AsyncClient<br/>HTTP/2, 5-10s timeout"]
        ENDPOINT1["Password Reset API"]
        ENDPOINT2["Signup Form with CSRF"]
        ENDPOINT3["Account Lookup API"]
    end
    
    RESULT["Result Object<br/>status: TAKEN/AVAILABLE/ERROR"]
    OUTPUT["Console/JSON/CSV output"]
    
    INPUT --> ORCHESTRATOR
    ORCHESTRATOR --> SEMAPHORE
    SEMAPHORE --> WORKER
    WORKER --> MODULE1 & MODULE2 & MODULE3 & MODULEN
    MODULE1 & MODULE2 & MODULE3 --> HTTP
    HTTP --> ENDPOINT1 & ENDPOINT2 & ENDPOINT3
    ENDPOINT1 & ENDPOINT2 & ENDPOINT3 --> RESULT
    RESULT --> OUTPUT
    
    MODULEN -.-> HTTP
```

**Sources**: [user_scanner/core/email_orchestrator.py:15-52](), [user_scanner/email_scan/social/mastodon.py:1-61]()

---

## Orchestrator Functions

The email orchestrator provides three entry points for different scan scopes:

| Function | Purpose | Parameters |
|----------|---------|-----------|
| `run_email_module_batch()` | Scan single module | `module: ModuleType, email: str, show_url: bool` |
| `run_email_category_batch()` | Scan entire category | `category_path: Path, email: str, show_url: bool` |
| `run_email_full_batch()` | Scan all categories | `email: str, show_url: bool` |

All three functions use the internal `_async_worker()` [user_scanner/core/email_orchestrator.py:15-41]() which:
1. Acquires semaphore slot
2. Extracts module name and category
3. Locates `validate_<module_name>` function
4. Executes validation (handles both coroutines and synchronous returns)
5. Enriches result with metadata (site_name, category, is_email=True)
6. Displays result to console

The orchestrator uses `asyncio.gather()` [user_scanner/core/email_orchestrator.py:52]() to execute all modules concurrently within the semaphore limit.

**Sources**: [user_scanner/core/email_orchestrator.py:44-78]()

---

## Module Structure and Discovery

### File System Organization

```mermaid
graph TB
    ROOT["user_scanner/email_scan/"]
    
    DEV["dev/<br/>github.py<br/>gitlab.py<br/>npm.py<br/>leetcode.py"]
    SOCIAL["social/<br/>instagram.py<br/>x.py<br/>mastodon.py<br/>reddit.py"]
    CREATOR["creator/<br/>medium.py<br/>patreon.py<br/>substack.py"]
    PIPELINE["pipeline/<br/>hubspot.py<br/>zoho.py<br/>salesforce.py"]
    NEWS["news/<br/>indiatimes.py<br/>nytimes.py"]
    ADULT["adult/<br/>(various platforms)"]
    SPORTS["sports/<br/>(various platforms)"]
    SHOPPING["shopping/<br/>(various platforms)"]
    
    ROOT --> DEV & SOCIAL & CREATOR & PIPELINE & NEWS & ADULT & SPORTS & SHOPPING
```

**Sources**: [README.md:186-200](), [user_scanner/core/helpers.py:35-46]()

### Module Interface Contract

Each email module must:
1. **File naming**: Placed in `email_scan/<category>/<platform>.py`
2. **Function naming**: Export `validate_<platform>(email: str) -> Result`
3. **Return type**: Always return a `Result` object with status AVAILABLE, TAKEN, or ERROR
4. **Optional attribute**: `SITE_NAME` for custom display name (if different from capitalized filename)

Example minimal structure:
```python
import httpx
from user_scanner.core.result import Result

async def validate_platform(email: str) -> Result:
    # validation logic
    return Result.taken(url="https://platform.com")
```

The orchestrator discovers modules via `load_categories(is_email=True)` [user_scanner/core/helpers.py:35]() which scans the `email_scan/` directory for subdirectories, then `load_modules(category_path)` [user_scanner/core/helpers.py:20]() which imports all `.py` files (excluding `__init__.py`).

**Sources**: [user_scanner/core/email_orchestrator.py:17-33](), [user_scanner/core/helpers.py:20-46]()

---

## Validation Patterns

Email modules implement three primary validation patterns based on platform architecture:

### Pattern Mapping to Code

```mermaid
graph LR
    subgraph "Multi-Step CSRF Flow"
        CSRF_GET["GET signup page<br/>extract csrf token"]
        CSRF_POST["POST with email<br/>+ token + payload"]
        CSRF_PARSE["Parse response<br/>for error messages"]
        
        CSRF_GET --> CSRF_POST --> CSRF_PARSE
    end
    
    subgraph "Direct API Check"
        API_REQ["GET/POST API endpoint<br/>with email parameter"]
        API_JSON["Parse JSON response<br/>check 'taken' field"]
        
        API_REQ --> API_JSON
    end
    
    subgraph "GraphQL Query"
        GQL_BUILD["Build GraphQL mutation<br/>with email variable"]
        GQL_POST["POST to /graphql"]
        GQL_EXTRACT["Extract data.*.ok field"]
        
        GQL_BUILD --> GQL_POST --> GQL_EXTRACT
    end
    
    CSRF_PARSE --> RESULT["Result Object"]
    API_JSON --> RESULT
    GQL_EXTRACT --> RESULT
    
    style CSRF_GET fill:#f9f9f9
    style API_REQ fill:#f9f9f9
    style GQL_BUILD fill:#f9f9f9
```

| Pattern | Example Module | Key Characteristics |
|---------|----------------|---------------------|
| CSRF Multi-Step | [mastodon.py:6-56]() | Extract token from initial GET, POST with form data, parse HTML/text response |
| Direct API | [x.py:4-42]() | Single GET/POST to JSON API, parse boolean `taken` field |
| GraphQL | [leetcode.py:5-55]() | Build mutation payload, send to `/graphql`, extract nested result |
| Form Submission | [instagram.py:6-64]() | Extract CSRF from cookies/HTML, POST to AJAX endpoint, check JSON status |

**Sources**: [user_scanner/email_scan/social/mastodon.py:1-61](), [user_scanner/email_scan/social/x.py:1-43](), [user_scanner/email_scan/dev/leetcode.py:1-56]()

---

## Platform Categories

The email scanning system covers 8 primary categories:

| Category | Directory | Example Platforms | Module Count |
|----------|-----------|-------------------|--------------|
| **Developer** | `email_scan/dev/` | GitHub, GitLab, npm, Stack Overflow, LeetCode, Replit | ~15 |
| **Social** | `email_scan/social/` | Instagram, X (Twitter), Mastodon, Reddit, LinkedIn | ~12 |
| **Creator** | `email_scan/creator/` | Medium, Patreon, Substack, Ko-fi | ~8 |
| **Pipeline/CRM** | `email_scan/pipeline/` | HubSpot, Zoho, Salesforce | ~5 |
| **News** | `email_scan/news/` | Times of India, NY Times | ~3 |
| **Adult** | `email_scan/adult/` | Various adult platforms | ~5 |
| **Sports** | `email_scan/sports/` | Sports betting and fantasy platforms | ~3 |
| **Shopping** | `email_scan/shopping/` | E-commerce platforms | ~4 |

Categories are loaded dynamically by scanning subdirectories under `email_scan/` [user_scanner/core/helpers.py:35-46](), filtering out special directories like `cli`, `utils`, `core`, and `__pycache__`.

**Sources**: [README.md:186-200](), [user_scanner/core/helpers.py:35-46]()

---

## Common Validation Workflows

### Workflow 1: CSRF Token Extraction and Form Submission

Used by platforms with CSRF protection on signup/password reset forms.

```mermaid
sequenceDiagram
    participant M as "Module (mastodon.py)"
    participant C as "httpx.AsyncClient"
    participant S as "Server"
    
    M->>C: GET /auth/sign_up
    C->>S: Request signup page
    S->>C: HTML with csrf-token
    C->>M: response.text
    M->>M: regex extract csrf_token
    
    M->>C: POST /auth with payload
    Note over M: payload includes:<br/>csrf_token<br/>email<br/>dummy password
    C->>S: Submit form data
    S->>C: Response (200/302)
    C->>M: response.text + status
    
    M->>M: Check for "has already been taken"
    M->>M: Return Result.taken() or Result.available()
```

**Implementation**: [user_scanner/email_scan/social/mastodon.py:19-50]()

**Sources**: [user_scanner/email_scan/social/mastodon.py:6-56]()

---

### Workflow 2: Direct API Query

Used by platforms with dedicated email availability APIs.

```mermaid
sequenceDiagram
    participant M as "Module (x.py)"
    participant C as "httpx.AsyncClient"
    participant API as "API Server"
    
    M->>C: GET /i/users/email_available.json?email=x
    C->>API: HTTP request with headers
    API->>C: JSON: {"taken": true/false}
    C->>M: response.json()
    
    M->>M: Extract "taken" field
    alt taken == true
        M->>M: Return Result.taken()
    else taken == false
        M->>M: Return Result.available()
    else rate limited (429)
        M->>M: Return Result.error("Rate limited")
    end
```

**Implementation**: [user_scanner/email_scan/social/x.py:4-38]()

**Sources**: [user_scanner/email_scan/social/x.py:1-43]()

---

### Workflow 3: GraphQL Mutation

Used by platforms with GraphQL APIs for authentication operations.

```mermaid
sequenceDiagram
    participant M as "Module (leetcode.py)"
    participant C as "httpx.AsyncClient"
    participant GQL as "GraphQL Endpoint"
    
    M->>M: Build mutation payload<br/>{"query": "...", "variables": {"email": "..."}}
    M->>C: POST /graphql with JSON payload
    Note over M: Headers include:<br/>x-csrftoken (static)<br/>Content-Type: application/json
    C->>GQL: GraphQL mutation request
    GQL->>C: JSON response
    C->>M: response.json()
    
    M->>M: Extract data.authRequestPasswordResetByEmail
    alt ok == true
        M->>M: Return Result.taken()
    else error == "Email does not exist"
        M->>M: Return Result.available()
    else other error
        M->>M: Return Result.error(message)
    end
```

**Implementation**: [user_scanner/email_scan/dev/leetcode.py:5-52]()

**Sources**: [user_scanner/email_scan/dev/leetcode.py:1-56]()

---

## Error Handling and Edge Cases

Email modules handle various failure modes:

| Error Type | Common Causes | Result Status | Example Reason |
|------------|---------------|---------------|----------------|
| **Rate Limiting** | Too many requests (429) | ERROR | "Rate limited, use '-d' flag" |
| **CSRF Failure** | Token extraction failed | ERROR | "CSRF token not found" |
| **Regional Block** | IP/region restrictions (403) | ERROR | "Region block, use VPN" |
| **Timeout** | Network latency | ERROR | "Connection timed out" |
| **Unexpected Response** | API changes | ERROR | "Unexpected response body" |
| **IP Flagged** | Anti-bot detection | ERROR | "Your IP has been flagged" |

All modules wrap HTTP operations in try-except blocks [user_scanner/email_scan/social/mastodon.py:55-56]() and return `Result.error()` with descriptive messages.

The orchestrator catches exceptions during module execution [user_scanner/core/email_orchestrator.py:38-39]() and converts them to ERROR results, ensuring one failing module doesn't crash the entire scan.

**Sources**: [user_scanner/email_scan/social/mastodon.py:46-56](), [user_scanner/email_scan/social/x.py:24-38](), [user_scanner/core/email_orchestrator.py:35-41]()

---

## Integration with Core Systems

### Result Object Enrichment

The orchestrator enriches each module's Result object with metadata:

```python
params = {
    "site_name": module_name.capitalize(),
    "username": email,  # stored as username field
    "category": actual_cat,
    "is_email": True,
}
result.update(**params)
```

**Source**: [user_scanner/core/email_orchestrator.py:21-26]()

The `is_email=True` flag differentiates email results from username results, affecting status interpretation:
- Email scans: TAKEN means "Registered", AVAILABLE means "Not Registered"
- Username scans: TAKEN means "Unavailable", AVAILABLE means "Available"

**Sources**: [user_scanner/core/email_orchestrator.py:21-41]()

---

### Concurrency Control

The email orchestrator uses a semaphore to limit concurrent requests:

```python
MAX_CONCURRENT_REQUESTS = 15
sem = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

async with sem:
    # Execute module validation
```

**Source**: [user_scanner/core/email_orchestrator.py:12](), [user_scanner/core/email_orchestrator.py:16]()

This prevents overwhelming target servers and reduces rate limiting risk. The semaphore is shared across all modules in a single batch, so if scanning 50 platforms for one email, only 15 requests execute simultaneously.

**Sources**: [user_scanner/core/email_orchestrator.py:12-52]()

---

## Usage Patterns

### CLI Mode

Email scanning is triggered via CLI flags:

```bash
# Single email, all modules
user-scanner -e john@example.com

# Single email, specific category
user-scanner -e john@example.com -c dev

# Single email, specific module
user-scanner -e john@example.com -m github

# Bulk email scan from file
user-scanner -ef emails.txt
```

**Sources**: [README.md:63-104]()

---

### Library Mode

Email scanning can be invoked programmatically:

```python
import asyncio
from user_scanner.core import engine
from user_scanner.email_scan.dev import github

async def main():
    result = await engine.check(github, "test@gmail.com")
    print(result.to_json())

asyncio.run(main())
```

The engine automatically detects `email_scan` in the module path and sets `is_email=True` [user_scanner/core/engine.py](), ensuring correct status interpretation.

**Sources**: [README.md:106-141]()

---

## Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| Concurrent Requests | 15 | Controlled by semaphore |
| Timeout per Module | 5-10s | Varies by module |
| Average Module Response | 0.5-2s | Network dependent |
| Full Scan Duration (50 modules) | 10-20s | For single email |
| Memory Footprint | ~50MB | During full scan |

Bulk scans process emails sequentially (one email at a time), with optional delays between emails via `-d` flag to avoid triggering anti-bot systems.

**Sources**: [user_scanner/core/email_orchestrator.py:12](), [user_scanner/email_scan/social/mastodon.py:18](), [user_scanner/email_scan/dev/leetcode.py:35]()

---

