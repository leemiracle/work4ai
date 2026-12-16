<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This document provides a high-level introduction to user-scanner, a dual-mode OSINT tool for email registration checking and username availability scanning across 100+ platforms. It covers the tool's architecture, core capabilities, entry points, and module organization.

For installation instructions and quick start examples, see [Installation and Quick Start](#1.1). For detailed CLI usage, see [Command Line Interface](#2). For programmatic usage, see [Library Mode](#7).

**Sources:** [README.md:1-237]()

---

## What is user-scanner?

user-scanner is a Python-based OSINT tool (version 1.3.0) that operates in two distinct modes:

1. **Email OSINT Mode**: Determines if an email address is registered on various platforms (returns `Registered` or `Not Registered`)
2. **Username Availability Mode**: Checks if a username is available or taken across platforms (returns `Available`, `Taken`, or `Error`)

Both modes share the same architecture and codebase, with behavior determined by the module's file path (`email_scan/` vs `user_scan/`).

**Sources:** [README.md:15-19](), [pyproject.toml:1-52](), [user_scanner/version.json:1-5]()

---

## Core Capabilities

| Capability | Description | Status Values |
|------------|-------------|---------------|
| Email Registration Check | Validate if email is registered on platforms | `Registered`, `Not Registered`, `Error` |
| Username Availability | Check if username is free for registration | `Available`, `Taken`, `Error` |
| Bulk Scanning | Process multiple targets from files | Same as single-target |
| Permutation Generation | Generate username variations (`-p` flag) | Same as single-target |
| Category Filtering | Scan specific platform categories | Same as single-target |
| Module Selection | Scan individual platforms | Same as single-target |
| Proxy Support | Route requests through proxy servers | N/A |
| Multiple Output Formats | Console, JSON, CSV export | N/A |

**Sources:** [README.md:21-31]()

---

## System Architecture

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        CLI["CLI Entry Point<br/>user_scanner.__main__.main()"]
        LibAPI["Library API<br/>user_scanner.core.engine"]
    end
    
    subgraph CoreOrch["Core Orchestration"]
        EmailOrch["email_orchestrator.py<br/>run_email_full_batch()<br/>run_email_category_batch()<br/>run_email_module_batch()"]
        UserOrch["orchestrator.py<br/>run_user_full()<br/>run_user_category()<br/>run_user_module()"]
        Engine["engine.py<br/>check()<br/>check_category()<br/>check_all()"]
    end
    
    subgraph ModuleSystem["Module Discovery & Loading"]
        Helpers["helpers.py<br/>load_categories()<br/>load_modules()<br/>find_module()"]
        EmailCat["email_scan/<br/>dev/, social/, creator/, pipeline/"]
        UserCat["user_scan/<br/>dev/, social/, creator/, gaming/"]
    end
    
    subgraph ValidationLayer["Validation Layer"]
        EmailMods["Email Modules<br/>validate_*() functions<br/>50+ platforms"]
        UserMods["Username Modules<br/>validate_*() functions<br/>50+ platforms"]
    end
    
    subgraph SupportSys["Support Systems"]
        ProxyMgr["ProxyManager<br/>helpers.py"]
        Updater["updater_logic.py<br/>check_for_updates()"]
        Formatter["formatter.py<br/>into_json()<br/>into_csv()"]
    end
    
    subgraph Output["Standardized Output"]
        ResultObj["Result<br/>result.py<br/>Status enum<br/>to_json(), to_csv(), show()"]
    end
    
    CLI --> EmailOrch
    CLI --> UserOrch
    CLI --> ProxyMgr
    CLI --> Updater
    
    LibAPI --> Engine
    
    EmailOrch --> Helpers
    UserOrch --> Helpers
    Engine --> Helpers
    
    Helpers --> EmailCat
    Helpers --> UserCat
    
    EmailCat --> EmailMods
    UserCat --> UserMods
    
    EmailMods --> ResultObj
    UserMods --> ResultObj
    
    EmailOrch --> ResultObj
    UserOrch --> ResultObj
    
    ResultObj --> Formatter
    CLI --> Formatter
```

**Diagram: System Architecture - Component Relationships**

This architecture implements a plugin-based system where platform-specific modules are dynamically discovered and loaded at runtime. The `Result` object serves as the universal contract between all components, ensuring consistent output regardless of entry point or validation path.

**Sources:** [user_scanner/__main__.py:1-331](), [user_scanner/core/orchestrator.py:1-140](), [user_scanner/core/result.py:1-178]()

---

## Entry Points

user-scanner supports two entry modes:

### CLI Entry Point

The command-line interface is defined in `user_scanner.__main__.main()` and provides the `user-scanner` command after pip installation.

```bash
# Installed via pyproject.toml configuration
user-scanner -e email@example.com
user-scanner -u username
```

**Sources:** [user_scanner/__main__.py:46-331](), [pyproject.toml:27-28]()

### Library API Entry Point

Programmatic access is available through the `user_scanner.core.engine` module, which provides three main functions:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `engine.check()` | Validate target against single module | `module`, `target`, `is_email` |
| `engine.check_category()` | Validate target against all modules in category | `category_path`, `target`, `is_email` |
| `engine.check_all()` | Validate target against all available modules | `target`, `is_email` |

For detailed API reference, see [Engine API Reference](#7.1).

**Sources:** [README.md:106-141]()

---

## Module Organization and Discovery

```mermaid
graph TB
    subgraph FileSystem["Filesystem Structure"]
        Root["user_scanner/"]
        
        EmailRoot["email_scan/"]
        EmailDev["email_scan/dev/<br/>github.py, gitlab.py, npm.py"]
        EmailSocial["email_scan/social/<br/>instagram.py, x.py, mastodon.py"]
        EmailCreator["email_scan/creator/<br/>medium.py, patreon.py"]
        EmailOther["email_scan/pipeline/, adult/, news/"]
        
        UserRoot["user_scan/"]
        UserDev["user_scan/dev/<br/>github.py, gitlab.py, replit.py"]
        UserSocial["user_scan/social/<br/>twitter.py, reddit.py, discord.py"]
        UserCreator["user_scan/creator/<br/>medium.py, twitch.py, hashnode.py"]
        UserGaming["user_scan/gaming/<br/>roblox.py, chess.py"]
        UserOther["user_scan/community/"]
    end
    
    subgraph LoadingProcess["Dynamic Loading Process"]
        LoadCat["load_categories(is_email)<br/>helpers.py:47-61"]
        LoadMod["load_modules(category_path)<br/>helpers.py:64-90"]
        FindMod["find_module(name, is_email)<br/>helpers.py:93-107"]
    end
    
    subgraph ModuleContract["Module Contract"]
        ValidateFunc["Each module exports:<br/>validate_<platform>(target) -> Result"]
        OptionalSite["Optional attribute:<br/>SITE_NAME = 'Platform Name'"]
    end
    
    Root --> EmailRoot
    Root --> UserRoot
    
    EmailRoot --> EmailDev
    EmailRoot --> EmailSocial
    EmailRoot --> EmailCreator
    EmailRoot --> EmailOther
    
    UserRoot --> UserDev
    UserRoot --> UserSocial
    UserRoot --> UserCreator
    UserRoot --> UserGaming
    UserRoot --> UserOther
    
    LoadCat --> EmailRoot
    LoadCat --> UserRoot
    
    LoadMod --> EmailDev
    LoadMod --> UserDev
    
    FindMod --> LoadCat
    FindMod --> LoadMod
    
    EmailDev --> ValidateFunc
    UserDev --> ValidateFunc
    ValidateFunc --> OptionalSite
```

**Diagram: Module Discovery and Plugin Architecture**

The system uses path-based introspection to distinguish email modules from username modules. The `load_categories()` function [user_scanner/core/helpers.py:47-61]() returns a dictionary of category paths based on the `is_email` parameter:

```python
# Email mode returns: {'dev': Path('user_scanner/email_scan/dev'), ...}
# Username mode returns: {'dev': Path('user_scanner/user_scan/dev'), ...}
categories = load_categories(is_email=True)
```

Each module must export a function named `validate_<platform>` that accepts a target (email or username) and returns a `Result` object.

**Sources:** [README.md:185-200](), [user_scanner/core/helpers.py:47-107]()

---

## Result Model

The `Result` class [user_scanner/core/result.py:54-178]() provides a standardized contract for all validation outcomes:

### Status Enum

```mermaid
graph LR
    Status["Status enum<br/>result.py:38-52"]
    
    Available["AVAILABLE = 1<br/>Username free OR<br/>Email not registered"]
    Taken["TAKEN = 0<br/>Username in use OR<br/>Email registered"]
    Error["ERROR = 2<br/>Network error,<br/>rate limit, etc."]
    
    Status --> Available
    Status --> Taken
    Status --> Error
    
    Available --> EmailLabel["to_label(is_email=True)<br/>'Not Registered'"]
    Available --> UserLabel["to_label(is_email=False)<br/>'Available'"]
    
    Taken --> EmailLabel2["to_label(is_email=True)<br/>'Registered'"]
    Taken --> UserLabel2["to_label(is_email=False)<br/>'Taken'"]
```

**Diagram: Status Enum and Label Resolution**

### Result Object Fields

| Field | Type | Purpose |
|-------|------|---------|
| `status` | `Status` | Validation outcome (AVAILABLE/TAKEN/ERROR) |
| `reason` | `str` or `Exception` | Error details or additional context |
| `username` | `str` | Target email or username being validated |
| `site_name` | `str` | Platform display name (e.g., "GitHub") |
| `category` | `str` | Category name (e.g., "Dev", "Social") |
| `url` | `str` | Platform URL (populated if `show_url=True`) |
| `is_email` | `bool` | Whether validation is for email or username |

### Result Factory Methods

The `Result` class provides three factory methods for creating instances:

```python
Result.available()  # Returns Status.AVAILABLE
Result.taken()      # Returns Status.TAKEN
Result.error(e)     # Returns Status.ERROR with reason
```

### Output Methods

| Method | Purpose | Format |
|--------|---------|--------|
| `to_json()` | Export as JSON string | `{"username": "...", "status": "...", ...}` |
| `to_csv()` | Export as CSV row | `username,category,site_name,status,url,reason` |
| `show()` | Print colorized console output | `[✔] GitHub (username): Available` |
| `get_console_output()` | Get console string without printing | Returns formatted string |

For detailed information on working with Result objects, see [Working with Result Objects](#7.2).

**Sources:** [user_scanner/core/result.py:1-178]()

---

## Key Components Reference

| Component | File Path | Primary Responsibility |
|-----------|-----------|------------------------|
| CLI Parser | `__main__.py:46-331` | Argument parsing, flag handling, output management |
| Email Orchestrator | `core/email_orchestrator.py` | Email scan workflow coordination |
| User Orchestrator | `core/orchestrator.py` | Username scan workflow coordination |
| Engine API | `core/engine.py` | Library mode entry point (check/check_category/check_all) |
| Module Helpers | `core/helpers.py` | Module discovery, loading, proxy management |
| Result Model | `core/result.py` | Standardized validation outcome representation |
| Formatter | `core/formatter.py` | JSON/CSV output formatting |
| Proxy Manager | `core/helpers.py:ProxyManager` | Proxy rotation and validation |
| Auto-Updater | `utils/updater_logic.py` | Version checking and upgrade prompts |
| Validation Helpers | `core/orchestrator.py:72-140` | `make_request()`, `generic_validate()`, `status_validate()` |

**Sources:** [user_scanner/__main__.py:1-331](), [user_scanner/core/orchestrator.py:1-140](), [user_scanner/core/result.py:1-178]()

---

## Concurrency Model

user-scanner implements a two-tier concurrency model:

### Target-Level Processing (Sequential)

When multiple targets are provided (bulk files, permutations), they are processed sequentially with optional delays (`-d` flag) to prevent server overload.

### Module-Level Processing (Concurrent)

For each target, all applicable modules execute concurrently using `asyncio.gather()` with a semaphore limiting concurrent requests to 15. This is implemented in:

- Email mode: `email_orchestrator.py` functions
- Username mode: `orchestrator.py` with `ThreadPoolExecutor(max_workers=10)`

For detailed information on batch processing and concurrency control, see [Engine and Orchestrator](#3.1).

**Sources:** [user_scanner/__main__.py:254-291](), [user_scanner/core/orchestrator.py:44-69]()

---

## Module Categories

### Email Scan Categories

| Category | Path | Example Platforms |
|----------|------|-------------------|
| dev | `email_scan/dev/` | GitHub, GitLab, npm, Huggingface |
| social | `email_scan/social/` | Instagram, X (Twitter), Mastodon |
| creator | `email_scan/creator/` | Medium, Patreon |
| pipeline | `email_scan/pipeline/` | HubSpot, Zoho |
| adult | `email_scan/adult/` | Adult platforms |
| news | `email_scan/news/` | News platforms |

### Username Scan Categories

| Category | Path | Example Platforms |
|----------|------|-------------------|
| dev | `user_scan/dev/` | GitHub, GitLab, Replit, npm |
| social | `user_scan/social/` | Twitter, Reddit, Discord, Instagram |
| creator | `user_scan/creator/` | Medium, Twitch, Hashnode, Dev.to |
| gaming | `user_scan/gaming/` | Roblox, Chess.com, Lichess, Battle.net |
| community | `user_scan/community/` | StackOverflow, HackerNews, Lemmy |

For complete platform coverage, see [Platform Coverage Reference](#10).

**Sources:** [README.md:185-200]()

---

## Support Systems Overview

user-scanner includes three independent support systems:

### Proxy Management

`ProxyManager` class provides round-robin proxy rotation with pre-scan validation. Proxies are tested against google.com before use, with working proxies saved to `validated_proxies.txt`.

For details, see [Proxy Management](#6.1).

### Auto-Update System

Checks PyPI on startup for newer versions, comparing local `version.json` (1.3.0) against latest release. Offers interactive upgrade via `pip install --upgrade`.

For details, see [Auto-Update System](#6.2).

### Output Formatting

Provides three output modes:
- Colorized console output using `colorama`
- JSON export via `formatter.into_json()`
- CSV export via `formatter.into_csv()`

For details, see [Output Formats and Export](#2.3) and [Output Formatting](#6.3).

**Sources:** [README.md:145-157](), [user_scanner/__main__.py:140-178](), [user_scanner/utils/updater_logic.py]()

---

## Dependencies

user-scanner requires the following core dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| httpx[http2] | >=0.27,<0.29 | HTTP client with HTTP/2 support |
| socksio | >=1.0,<2 | SOCKS proxy support |
| colorama | >=0.4,<1 | Cross-platform colored terminal output |

Minimum Python version: **3.10**

**Sources:** [pyproject.toml:15-21](), [README.md:206-208]()

---

