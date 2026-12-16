<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 8 Module Development Guide · fetched 2026-11-19 -->

# Module Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/core/__init__.py](user_scanner/core/__init__.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This guide provides a comprehensive overview of how to develop new platform support modules for user-scanner. It covers the plugin-style architecture, module organization, validation interface contracts, and development workflow.

For specific implementation details, see:
- Module structure and naming conventions: [Module Structure and Conventions](#8.1)
- Email validation implementation: [Writing Email Validators](#8.2)
- Username validation implementation: [Writing Username Validators](#8.3)
- Testing strategies and examples: [Testing and Validation](#8.4)

**Sources**: [CONTRIBUTING.md:1-11](), [README.md:183-200]()

---

## Architecture Overview

The user-scanner system uses a **plugin-style architecture** where new platform support is added by simply dropping a Python file in the appropriate category directory. No central registration or configuration is required—modules are discovered at runtime via introspection.

### Module Organization by Scan Type and Category

```mermaid
graph TB
    ROOT["user_scanner/"]
    
    subgraph EMAIL["Email Scan Modules<br/>(email_scan/)"]
        ES_DEV["dev/<br/>github.py, gitlab.py, npm.py"]
        ES_SOCIAL["social/<br/>instagram.py, x.py, mastodon.py"]
        ES_CREATOR["creator/<br/>medium.py, patreon.py"]
        ES_PIPELINE["pipeline/<br/>hubspot.py, zoho.py"]
        ES_OTHER["adult/, news/, sports/"]
    end
    
    subgraph USER["Username Scan Modules<br/>(user_scan/)"]
        US_DEV["dev/<br/>github.py, gitlab.py, replit.py"]
        US_SOCIAL["social/<br/>twitter.py, reddit.py, discord.py"]
        US_CREATOR["creator/<br/>medium.py, twitch.py, hashnode.py"]
        US_GAMING["gaming/<br/>chess_com.py, roblox.py"]
        US_COMMUNITY["community/<br/>stackoverflow.py"]
    end
    
    subgraph CORE["Core Loading Infrastructure"]
        HELPERS["core/helpers.py<br/>load_categories()<br/>load_modules()"]
        ENGINE["core/engine.py<br/>check()<br/>check_category()"]
        ORCH["core/orchestrator.py<br/>status_validate()<br/>generic_validate()"]
    end
    
    ROOT --> EMAIL
    ROOT --> USER
    ROOT --> CORE
    
    EMAIL --> ES_DEV
    EMAIL --> ES_SOCIAL
    EMAIL --> ES_CREATOR
    EMAIL --> ES_PIPELINE
    EMAIL --> ES_OTHER
    
    USER --> US_DEV
    USER --> US_SOCIAL
    USER --> US_CREATOR
    USER --> US_GAMING
    USER --> US_COMMUNITY
    
    HELPERS --> EMAIL
    HELPERS --> USER
    ENGINE --> HELPERS
```

**Key characteristics**:
- **Dual-mode structure**: Separate directories for `email_scan/` and `user_scan/` modules
- **Category-based organization**: Modules grouped by platform type (dev, social, creator, gaming, etc.)
- **File-based detection**: Module type (email vs username) automatically detected via file path
- **No registration required**: Modules discovered dynamically by `helpers.load_categories()` and `helpers.load_modules()`

**Sources**: [README.md:186-200](), [CONTRIBUTING.md:5-9]()

---

## Module Discovery and Loading Flow

The following diagram shows how modules are discovered and loaded at runtime:

```mermaid
sequenceDiagram
    participant CLI as "__main__.py"
    participant Engine as "engine.check_category()"
    participant Helpers as "helpers.load_categories()"
    participant LoadMods as "helpers.load_modules()"
    participant Module as "platform.py"
    
    CLI->>Engine: check_category(category_name, target)
    Engine->>Helpers: load_categories()
    
    Note over Helpers: Scans user_scanner/<br/>for email_scan/ and user_scan/<br/>directories
    
    Helpers->>Helpers: Identify category paths
    Helpers->>LoadMods: load_modules(category_path)
    
    Note over LoadMods: For each .py file in category:<br/>1. Import module<br/>2. Find validate_* function<br/>3. Detect is_email from path
    
    LoadMods->>Module: importlib.import_module()
    LoadMods->>Module: Inspect for validate_* function
    Module-->>LoadMods: Return module object
    LoadMods-->>Helpers: List of module objects
    Helpers-->>Engine: Category modules with metadata
    
    Engine->>Module: await validate_platform(target)
    Module-->>Engine: Return Result object
```

**Key functions**:
- `helpers.load_categories()`: Discovers all category directories under `email_scan/` and `user_scan/`
- `helpers.load_modules(path)`: Imports all Python modules from a category directory
- Path-based detection: If module path contains `email_scan`, `is_email=True` is set automatically

**Sources**: [CONTRIBUTING.md:5-9](), [README.md:186-200]()

---

## The Validation Interface Contract

Every module must export exactly one validation function following this naming convention:

```mermaid
graph LR
    subgraph "Module File"
        FILE["platform_name.py"]
    end
    
    subgraph "Required Exports"
        FUNC["validate_&lt;platform_name&gt;(target: str)"]
        OPTIONAL["Optional: SITE_NAME attribute"]
    end
    
    subgraph "Return Type"
        RESULT["Result object"]
        AVAILABLE["Result.available()"]
        TAKEN["Result.taken()"]
        ERROR["Result.error(reason)"]
    end
    
    FILE --> FUNC
    FILE --> OPTIONAL
    FUNC --> RESULT
    RESULT --> AVAILABLE
    RESULT --> TAKEN
    RESULT --> ERROR
```

### Function Signature Requirements

| Element | Requirement | Example |
|---------|-------------|---------|
| **File name** | Platform name, lowercase, no spaces | `github.py`, `reddit.py`, `chess_com.py` |
| **Function name** | `validate_<platform>` | `validate_github`, `validate_reddit` |
| **Parameter** | Single string: username or email | `def validate_github(user: str)` |
| **Return type** | `Result` object | `return Result.available()` |
| **Async support** | `async def` for email modules | `async def validate_mastodon(email: str)` |

### Optional Attributes

```python
# Recommended: Provides display name for output
SITE_NAME = "GitHub"  # Overrides default name derivation
```

**Sources**: [CONTRIBUTING.md:12-17](), [CONTRIBUTING.md:129-140]()

---

## Validation Pattern Overview

The system provides two helper functions in `core/orchestrator.py` to simplify module development:

```mermaid
graph TD
    MODULE["Your Module"]
    
    subgraph "Pattern Choice"
        STATUS["status_validate()<br/>Simple status code checks"]
        GENERIC["generic_validate()<br/>Custom response processing"]
        CUSTOM["Direct httpx implementation<br/>Complex multi-step flows"]
    end
    
    subgraph "Use Cases"
        UC1["404 = Available<br/>200 = Taken"]
        UC2["Parse JSON/HTML response<br/>Check specific fields"]
        UC3["CSRF token extraction<br/>Multi-step form submission"]
    end
    
    MODULE --> STATUS
    MODULE --> GENERIC
    MODULE --> CUSTOM
    
    STATUS --> UC1
    GENERIC --> UC2
    CUSTOM --> UC3
    
    STATUS --> RESULT["Result.available()"]
    GENERIC --> RESULT
    CUSTOM --> RESULT
```

### status_validate Helper

**Signature**: `status_validate(url, available, taken, show_url=None, headers=None, timeout=5.0, follow_redirects=False)`

**Use case**: Sites where HTTP status codes directly indicate availability

**Example pattern**:
```python
from user_scanner.core.orchestrator import status_validate

def validate_launchpad(user):
    url = f"https://launchpad.net/~{user}"
    show_url = "https://launchpad.net"
    return status_validate(url, available=404, taken=200, show_url=show_url)
```

**Sources**: [CONTRIBUTING.md:220-244]()

### generic_validate Helper

**Signature**: `generic_validate(url, processor, headers=None, show_url=None, timeout=5.0, follow_redirects=False)`

**Use case**: Sites requiring custom response inspection

**Processor signature**: `def processor(response: httpx.Response) -> Result`

**Example pattern**:
```python
from user_scanner.core.orchestrator import generic_validate, Result

def validate_github(user: str) -> Result:
    url = f"https://github.com/signup_check/username?value={user}"
    show_url = "https://github.com"
    
    def process(response):
        if response.status_code == 200:
            return Result.available()
        elif response.status_code == 422:
            return Result.taken()
        return Result.error(f"Unexpected status: {response.status_code}")
    
    return generic_validate(url, process, show_url=show_url)
```

**Sources**: [CONTRIBUTING.md:148-218]()

---

## Development Workflow

The following diagram illustrates the complete module development lifecycle:

```mermaid
graph TD
    START["Identify platform to add"]
    
    CHOOSE_TYPE{"Email or<br/>Username scan?"}
    
    EMAIL_PATH["Create file in<br/>email_scan/&lt;category&gt;/"]
    USER_PATH["Create file in<br/>user_scan/&lt;category&gt;/"]
    
    CHOOSE_PATTERN{"Validation<br/>complexity?"}
    
    SIMPLE["Use status_validate()<br/>for simple checks"]
    MEDIUM["Use generic_validate()<br/>with processor callback"]
    COMPLEX["Implement custom<br/>async multi-step flow"]
    
    IMPLEMENT["Write validate_&lt;name&gt;()<br/>function"]
    
    TEST_MANUAL["Manual testing:<br/>python -m user_scanner.&lt;path&gt;.module"]
    TEST_UNIT["Write unit tests in<br/>tests/ directory"]
    
    SUBMIT["Submit PR with:<br/>- Module file<br/>- Tests<br/>- Documentation"]
    
    START --> CHOOSE_TYPE
    CHOOSE_TYPE -->|Email| EMAIL_PATH
    CHOOSE_TYPE -->|Username| USER_PATH
    
    EMAIL_PATH --> CHOOSE_PATTERN
    USER_PATH --> CHOOSE_PATTERN
    
    CHOOSE_PATTERN -->|Status codes only| SIMPLE
    CHOOSE_PATTERN -->|Response parsing| MEDIUM
    CHOOSE_PATTERN -->|Multi-step/CSRF| COMPLEX
    
    SIMPLE --> IMPLEMENT
    MEDIUM --> IMPLEMENT
    COMPLEX --> IMPLEMENT
    
    IMPLEMENT --> TEST_MANUAL
    TEST_MANUAL --> TEST_UNIT
    TEST_UNIT --> SUBMIT
```

### Step-by-Step Process

1. **Choose scan type and category**
   - Email OSINT → `email_scan/<category>/`
   - Username availability → `user_scan/<category>/`
   - Categories: `dev/`, `social/`, `creator/`, `gaming/`, `community/`, etc.

2. **Select validation pattern**
   - Status codes only? → `status_validate()`
   - Need response parsing? → `generic_validate()`
   - Multi-step flow/CSRF? → Custom `async` implementation

3. **Implement validation function**
   - File name: `platform.py` (lowercase, no spaces)
   - Function name: `validate_<platform>(target: str) -> Result`
   - Use `async def` for email modules

4. **Test manually**
   ```bash
   # Test as standalone module
   python -m user_scanner.email_scan.social.mastodon
   
   # Test via CLI
   user-scanner -e test@example.com -m mastodon
   user-scanner -u testuser -m github
   ```

5. **Write unit tests**
   - Create test file in `tests/` directory
   - Mock external HTTP requests
   - Test all result states: available, taken, error

6. **Submit pull request**
   - Include module file
   - Include tests
   - Update documentation if needed

**Sources**: [CONTRIBUTING.md:1-11](), [CONTRIBUTING.md:122-247]()

---

## Module Implementation Checklist

Use this checklist to ensure your module meets all requirements:

### General Requirements

- [ ] File placed in correct directory: `email_scan/<category>/` or `user_scan/<category>/`
- [ ] File name is platform name in lowercase (e.g., `github.py`, `stackoverflow.py`)
- [ ] Function name follows convention: `validate_<platform>`
- [ ] Function accepts single string parameter (email or username)
- [ ] Function returns `Result` object
- [ ] Email modules use `async def`, username modules use `def`

### Result Handling

- [ ] Returns `Result.available()` when target is available/not registered
- [ ] Returns `Result.taken()` when target is taken/registered  
- [ ] Returns `Result.error(reason)` with descriptive message on errors
- [ ] All `Result` objects include `url` parameter (via `show_url` or directly)
- [ ] Error messages are concise and helpful (e.g., "Rate limited; try using '-d' flag")

### HTTP Best Practices

- [ ] Uses appropriate helper function (`status_validate` or `generic_validate`) when possible
- [ ] Includes sensible User-Agent header
- [ ] Sets reasonable timeout (5-15 seconds)
- [ ] Uses `http2=True` for `httpx.AsyncClient` in email modules
- [ ] Handles redirects appropriately (`follow_redirects` parameter)

### Error Handling

- [ ] Catches and handles network errors gracefully
- [ ] Returns `Result.error()` instead of raising exceptions
- [ ] Provides specific error reasons (e.g., "CSRF token not found", "Invalid username format")
- [ ] Handles rate limiting scenarios (status 429)

### Testing

- [ ] Module can be run standalone for manual testing
- [ ] Unit tests written in `tests/` directory
- [ ] Tests mock external HTTP requests
- [ ] Tests cover all result states (available, taken, error)
- [ ] Tests validate input handling

### Documentation

- [ ] Docstring explains module behavior
- [ ] Special requirements documented (API keys, rate limits, etc.)
- [ ] Non-obvious validation logic explained with comments

**Sources**: [CONTRIBUTING.md:20-28](), [CONTRIBUTING.md:250-295]()

---

## Example Module Comparison

The following table compares different validation patterns with real examples from the codebase:

| Pattern | Module | Path | Key Technique |
|---------|--------|------|---------------|
| **Status Validate** | Launchpad | `user_scan/dev/launchpad.py` | 404=available, 200=taken |
| **Generic Validate** | GitHub | `user_scan/dev/github.py` | Custom processor checks JSON response |
| **Multi-step Email** | Mastodon | `email_scan/social/mastodon.py` | CSRF token extraction + form POST |
| **API-based Email** | HubSpot | `email_scan/pipeline/hubspot.py` | Direct API login attempt |

### Pattern Selection Decision Tree

```mermaid
graph TD
    Q1{"Does platform use<br/>simple status codes?"}
    Q2{"Need to parse<br/>response body?"}
    Q3{"Multi-step flow<br/>or CSRF tokens?"}
    
    P1["Use status_validate()"]
    P2["Use generic_validate()<br/>with processor"]
    P3["Custom async<br/>implementation"]
    
    Q1 -->|Yes: 404/200| P1
    Q1 -->|No| Q2
    Q2 -->|Yes| P3
    Q2 -->|No| Q3
    Q3 -->|Yes| P3
    Q3 -->|No| P2
```

**Sources**: [CONTRIBUTING.md:29-119](), [CONTRIBUTING.md:220-244]()

---

## Common Pitfalls and Solutions

| Pitfall | Problem | Solution |
|---------|---------|----------|
| **Missing show_url** | Output shows raw API URL instead of user-friendly domain | Always pass `show_url` parameter with display URL |
| **Blocking calls in email modules** | Using synchronous code causes performance issues | Use `async def` and `httpx.AsyncClient` for all email modules |
| **Raising exceptions** | Uncaught exceptions crash the scan | Return `Result.error(reason)` instead of raising |
| **No timeout** | Hangs indefinitely on slow responses | Set explicit timeout (5-15 seconds) |
| **Hard-coded credentials** | Test accounts in code | Document required environment variables instead |
| **Generic error messages** | "Error" doesn't help debugging | Provide specific reasons: "Rate limited", "CSRF token not found" |

**Sources**: [CONTRIBUTING.md:250-280](), [CONTRIBUTING.md:29-119]()

---

## Next Steps

Once you understand the module development fundamentals:

1. **Review structure requirements**: [Module Structure and Conventions](#8.1)
2. **Implement email validator**: [Writing Email Validators](#8.2)
3. **Implement username validator**: [Writing Username Validators](#8.3)
4. **Write tests**: [Testing and Validation](#8.4)

For questions or issues during development:
- Review existing modules in the codebase as examples
- Check the troubleshooting guide: [Troubleshooting](#9)
- Open an issue on GitHub for guidance

**Sources**: [CONTRIBUTING.md:1-297](), [README.md:202-203]()

---

