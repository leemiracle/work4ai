# Page: Overview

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

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FLAGS.md](docs/FLAGS.md)
- [docs/USAGE.md](docs/USAGE.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This page covers the installation process for user-scanner and basic usage examples to perform your first email and username scans. It provides step-by-step instructions for setting up the tool via pip and demonstrates fundamental scanning operations.

For comprehensive CLI flag documentation, see [Command Line Interface](#2). For programmatic usage via the Python API, see [Library Mode](#7). For understanding the core architecture and how scans work internally, see [Core Architecture](#3).

---

## Purpose and Scope

This guide will walk you through:

1. Installing user-scanner from PyPI
2. Verifying the installation
3. Running your first email scan
4. Running your first username scan
5. Understanding basic output

---

## Prerequisites

User-scanner requires Python 3.10 or higher. The tool has been tested on:

- **Linux** (all major distributions)
- **Windows** (PowerShell and Command Prompt)
- **macOS** (Intel and Apple Silicon)
- **Termux** (Android)

The following dependencies are automatically installed:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `httpx[http2]` | >=0.27, <0.29 | Async HTTP client with HTTP/2 support |
| `socksio` | >=1.0, <2 | SOCKS proxy protocol support |
| `colorama` | >=0.4, <1 | Cross-platform colored terminal output |

**Sources**: [pyproject.toml:21](), [pyproject.toml:15-19](), [README.md:7-9]()

---

## Installation Flow

The following diagram illustrates the installation and execution pipeline:

```mermaid
graph TD
    PIP["pip install user-scanner"]
    PYPI["PyPI Package Repository<br/>user-scanner 1.3.0"]
    INSTALL["Installation Process<br/>flit_core builds package"]
    LOCATION["Site-packages Location<br/>user_scanner/ module"]
    
    ENTRY["Entry Point Registration<br/>'user-scanner' command"]
    MAIN["__main__.py:main()"]
    
    PIP --> PYPI
    PYPI --> INSTALL
    INSTALL --> LOCATION
    INSTALL --> ENTRY
    
    ENTRY -.mapped to.-> MAIN
    
    USER["User executes:<br/>$ user-scanner -u john"]
    USER --> ENTRY
```

**Diagram 1: Installation to Execution Pipeline**

This diagram shows how the `pip install` command retrieves the package from PyPI, installs it into the Python site-packages directory, and registers the `user-scanner` command-line entry point that maps to the `main()` function in [__main__.py]().

**Sources**: [pyproject.toml:1-3](), [pyproject.toml:27-28](), [README.md:48-54]()

---

## Installation Steps

### Step 1: Virtual Environment (Optional but Recommended)

Creating a virtual environment isolates user-scanner's dependencies from your system Python installation:

```bash
# Create virtual environment
python -m venv .venv
```

Activate the environment:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

**Sources**: [README.md:33-46]()

---

### Step 2: Upgrade pip

Ensure you have the latest pip version to avoid installation issues:

```bash
python -m pip install --upgrade pip
```

**Sources**: [README.md:49-50]()

---

### Step 3: Install user-scanner

Install the package from PyPI:

```bash
pip install user-scanner
```

This command:
1. Downloads user-scanner version 1.3.0 from PyPI
2. Installs required dependencies (httpx, colorama, socksio)
3. Registers the `user-scanner` command globally
4. Makes the `user_scanner` Python package importable

**Sources**: [README.md:52-54](), [pyproject.toml:6-7]()

---

### Step 4: Verify Installation

Confirm the installation by checking the version:

```bash
user-scanner --version
```

Expected output:
```
user-scanner version 1.3.0
```

The version information is stored in [user_scanner/version.json:2]() and displayed via the CLI.

**Sources**: [user_scanner/version.json:1-4](), [README.md:5]()

---

## Command Entry Point Architecture

The following diagram maps the CLI command to the underlying code execution path:

```mermaid
graph LR
    CMD["$ user-scanner -e test@gmail.com"]
    ENTRY["Entry Point:<br/>pyproject.toml scripts"]
    MAIN_FUNC["__main__.py:<br/>main() function"]
    ORCH["Orchestrator Selection"]
    EMAIL_ORCH["email_orchestrator.py"]
    USER_ORCH["user_orchestrator.py"]
    ENGINE["engine.py:<br/>check_all()"]
    MODULES["Platform Modules:<br/>email_scan/* or user_scan/*"]
    RESULT["Result Objects"]
    
    CMD --> ENTRY
    ENTRY --> MAIN_FUNC
    MAIN_FUNC --> ORCH
    ORCH -->|"-e flag"| EMAIL_ORCH
    ORCH -->|"-u flag"| USER_ORCH
    EMAIL_ORCH --> ENGINE
    USER_ORCH --> ENGINE
    ENGINE --> MODULES
    MODULES --> RESULT
```

**Diagram 2: CLI Command to Code Execution Flow**

When you run `user-scanner -e <email>` or `user-scanner -u <username>`, the entry point defined in [pyproject.toml:27-28]() invokes `main()` from [__main__.py](). The main function parses arguments and delegates to either `email_orchestrator.py` or `user_orchestrator.py`, which use the `engine` module to load and execute platform-specific validation modules.

**Sources**: [pyproject.toml:27-28](), [README.md:68-69]()

---

## First Email Scan

### Single Email Scan Across All Platforms

To check if an email is registered across all supported platforms:

```bash
user-scanner -e john_doe@gmail.com
```

This command:
1. Loads all modules from the `email_scan/` directory tree
2. Executes validation functions concurrently (up to 15 simultaneous requests)
3. Returns results with status: `Registered`, `Not Registered`, or `Error`

**Example Output:**
```
[✔] Github (john_doe@gmail.com): Registered
[✔] Instagram (john_doe@gmail.com): Registered
[✔] X (Twitter) (john_doe@gmail.com): Not Registered
[✖] Hubspot (john_doe@gmail.com): Error - [429] Rate limit exceeded
```

**Sources**: [README.md:68]()

---

### Category-Specific Email Scan

To scan only developer platforms (GitHub, GitLab, npm, etc.):

```bash
user-scanner -e john_doe@gmail.com -c dev
```

The `-c` flag restricts scanning to modules in the `email_scan/dev/` directory.

**Available Categories:**
- `dev` - Developer platforms (GitHub, GitLab, npm, Hugging Face, etc.)
- `social` - Social media (Instagram, X/Twitter, Mastodon, etc.)
- `creator` - Creator platforms (Medium, Patreon, etc.)
- `pipeline` - Marketing/CRM (HubSpot, Zoho, etc.)
- `adult`, `news`, `sports`, `shopping` - Various other categories

**Sources**: [README.md:92](), [README.md:186-200]()

---

### Single Module Email Scan

To check only a specific platform:

```bash
user-scanner -e john_doe@gmail.com -m github
```

The `-m` flag targets a single module file (e.g., `email_scan/dev/github.py`).

**Sources**: [README.md:93](), [docs/FLAGS.md:13]()

---

## First Username Scan

### Single Username Scan Across All Platforms

To check username availability across all supported platforms:

```bash
user-scanner -u john_doe
```

This command:
1. Loads all modules from the `user_scan/` directory tree
2. Executes validation functions concurrently
3. Returns results with status: `Available`, `Taken`, or `Error`

**Example Output:**
```
[✔] Github (john_doe): Taken
[✔] Twitter (john_doe): Taken
[✔] Reddit (john_doe): Available
[✖] Discord (john_doe): Error - Connection timeout
```

**Sources**: [README.md:69]()

---

### Category-Specific Username Scan

To scan only developer platforms:

```bash
user-scanner -u john_doe -c dev
```

**Available Categories:**
- `dev` - Developer platforms (GitHub, GitLab, Replit, etc.)
- `social` - Social platforms (Twitter, Reddit, Instagram, Discord, etc.)
- `creator` - Creator platforms (Medium, Twitch, Hashnode, etc.)
- `gaming` - Gaming platforms (Roblox, Chess.com, Lichess, etc.)
- `community` - Forums and Q&A sites (StackOverflow, Lemmy, etc.)

**Sources**: [README.md:92](), [README.md:194-199]()

---

## Understanding Output

### Status Meanings

| Scan Type | Status | Meaning |
|-----------|--------|---------|
| Email Scan | `Registered` | The email is registered on the platform |
| Email Scan | `Not Registered` | The email is not registered on the platform |
| Username Scan | `Taken` | The username is already in use |
| Username Scan | `Available` | The username is available for registration |
| Both | `Error` | The scan encountered an issue (rate limit, timeout, etc.) |

**Sources**: [README.md:25](), [docs/USAGE.md:9](), [docs/USAGE.md:48]()

---

### Verbose Mode

To see the URLs being checked during scans:

```bash
user-scanner -v -e johndoe@gmail.com -c dev
```

**Example Output with Verbose Mode:**
```
[✔] Huggingface [https://huggingface.co] (johndoe@gmail.com): Registered
[✔] Envato [https://account.envato.com] (johndoe@gmail.com): Registered
[✔] Replit [https://replit.com] (johndoe@gmail.com): Registered
```

The `-v` flag displays the platform URL in brackets for each check.

**Sources**: [README.md:72-85](), [docs/FLAGS.md:12]()

---

## Quick Start Summary Table

| Task | Command | Output Format |
|------|---------|---------------|
| Scan single email | `user-scanner -e john@example.com` | Console output with Registered/Not Registered status |
| Scan single username | `user-scanner -u john_doe` | Console output with Available/Taken status |
| Scan email by category | `user-scanner -e john@example.com -c dev` | Results from dev/ category only |
| Scan username by category | `user-scanner -u john_doe -c social` | Results from social/ category only |
| Scan specific module | `user-scanner -e john@example.com -m github` | Single platform result |
| Enable verbose output | `user-scanner -v -u john_doe` | Includes platform URLs in output |

**Sources**: [README.md:62-104](), [docs/FLAGS.md:1-21]()

---

## Bulk Scanning Quick Reference

For scanning multiple targets from files:

```bash
# Scan multiple emails from file
user-scanner -ef emails.txt

# Scan multiple usernames from file
user-scanner -uf usernames.txt
```

Input files should contain one email or username per line. Comments (lines starting with `#`) and blank lines are ignored.

For detailed bulk scanning options, see [Basic Scanning Operations](#2.1).

**Sources**: [README.md:96-104](), [docs/FLAGS.md:8-9]()

---

## Library Mode Quick Reference

User-scanner can also be used as a Python library for programmatic integration:

```python
import asyncio
from user_scanner.core import engine
from user_scanner.email_scan.dev import github

async def main():
    result = await engine.check(github, "test@gmail.com")
    print(result.to_json())

asyncio.run(main())
```

**Expected Output:**
```json
{
    "email": "test@gmail.com",
    "category": "Dev",
    "site_name": "Github",
    "status": "Registered",
    "url": "https://github.com",
    "reason": ""
}
```

The `engine.check()` function automatically detects whether the module is from `email_scan/` or `user_scan/` and adjusts the output accordingly.

For comprehensive library usage including category scans and full system scans, see [Library Mode (Programmatic Usage)](#7).

**Sources**: [README.md:106-141](), [docs/USAGE.md:1-38]()

---

## Next Steps

After completing your first scan, explore:

- **[Command Line Interface](#2)** - Complete reference for all CLI flags and options
- **[Key Concepts](#1.2)** - Understanding modules, categories, and Result objects
- **[Output Formats and Export](#2.3)** - JSON and CSV export capabilities
- **[Advanced CLI Options](#2.2)** - Proxy usage, permutation generation, and delays
- **[Library Mode](#7)** - Using user-scanner programmatically in your Python scripts

**Sources**: [README.md:56-104]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This page explains the fundamental concepts that underpin user-scanner's architecture and operation. These concepts include the module system, category organization, the Result object contract, dual-mode scanning (email vs username), and the status enumeration system.

For installation and basic usage examples, see [Installation and Quick Start](#1.1). For the internal architecture implementing these concepts, see [Core Architecture](#3).

---

## Modules and Validation Functions

A **module** is a Python file that implements platform-specific validation logic. Each module must export a function named `validate_<platform>` that accepts a target (email or username) and returns a `Result` object.

### Module Contract

```mermaid
graph LR
    subgraph "Module Requirements"
        FILE["Python file in category directory"]
        FUNC["validate_<name> function"]
        RETURN["Returns Result object"]
        OPTIONAL["Optional: SITE_NAME attribute"]
    end
    
    FILE --> FUNC
    FUNC --> RETURN
    FILE --> OPTIONAL
    
    subgraph "Example: github.py"
        GITHUB_FILE["user_scan/dev/github.py"]
        GITHUB_FUNC["validate_github(username) -> Result"]
        GITHUB_NAME["SITE_NAME = 'Github'"]
    end
    
    FILE -.implements.-> GITHUB_FILE
    FUNC -.implements.-> GITHUB_FUNC
    OPTIONAL -.implements.-> GITHUB_NAME
```

**Sources**: [user_scanner/core/orchestrator.py:11-29](), [user_scanner/core/helpers.py](), [README.md:185-200]()

### Module Discovery

Modules are discovered dynamically at runtime using the `load_modules` function. The system:

1. Scans category directories for `.py` files
2. Imports each module
3. Searches for functions matching the `validate_*` pattern
4. Detects whether a module is for email or username scanning based on its file path

| Component | Function | Source File |
|-----------|----------|-------------|
| Category loading | `load_categories(is_email=False)` | helpers.py |
| Module loading | `load_modules(category_path)` | helpers.py |
| Module search | `find_module(name, is_email)` | helpers.py |
| Site name extraction | `get_site_name(module)` | helpers.py |

**Sources**: [user_scanner/core/helpers.py](), [user_scanner/__main__.py:115-133]()

---

## Categories and Organization

**Categories** are directory-based organizational units that group related platforms. Each category corresponds to a subdirectory under `user_scan/` or `email_scan/`.

### Category Structure

```mermaid
graph TB
    subgraph "user_scan Categories"
        US_DEV["dev/<br/>GitHub, GitLab, npm, Replit"]
        US_SOCIAL["social/<br/>Twitter, Reddit, Instagram, Discord"]
        US_CREATOR["creator/<br/>Medium, Twitch, Hashnode, Patreon"]
        US_GAMING["gaming/<br/>Roblox, Chess.com, Battle.net"]
        US_COMMUNITY["community/<br/>StackOverflow, HackerNews, Lemmy"]
    end
    
    subgraph "email_scan Categories"
        ES_DEV["dev/<br/>GitHub, GitLab, npm"]
        ES_SOCIAL["social/<br/>Instagram, X, Mastodon"]
        ES_CREATOR["creator/<br/>Medium, Patreon"]
        ES_PIPELINE["pipeline/<br/>HubSpot, Zoho"]
        ES_OTHER["adult, news, sports, shopping"]
    end
    
    CLI["-c flag specifies category"]
    CLI --> US_DEV
    CLI --> ES_DEV
```

**Sources**: [README.md:185-200](), [user_scanner/__main__.py:63-64]()

### Category-Based Scanning

Users can scan a specific category using the `-c` flag:

```bash
user-scanner -u john_doe -c dev      # Scan only developer platforms
user-scanner -e user@email.com -c social  # Scan only social platforms
```

The orchestrator loads all modules in the specified category and executes them concurrently:

**Sources**: [user_scanner/__main__.py:278-288](), [user_scanner/core/orchestrator.py:44-58]()

---

## The Result Object

The `Result` class in [user_scanner/core/result.py]() is the universal contract for all scan outcomes. Every validation function must return a `Result` instance.

### Result Structure

```mermaid
classDiagram
    class Status {
        <<enumeration>>
        TAKEN = 0
        AVAILABLE = 1
        ERROR = 2
        +to_label(is_email) str
    }
    
    class Result {
        +Status status
        +str|Exception reason
        +str username
        +str site_name
        +str category
        +str url
        +bool is_email
        +update(**kwargs) Result
        +to_json() str
        +to_csv() str
        +show(show_url) Result
        +get_console_output(show_url) str
    }
    
    Result --> Status
    
    class ResultFactories {
        <<static methods>>
        +taken(reason, **kwargs) Result
        +available(reason, **kwargs) Result
        +error(reason, **kwargs) Result
        +from_number(int, reason) Result
    }
    
    ResultFactories --> Result
```

**Sources**: [user_scanner/core/result.py:1-178](), [tests/test_result.py]()

### Result Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `status` | `Status` | Outcome of validation (TAKEN/AVAILABLE/ERROR) | `Status.AVAILABLE` |
| `reason` | `str \| Exception \| None` | Optional explanation for the status | `"Rate limit exceeded"` |
| `username` | `str \| None` | Target email or username | `"john_doe"` |
| `site_name` | `str \| None` | Human-readable platform name | `"GitHub"` |
| `category` | `str \| None` | Category name (Dev, Social, etc.) | `"Dev"` |
| `url` | `str` | Platform base URL | `"https://github.com"` |
| `is_email` | `bool` | Whether this is an email scan | `True` or `False` |

**Sources**: [user_scanner/core/result.py:54-70]()

### Creating Results

Modules create `Result` instances using factory methods:

```python
# Available/Not Registered
return Result.available()

# Taken/Registered
return Result.taken()

# Error with reason
return Result.error("Rate limit exceeded")
return Result.error(Exception("Timeout"))
```

**Sources**: [user_scanner/core/result.py:72-83](), [tests/test_result.py:10-44]()

---

## Dual-Mode Operation

User-scanner operates in two distinct modes based on the module's file path. The system automatically detects the mode using path inspection.

### Path-Based Mode Detection

```mermaid
graph TD
    MODULE["Module file path"]
    
    DETECT{"Contains<br/>'email_scan'?"}
    
    EMAIL_MODE["is_email = True<br/>Status labels:<br/>TAKEN → Registered<br/>AVAILABLE → Not Registered"]
    
    USER_MODE["is_email = False<br/>Status labels:<br/>TAKEN → Taken<br/>AVAILABLE → Available"]
    
    MODULE --> DETECT
    DETECT -->|Yes| EMAIL_MODE
    DETECT -->|No| USER_MODE
    
    EMAIL_EXAMPLE["user_scanner/email_scan/dev/github.py<br/>→ Email OSINT mode"]
    USER_EXAMPLE["user_scanner/user_scan/dev/github.py<br/>→ Username availability mode"]
    
    EMAIL_MODE -.example.-> EMAIL_EXAMPLE
    USER_MODE -.example.-> USER_EXAMPLE
```

**Sources**: [user_scanner/core/helpers.py](), [user_scanner/core/result.py:43-48]()

### Mode Differences

| Aspect | Email Mode | Username Mode |
|--------|------------|---------------|
| Purpose | OSINT: Find where email is registered | Find available usernames for branding |
| TAKEN meaning | Email is registered on platform | Username is already taken |
| AVAILABLE meaning | Email is not registered | Username is available to claim |
| Typical use case | `user-scanner -e target@email.com` | `user-scanner -u john_doe` |
| Status label (TAKEN) | `"Registered"` | `"Taken"` |
| Status label (AVAILABLE) | `"Not Registered"` | `"Available"` |
| Console icon (TAKEN) | `[✔]` (green) | `[✘]` (red) |
| Console icon (AVAILABLE) | `[✘]` (red) | `[✔]` (green) |

**Sources**: [user_scanner/core/result.py:141-156](), [README.md:14-25]()

### Implementation Example

The `is_email` flag affects how `Result` objects display their status:

```python
# From result.py:43-48
def to_label(self, is_email=False):
    if self == Status.ERROR:
        return "Error"
    if is_email:
        return "Registered" if self == Status.TAKEN else "Not Registered"
    return "Taken" if self == Status.TAKEN else "Available"
```

**Sources**: [user_scanner/core/result.py:43-48]()

---

## Status System

The `Status` enum defines three possible outcomes for any validation attempt.

### Status Enumeration

```mermaid
graph LR
    subgraph "Status Enum Values"
        TAKEN["TAKEN = 0"]
        AVAILABLE["AVAILABLE = 1"]
        ERROR["ERROR = 2"]
    end
    
    subgraph "Email Mode Labels"
        E_TAKEN["'Registered'<br/>green [✔]"]
        E_AVAILABLE["'Not Registered'<br/>red [✘]"]
        E_ERROR["'Error'<br/>yellow [!]"]
    end
    
    subgraph "Username Mode Labels"
        U_TAKEN["'Taken'<br/>red [✘]"]
        U_AVAILABLE["'Available'<br/>green [✔]"]
        U_ERROR["'Error'<br/>yellow [!]"]
    end
    
    TAKEN -->|is_email=True| E_TAKEN
    TAKEN -->|is_email=False| U_TAKEN
    
    AVAILABLE -->|is_email=True| E_AVAILABLE
    AVAILABLE -->|is_email=False| U_AVAILABLE
    
    ERROR --> E_ERROR
    ERROR --> U_ERROR
```

**Sources**: [user_scanner/core/result.py:38-52]()

### Status Meanings

#### TAKEN (value: 0)

- **Email mode**: The email address is registered on the platform
- **Username mode**: The username is already taken/claimed
- **When to use**: Platform confirms the target exists

#### AVAILABLE (value: 1)

- **Email mode**: The email address is not registered
- **Username mode**: The username is available for registration
- **When to use**: Platform confirms the target does not exist

#### ERROR (value: 2)

- **Both modes**: The validation could not be completed
- **When to use**: Network errors, rate limits, unexpected responses, timeouts

**Sources**: [user_scanner/core/result.py:38-42](), [tests/test_result.py:4-7]()

### Status Conversion

The `Result` class provides numeric conversion for serialization:

| Method | Purpose | Example |
|--------|---------|---------|
| `to_number()` | Convert status to integer | `result.to_number() → 0, 1, or 2` |
| `from_number(int)` | Create Result from integer | `Result.from_number(0) → TAKEN` |

**Sources**: [user_scanner/core/result.py:84-93](), [tests/test_result.py:58-79]()

---

## Error Handling and Reasons

The `Result` object supports optional reasons to explain the outcome, particularly for ERROR status.

### Reason Types

```mermaid
graph TD
    REASON["Result.reason field"]
    
    NONE["None<br/>No explanation provided"]
    STRING["str<br/>Custom message"]
    EXCEPTION["Exception<br/>Caught error object"]
    
    REASON --> NONE
    REASON --> STRING
    REASON --> EXCEPTION
    
    HUMANIZE["humanize_exception()<br/>Converts exceptions to readable text"]
    
    EXCEPTION --> HUMANIZE
    
    EXAMPLES["Examples:<br/>'Rate limit exceeded'<br/>'TimeoutException: Connection timeout'<br/>'Connection closed by remote server'"]
    
    HUMANIZE --> EXAMPLES
```

**Sources**: [user_scanner/core/result.py:29-36](), [user_scanner/core/result.py:95-104]()

### Common Error Reasons

| Reason | Description | Typical Cause |
|--------|-------------|---------------|
| Rate limit exceeded | Platform is throttling requests | Too many requests without delay |
| Timeout | Request took too long | Slow network or server |
| Connection closed by remote server | Server terminated connection | Regional block, firewall |
| Could not resolve hostname | DNS lookup failed | Network issues, invalid domain |
| 403 Forbidden | Access denied | Regional restrictions, IP block |

**Sources**: [user_scanner/core/result.py:29-36](), [README.md:229-237]()

---

## Result Output Formats

The `Result` object provides three output formats for different consumption scenarios.

### Format Comparison

```mermaid
graph TB
    RESULT["Result Object"]
    
    subgraph "Output Methods"
        CONSOLE["get_console_output(show_url)<br/>Colorized terminal display"]
        JSON["to_json()<br/>JSON string format"]
        CSV["to_csv()<br/>CSV row format"]
    end
    
    RESULT --> CONSOLE
    RESULT --> JSON
    RESULT --> CSV
    
    subgraph "Use Cases"
        HUMAN["Human operator<br/>Interactive CLI"]
        API["Programmatic integration<br/>API consumption"]
        ANALYSIS["Data analysis<br/>Spreadsheet import"]
    end
    
    CONSOLE --> HUMAN
    JSON --> API
    CSV --> ANALYSIS
```

**Sources**: [user_scanner/core/result.py:117-177](), [user_scanner/core/formatter.py]()

### Console Output Format

Format: `[icon] site_name [url] (username): status (reason)`

Example:
```
[✔] GitHub [https://github.com] (john_doe): Available
[✘] Twitter (john_doe): Taken
[!] Reddit (john_doe): Error (Rate limit exceeded)
```

**Sources**: [user_scanner/core/result.py:157-172]()

### JSON Output Format

```json
{
  "username": "john_doe",
  "category": "Dev",
  "site_name": "GitHub",
  "status": "Available",
  "url": "https://github.com",
  "reason": ""
}
```

For email scans, the `"username"` key is replaced with `"email"`.

**Sources**: [user_scanner/core/result.py:120-124](), [README.md:131-141]()

### CSV Output Format

Format: `username,category,site_name,status,url,reason`

Example:
```csv
john_doe,Dev,GitHub,Available,https://github.com,
john_doe,Social,Twitter,Taken,https://twitter.com,
john_doe,Social,Reddit,Error,https://reddit.com,Rate limit exceeded
```

**Sources**: [user_scanner/core/result.py:126-127]()

---

## Module Validation Patterns

User-scanner provides reusable validation patterns to simplify module development.

### Pattern Overview

```mermaid
graph TB
    subgraph "Validation Patterns"
        STATUS["status_validate()<br/>HTTP status code checking"]
        GENERIC["generic_validate()<br/>Custom response processing"]
        MANUAL["Manual implementation<br/>Full control"]
    end
    
    subgraph "Pattern Usage"
        SIMPLE["Simple APIs<br/>404=available, 200=taken"]
        COMPLEX["Complex APIs<br/>JSON/HTML parsing"]
        MULTISTEP["Multi-step flows<br/>CSRF tokens, forms"]
    end
    
    STATUS --> SIMPLE
    GENERIC --> COMPLEX
    MANUAL --> MULTISTEP
    
    HTTP["make_request()<br/>HTTP client wrapper"]
    
    STATUS --> HTTP
    GENERIC --> HTTP
    MANUAL --> HTTP
```

**Sources**: [user_scanner/core/orchestrator.py:100-140]()

### status_validate Pattern

Simplest pattern for platforms where HTTP status codes directly indicate availability:

```python
# From orchestrator.py
def status_validate(url, available, taken, **kwargs):
    """
    available: int or List[int] - status codes meaning available
    taken: int or List[int] - status codes meaning taken
    """
```

Example usage:
```python
# 404 = available, 200 = taken
return status_validate(
    f"https://platform.com/users/{username}",
    available=404,
    taken=200
)
```

**Sources**: [user_scanner/core/orchestrator.py:116-140]()

### generic_validate Pattern

For platforms requiring custom response processing:

```python
def generic_validate(url, func, **kwargs):
    """
    func: Callable[[httpx.Response], Result]
    """
```

Example usage:
```python
def processor(response):
    data = response.json()
    if data.get("exists"):
        return Result.taken()
    return Result.available()

return generic_validate(
    f"https://api.platform.com/check/{username}",
    processor
)
```

**Sources**: [user_scanner/core/orchestrator.py:100-114]()

---

## Summary Table

| Concept | Key Entity | Location | Purpose |
|---------|------------|----------|---------|
| Module | `validate_<name>` function | Module files | Platform-specific validation logic |
| Category | Directory structure | `user_scan/`, `email_scan/` | Organize modules by platform type |
| Result | `Result` class | `core/result.py` | Universal contract for scan outcomes |
| Status | `Status` enum | `core/result.py` | Three-state validation result |
| Dual-mode | `is_email` flag | Detected from path | Email OSINT vs username availability |
| Validation patterns | `status_validate`, `generic_validate` | `core/orchestrator.py` | Reusable validation helpers |

**Sources**: All sections above

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FLAGS.md](docs/FLAGS.md)
- [docs/USAGE.md](docs/USAGE.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the command-line interface of user-scanner. It covers the `user-scanner` command entry point, all available flags, argument parsing architecture, and how the CLI delegates to the core orchestration layer.

For detailed usage patterns of specific scanning operations, see [Basic Scanning Operations](#2.1). For advanced features like proxy validation and permutation generation, see [Advanced CLI Options](#2.2). For output formatting and file export mechanisms, see [Output Formats and Export](#2.3). For programmatic usage without the CLI, see [Library Mode](#7).

**Sources**: [README.md:1-238](), [pyproject.toml:27-28]()

---

## Entry Point and Command Structure

The CLI is accessible via the `user-scanner` command, which is registered as a console script entry point in [pyproject.toml:27-28](). This entry point invokes the `main()` function defined in [user_scanner/__main__.py:46-328]().

The command follows this general structure:

```
user-scanner [TARGET_FLAGS] [MODE_FLAGS] [OUTPUT_FLAGS] [SUPPORT_FLAGS]
```

All flags are optional, but at least one target flag (`-u`, `-e`, `-uf`, or `-ef`) must be provided for scanning operations. Special flags like `--version`, `-U`, `-lu`, and `-le` can be used independently.

**Sources**: [user_scanner/__main__.py:46-103](), [pyproject.toml:27-28]()

---

## Argument Parser Architecture

The CLI uses Python's `argparse` library to define and validate command-line arguments. The parser is structured with mutually exclusive groups to prevent conflicting target specifications.

### Argument Parser Structure

```mermaid
graph TB
    subgraph "ArgumentParser (user-scanner)"
        PARSER["argparse.ArgumentParser<br/>prog='user-scanner'"]
        
        subgraph "Mutually Exclusive Group"
            U["-u/--username<br/>single username"]
            E["-e/--email<br/>single email"]
            UF["-uf/--username-file<br/>username file"]
            EF["-ef/--email-file<br/>email file"]
        end
        
        subgraph "Mode Selection Arguments"
            M["-m/--module<br/>single module"]
            C["-c/--category<br/>category scan"]
            DEFAULT["(no flag)<br/>full scan"]
        end
        
        subgraph "Output Arguments"
            F["-f/--format<br/>csv or json"]
            O["-o/--output<br/>file path"]
            V["-v/--verbose<br/>show URLs"]
        end
        
        subgraph "Advanced Arguments"
            P_ARG["-p/--permute<br/>pattern"]
            S["-s/--stop<br/>limit"]
            D["-d/--delay<br/>seconds"]
            PROXY["-P/--proxy-file<br/>proxy list"]
            VALIDATE["--validate-proxies<br/>flag"]
        end
        
        subgraph "Utility Arguments"
            LU["-lu/--list-user<br/>list modules"]
            LE["-le/--list-email<br/>list modules"]
            VERSION["--version<br/>show version"]
            UPDATE["-U/--update<br/>upgrade tool"]
        end
    end
    
    PARSER --> U & E & UF & EF
    PARSER --> M & C & DEFAULT
    PARSER --> F & O & V
    PARSER --> P_ARG & S & D & PROXY & VALIDATE
    PARSER --> LU & LE & VERSION & UPDATE
```

The parser is initialized at [user_scanner/__main__.py:47-102]() with the following structure:

| Argument Group | Arguments | Mutual Exclusivity |
|---|---|---|
| **Target Input** | `-u`, `-e`, `-uf`, `-ef` | Yes (lines 52-61) |
| **Mode Selection** | `-m`, `-c`, (default full scan) | No, but mode precedence applies |
| **Output Control** | `-f`, `-o`, `-v` | No |
| **Advanced Features** | `-p`, `-s`, `-d`, `-P`, `--validate-proxies` | No |
| **Utility Commands** | `-lu`, `-le`, `--version`, `-U` | No, but exit after execution |

**Sources**: [user_scanner/__main__.py:46-102](), [docs/FLAGS.md:1-21]()

---

## Flag Categories and Descriptions

The following table provides a complete reference of all available flags, organized by functional category:

| Flag | Type | Description | Code Reference |
|------|------|-------------|----------------|
| **Target Input Flags** | | | |
| `-u, --username` | `str` | Single username to scan | [__main__.py:54-55]() |
| `-e, --email` | `str` | Single email to scan | [__main__.py:56]() |
| `-uf, --username-file` | `str` | File containing usernames (one per line) | [__main__.py:58-59]() |
| `-ef, --email-file` | `str` | File containing emails (one per line) | [__main__.py:60-61]() |
| **Mode Selection Flags** | | | |
| `-m, --module` | `str` | Scan only a specific module (e.g., `github`) | [__main__.py:66]() |
| `-c, --category` | `str` | Scan all modules in a category (e.g., `dev`, `social`) | [__main__.py:63-64]() |
| (none) | - | Full scan across all categories (default behavior) | [__main__.py:289-291]() |
| **Output Flags** | | | |
| `-f, --format` | `choice` | Output format: `csv` or `json` | [__main__.py:87]() |
| `-o, --output` | `str` | File path for saving results | [__main__.py:89]() |
| `-v, --verbose` | `flag` | Display URLs of checked sites in console output | [__main__.py:74-75]() |
| **Advanced Flags** | | | |
| `-p, --permute` | `str` | Pattern for generating username/email permutations | [__main__.py:77-78]() |
| `-s, --stop` | `int` | Maximum number of permutations to generate (default: 100) | [__main__.py:80-81]() |
| `-d, --delay` | `float` | Delay in seconds between checking targets (default: 0) | [__main__.py:83-84]() |
| `-P, --proxy-file` | `str` | Path to proxy list file (one proxy per line) | [__main__.py:91-92]() |
| `--validate-proxies` | `flag` | Validate proxies against google.com before scanning | [__main__.py:94-96]() |
| **Utility Flags** | | | |
| `-lu, --list-user` | `flag` | List all available username scanning modules | [__main__.py:68-69]() |
| `-le, --list-email` | `flag` | List all available email scanning modules | [__main__.py:71-72]() |
| `--version` | `flag` | Display current version and exit | [__main__.py:101]() |
| `-U, --update` | `flag` | Update user-scanner via pip | [__main__.py:98-99]() |

**Sources**: [user_scanner/__main__.py:54-102](), [docs/FLAGS.md:3-21]()

---

## CLI Execution Flow

The following diagram illustrates the complete execution flow from command invocation through result output:

```mermaid
graph TD
    START["user-scanner command invoked"]
    PARSE["argparse.parse_args()<br/>[__main__.py:103]"]
    
    subgraph "Early Exit Paths"
        UPDATE_CHECK{"args.update?<br/>[line 105]"}
        UPDATE_EXEC["update_self()<br/>[line 106]"]
        
        VERSION_CHECK{"args.version?<br/>[line 110]"}
        VERSION_PRINT["load_local_version()<br/>print version [line 111-112]"]
        
        LIST_USER{"args.list_user?<br/>[line 115]"}
        LIST_EMAIL{"args.list_email?<br/>[line 125]"}
        LIST_MODS["load_categories()<br/>load_modules()<br/>print modules [lines 116-133]"]
    end
    
    VALIDATE_TARGET{"Target flag present?<br/>[line 135]"}
    HELP["parser.print_help()<br/>[line 136]"]
    
    subgraph "Proxy Setup"
        PROXY_CHECK{"args.proxy_file?<br/>[line 140]"}
        VALIDATE_PROXY_CHECK{"args.validate_proxies?<br/>[line 143]"}
        VALIDATE_PROXIES["validate_proxies()<br/>save validated_proxies.txt<br/>[lines 145-168]"]
        SET_PROXY["set_proxy_manager()<br/>[line 168 or 172]"]
    end
    
    UPDATE_CHECK_BANNER["check_for_updates()<br/>print_banner()<br/>[lines 180-181]"]
    
    subgraph "Target Processing"
        EMAIL_FILE_CHECK{"args.email_file?<br/>[line 184]"}
        USERNAME_FILE_CHECK{"args.username_file?<br/>[line 214]"}
        
        LOAD_EMAILS["Read file, validate email format<br/>[lines 186-206]"]
        LOAD_USERNAMES["Read file, skip comments/blanks<br/>[lines 216-226]"]
        
        SINGLE_TARGET["Single target from args.username or args.email<br/>[lines 234-240]"]
    end
    
    subgraph "Permutation Handling"
        PERMUTE_CHECK{"args.permute AND<br/>single target?<br/>[line 243]"}
        GENERATE_PERMS["generate_permutations()<br/>[lines 245-248]"]
    end
    
    subgraph "Scanning Loop"
        TARGET_LOOP["for target in targets<br/>[line 256]"]
        DELAY_CHECK{"i != 0 AND args.delay?<br/>[line 257]"}
        APPLY_DELAY["time.sleep(args.delay)<br/>[line 258]"]
        
        MODE_CHECK{"Which mode?"}
        
        MODULE_MODE["args.module<br/>find_module()<br/>run_*_module_batch [lines 266-276]"]
        CATEGORY_MODE["args.category<br/>load_categories()<br/>run_*_category [lines 278-288]"]
        FULL_MODE["(default)<br/>run_*_full [lines 290-291]"]
    end
    
    subgraph "Output Processing"
        OUTPUT_CHECK{"args.output?<br/>[line 293]"}
        FORMAT_DATA["formatter.into_csv() or<br/>formatter.into_json()<br/>[lines 294-295]"]
        
        JSON_MERGE["JSON: Load existing, merge, write<br/>[lines 297-312]"]
        CSV_APPEND["CSV: Append to file<br/>[lines 314-324]"]
        
        SAVE_SUCCESS["Print success message<br/>[line 326]"]
    end
    
    END["Exit"]
    
    START --> PARSE
    PARSE --> UPDATE_CHECK
    UPDATE_CHECK -->|Yes| UPDATE_EXEC --> END
    UPDATE_CHECK -->|No| VERSION_CHECK
    VERSION_CHECK -->|Yes| VERSION_PRINT --> END
    VERSION_CHECK -->|No| LIST_USER
    LIST_USER -->|Yes| LIST_MODS --> END
    LIST_USER -->|No| LIST_EMAIL
    LIST_EMAIL -->|Yes| LIST_MODS
    LIST_EMAIL -->|No| VALIDATE_TARGET
    
    VALIDATE_TARGET -->|No| HELP --> END
    VALIDATE_TARGET -->|Yes| PROXY_CHECK
    
    PROXY_CHECK -->|Yes| VALIDATE_PROXY_CHECK
    VALIDATE_PROXY_CHECK -->|Yes| VALIDATE_PROXIES --> SET_PROXY
    VALIDATE_PROXY_CHECK -->|No| SET_PROXY
    PROXY_CHECK -->|No| UPDATE_CHECK_BANNER
    SET_PROXY --> UPDATE_CHECK_BANNER
    
    UPDATE_CHECK_BANNER --> EMAIL_FILE_CHECK
    EMAIL_FILE_CHECK -->|Yes| LOAD_EMAILS --> PERMUTE_CHECK
    EMAIL_FILE_CHECK -->|No| USERNAME_FILE_CHECK
    USERNAME_FILE_CHECK -->|Yes| LOAD_USERNAMES --> PERMUTE_CHECK
    USERNAME_FILE_CHECK -->|No| SINGLE_TARGET --> PERMUTE_CHECK
    
    PERMUTE_CHECK -->|Yes| GENERATE_PERMS --> TARGET_LOOP
    PERMUTE_CHECK -->|No| TARGET_LOOP
    
    TARGET_LOOP --> DELAY_CHECK
    DELAY_CHECK -->|Yes| APPLY_DELAY --> MODE_CHECK
    DELAY_CHECK -->|No| MODE_CHECK
    
    MODE_CHECK -->|module| MODULE_MODE
    MODE_CHECK -->|category| CATEGORY_MODE
    MODE_CHECK -->|full| FULL_MODE
    
    MODULE_MODE --> TARGET_LOOP
    CATEGORY_MODE --> TARGET_LOOP
    FULL_MODE --> TARGET_LOOP
    
    TARGET_LOOP -->|Done| OUTPUT_CHECK
    
    OUTPUT_CHECK -->|Yes| FORMAT_DATA
    FORMAT_DATA -->|json| JSON_MERGE --> SAVE_SUCCESS
    FORMAT_DATA -->|csv| CSV_APPEND --> SAVE_SUCCESS
    OUTPUT_CHECK -->|No| END
    SAVE_SUCCESS --> END
```

**Sources**: [user_scanner/__main__.py:46-328]()

---

## Target Input Processing

The CLI supports four mutually exclusive target input methods, enforced by `argparse.add_mutually_exclusive_group()` at [user_scanner/__main__.py:52]():

### Single Target Input

- **Single Username** (`-u`): Accepts a single username string. No format validation is performed. [__main__.py:54-55]()
- **Single Email** (`-e`): Accepts a single email string. Validated against regex pattern `^[^@\s]+@[^@\s]+\.[^@\s]+$` at [__main__.py:235]()

### Bulk File Input

- **Username File** (`-uf`): Reads file line-by-line, skipping empty lines and lines starting with `#`. [__main__.py:216-218]()
- **Email File** (`-ef`): Reads file line-by-line, validates each email against regex, skips invalid entries with warning. [__main__.py:186-196]()

File reading handles UTF-8 encoding and strips whitespace from each line. Comments (lines starting with `#`) are automatically filtered.

**Sources**: [user_scanner/__main__.py:184-240]()

---

## Mode Selection and Orchestration Delegation

The CLI supports three scanning modes with decreasing granularity. When multiple mode flags are present, module mode takes precedence over category mode, which takes precedence over full scan.

```mermaid
graph LR
    subgraph "Mode Selection Logic [__main__.py:265-291]"
        CHECK_MODULE{"args.module?<br/>[line 265]"}
        CHECK_CATEGORY{"args.category?<br/>[line 278]"}
        DEFAULT_FULL["(default)<br/>full scan"]
    end
    
    subgraph "Username Orchestration"
        USER_MODULE["run_user_module()<br/>[orchestrator.py:32]"]
        USER_CATEGORY["run_user_category()<br/>[orchestrator.py:44]"]
        USER_FULL["run_user_full()<br/>[orchestrator.py:61]"]
    end
    
    subgraph "Email Orchestration"
        EMAIL_MODULE["run_email_module_batch()<br/>[email_orchestrator.py]"]
        EMAIL_CATEGORY["run_email_category_batch()<br/>[email_orchestrator.py]"]
        EMAIL_FULL["run_email_full_batch()<br/>[email_orchestrator.py]"]
    end
    
    CHECK_MODULE -->|Yes| MODULE_PATH
    CHECK_MODULE -->|No| CHECK_CATEGORY
    CHECK_CATEGORY -->|Yes| CATEGORY_PATH
    CHECK_CATEGORY -->|No| DEFAULT_FULL
    
    MODULE_PATH["find_module(args.module)<br/>[__main__.py:266]"]
    CATEGORY_PATH["load_categories().get(args.category)<br/>[__main__.py:279]"]
    
    MODULE_PATH -->|is_email=True| EMAIL_MODULE
    MODULE_PATH -->|is_email=False| USER_MODULE
    
    CATEGORY_PATH -->|is_email=True| EMAIL_CATEGORY
    CATEGORY_PATH -->|is_email=False| USER_CATEGORY
    
    DEFAULT_FULL -->|is_email=True| EMAIL_FULL
    DEFAULT_FULL -->|is_email=False| USER_FULL
```

The `is_email` boolean flag, determined by whether `-e`/`-ef` or `-u`/`-uf` was used, controls which orchestrator functions are invoked. This is set at [__main__.py:205](), [__main__.py:225](), and [__main__.py:234]().

| Mode | Flag | Orchestrator Function | Module Count |
|------|------|----------------------|--------------|
| **Module Scan** | `-m MODULE` | `run_user_module()` or `run_email_module_batch()` | 1 module |
| **Category Scan** | `-c CATEGORY` | `run_user_category()` or `run_email_category_batch()` | 5-20 modules (varies by category) |
| **Full Scan** | (none) | `run_user_full()` or `run_email_full_batch()` | 100+ modules |

**Sources**: [user_scanner/__main__.py:265-291](), [user_scanner/core/orchestrator.py:32-69]()

---

## Validation and Error Handling

The CLI implements several validation layers:

### Email Format Validation

Single emails are validated at [__main__.py:235]():
```python
if is_email and not re.findall(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", args.email):
    print(R + "[✘] Error: Invalid email format." + X)
    sys.exit(1)
```

For bulk email files, invalid emails are skipped with a warning at [__main__.py:193-196]():
```python
for email in emails:
    if re.findall(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        valid_emails.append(email)
    else:
        print(f"{Y}[!] Skipping invalid email format: {email}{X}")
```

### Module/Category Existence

When `-m` or `-c` flags are used, the CLI validates that the specified module or category exists. If not found, an error message is printed but execution continues without exiting (allowing bulk operations to proceed). [__main__.py:272-276](), [__main__.py:284-288]()

### Permutation Restrictions

Permutations (`-p` flag) cannot be combined with file-based input. This is enforced at [__main__.py:249-252]():
```python
elif args.permute and (args.username_file or args.email_file):
    print(f"{R}[✘] Error: Permutations not supported with file-based scanning{X}")
    sys.exit(1)
```

### Proxy File Loading

Proxy file loading is wrapped in a try-except block at [__main__.py:176-178]() to catch file read errors and invalid proxy formats.

**Sources**: [user_scanner/__main__.py:193-196, 235-237, 249-252, 272-288]()

---

## Colorized Console Output

The CLI uses the `colorama` library for cross-platform colored terminal output. Color codes are defined as module-level constants at [user_scanner/__main__.py:36-41]():

| Color Code | Usage |
|------------|-------|
| `R` (Red) | Error messages, invalid inputs |
| `G` (Green) | Success messages, positive statuses |
| `C` (Cyan) | Informational messages, section headers |
| `Y` (Yellow) | Warnings |
| `X` (Reset) | Reset to default color |

The verbose flag (`-v`) controls whether URLs are displayed in output. This is passed through the `show_url` parameter to orchestrator functions at [__main__.py:270, 282, 291]() and ultimately to `Result.get_console_output()` at [user_scanner/core/result.py:157-171]().

**Sources**: [user_scanner/__main__.py:36-41](), [user_scanner/core/result.py:157-171]()

---

## Integration with Core Systems

The CLI acts as a thin orchestration layer that delegates to core systems:

| System | Functions Used | Purpose |
|--------|---------------|---------|
| **Module Loading** | `load_categories()`, `load_modules()`, `find_module()` | Dynamic discovery of scan modules [__main__.py:14-22]() |
| **Proxy Management** | `set_proxy_manager()`, `get_proxy_count()`, `validate_proxies()` | Proxy rotation and validation [__main__.py:20-21, 140-178]() |
| **Orchestration** | `run_user_*()`, `run_email_*()` functions | Execute scans and collect results [__main__.py:24-34]() |
| **Formatting** | `formatter.into_json()`, `formatter.into_csv()` | Convert results to output formats [__main__.py:10, 294-295]() |
| **Updates** | `check_for_updates()`, `update_self()` | Version checking and auto-update [__main__.py:11-12, 106, 180]() |

All imports are organized at [user_scanner/__main__.py:1-41](), with core functionality imported from the `user_scanner.core` and `user_scanner.utils` packages.

**Sources**: [user_scanner/__main__.py:1-41](), [user_scanner/core/helpers.py](), [user_scanner/core/orchestrator.py]()

---

# Page: Basic Scanning Operations

# Basic Scanning Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FLAGS.md](docs/FLAGS.md)
- [docs/USAGE.md](docs/USAGE.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This document covers the fundamental scanning operations available in the user-scanner CLI: single target scanning, bulk file scanning, module-specific scanning, and category-based scanning. These operations form the core functionality for checking email registration status and username availability across platforms.

For advanced features like permutation generation, delays, and proxy configuration, see [Advanced CLI Options](#2.2). For output formatting and export options, see [Output Formats and Export](#2.3). For programmatic usage via the library API, see [Library Mode](#7).

---

## Single Target Scanning

Single target scanning checks one email or username across selected platforms. The system automatically determines the scan type (email vs. username) based on the flag used.

### Username Scanning (-u)

The `-u` or `--username` flag initiates a username availability scan:

```bash
user-scanner -u john_doe
```

This command checks if the username `john_doe` is available or taken across all supported platforms in the `user_scan/` directory structure. The system calls [`run_user_full`](user_scanner/core/orchestrator.py:61-69)() which iterates through all categories.

### Email Scanning (-e)

The `-e` or `--email` flag initiates an email registration scan:

```bash
user-scanner -e john_doe@gmail.com
```

This command checks if the email is registered across platforms. Email validation is performed at [__main__.py:235-237]() using regex pattern `^[^@\s]+@[^@\s]+\.[^@\s]+$`. Invalid email formats are rejected before scanning begins.

The system calls [`run_email_full_batch`](user_scanner/core/email_orchestrator.py)() to scan across all email modules in the `email_scan/` directory structure.

### Execution Differences

| Aspect | Username Scan | Email Scan |
|--------|---------------|------------|
| Flag | `-u` | `-e` |
| Status Labels | "Available" / "Taken" | "Registered" / "Not Registered" |
| Module Path | `user_scanner/user_scan/` | `user_scanner/email_scan/` |
| Orchestrator Function | `run_user_full()` | `run_email_full_batch()` |
| Validation | None (all strings accepted) | Regex validation required |

**Sources:** [__main__.py:54-56](), [__main__.py:234-240](), [user_scanner/core/orchestrator.py:61-69]()

---

## Bulk File Scanning

Bulk scanning processes multiple targets from a text file, scanning each target sequentially across all selected platforms.

### Username File Scanning (-uf)

The `-uf` or `--username-file` flag reads usernames from a file:

```bash
user-scanner -uf usernames.txt
```

**File Format Requirements:**
- One username per line
- Blank lines are skipped
- Lines starting with `#` are treated as comments and ignored
- No validation is performed on username format

The file parsing logic is at [__main__.py:214-232]():

```python
with open(args.username_file, 'r', encoding='utf-8') as f:
    usernames = [line.strip() for line in f if line.strip() 
                            and not line.startswith('#')]
```

### Email File Scanning (-ef)

The `-ef` or `--email-file` flag reads emails from a file:

```bash
user-scanner -ef emails.txt
```

**File Format Requirements:**
- One email per line
- Blank lines are skipped
- Lines starting with `#` are ignored
- Email validation is enforced for each line

Invalid email formats are reported but skipped rather than aborting the entire scan [__main__.py:192-196]():

```
[!] Skipping invalid email format: notanemail
```

If no valid emails are found, the scan terminates with an error [__main__.py:198-201]().

### Sequential Processing

Bulk scans process targets sequentially. For a file containing N targets, the system:
1. Loads all targets into memory [__main__.py:186-232]()
2. Iterates through each target [__main__.py:256-291]()
3. For each target, concurrently scans all modules (up to 15 concurrent requests per target)
4. Accumulates results in a list [__main__.py:254]()

**Sources:** [__main__.py:184-232](), [__main__.py:256-291]()

---

## Module Selection (-m)

The `-m` or `--module` flag restricts scanning to a single platform module:

```bash
user-scanner -u john_doe -m github
user-scanner -e test@gmail.com -m instagram
```

### Module Name Resolution

Module names use underscores instead of dots. The system converts dots to underscores automatically [__main__.py:266]():

```python
modules = find_module(args.module.replace(".", "_"), is_email)
```

The [`find_module`](user_scanner/core/helpers.py)() function searches for matching module files in the appropriate scan directory (`user_scan/` or `email_scan/`).

### Execution Path

For module-specific scans:
- Username scans call [`run_user_module`](user_scanner/core/orchestrator.py:32-41)()
- Email scans call [`run_email_module_batch`](user_scanner/core/email_orchestrator.py)()

These functions:
1. Locate the `validate_*` function within the module [orchestrator.py:12-13]()
2. Execute the validation function with the target [orchestrator.py:25]()
3. Enrich the result with site name and category metadata [orchestrator.py:26-27]()
4. Display the result to console [orchestrator.py:39]()

### Module Not Found Handling

If the specified module doesn't exist, the system prints an error message [__main__.py:272-276]():

```
[!] User module 'nonexistent' not found.
```

The scan continues without terminating (important for bulk operations).

**Sources:** [__main__.py:265-276](), [user_scanner/core/orchestrator.py:32-41](), [user_scanner/core/orchestrator.py:11-29]()

---

## Category Filtering (-c)

The `-c` or `--category` flag restricts scanning to all platforms within a specific category:

```bash
user-scanner -u john_doe -c dev
user-scanner -e test@gmail.com -c social
```

### Available Categories

Categories are determined by subdirectory structure:

**Username Categories** (under `user_scan/`):
- `dev` - Developer platforms (GitHub, GitLab, npm, Replit, etc.)
- `social` - Social media (Twitter/X, Reddit, Instagram, Discord, etc.)
- `creator` - Creator platforms (Medium, Hashnode, Twitch, Patreon, etc.)
- `gaming` - Gaming platforms (Chess.com, Roblox, Battle.net, etc.)
- `community` - Forums and communities (StackOverflow, HackerNews, etc.)

**Email Categories** (under `email_scan/`):
- `dev` - Developer platforms
- `social` - Social media platforms
- `creator` - Creator platforms
- `pipeline` - Marketing/CRM platforms (HubSpot, Zoho, etc.)
- `adult` - Adult sites
- Additional categories based on directory structure

### Category Loading

The [`load_categories`](user_scanner/core/helpers.py)() function discovers categories by scanning the filesystem [__main__.py:116-133](). It accepts an `is_email` parameter to determine whether to scan `user_scan/` or `email_scan/` directories.

### Execution Path

Category scans use:
- Username: [`run_user_category`](user_scanner/core/orchestrator.py:44-58)()
- Email: [`run_email_category_batch`](user_scanner/core/email_orchestrator.py)()

These functions:
1. Print a category header [orchestrator.py:46]()
2. Load all modules in the category [orchestrator.py:49]()
3. Execute modules concurrently using ThreadPoolExecutor [orchestrator.py:51-56]()
4. Collect and display results [orchestrator.py:53-56]()

### Category Not Found Handling

If the specified category doesn't exist [__main__.py:283-288]():

```
[!] User category 'invalid' not found.
```

**Sources:** [__main__.py:278-288](), [user_scanner/core/orchestrator.py:44-58](), [README.md:186-200]()

---

## Full Scans (Default Behavior)

When neither `-m` nor `-c` is specified, the system performs a full scan across all available modules:

```bash
user-scanner -u john_doe
user-scanner -e test@gmail.com
```

### Execution Flow

Full scans iterate through every category, scanning all modules within each:

```mermaid
graph TB
    START["Full Scan Initiated"]
    LOAD["load_categories()"]
    LOOP["For each category"]
    CAT["run_user_category() or<br/>run_email_category_batch()"]
    MODS["Load all modules in category"]
    EXEC["Execute modules concurrently<br/>(ThreadPoolExecutor)"]
    COLLECT["Collect results"]
    NEXT["Next category"]
    END["Return all results"]
    
    START --> LOAD
    LOAD --> LOOP
    LOOP --> CAT
    CAT --> MODS
    MODS --> EXEC
    EXEC --> COLLECT
    COLLECT --> NEXT
    NEXT --> LOOP
    NEXT --> END
```

For username scans, [`run_user_full`](user_scanner/core/orchestrator.py:61-69)() implements this logic [orchestrator.py:61-69]():

```python
def run_user_full(username: str, show_url: bool = False) -> List[Result]:
    results = []
    categories = list(load_categories().values())
    for category_path in categories:
        temp = run_user_category(category_path, username, show_url=show_url)
        results.extend(temp)
    return results
```

The same pattern applies to email scans via `run_email_full_batch()`.

**Sources:** [user_scanner/core/orchestrator.py:61-69](), [__main__.py:289-291]()

---

## Command Dispatch Flow

The following diagram shows how CLI arguments are parsed and dispatched to the appropriate execution functions:

```mermaid
graph TB
    CLI["argparse.ArgumentParser<br/>(__main__.py:47-102)"]
    
    ARGS["Parsed Arguments"]
    
    CHECK_EMAIL{"args.email or<br/>args.email_file?"}
    CHECK_MODULE{"args.module?"}
    CHECK_CATEGORY{"args.category?"}
    
    EMAIL_FLAG["is_email = True"]
    USER_FLAG["is_email = False"]
    
    MODULE_DISPATCH["find_module(args.module, is_email)"]
    CATEGORY_DISPATCH["load_categories(is_email)<br/>.get(args.category)"]
    FULL_DISPATCH["Full scan"]
    
    USER_MODULE["run_user_module()"]
    USER_CATEGORY["run_user_category()"]
    USER_FULL["run_user_full()"]
    
    EMAIL_MODULE["run_email_module_batch()"]
    EMAIL_CATEGORY["run_email_category_batch()"]
    EMAIL_FULL["run_email_full_batch()"]
    
    RESULTS["results.extend()"]
    
    CLI --> ARGS
    ARGS --> CHECK_EMAIL
    
    CHECK_EMAIL -->|Yes| EMAIL_FLAG
    CHECK_EMAIL -->|No| USER_FLAG
    
    EMAIL_FLAG --> CHECK_MODULE
    USER_FLAG --> CHECK_MODULE
    
    CHECK_MODULE -->|Yes| MODULE_DISPATCH
    CHECK_MODULE -->|No| CHECK_CATEGORY
    
    CHECK_CATEGORY -->|Yes| CATEGORY_DISPATCH
    CHECK_CATEGORY -->|No| FULL_DISPATCH
    
    MODULE_DISPATCH -->|is_email=True| EMAIL_MODULE
    MODULE_DISPATCH -->|is_email=False| USER_MODULE
    
    CATEGORY_DISPATCH -->|is_email=True| EMAIL_CATEGORY
    CATEGORY_DISPATCH -->|is_email=False| USER_CATEGORY
    
    FULL_DISPATCH -->|is_email=True| EMAIL_FULL
    FULL_DISPATCH -->|is_email=False| USER_FULL
    
    EMAIL_MODULE --> RESULTS
    EMAIL_CATEGORY --> RESULTS
    EMAIL_FULL --> RESULTS
    USER_MODULE --> RESULTS
    USER_CATEGORY --> RESULTS
    USER_FULL --> RESULTS
```

**Sources:** [__main__.py:46-103](), [__main__.py:265-291]()

---

## Module Discovery and Execution

This diagram shows how the system discovers and executes platform modules:

```mermaid
graph TB
    LOAD_CAT["load_categories(is_email)<br/>(helpers.py)"]
    SCAN_DIR["Scan user_scan/ or email_scan/<br/>subdirectories"]
    CAT_PATHS["Return dict of<br/>category_name: Path"]
    
    LOAD_MOD["load_modules(category_path)<br/>(helpers.py)"]
    IMPORT_MOD["importlib.import_module()"]
    MOD_LIST["List of ModuleType objects"]
    
    WORKER["_worker_single(module, target)<br/>(orchestrator.py:11-29)"]
    FIND_FUNC["Find validate_* function<br/>using getattr()"]
    EXEC_FUNC["func(username) -> Result"]
    ENRICH["result.update(site_name, category)"]
    
    DISPLAY["result.show() or<br/>print(result.get_console_output())"]
    
    LOAD_CAT --> SCAN_DIR
    SCAN_DIR --> CAT_PATHS
    
    CAT_PATHS --> LOAD_MOD
    LOAD_MOD --> IMPORT_MOD
    IMPORT_MOD --> MOD_LIST
    
    MOD_LIST --> WORKER
    WORKER --> FIND_FUNC
    FIND_FUNC --> EXEC_FUNC
    EXEC_FUNC --> ENRICH
    ENRICH --> DISPLAY
```

The `_worker_single` function at [orchestrator.py:11-29]() performs the core work:

1. Locates the `validate_*` function using introspection [orchestrator.py:12-13]()
2. Executes the function with the target [orchestrator.py:25]()
3. Catches exceptions and converts them to error results [orchestrator.py:28-29]()
4. Returns a standardized `Result` object [orchestrator.py:26]()

**Sources:** [user_scanner/core/orchestrator.py:11-29](), [user_scanner/core/helpers.py]()

---

## Command Patterns Summary

The table below summarizes the basic scanning command patterns:

| Operation | Command Pattern | Main Function Called |
|-----------|----------------|----------------------|
| Single username scan (all) | `user-scanner -u USERNAME` | `run_user_full()` |
| Single email scan (all) | `user-scanner -e EMAIL` | `run_email_full_batch()` |
| Bulk username scan | `user-scanner -uf FILE` | `run_user_full()` (per username) |
| Bulk email scan | `user-scanner -ef FILE` | `run_email_full_batch()` (per email) |
| Username + specific module | `user-scanner -u USERNAME -m MODULE` | `run_user_module()` |
| Email + specific module | `user-scanner -e EMAIL -m MODULE` | `run_email_module_batch()` |
| Username + category | `user-scanner -u USERNAME -c CATEGORY` | `run_user_category()` |
| Email + category | `user-scanner -e EMAIL -c CATEGORY` | `run_email_category_batch()` |

### Combining Flags

Module selection (`-m`) and category filtering (`-c`) are mutually exclusive with full scans but can be combined with:
- Single target flags (`-u`, `-e`)
- Bulk file flags (`-uf`, `-ef`)
- Other flags like `-v` (verbose), `-f` (format), `-o` (output)

Example combinations:
```bash
# Scan multiple emails, only GitHub module
user-scanner -ef emails.txt -m github

# Scan single username, dev category only
user-scanner -u john_doe -c dev

# Scan bulk usernames, social category
user-scanner -uf usernames.txt -c social
```

**Sources:** [__main__.py:46-103](), [__main__.py:265-291](), [docs/FLAGS.md:1-21]()

---

## Target Iteration and Delays

When processing multiple targets (bulk files or permutations), the system iterates sequentially [__main__.py:256-291]():

```python
for i, target in enumerate(targets):
    if i != 0 and args.delay:
        time.sleep(args.delay)
    
    # Scan current target...
```

The delay flag (`-d`) is applied between targets to prevent rate limiting (covered in [Advanced CLI Options](#2.2)). Within each target scan, modules execute concurrently via `ThreadPoolExecutor` with `max_workers=10` [orchestrator.py:51]().

**Sources:** [__main__.py:256-264](), [user_scanner/core/orchestrator.py:51-56]()

---

# Page: Advanced CLI Options

# Advanced CLI Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This page documents advanced command-line options that enhance scanning capabilities: permutation generation for systematic target enumeration, request delays for rate limit mitigation, proxy support with rotation and validation, and verbose output for debugging. For basic scanning operations using `-e`, `-u`, `-m`, and `-c` flags, see [Basic Scanning Operations](#2.1). For output formatting options, see [Output Formats and Export](#2.3).

---

## Overview of Advanced Options

The following table summarizes the advanced CLI options covered in this document:

| Flag | Short Form | Purpose | Requires | Mutually Exclusive With |
|------|------------|---------|----------|------------------------|
| `--permute` | `-p` | Generate username/email variations | Single target (`-u` or `-e`) | Bulk files (`-uf`, `-ef`) |
| `--stop` | `-s` | Limit permutation count | `-p` flag | None |
| `--delay` | `-d` | Add delay between targets | Any target input | None |
| `--proxy-file` | `-P` | Enable proxy rotation | None | None |
| `--validate-proxies` | None | Pre-validate proxies | `-P` flag | None |
| `--verbose` | `-v` | Show platform URLs | Any scan mode | None |

**Sources:** [user_scanner/__main__.py:47-102]()

---

## Permutation Generation System

### Purpose and Usage

The permutation system generates variations of a base username or email by appending character combinations from a specified pattern. This enables systematic enumeration of similar usernames (e.g., `john`, `john1`, `john2`, `johna`, `johnb`) to identify available alternatives for branding or find related accounts in OSINT workflows.

### Command Syntax

```bash
# Basic permutation with pattern
user-scanner -u john -p "123"        # Generates: john, john1, john2, john3, john12, john13, ...

# Limit permutation count
user-scanner -u john -p "abc" -s 20  # Generate max 20 permutations

# Email permutations (inserts before @)
user-scanner -e john@example.com -p "xyz"  # Generates: john@example.com, johnx@example.com, ...
```

### Permutation Algorithm

```mermaid
graph TD
    Input["Input: base target + pattern"]
    IsEmail{"is_email?"}
    SplitEmail["Split: local + domain"]
    BaseList["Create list with base target"]
    PatternLoop["For each character in pattern"]
    GenerateCombo["Generate all combinations<br/>(single, pairs, triples, ...)"]
    AppendUsername["Append to username:<br/>base + combo"]
    InsertEmail["Insert before @:<br/>local + combo + @ + domain"]
    CheckLimit{"Count > limit?"}
    ReturnList["Return permutation list"]
    
    Input --> IsEmail
    IsEmail -->|Yes| SplitEmail
    IsEmail -->|No| BaseList
    SplitEmail --> BaseList
    BaseList --> PatternLoop
    PatternLoop --> GenerateCombo
    GenerateCombo --> IsEmail
    IsEmail -->|No| AppendUsername
    IsEmail -->|Yes| InsertEmail
    AppendUsername --> CheckLimit
    InsertEmail --> CheckLimit
    CheckLimit -->|No, continue| PatternLoop
    CheckLimit -->|Yes, stop| ReturnList
    PatternLoop -->|Exhausted| ReturnList
```

**Diagram: Permutation Generation Logic Flow**

The algorithm generates all possible combinations of the pattern characters and creates new targets by appending (for usernames) or inserting before the `@` symbol (for emails). The default limit is 100 permutations to prevent excessive generation.

**Sources:** [user_scanner/__main__.py:243-252](), [user_scanner/core/helpers.py]()

### Implementation Details

#### Pattern Interpretation

The pattern string is treated as a set of characters. The system generates:
1. The base target (original input)
2. Single character appends: `base + char`
3. Two character combinations: `base + char1 + char2`
4. Three character combinations and beyond (up to pattern length)

For example, pattern `"abc"` generates: `a`, `b`, `c`, `ab`, `ac`, `ba`, `bc`, `ca`, `cb`, `abc`, `acb`, `bac`, `bca`, `cab`, `cba`.

#### Email Handling

Email permutations preserve the domain component:
- Input: `john@example.com`, pattern: `"12"`
- Output: `john@example.com`, `john1@example.com`, `john2@example.com`, `john12@example.com`, `john21@example.com`

The insertion occurs before the `@` symbol, ensuring valid email format is maintained.

**Sources:** [tests/test_helpers.py:10-30]()

### Limitations and Restrictions

| Restriction | Reason | Workaround |
|-------------|--------|------------|
| Cannot use with `-uf` or `-ef` | Bulk files already contain multiple targets | Generate permutations externally and use file input |
| Default limit: 100 | Prevents accidental generation of millions of targets | Use `-s` to override |
| No regex patterns | Simplicity and predictability | Pre-generate targets with external tools |
| Sequential scanning | Permutations checked one-by-one | Results appear progressively during execution |

Error handling:
```bash
# This will fail with error
user-scanner -uf users.txt -p "123"
# Output: [✘] Error: Permutations not supported with file-based scanning
```

**Sources:** [user_scanner/__main__.py:249-252]()

---

## Request Delay Control

### Purpose

The `-d` / `--delay` flag introduces a sleep interval between processing different targets, providing rate limit mitigation for consecutive scans. This delay is applied **between targets**, not between modules/platforms.

### Syntax and Behavior

```bash
# Add 2 second delay between targets
user-scanner -uf emails.txt -d 2.0

# Fractional seconds supported
user-scanner -u john -p "123" -d 0.5  # 500ms delay
```

### Delay Application Flow

```mermaid
graph LR
    Start["Start Scanning"]
    Target1["Process Target 1<br/>(all modules concurrently)"]
    Delay1["Sleep: delay seconds"]
    Target2["Process Target 2<br/>(all modules concurrently)"]
    Delay2["Sleep: delay seconds"]
    Target3["Process Target N<br/>(all modules concurrently)"]
    End["Complete"]
    
    Start --> Target1
    Target1 --> Delay1
    Delay1 --> Target2
    Target2 --> Delay2
    Delay2 --> Target3
    Target3 --> End
```

**Diagram: Delay Application Between Targets**

**Important:** The delay is **not applied** before the first target. Delays occur only between subsequent targets.

**Sources:** [user_scanner/__main__.py:256-258]()

### Implementation

The delay mechanism uses Python's `time.sleep()` function:

```python
# From __main__.py:256-258
for i, target in enumerate(targets):
    if i != 0 and args.delay:
        time.sleep(args.delay)
```

This implementation ensures:
- No delay before first target (check: `i != 0`)
- Delay only if flag was provided (check: `args.delay`)
- Delay value can be float (supports fractional seconds)

### Use Cases

| Scenario | Recommended Delay | Rationale |
|----------|-------------------|-----------|
| Single target, full scan | 0 (default) | Modules execute concurrently; no server is hit repeatedly |
| Bulk file (10-50 targets) | 1-2 seconds | Moderate pacing to avoid pattern detection |
| Bulk file (50+ targets) | 2-5 seconds | Conservative approach for long-running scans |
| Permutations (high count) | 0.5-1 second | Balance between speed and politeness |
| With proxies enabled | 0-0.5 seconds | Proxy rotation reduces per-server load |

**Sources:** [user_scanner/__main__.py:83-84](), [user_scanner/__main__.py:256-258]()

---

## Proxy Support System

### Architecture Overview

```mermaid
graph TB
    ProxyFile["proxies.txt<br/>(user-provided)"]
    ProxyManager["ProxyManager class<br/>(helpers.py)"]
    ParseProxies["Parse & normalize<br/>(add http:// if missing)"]
    ProxyList["Internal proxy list<br/>(in-memory)"]
    CurrentIndex["Current index<br/>(thread-safe counter)"]
    GetProxy["get_next_proxy()<br/>returns proxy string"]
    ModuleExecution["Module HTTP requests<br/>(make_request)"]
    Rotation["Round-robin rotation<br/>(wraps at end)"]
    
    ProxyFile --> ProxyManager
    ProxyManager --> ParseProxies
    ParseProxies --> ProxyList
    ProxyList --> GetProxy
    CurrentIndex --> GetProxy
    GetProxy --> ModuleExecution
    GetProxy --> Rotation
    Rotation --> CurrentIndex
    
    style ProxyManager fill:#f9f9f9
    style GetProxy fill:#f9f9f9
```

**Diagram: Proxy Management System Architecture**

**Sources:** [user_scanner/core/helpers.py](), [tests/test_helpers.py:252-327]()

### Proxy File Format

The proxy file should contain one proxy per line. Supported formats:

```text
# Comments allowed (lines starting with #)
http://proxy1.example.com:8080
socks5://proxy2.example.com:1080
proxy3.example.com:3128          # HTTP assumed if no protocol
user:pass@proxy4.example.com:8080

# Blank lines ignored
```

**Protocol handling:**
- If no protocol specified, `http://` is prepended automatically
- Supported protocols: `http://`, `https://`, `socks5://`
- SOCKS5 support requires `socksio` dependency (included in installation)

**Sources:** [tests/test_helpers.py:252-275]()

### Loading Proxies

```bash
# Load proxies from file
user-scanner -u john -P proxies.txt

# Console output shows proxy count
# [+] Loaded 15 proxies from proxies.txt
```

The proxy file is loaded during CLI initialization, before scanning begins. The `ProxyManager` class handles:
1. File reading with UTF-8 encoding
2. Stripping whitespace and comments
3. Protocol normalization
4. Validation that file is non-empty

**Sources:** [user_scanner/__main__.py:140-178]()

### Proxy Rotation Mechanism

#### Round-Robin Strategy

```mermaid
graph LR
    Proxy1["Proxy 1"]
    Proxy2["Proxy 2"]
    Proxy3["Proxy 3"]
    Module1["Module Request 1"]
    Module2["Module Request 2"]
    Module3["Module Request 3"]
    Module4["Module Request 4"]
    WrapAround["Wrap to start"]
    
    Proxy1 --> Module1
    Proxy2 --> Module2
    Proxy3 --> Module3
    WrapAround --> Module4
    Module3 --> WrapAround
    WrapAround -.-> Proxy1
```

**Diagram: Round-Robin Proxy Rotation**

Each call to `get_next_proxy()` returns the next proxy in the list and increments the internal counter. When the counter reaches the end, it wraps to zero. This ensures even distribution across all proxies.

**Thread Safety:** The `ProxyManager` uses a threading lock to ensure the counter increment is atomic, preventing race conditions when multiple modules execute concurrently.

**Sources:** [tests/test_helpers.py:276-327]()

### Global Proxy Manager

The proxy system uses a global singleton pattern accessible via helper functions:

| Function | Purpose | Returns |
|----------|---------|---------|
| `set_proxy_manager(filepath)` | Initialize global ProxyManager | None |
| `get_proxy()` | Get next proxy in rotation | Proxy string or None |
| `get_proxy_count()` | Get total proxy count | Integer |

Modules access proxies through `get_proxy()`, which integrates with the HTTP request layer:

```python
# From orchestrator.py:72-97
def make_request(url: str, **kwargs) -> httpx.Response:
    if "proxy" not in kwargs:
        proxy_val = get_proxy()  # Automatic proxy injection
    # ... request execution
```

**Sources:** [user_scanner/core/orchestrator.py:72-97](), [tests/test_helpers.py:295-306]()

---

## Proxy Validation System

### Purpose and Workflow

The `--validate-proxies` flag performs pre-scan validation of all proxies against `google.com`, filtering out non-working proxies before scanning begins. This prevents scan failures due to dead proxies and saves time.

### Validation Process

```mermaid
graph TD
    Start["--validate-proxies flag"]
    LoadAll["Load all proxies from file"]
    ShowCount["Display: Testing N proxies"]
    ParallelTest["Parallel validation<br/>(ThreadPoolExecutor)"]
    TestGoogle["Test GET google.com<br/>(5s timeout)"]
    CheckStatus{"Status 200?"}
    AddWorking["Add to working_proxies list"]
    SkipProxy["Skip proxy"]
    AllTested{"All tested?"}
    CheckEmpty{"working_proxies empty?"}
    ExitError["Exit with error code 1"]
    SaveFile["Save to validated_proxies.txt"]
    UseValidated["Load ProxyManager from<br/>validated_proxies.txt"]
    ShowSuccess["Display: Using N validated proxies"]
    ContinueScan["Continue to scanning"]
    
    Start --> LoadAll
    LoadAll --> ShowCount
    ShowCount --> ParallelTest
    ParallelTest --> TestGoogle
    TestGoogle --> CheckStatus
    CheckStatus -->|Yes| AddWorking
    CheckStatus -->|No| SkipProxy
    AddWorking --> AllTested
    SkipProxy --> AllTested
    AllTested -->|No| TestGoogle
    AllTested -->|Yes| CheckEmpty
    CheckEmpty -->|Yes| ExitError
    CheckEmpty -->|No| SaveFile
    SaveFile --> UseValidated
    UseValidated --> ShowSuccess
    ShowSuccess --> ContinueScan
```

**Diagram: Proxy Validation Workflow**

**Sources:** [user_scanner/__main__.py:143-170]()

### Implementation Details

#### Validation Logic

The validation function tests each proxy by attempting a GET request to `google.com` with a 5-second timeout:

```python
# Conceptual implementation (actual code in helpers.py)
def validate_single_proxy(proxy):
    try:
        with httpx.Client(proxy=proxy, timeout=5.0) as client:
            response = client.get("https://www.google.com")
            return response.status_code == 200
    except Exception:
        return False
```

Only proxies that return HTTP 200 are considered valid. This catches:
- Connection timeouts
- Connection refused errors
- SOCKS authentication failures
- DNS resolution failures
- SSL/TLS handshake failures

**Sources:** [tests/test_helpers.py:193-250]()

#### Parallel Execution

Validation uses `ThreadPoolExecutor` with configurable worker count (default: 10) to test multiple proxies simultaneously. This significantly reduces validation time for large proxy lists.

#### Output Files

| File | Created When | Purpose |
|------|--------------|---------|
| `proxies.txt` | User-provided | Input file with all proxies |
| `validated_proxies.txt` | After validation | Working proxies only, used for scanning |

The validated file persists after the scan completes, allowing reuse:

```bash
# First run: validate and scan
user-scanner -u john -P proxies.txt --validate-proxies

# Subsequent runs: use validated file directly (faster)
user-scanner -u jane -P validated_proxies.txt
```

### Error Handling

| Scenario | Behavior | Exit Code |
|----------|----------|-----------|
| All proxies fail validation | Print error, exit immediately | 1 |
| Some proxies fail | Continue with working proxies only | 0 |
| Validation file I/O error | Print error, exit | 1 |
| Empty proxy file | Print error, exit | 1 |

Example output:

```bash
$ user-scanner -u john -P bad_proxies.txt --validate-proxies
[*] Validating proxies from bad_proxies.txt...
[*] Testing 10 proxies...
[✘] No working proxies found
# Exit code: 1
```

```bash
$ user-scanner -u john -P mixed_proxies.txt --validate-proxies
[*] Validating proxies from mixed_proxies.txt...
[*] Testing 20 proxies...
[+] Found 12 working proxies out of 20
[+] Using 12 validated proxies
# Scan continues...
```

**Sources:** [user_scanner/__main__.py:155-170](), [tests/test_helpers.py:194-237]()

### Performance Considerations

| Proxy Count | Approximate Validation Time | Recommendation |
|-------------|----------------------------|----------------|
| 1-10 proxies | < 10 seconds | Always validate |
| 10-50 proxies | 10-30 seconds | Validate once, reuse file |
| 50-100 proxies | 30-60 seconds | Validate once, reuse file |
| 100+ proxies | 1-2 minutes | Consider pre-validation script |

**Sources:** [tests/test_helpers.py:239-250]()

---

## Verbose Output Mode

### Purpose

The `-v` / `--verbose` flag enhances console output by displaying the full URL of each platform being checked. This is useful for:
- Debugging module behavior
- Verifying correct endpoints are being tested
- Understanding which specific pages are being accessed
- Educational purposes (learning about platform detection mechanisms)

### Usage Example

```bash
# Standard output (without -v)
user-scanner -u johndoe -c dev

# Output:
# == Dev SITES ==
#   [✔] Github (johndoe): Available
#   [✔] Gitlab (johndoe): Available
#   [✔] npm (johndoe): Taken
```

```bash
# Verbose output (with -v)
user-scanner -v -u johndoe -c dev

# Output:
# == Dev SITES ==
#   [✔] Github [https://github.com/johndoe] (johndoe): Available
#   [✔] Gitlab [https://gitlab.com/johndoe] (johndoe): Available
#   [✔] npm [https://www.npmjs.com/~johndoe] (johndoe): Taken
```

**Sources:** [README.md:72-85]()

### Output Format Comparison

| Element | Standard Mode | Verbose Mode |
|---------|--------------|--------------|
| Icon | `[✔]` or `[✘]` or `[!]` | Same |
| Site Name | Platform name | Same |
| **URL** | **Not shown** | **[https://...]** |
| Target | `(username)` or `(email)` | Same |
| Status | `Available`/`Taken`/`Error` | Same |
| Reason | `(reason)` if applicable | Same |

### Implementation

The verbose flag is passed through the execution chain:

```mermaid
graph LR
    CLI["CLI args.verbose"]
    MainLoop["__main__.py target loop"]
    OrchestratorCall["run_user_*/run_email_*<br/>(show_url parameter)"]
    WorkerFunction["_worker_single"]
    ResultObject["Result.update(url=...)"]
    ConsoleOutput["Result.get_console_output<br/>(show_url=True)"]
    Display["print() with URL"]
    
    CLI --> MainLoop
    MainLoop --> OrchestratorCall
    OrchestratorCall --> WorkerFunction
    WorkerFunction --> ResultObject
    ResultObject --> ConsoleOutput
    ConsoleOutput --> Display
```

**Diagram: Verbose Flag Propagation**

The `show_url` parameter flows from CLI parsing through orchestrator functions to the `Result.get_console_output()` method, which conditionally includes the URL in the formatted string.

**Sources:** [user_scanner/__main__.py:74-76](), [user_scanner/core/result.py:157-177]()

### Result Object URL Field

Each `Result` object has a `url` field that stores the platform's base URL or the specific endpoint tested:

```python
# From result.py:61-69
class Result:
    def __init__(self, status: Status, reason: str | Exception | None = None, **kwargs):
        # ...
        self.url = ""  # Initialized as empty string
        self.update(**kwargs)

    def update(self, **kwargs):
        for field in ("username", "site_name", "category", "is_email", "url"):
            if field in kwargs and kwargs[field] is not None:
                setattr(self, field, kwargs[field])
```

Modules set the URL via:
- `Result.update(url="https://example.com")`
- `status_validate()` and `generic_validate()` automatically capture URLs from their `url` parameter

**Sources:** [user_scanner/core/result.py:54-70](), [user_scanner/core/orchestrator.py:100-139]()

### URL Display Logic

```python
# From result.py:157-171 (simplified)
def get_console_output(self, show_url=False) -> str:
    site_name = self.site_name
    status_text = self.status.to_label(self.is_email)
    username = f"({self.username})" if self.username else ""
    
    # URL display conditional
    url_display = f" [{self.url}]" if show_url and self.url else ""
    
    color = self.get_output_color()
    icon = self.get_output_icon()
    reason = f" ({self.get_reason()})" if self.has_reason() else ""
    
    return f"  {color}{icon} {site_name}{url_display} {username}: {status_text}{reason}{Style.RESET_ALL}"
```

The URL is only included when:
1. `show_url=True` (verbose mode enabled)
2. `self.url` is non-empty (module set a URL)

**Sources:** [user_scanner/core/result.py:157-171]()

### Compatibility with Output Formats

The verbose flag **only affects console output**. Export formats (JSON and CSV) always include the `url` field regardless of the `-v` flag:

| Output Type | URL Included When |
|-------------|-------------------|
| Console (default) | Only with `-v` flag |
| JSON (`-f json`) | Always |
| CSV (`-f csv`) | Always |

This allows users to get machine-readable output with URLs without cluttering the console during large scans.

**Sources:** [user_scanner/core/result.py:120-127](), [user_scanner/core/formatter.py]()

---

## Combining Advanced Options

### Example Workflows

#### Systematic Username Enumeration with Delays

```bash
# Find available username variations with rate limiting
user-scanner -u developer -p "0123456789" -s 50 -d 1.0 -c dev -o results.json -f json
```

This command:
1. Generates up to 50 permutations of "developer" (developer, developer1, developer2, ...)
2. Scans only dev category platforms
3. Adds 1 second delay between each permutation
4. Saves results to JSON file

#### Bulk Email OSINT with Validated Proxies

```bash
# First: validate proxies
user-scanner -e test@example.com -P proxies.txt --validate-proxies -m github

# Then: bulk scan with validated proxies
user-scanner -ef email_list.txt -P validated_proxies.txt -d 2 -v -o report.csv -f csv
```

This workflow:
1. Tests proxies and saves working ones
2. Runs bulk email scan with verified proxies
3. Uses verbose mode for debugging
4. Applies 2-second delays between emails
5. Exports to CSV for analysis

#### Debug Mode Full Scan

```bash
# Detailed output for troubleshooting
user-scanner -v -u testuser -c social -d 0.5 -o debug_log.json -f json
```

This enables maximum visibility:
1. Verbose URLs shown in console
2. Social platforms only (smaller set)
3. Short delays to observe rate limiting
4. JSON export captures all details

**Sources:** [user_scanner/__main__.py:46-327]()

### Flag Interaction Matrix

| Primary Flag | Compatible With | Incompatible With | Notes |
|--------------|----------------|-------------------|-------|
| `-p` | `-s`, `-d`, `-v`, `-P`, `-c`, `-m`, `-f`, `-o` | `-uf`, `-ef` | Permutations require single target |
| `-s` | Only `-p` | All others | Only meaningful with permutations |
| `-d` | All target types, all output flags | None | Works universally |
| `-P` | All flags | None | Proxies work with any scan mode |
| `--validate-proxies` | `-P` only | None without `-P` | Requires proxy file |
| `-v` | All scan modes | None | Affects console only |

**Sources:** [user_scanner/__main__.py:52-102]()

---

## Performance and Rate Limiting Considerations

### Request Concurrency Model

Advanced options interact with the underlying concurrency model:

```mermaid
graph TB
    Target1["Target 1"]
    Delay1["Delay -d seconds"]
    Target2["Target 2"]
    Modules1["15 concurrent module requests<br/>(asyncio.gather)"]
    Modules2["15 concurrent module requests<br/>(asyncio.gather)"]
    Semaphore["MAX_CONCURRENT_REQUESTS=15<br/>(semaphore limit)"]
    
    Target1 --> Modules1
    Modules1 --> Delay1
    Delay1 --> Target2
    Target2 --> Modules2
    Modules1 -.controlled by.-> Semaphore
    Modules2 -.controlled by.-> Semaphore
```

**Diagram: Delay and Concurrency Interaction**

Key points:
- **Delays** are applied between targets (sequential)
- **Module execution** within a target is concurrent (parallel)
- **Proxy rotation** occurs per module request
- **Semaphore** limits concurrent requests to 15 regardless of module count

**Sources:** [user_scanner/core/email_orchestrator.py](), [user_scanner/core/orchestrator.py]()

### Recommended Settings by Scenario

| Scenario | Proxies | Delay | Permutations | Rationale |
|----------|---------|-------|--------------|-----------|
| Single username, no proxies | No | 0 | None | Fast, low risk |
| Single username, proxies | Yes (validated) | 0-0.5s | None | Proxy rotation handles distribution |
| Permutations < 20 | Optional | 0.5-1s | Any | Moderate target count |
| Permutations 20-100 | Recommended | 1-2s | -s 100 | Large scan, be conservative |
| Bulk file < 50 | Optional | 1-2s | N/A | Standard bulk processing |
| Bulk file 50+ | Strongly recommended | 2-5s | N/A | High volume, use proxies + delays |
| Email OSINT bulk | Required | 2-3s | N/A | Emails trigger more complex checks |

**Sources:** [user_scanner/__main__.py:43]() (MAX_PERMUTATIONS_LIMIT), [user_scanner/core/orchestrator.py]()

---

## Error Handling and Exit Codes

### Common Error Scenarios

| Error Condition | Exit Code | Console Message |
|-----------------|-----------|-----------------|
| Invalid permutation usage | 1 | `[✘] Error: Permutations not supported with file-based scanning` |
| All proxies invalid | 1 | `[✘] No working proxies found` |
| Proxy file not found | 1 | `[✘] Error loading proxies: ...` |
| Invalid email format | 1 | `[✘] Error: Invalid email format.` |
| Empty bulk file | 1 | `[✘] Error: No valid emails/usernames found in ...` |
| File I/O error | 1 | `[✘] Error reading email/username file: ...` |

### Graceful Degradation

Some error conditions allow partial execution:

**Partial proxy validation success:**
```bash
# 5 of 10 proxies work - continues with 5
[*] Testing 10 proxies...
[+] Found 5 working proxies out of 10
[+] Using 5 validated proxies
# Scan proceeds
```

**Invalid entries in bulk file:**
```bash
# File has 3 valid, 2 invalid emails - continues with 3
[!] Skipping invalid email format: bad-email
[!] Skipping invalid email format: another-bad
[+] Loaded 3 emails from emails.txt
# Scan proceeds
```

**Sources:** [user_scanner/__main__.py:183-252]()

---

**Sources for this document:** [user_scanner/__main__.py:47-327](), [user_scanner/core/helpers.py](), [user_scanner/core/orchestrator.py:72-139](), [user_scanner/core/result.py:54-177](), [tests/test_helpers.py:10-327](), [tests/test_orchestrator.py:1-48](), [README.md:56-157](), [pyproject.toml:15-18]()

---

# Page: Output Formats and Export

# Output Formats and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_formatter.py](tests/test_formatter.py)
- [tests/test_update.py](tests/test_update.py)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/formatter.py](user_scanner/core/formatter.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This page documents the output formatting capabilities of user-scanner's command-line interface. It covers the three output formats (console, JSON, CSV), the `-o` flag for file export, and merge strategies for incremental results. For details on the internal formatter implementation and Result object structure, see [Result Model and Status System](#3.3) and [Output Formatting](#6.3).

---

## Console Output (Default)

When no output format is specified, user-scanner displays results directly to the console with color-coded status indicators.

### Basic Console Format

Each result line follows this structure:

```
[icon] SiteName (target): Status (optional_reason)
```

The console output uses three status-dependent elements:

| Status | Icon | Color | Example |
|--------|------|-------|---------|
| Available (username) | `[✔]` | Green | `[✔] GitHub (john_doe): Available` |
| Taken (username) | `[✘]` | Red | `[✘] Twitter (john_doe): Taken` |
| Registered (email) | `[✔]` | Green | `[✔] GitHub (test@gmail.com): Registered` |
| Not Registered (email) | `[✘]` | Red | `[✘] Twitter (test@gmail.com): Not Registered` |
| Error | `[!]` | Yellow | `[!] Reddit (john_doe): Error (TimeoutError)` |

The color scheme inverts between email and username scanning: for emails, green indicates registration (TAKEN status), while for usernames, green indicates availability (AVAILABLE status). This is implemented in [user_scanner/core/result.py:141-147]().

**Sources:** [user_scanner/core/result.py:141-177](), [README.md:78-85]()

### Verbose Mode

The `-v` or `--verbose` flag adds the platform's base URL to each result line:

```bash
user-scanner -v -e johndoe@gmail.com -c dev
```

Output example:
```
[✔] Huggingface [https://huggingface.co] (johndoe@gmail.com): Registered
[✔] Replit [https://replit.com] (johndoe@gmail.com): Registered
```

The URL is stored in the `Result.url` field and conditionally displayed via the `show_url` parameter in [user_scanner/core/result.py:157-171]().

**Sources:** [user_scanner/__main__.py:74-76](), [user_scanner/core/result.py:157-171](), [README.md:72-85]()

---

## JSON Export

The `-f json` flag exports results as a JSON array of objects.

### JSON Structure

```json
[
  {
    "username": "john_doe",
    "category": "Dev",
    "site_name": "Github",
    "status": "Available",
    "url": "https://github.com",
    "reason": ""
  },
  {
    "username": "john_doe",
    "category": "Social",
    "site_name": "Twitter",
    "status": "Taken",
    "url": "https://twitter.com",
    "reason": ""
  }
]
```

### Field Descriptions

| Field | Type | Description |
|-------|------|-------------|
| `username` / `email` | string | The target being scanned (field name changes for email scans) |
| `category` | string | Platform category (e.g., "Dev", "Social", "Creator") |
| `site_name` | string | Platform display name |
| `status` | string | Human-readable status: "Available"/"Taken"/"Error" or "Registered"/"Not Registered"/"Error" |
| `url` | string | Platform base URL |
| `reason` | string | Error message if status is "Error", otherwise empty |

For email scans, the `username` field is automatically renamed to `email` in [user_scanner/core/result.py:122-124]().

### JSON Template

The JSON format is generated from a template at [user_scanner/core/result.py:16-23]():

```python
JSON_TEMPLATE = """{
\t"username": "{username}",
\t"category": "{category}",
\t"site_name": "{site_name}",
\t"status": "{status}",
\t"url": "{url}",
\t"reason": "{reason}"
}"""
```

**Sources:** [user_scanner/core/result.py:16-24, 106-124](), [user_scanner/core/formatter.py:16-24](), [README.md:122-141]()

---

## CSV Export

The `-f csv` flag exports results as comma-separated values with a header row.

### CSV Structure

```csv
username,category,site_name,status,url,reason
john_doe,Dev,Github,Available,https://github.com,
john_doe,Social,Twitter,Taken,https://twitter.com,
john_doe,Gaming,Roblox,Error,https://roblox.com,Connection timeout
```

### CSV Header

The header is defined at [user_scanner/core/formatter.py:5]():

```python
CSV_HEADER = "username,category,site_name,status,url,reason"
```

### CSV Template

Each result row follows the template at [user_scanner/core/result.py:26]():

```python
CSV_TEMPLATE = "{username},{category},{site_name},{status},{url},{reason}"
```

Unlike JSON, the CSV format does not rename the `username` field for email scans—the column name remains `username` regardless of scan type.

**Sources:** [user_scanner/core/result.py:26-27, 126-127](), [user_scanner/core/formatter.py:5, 27-28]()

---

## File Export with `-o`

The `-o` or `--output` flag saves results to a file. When combined with `-f`, it determines the output format.

### Basic Usage

```bash
# JSON export
user-scanner -u john_doe -f json -o results.json

# CSV export
user-scanner -u john_doe -f csv -o results.csv
```

If `-f` is omitted with `-o`, the default format is JSON.

**Sources:** [user_scanner/__main__.py:89]()

### Merge Strategies

When the output file already exists, user-scanner implements format-specific merge strategies to support incremental scanning.

#### JSON Merge Strategy

For JSON files, the tool:
1. Reads the existing file at [user_scanner/__main__.py:300-305]()
2. Validates it contains a JSON array of objects
3. Parses new results from the current scan at [user_scanner/__main__.py:307-309]()
4. Appends new items to the existing array using `list.extend()`
5. Writes the merged array back with proper formatting

```python
# Simplified merge logic from __main__.py:298-312
data = []
try:
    with open(args.output, "r", encoding="utf-8") as f:
        old = json.load(f)
        if isinstance(old, list) and all(isinstance(x, dict) for x in old):
            data = old
except Exception:
    pass

new_items = json.loads(content)
if isinstance(new_items, list) and all(isinstance(x, dict) for x in new_items):
    data.extend(new_items)

with open(args.output, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
```

This strategy rewrites the entire file, ensuring valid JSON structure even after multiple scans.

**Sources:** [user_scanner/__main__.py:297-312]()

#### CSV Merge Strategy

For CSV files, the tool:
1. Checks if the file has existing content at [user_scanner/__main__.py:315-319]()
2. Opens the file in append mode (`"a"`)
3. Adds a newline separator if content exists
4. Appends new CSV rows (without re-writing the header)

```python
# Simplified merge logic from __main__.py:314-324
try:
    with open(args.output, "r", encoding="utf-8") as init_file:
        has_content = init_file.read().strip() != ""
except Exception:
    has_content = False

with open(args.output, "a", encoding="utf-8") as f:
    if has_content:
        f.write("\n")
    f.write(content)
```

This append-only strategy is more efficient than JSON merging but produces duplicate headers if the file is created empty on each run. The formatter includes the header in [user_scanner/core/formatter.py:28]().

**Sources:** [user_scanner/__main__.py:314-324](), [user_scanner/core/formatter.py:27-28]()

---

## Format Conversion Flow

The following diagram shows how scan results are transformed into different output formats:

```mermaid
graph TD
    subgraph ScanExecution["Scan Execution Layer"]
        ORCH["Orchestrators<br/>(orchestrator.py, email_orchestrator.py)"]
        MODS["Platform Modules<br/>(validate_* functions)"]
    end
    
    subgraph ResultLayer["Result Aggregation"]
        RESULT["Result Objects<br/>(Result class)"]
        RESLIST["List[Result]<br/>(results variable in __main__)"]
    end
    
    subgraph FormatConversion["Format Conversion"]
        TO_JSON["result.to_json()<br/>result.py:120-124"]
        TO_CSV["result.to_csv()<br/>result.py:126-127"]
        TO_CONSOLE["result.get_console_output()<br/>result.py:157-171"]
    end
    
    subgraph AggregateFormatters["Aggregate Formatters"]
        INTO_JSON["formatter.into_json()<br/>formatter.py:16-24"]
        INTO_CSV["formatter.into_csv()<br/>formatter.py:27-28"]
    end
    
    subgraph OutputDestinations["Output Destinations"]
        CONSOLE["Console<br/>(stdout with colorama)"]
        JSONFILE["JSON File<br/>(-o flag + merge)"]
        CSVFILE["CSV File<br/>(-o flag + append)"]
    end
    
    MODS -->|"returns"| RESULT
    ORCH -->|"collects"| RESLIST
    RESULT -->|"aggregated into"| RESLIST
    
    RESLIST -->|"for each result"| TO_JSON
    RESLIST -->|"for each result"| TO_CSV
    RESULT -->|"immediate display"| TO_CONSOLE
    
    TO_JSON -->|"combined by"| INTO_JSON
    TO_CSV -->|"combined by"| INTO_CSV
    
    TO_CONSOLE -->|"print()"| CONSOLE
    INTO_JSON -->|"__main__.py:297-312"| JSONFILE
    INTO_CSV -->|"__main__.py:314-324"| CSVFILE
```

**Diagram: Result-to-Output Transformation Pipeline**

### Key Transformation Points

1. **Result Creation**: Each platform module returns a `Result` object with `status`, `site_name`, `url`, and other fields
2. **Console Output**: The `Result.get_console_output()` method directly formats individual results for terminal display
3. **Individual Serialization**: `Result.to_json()` and `Result.to_csv()` convert single results to format-specific strings
4. **Aggregate Formatting**: `formatter.into_json()` and `formatter.into_csv()` combine multiple results with proper structure (JSON arrays, CSV headers)
5. **File Writing**: The `__main__.py` module implements merge/append logic before writing to disk

**Sources:** [user_scanner/core/result.py:106-127, 157-171](), [user_scanner/core/formatter.py:16-28](), [user_scanner/__main__.py:293-326]()

---

## Code Entity Mapping

The table below maps natural language concepts to specific code entities:

| Concept | Code Entity | File Location |
|---------|-------------|---------------|
| Console output formatting | `Result.get_console_output()` | [user_scanner/core/result.py:157-171]() |
| Console display | `Result.show()` | [user_scanner/core/result.py:173-177]() |
| Single result to JSON | `Result.to_json()` | [user_scanner/core/result.py:120-124]() |
| Single result to CSV | `Result.to_csv()` | [user_scanner/core/result.py:126-127]() |
| Multiple results to JSON | `formatter.into_json(results)` | [user_scanner/core/formatter.py:16-24]() |
| Multiple results to CSV | `formatter.into_csv(results)` | [user_scanner/core/formatter.py:27-28]() |
| JSON output flag | `-f json` argument | [user_scanner/__main__.py:87]() |
| CSV output flag | `-f csv` argument | [user_scanner/__main__.py:87]() |
| Output file path | `-o OUTPUT` argument | [user_scanner/__main__.py:89]() |
| Verbose URL display | `-v` / `--verbose` flag | [user_scanner/__main__.py:74-76]() |
| JSON merge logic | `__main__.main()` lines 297-312 | [user_scanner/__main__.py:297-312]() |
| CSV append logic | `__main__.main()` lines 314-324 | [user_scanner/__main__.py:314-324]() |
| Result list variable | `results` | [user_scanner/__main__.py:254]() |

**Sources:** [user_scanner/__main__.py:46-103, 254-326](), [user_scanner/core/result.py:120-177](), [user_scanner/core/formatter.py:1-28]()

---

## Usage Examples

### Console Output Only (Default)

```bash
user-scanner -u john_doe -c dev
```

Results print to stdout with colors, no file is created.

### Console + JSON File

```bash
user-scanner -u john_doe -f json -o scan_results.json
```

Results display in console **and** save to `scan_results.json`.

### CSV Export with Verbose URLs

```bash
user-scanner -e test@example.com -v -f csv -o emails.csv
```

Console shows URLs, CSV file includes URLs in the `url` column.

### Incremental Scanning (Multiple Runs)

```bash
# First scan: dev platforms
user-scanner -u john_doe -c dev -f json -o john_doe.json

# Second scan: social platforms (merges into existing file)
user-scanner -u john_doe -c social -f json -o john_doe.json
```

The JSON file will contain results from both scans in a single array.

**Sources:** [user_scanner/__main__.py:293-326](), [README.md:61-104]()

---

# Page: Core Architecture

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

# Page: Engine and Orchestrator

# Engine and Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_engine.py](tests/test_engine.py)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/email_orchestrator.py](user_scanner/core/email_orchestrator.py)
- [user_scanner/core/helpers.py](user_scanner/core/helpers.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)

</details>



This document describes the core execution layer of user-scanner, which orchestrates the scanning of targets (emails or usernames) across multiple platform modules. It covers the engine API used for programmatic/library access, the orchestrator functions used by the CLI, concurrency control mechanisms, and batch processing patterns.

For information about module loading and discovery, see [Module Discovery and Loading](#3.2). For details on the Result object returned by all scan operations, see [Result Model and Status System](#3.3).

---

## Overview

The user-scanner execution layer consists of two complementary systems:

1. **Engine API** (`user_scanner.core.engine`): Async-first library interface providing `check()`, `check_category()`, and `check_all()` functions for programmatic usage
2. **Orchestrator Functions**: CLI-focused execution layer split between:
   - `user_scanner.core.orchestrator`: Username scanning with ThreadPoolExecutor
   - `user_scanner.core.email_orchestrator`: Email scanning with asyncio/semaphore

Both systems delegate to platform-specific validation modules and return standardized `Result` objects. The key architectural difference is concurrency handling: the engine uses asyncio throughout, while the orchestrators adapt their concurrency model based on scan type.

**Sources**: [user_scanner/core/orchestrator.py:1-140](), [user_scanner/core/email_orchestrator.py:1-79](), [tests/test_engine.py:1-312]()

---

## Engine API Architecture

The engine module provides three primary functions for library consumers:

```mermaid
graph TD
    subgraph "Engine API (user_scanner.core.engine)"
        CHECK["check(module, target, is_email=True)"]
        CHECK_CAT["check_category(category, target, is_email=True)"]
        CHECK_ALL["check_all(target, is_email=True)"]
    end
    
    subgraph "Helpers Layer"
        LOAD_CAT["load_categories(is_email)"]
        LOAD_MOD["load_modules(category_path)"]
        FIND_CAT["find_category(module)"]
        GET_SITE["get_site_name(module)"]
    end
    
    subgraph "Module Layer"
        VALIDATE["validate_<platform>(target)"]
    end
    
    subgraph "Output"
        RESULT["Result object"]
        RESULT_LIST["List[Result]"]
    end
    
    CHECK --> VALIDATE
    CHECK --> FIND_CAT
    CHECK --> GET_SITE
    CHECK --> RESULT
    
    CHECK_CAT --> LOAD_CAT
    CHECK_CAT --> LOAD_MOD
    CHECK_CAT --> CHECK
    CHECK_CAT --> RESULT_LIST
    
    CHECK_ALL --> LOAD_CAT
    CHECK_ALL --> CHECK_CAT
    CHECK_ALL --> RESULT_LIST
    
    VALIDATE --> RESULT
```

**Engine Function Signatures**:

| Function | Parameters | Returns | Description |
|----------|-----------|---------|-------------|
| `check()` | `module: ModuleType`<br>`target: str`<br>`is_email: bool = True` | `Result` | Executes a single module's validation function, enriches result with metadata |
| `check_category()` | `category: str`<br>`target: str`<br>`is_email: bool = True` | `List[Result]` | Executes all modules in a category concurrently using asyncio.gather |
| `check_all()` | `target: str`<br>`is_email: bool = True` | `List[Result]` | Executes all modules across all categories, flattening nested results |

**Sources**: [tests/test_engine.py:50-312]()

---

## Engine Execution Flow

### check() Function

The `check()` function handles single-module execution with the following logic:

```mermaid
flowchart TD
    START["check(module, target, is_email)"]
    DETECT["Detect is_email from module.__file__ path<br/>(email_scan vs user_scan)"]
    FIND_FUNC["Search for validate_* function in module"]
    FUNC_FOUND{Function found?}
    ASYNC_CHECK{Is function async?}
    AWAIT["await func(target)"]
    CALL["result = func(target)"]
    ERROR_RESULT["Return Result.error('Function not found')"]
    ENRICH["Enrich result with:<br/>- username/email<br/>- site_name (from module name)<br/>- category (from path)<br/>- is_email flag"]
    RETURN["Return enriched Result"]
    
    START --> DETECT
    DETECT --> FIND_FUNC
    FIND_FUNC --> FUNC_FOUND
    FUNC_FOUND -->|No| ERROR_RESULT
    FUNC_FOUND -->|Yes| ASYNC_CHECK
    ASYNC_CHECK -->|Yes| AWAIT
    ASYNC_CHECK -->|No| CALL
    AWAIT --> ENRICH
    CALL --> ENRICH
    ERROR_RESULT --> ENRICH
    ENRICH --> RETURN
```

The engine automatically detects whether a module is for email or username scanning by inspecting `module.__file__` for `"email_scan"` or `"user_scan"` in the path ([tests/test_engine.py:100-123]()). If `is_email` is not explicitly provided, it defaults to `True`.

**Metadata Enrichment**: The engine calls `get_site_name(module)` to extract a human-readable platform name (e.g., "GitHub", "X (Twitter)") and `find_category(module)` to determine the category (e.g., "Dev", "Social"). These values are injected into the `Result` object via `result.update()` ([tests/test_engine.py:138-150]()).

**Sources**: [tests/test_engine.py:52-150](), [user_scanner/core/helpers.py:13-18](), [user_scanner/core/helpers.py:60-71]()

---

### check_category() Function

Executes all modules within a specified category concurrently:

```mermaid
flowchart TD
    START["check_category(category, target, is_email)"]
    LOAD_CATS["categories = load_categories(is_email)"]
    NORMALIZE["category = category.lower()"]
    FOUND{category in categories?}
    ERROR["Raise ValueError:<br/>'Category not found in email_scan/user_scan'"]
    GET_PATH["category_path = categories[category]"]
    LOAD_MODS["modules = load_modules(category_path)"]
    EMPTY{modules is empty?}
    RETURN_EMPTY["Return []"]
    GATHER["tasks = [check(m, target) for m in modules]<br/>results = await asyncio.gather(*tasks)"]
    RETURN["Return flattened List[Result]"]
    
    START --> LOAD_CATS
    LOAD_CATS --> NORMALIZE
    NORMALIZE --> FOUND
    FOUND -->|No| ERROR
    FOUND -->|Yes| GET_PATH
    GET_PATH --> LOAD_MODS
    LOAD_MODS --> EMPTY
    EMPTY -->|Yes| RETURN_EMPTY
    EMPTY -->|No| GATHER
    GATHER --> RETURN
```

The function performs case-insensitive category matching ([tests/test_engine.py:192-206]()) and raises a `ValueError` with a descriptive message if the category doesn't exist ([tests/test_engine.py:220-237]()).

**Concurrency**: Uses `asyncio.gather()` to execute all module checks in parallel, waiting for all to complete before returning results.

**Sources**: [tests/test_engine.py:153-237](), [user_scanner/core/helpers.py:35-46]()

---

### check_all() Function

Scans the target across all categories:

```mermaid
flowchart TD
    START["check_all(target, is_email)"]
    LOAD_CATS["categories = load_categories(is_email)"]
    LOOP["For each category in categories"]
    CHECK_CAT["results = await check_category(cat, target, is_email)"]
    FLATTEN["Flatten nested List[List[Result]] into List[Result]"]
    RETURN["Return aggregated List[Result]"]
    
    START --> LOAD_CATS
    LOAD_CATS --> LOOP
    LOOP --> CHECK_CAT
    CHECK_CAT --> FLATTEN
    FLATTEN --> RETURN
```

This function loads all categories for the specified scan type (email or username), then delegates to `check_category()` for each one. Results are flattened from nested lists into a single list ([tests/test_engine.py:280-293]()).

**Error Propagation**: If any category scan raises an exception, it propagates immediately, halting execution ([tests/test_engine.py:296-312]()).

**Sources**: [tests/test_engine.py:240-312]()

---

## CLI Orchestrator Functions

The CLI uses a separate orchestration layer optimized for console output and progress display:

```mermaid
graph TB
    subgraph "CLI Entry (__main__.py)"
        MAIN["main()"]
        ARGS["Parse args<br/>(username/email, module/category)"]
    end
    
    subgraph "User Orchestrator (orchestrator.py)"
        RUN_MOD["run_user_module(module, username)"]
        RUN_CAT["run_user_category(category_path, username)"]
        RUN_FULL["run_user_full(username)"]
        WORKER["_worker_single(module, username)"]
        THREAD_POOL["ThreadPoolExecutor(max_workers=10)"]
    end
    
    subgraph "Email Orchestrator (email_orchestrator.py)"
        RUN_EMAIL_MOD["run_email_module_batch(module, email)"]
        RUN_EMAIL_CAT["run_email_category_batch(category_path, email)"]
        RUN_EMAIL_FULL["run_email_full_batch(email)"]
        ASYNC_WORKER["_async_worker(module, email, semaphore)"]
        RUN_BATCH["_run_batch(modules, email)"]
        SEMAPHORE["Semaphore(MAX_CONCURRENT_REQUESTS=15)"]
    end
    
    MAIN --> ARGS
    ARGS -->|username + module| RUN_MOD
    ARGS -->|username + category| RUN_CAT
    ARGS -->|username only| RUN_FULL
    ARGS -->|email + module| RUN_EMAIL_MOD
    ARGS -->|email + category| RUN_EMAIL_CAT
    ARGS -->|email only| RUN_EMAIL_FULL
    
    RUN_MOD --> WORKER
    RUN_CAT --> THREAD_POOL
    THREAD_POOL --> WORKER
    RUN_FULL --> RUN_CAT
    
    RUN_EMAIL_MOD --> RUN_BATCH
    RUN_EMAIL_CAT --> RUN_BATCH
    RUN_EMAIL_FULL --> RUN_BATCH
    RUN_BATCH --> SEMAPHORE
    SEMAPHORE --> ASYNC_WORKER
```

**Sources**: [user_scanner/__main__.py:256-292](), [user_scanner/core/orchestrator.py:11-69](), [user_scanner/core/email_orchestrator.py:15-78]()

---

## User Orchestrator (Username Scanning)

The user orchestrator uses synchronous execution with threading for username scans:

### _worker_single() Function

Core worker that executes a single module's validation function:

```python
# Simplified logic from orchestrator.py:11-30
def _worker_single(module: ModuleType, username: str) -> Result:
    # 1. Find validate_* function
    func = next((getattr(module, f) for f in dir(module)
                 if f.startswith("validate_") and callable(getattr(module, f))), None)
    
    # 2. Get site name for display
    site_name = get_site_name(module)
    
    # 3. Execute or return error
    if not func:
        return Result.error(f"{site_name} has no validate_ function", ...)
    
    try:
        result: Result = func(username)
        result.update(site_name=site_name, username=username)
        return result
    except Exception as e:
        return Result.error(e, site_name=site_name, username=username)
```

**Sources**: [user_scanner/core/orchestrator.py:11-30]()

### run_user_category() Function

Executes all modules in a category using ThreadPoolExecutor:

```python
# From orchestrator.py:44-58
def run_user_category(category_path: Path, username: str, show_url: bool = False):
    print(f"\n{Fore.MAGENTA}== {category_name} SITES =={Style.RESET_ALL}")
    
    results = []
    modules = load_modules(category_path)
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        exec_map = executor.map(lambda m: _worker_single(m, username), modules)
        for result in exec_map:
            result.update(category=category_name)
            results.append(result)
            result.show(show_url=show_url)  # Immediate console output
    
    return results
```

**Key Design Choice**: Uses `executor.map()` which maintains result order and blocks until all tasks complete. Results are printed immediately as they arrive via `result.show()` ([user_scanner/core/orchestrator.py:44-58]()).

**Sources**: [user_scanner/core/orchestrator.py:44-58]()

---

## Email Orchestrator (Email Scanning)

The email orchestrator uses pure asyncio for email scans, optimized for I/O-bound operations:

### Concurrency Control with Semaphore

```python
# From email_orchestrator.py:12-13
MAX_CONCURRENT_REQUESTS = 15

# From email_orchestrator.py:15-42
async def _async_worker(module: ModuleType, email: str, sem: asyncio.Semaphore):
    async with sem:  # Limit concurrent requests
        func = getattr(module, func_name)
        
        try:
            res = func(email)
            result = await res if asyncio.iscoroutine(res) else res
        except Exception as e:
            result = Result.error(e)
        
        return result.update(**params).show(show_url=show_url)
```

The semaphore limits concurrent HTTP requests to 15, preventing rate limiting and resource exhaustion ([user_scanner/core/email_orchestrator.py:12-42]()).

**Async Detection**: The worker checks if `func(email)` returns a coroutine using `asyncio.iscoroutine()`, allowing it to handle both sync and async validation functions ([user_scanner/core/email_orchestrator.py:36-37]()).

### Batch Execution with asyncio.gather()

```python
# From email_orchestrator.py:44-53
async def _run_batch(modules: List[ModuleType], email: str):
    sem = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
    tasks = []
    for module in modules:
        tasks.append(_async_worker(module, email, sem, show_url))
    
    if not tasks:
        return []
    return list(await asyncio.gather(*tasks))
```

Uses `asyncio.gather()` to execute all tasks concurrently, subject to the semaphore limit. The semaphore ensures at most 15 HTTP requests are in-flight at any time ([user_scanner/core/email_orchestrator.py:44-53]()).

**Sources**: [user_scanner/core/email_orchestrator.py:12-53]()

---

## Concurrency Model Comparison

| Aspect | User Orchestrator | Email Orchestrator |
|--------|-------------------|-------------------|
| **Concurrency Primitive** | `ThreadPoolExecutor` | `asyncio.gather()` + `Semaphore` |
| **Max Workers** | 10 threads | 15 concurrent requests |
| **Execution Model** | Thread pool with blocking I/O | Async/await with non-blocking I/O |
| **Module Support** | Sync functions only | Both sync and async functions |
| **Console Output** | Immediate (printed as tasks complete) | Immediate (printed from within async worker) |
| **Use Case** | Username availability checks (simpler APIs) | Email validation (often multi-step flows) |

The different concurrency models reflect the nature of the underlying operations:
- Username checks are typically simple GET requests with status code inspection
- Email checks often require multi-step flows (CSRF token extraction, form submission) that benefit from async/await patterns

**Sources**: [user_scanner/core/orchestrator.py:51](), [user_scanner/core/email_orchestrator.py:12]()

---

## Batch Processing Flow

Both orchestrators support three levels of batch processing:

```mermaid
flowchart TD
    START["Target Input<br/>(single or file-based)"]
    TARGET_LOOP["For each target in targets"]
    DELAY{"delay > 0?"}
    SLEEP["time.sleep(delay)"]
    SCOPE{"Scan Scope"}
    
    MODULE["Single Module<br/>run_*_module()"]
    CATEGORY["Category<br/>run_*_category()"]
    FULL["Full Scan<br/>run_*_full()"]
    
    EXECUTE["Execute scan<br/>(Thread pool or asyncio)"]
    RESULTS["Collect results<br/>results.extend(scan_results)"]
    OUTPUT["Format & save output<br/>(JSON/CSV/console)"]
    
    START --> TARGET_LOOP
    TARGET_LOOP --> DELAY
    DELAY -->|Yes| SLEEP
    DELAY -->|No| SCOPE
    SLEEP --> SCOPE
    
    SCOPE -->|--module| MODULE
    SCOPE -->|--category| CATEGORY
    SCOPE -->|default| FULL
    
    MODULE --> EXECUTE
    CATEGORY --> EXECUTE
    FULL --> EXECUTE
    
    EXECUTE --> RESULTS
    RESULTS --> TARGET_LOOP
    TARGET_LOOP -->|All targets processed| OUTPUT
```

**Delay Between Targets**: The CLI supports a `--delay` flag to insert sleep intervals between consecutive targets, preventing server overload when scanning bulk lists ([user_scanner/__main__.py:257-258]()).

**Result Accumulation**: Results from all targets and modules are accumulated in a single list (`results = []`), then passed to the formatter for JSON/CSV export or console display ([user_scanner/__main__.py:254](), [user_scanner/__main__.py:293-326]()).

**Sources**: [user_scanner/__main__.py:254-326]()

---

## Helper Function Integration

The orchestrators delegate to helper functions in `user_scanner.core.helpers`:

| Helper Function | Purpose | Used By |
|----------------|---------|---------|
| `load_categories(is_email)` | Returns `Dict[str, Path]` of category names to paths | All orchestrators, engine |
| `load_modules(category_path)` | Returns `List[ModuleType]` of Python modules in category | All orchestrators, engine |
| `get_site_name(module)` | Extracts human-readable site name from module | Orchestrators, engine |
| `find_category(module)` | Infers category from module's `__file__` path | Orchestrators, engine |
| `find_module(name, is_email)` | Searches all categories for a module by name | CLI entry point |

**Dynamic Module Loading**: Modules are loaded using `importlib.util.spec_from_file_location()` and `exec_module()`, enabling the plugin architecture where new platforms are added by simply dropping a `.py` file in the appropriate category folder ([user_scanner/core/helpers.py:20-32]()).

**Sources**: [user_scanner/core/helpers.py:13-71]()

---

## Error Handling and Resilience

Both the engine and orchestrators implement graceful error handling:

### Module-Level Errors

If a validation function raises an exception, it's caught and converted to `Result.error()`:

```python
# From orchestrator.py:28-29
except Exception as e:
    return Result.error(e, site_name=site_name, username=username)
```

This ensures one failing module doesn't halt the entire scan. The error is displayed with a yellow `[!]` icon and includes the exception message ([user_scanner/core/result.py:141-156]()).

### Missing Validation Functions

If a module lacks a `validate_*` function, a descriptive error is returned:

```python
# From orchestrator.py:18-22
if not func:
    return Result.error(
        f"{site_name} has no validate_ function",
        site_name=site_name,
        username=username,
    )
```

**Sources**: [user_scanner/core/orchestrator.py:18-29](), [user_scanner/core/email_orchestrator.py:35-40]()

---

## Integration with Proxy System

The orchestrators integrate with the global `ProxyManager` (see [Proxy Management](#6.1)) via helper functions:

```python
# From helpers.py:189-194
def get_proxy() -> Optional[str]:
    """Get the next proxy from the global proxy manager."""
    if _proxy_manager:
        return _proxy_manager.get_next_proxy()
    return None
```

The `make_request()` wrapper in `orchestrator.py` automatically fetches the next proxy via `get_proxy()` for each HTTP request ([user_scanner/core/orchestrator.py:88-97]()). This enables transparent proxy rotation across all username validation modules.

Email validation modules must explicitly pass the proxy to their HTTP clients, as the email orchestrator doesn't provide a centralized request wrapper.

**Sources**: [user_scanner/core/helpers.py:189-201](), [user_scanner/core/orchestrator.py:72-98]()

---

## Summary

The Engine and Orchestrator layer provides two execution interfaces:

1. **Engine API** (`check`, `check_category`, `check_all`): Pure asyncio interface for library consumers, tested in [tests/test_engine.py:1-312]()
2. **CLI Orchestrators**: Optimized for console output with ThreadPoolExecutor (username) or asyncio+semaphore (email)

Both systems:
- Dynamically load and execute platform validation modules
- Enrich results with metadata (site_name, category, is_email)
- Handle errors gracefully without halting scans
- Support three scope levels (module, category, full)
- Integrate with proxy rotation for rate limit mitigation

The dual concurrency models (threads vs async) reflect the operational characteristics of username vs. email validation workflows.

**Sources**: [user_scanner/core/orchestrator.py:1-140](), [user_scanner/core/email_orchestrator.py:1-79](), [tests/test_engine.py:1-312](), [user_scanner/__main__.py:254-292]()

---

# Page: Module Discovery and Loading

# Module Discovery and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/core/email_orchestrator.py](user_scanner/core/email_orchestrator.py)
- [user_scanner/core/helpers.py](user_scanner/core/helpers.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This document describes the dynamic module discovery and loading system that enables user-scanner's plugin architecture. The system uses filesystem introspection to automatically discover platform modules organized in category directories, eliminating the need for central registration or configuration files.

For information about how loaded modules are executed, see [Engine and Orchestrator](#3.1). For details on the module interface contract, see [Module Structure and Conventions](#8.1).

---

## Overview of the Discovery System

The module loading system operates through three core functions defined in [`user_scanner/core/helpers.py`](). These functions work together to:

1. **Discover categories**: Scan the filesystem for category directories under `email_scan/` or `user_scan/`
2. **Load modules**: Import Python modules from category directories using `importlib`
3. **Detect mode**: Automatically determine if a module is for email or username scanning based on its file path

This architecture enables contributors to add new platform support by simply placing a Python file in the appropriate category directory—no imports, no registration, no central manifest.

**Sources**: [user_scanner/core/helpers.py:1-202](), [README.md:185-200]()

---

## Filesystem Organization and Naming Conventions

The system expects a strict directory hierarchy:

```
user_scanner/
├── email_scan/          # Email OSINT modules
│   ├── dev/             # Developer platforms
│   ├── social/          # Social networks
│   ├── creator/         # Creator platforms
│   ├── pipeline/        # Marketing automation
│   └── ...
├── user_scan/           # Username availability modules
│   ├── dev/             # Developer platforms
│   ├── social/          # Social networks
│   ├── creator/         # Creator platforms
│   ├── gaming/          # Gaming platforms
│   ├── community/       # Forums and communities
│   └── ...
└── core/
    ├── helpers.py       # Module loading logic
    ├── engine.py        # Execution engine
    └── ...
```

### Directory Naming Rules

| Directory Type | Naming Convention | Example |
|----------------|-------------------|---------|
| Root scan folders | `email_scan` or `user_scan` | Fixed names |
| Category folders | Lowercase, single word | `dev`, `social`, `creator` |
| Module files | `<platform>.py` | `github.py`, `mastodon.py` |
| Function names | `validate_<platform>` | `validate_github()`, `validate_mastodon()` |

**Excluded directories**: Any folder named `cli`, `utils`, `core`, or containing `__` (like `__pycache__`) is automatically skipped during discovery.

**Sources**: [user_scanner/core/helpers.py:35-46](), [README.md:185-200]()

---

## Category Discovery Process

### Diagram: Category Discovery Flow

```mermaid
graph TD
    Start["load_categories(is_email)"]
    Determine["Determine root folder<br/>is_email=True → 'email_scan'<br/>is_email=False → 'user_scan'"]
    GetRoot["root = Path(__file__).parent.parent / folder_name"]
    Iterate["Iterate root.iterdir()"]
    Check{"Is directory AND<br/>not in ['cli', 'utils', 'core'] AND<br/>no '__' in name?"}
    AddCategory["categories[subfolder.name] = subfolder.resolve()"]
    Return["Return Dict[str, Path]"]
    
    Start --> Determine
    Determine --> GetRoot
    GetRoot --> Iterate
    Iterate --> Check
    Check -->|Yes| AddCategory
    Check -->|No| Iterate
    AddCategory --> Iterate
    Iterate -->|Done| Return
```

### Implementation: `load_categories()`

The `load_categories()` function is defined in [user_scanner/core/helpers.py:35-46]():

```python
def load_categories(is_email: bool = False) -> Dict[str, Path]:
    folder_name = "email_scan" if is_email else "user_scan"
    root = Path(__file__).resolve().parent.parent / folder_name
    categories = {}

    for subfolder in root.iterdir():
        if subfolder.is_dir() and \
                subfolder.name.lower() not in ["cli", "utils", "core"] and \
                "__" not in subfolder.name:
            categories[subfolder.name] = subfolder.resolve()

    return categories
```

### Return Value

The function returns a dictionary mapping category names to their absolute filesystem paths:

```python
{
    "dev": Path("/path/to/user_scanner/email_scan/dev"),
    "social": Path("/path/to/user_scanner/email_scan/social"),
    "creator": Path("/path/to/user_scanner/email_scan/creator"),
    ...
}
```

**Sources**: [user_scanner/core/helpers.py:35-46](), [tests/test_engine.py:158-188]()

---

## Module Loading Process

### Diagram: Module Loading Flow

```mermaid
graph TD
    Start["load_modules(category_path)"]
    Glob["Iterate category_path.glob('*.py')"]
    Skip{"file.name == '__init__.py'?"}
    CreateSpec["spec = spec_from_file_location(file.stem, str(file))"]
    ValidSpec{"spec and spec.loader<br/>exist?"}
    CreateModule["module = module_from_spec(spec)"]
    ExecModule["spec.loader.exec_module(module)"]
    Append["modules.append(module)"]
    Return["Return List[ModuleType]"]
    
    Start --> Glob
    Glob --> Skip
    Skip -->|Yes| Glob
    Skip -->|No| CreateSpec
    CreateSpec --> ValidSpec
    ValidSpec -->|No| Glob
    ValidSpec -->|Yes| CreateModule
    CreateModule --> ExecModule
    ExecModule --> Append
    Append --> Glob
    Glob -->|Done| Return
```

### Implementation: `load_modules()`

The `load_modules()` function is defined in [user_scanner/core/helpers.py:20-32]():

```python
def load_modules(category_path: Path) -> List[ModuleType]:
    modules = []
    for file in category_path.glob("*.py"):
        if file.name == "__init__.py":
            continue
        spec = importlib.util.spec_from_file_location(file.stem, str(file))
        if spec is None or spec.loader is None:
            continue
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        modules.append(module)
    return modules
```

### Loading Mechanics

| Step | Function | Purpose |
|------|----------|---------|
| 1. Glob | `category_path.glob("*.py")` | Find all Python files |
| 2. Filter | `if file.name == "__init__.py": continue` | Skip package init files |
| 3. Create Spec | `spec_from_file_location(file.stem, str(file))` | Create module specification |
| 4. Validate | `if spec is None or spec.loader is None: continue` | Skip invalid modules |
| 5. Instantiate | `module_from_spec(spec)` | Create module object |
| 6. Execute | `spec.loader.exec_module(module)` | Run module code to populate namespace |
| 7. Collect | `modules.append(module)` | Add to return list |

The use of `importlib.util.spec_from_file_location()` allows loading modules directly from filesystem paths without requiring them to be in `sys.path` or have proper package structure.

**Sources**: [user_scanner/core/helpers.py:20-32](), [user_scanner/core/email_orchestrator.py:63-64]()

---

## Path-Based Mode Detection

The system automatically determines whether a module is for email scanning or username scanning by analyzing its `__file__` attribute:

### Detection Logic

```python
# In engine.py, the is_email flag is determined by checking the module's path
module_file = module.__file__
if "email_scan" in module_file:
    is_email = True
elif "user_scan" in module_file:
    is_email = False
```

### Diagram: Path to Behavior Mapping

```mermaid
graph LR
    ModulePath["module.__file__"]
    EmailCheck{"Contains 'email_scan'?"}
    UserCheck{"Contains 'user_scan'?"}
    EmailMode["is_email = True<br/>Status: Registered/Not Registered"]
    UserMode["is_email = False<br/>Status: Available/Taken"]
    Default["Default handling"]
    
    ModulePath --> EmailCheck
    EmailCheck -->|Yes| EmailMode
    EmailCheck -->|No| UserCheck
    UserCheck -->|Yes| UserMode
    UserCheck -->|No| Default
```

### Example Path Analysis

| Module Path | Detected Mode | Status Labels |
|-------------|---------------|---------------|
| `/path/email_scan/dev/github.py` | `is_email=True` | Registered / Not Registered |
| `/path/user_scan/social/twitter.py` | `is_email=False` | Available / Taken |
| `/path/email_scan/creator/patreon.py` | `is_email=True` | Registered / Not Registered |
| `/path/user_scan/gaming/roblox.py` | `is_email=False` | Available / Taken |

This path-based detection is tested extensively in [tests/test_engine.py:100-123](), where stub modules with different paths verify the automatic mode selection.

**Sources**: [tests/test_engine.py:30-47](), [tests/test_engine.py:100-123]()

---

## Module Search Functions

### `find_module()`: Locate Module by Name

The `find_module()` function searches across all categories for a module with a specific name, defined in [user_scanner/core/helpers.py:49-57]():

```python
def find_module(name: str, is_email: bool = False) -> List[ModuleType]:
    name = name.lower()

    return [
        module
        for category_path in load_categories(is_email).values()
        for module in load_modules(category_path)
        if module.__name__.split(".")[-1].lower() == name
    ]
```

**Behavior**:
- Case-insensitive search: `find_module("GitHub")` matches `github.py`
- Returns list (may contain multiple matches if same name exists in different categories)
- Searches only in `email_scan/` or `user_scan/` based on `is_email` parameter
- Module name extracted from `module.__name__` (e.g., `"github"` from full name `"user_scanner.email_scan.dev.github"`)

**Usage in CLI**: When the user specifies `-m github`, the CLI calls `find_module("github", is_email=...)` to locate the module across all categories without requiring the user to specify which category.

### `find_category()`: Extract Category from Module

The `find_category()` function determines which category a module belongs to by examining its file path, defined in [user_scanner/core/helpers.py:60-70]():

```python
def find_category(module: ModuleType) -> str | None:
    module_file = getattr(module, '__file__', None)
    if not module_file:
        return None

    category = Path(module_file).parent.name.lower()
    if category in load_categories(False) or category in load_categories(True):
        return category.capitalize()

    return None
```

**Behavior**:
- Extracts parent directory name from `module.__file__`
- Validates that directory is a recognized category
- Returns capitalized category name: `"Dev"`, `"Social"`, `"Creator"`
- Returns `None` if module path doesn't match expected structure

**Usage in Engine**: The engine calls `find_category(module)` to enrich Result objects with category metadata for display and filtering purposes. See [user_scanner/core/email_orchestrator.py:19]().

**Sources**: [user_scanner/core/helpers.py:49-70](), [user_scanner/core/email_orchestrator.py:19]()

---

## Integration with Engine Execution

### Diagram: Discovery to Execution Flow

```mermaid
graph TD
    UserCommand["User command:<br/>user-scanner -u john -c dev"]
    LoadCats["engine: load_categories(is_email=False)"]
    GetCatPath["categories['dev'] → Path"]
    LoadMods["engine: load_modules(cat_path)"]
    ModuleList["List of ModuleType objects<br/>[github_mod, gitlab_mod, ...]"]
    CheckFunc["For each module:<br/>check(module, 'john')"]
    GetFunc["func_name = 'validate_github'<br/>func = getattr(module, func_name)"]
    Execute["result = await func('john')"]
    Enrich["result.update(site_name='Github',<br/>category='Dev', is_email=False)"]
    
    UserCommand --> LoadCats
    LoadCats --> GetCatPath
    GetCatPath --> LoadMods
    LoadMods --> ModuleList
    ModuleList --> CheckFunc
    CheckFunc --> GetFunc
    GetFunc --> Execute
    Execute --> Enrich
```

### Code Path Example

When a user runs `user-scanner -u john_doe -c dev`:

1. **CLI parses arguments** in [user_scanner/__main__.py]()
2. **Engine loads categories**: `categories = load_categories(is_email=False)`
3. **Engine gets category path**: `dev_path = categories["dev"]`
4. **Engine loads modules**: `modules = load_modules(dev_path)`
5. **Engine iterates modules**: For each `module` in `modules`:
   - Extract function name: `validate_github`, `validate_gitlab`, etc.
   - Call function: `result = await validate_github("john_doe")`
   - Enrich result with metadata
6. **Results are formatted and displayed**

This flow is orchestrated by functions in [user_scanner/core/engine.py]() which call the helper functions documented here.

**Sources**: [user_scanner/core/helpers.py:1-202](), [tests/test_engine.py:154-188]()

---

## Plugin Architecture Benefits

### Zero-Configuration Module Addition

The dynamic discovery system provides several architectural advantages:

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| **No Central Registry** | Modules discovered via filesystem scan | Add platform by creating single file |
| **Automatic Categorization** | Category inferred from directory structure | Logical organization without metadata |
| **Mode Detection** | Path parsing (`email_scan` vs `user_scan`) | Single codebase serves dual purposes |
| **Naming Convention** | Function name derived from filename | Predictable interface without imports |
| **Lazy Loading** | Modules loaded only when needed | Fast startup time |

### Adding a New Platform Module

To add support for a new platform (e.g., "example.com"):

1. **Choose mode**: Email scanning or username availability?
2. **Choose category**: Is it a dev platform, social network, creator platform, etc.?
3. **Create file**: Place `example.py` in appropriate directory:
   - Email: `user_scanner/email_scan/social/example.py`
   - Username: `user_scanner/user_scan/social/example.py`
4. **Implement function**: Define `validate_example(target)` that returns a `Result` object
5. **Done**: The module is automatically discovered and integrated

No changes needed to:
- Import statements
- Configuration files
- Central module registries
- Engine or orchestrator code

### Discovery Performance

The discovery system scans the filesystem once per category request. With typical deployments having ~10 categories and ~10 modules per category:

- `load_categories()`: Single `iterdir()` call on root folder (~10 entries)
- `load_modules()`: Single `glob("*.py")` call per category (~10 files)
- Total filesystem operations: ~20 per full scan

Modules are loaded using `importlib` which caches the compiled bytecode in `__pycache__/`, making subsequent loads fast.

**Sources**: [README.md:185-202](), [CONTRIBUTING.md:1-100]()

---

## Testing the Discovery System

The discovery system is tested through unit tests that verify:

### Category Discovery Tests

[tests/test_engine.py:158-188]() tests that:
- `load_categories()` respects the `is_email` parameter
- Category lookups are case-insensitive
- Invalid category names raise appropriate errors

### Module Loading Tests

[tests/test_engine.py:52-75]() tests that:
- Async validation functions are awaited correctly
- Sync validation functions execute normally
- Missing validation functions return error results
- Module exceptions are caught and converted to error results

### Path Detection Tests

[tests/test_engine.py:100-123]() tests that:
- `email_scan` paths result in `is_email=True`
- `user_scan` paths result in `is_email=False`
- Category extraction works correctly from module paths

### Mock Module Structure

Test fixtures create stub modules with controlled `__file__` attributes to simulate different filesystem locations:

```python
@pytest.fixture
def github_stub():
    module = ModuleType("github")
    module.__file__ = "/some/path/email_scan/dev/github.py"
    return module
```

This allows testing the discovery logic without requiring actual filesystem setup.

**Sources**: [tests/test_engine.py:29-48](), [tests/test_engine.py:52-123]()

---

## Summary

The module discovery and loading system provides user-scanner's plugin architecture through:

1. **`load_categories(is_email)`**: Discovers category directories from filesystem
2. **`load_modules(category_path)`**: Imports Python modules using `importlib`
3. **Path-based detection**: Automatically determines email vs username mode
4. **`find_module(name, is_email)`**: Searches for modules by name across categories
5. **`find_category(module)`**: Extracts category from module file path

This design enables zero-configuration module addition—contributors simply place a Python file in the appropriate category directory, and the system automatically integrates it into the scanning workflow.

**Sources**: [user_scanner/core/helpers.py:1-202](), [README.md:185-202](), [tests/test_engine.py:1-312]()

---

# Page: Result Model and Status System

# Result Model and Status System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_formatter.py](tests/test_formatter.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_update.py](tests/test_update.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/formatter.py](user_scanner/core/formatter.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)

</details>



This document defines the `Result` class and `Status` enum, which serve as the universal output contract for all scanning operations in user-scanner. Every module returns a `Result` object, enabling consistent processing regardless of the platform being scanned.

For information about how modules create Results during validation, see [Module Structure and Conventions](#8.1). For details on how Results are formatted for output, see [Output Formats and Export](#2.3).

---

## Overview

The Result model provides a standardized way to represent scan outcomes across 100+ platform-specific modules. The system uses a three-state status model (`AVAILABLE`, `TAKEN`, `ERROR`) that adapts its semantic meaning based on the scan type (email vs. username).

**Key Components:**
- **`Status` enum**: Three-state model defined in [user_scanner/core/result.py:38-52]()
- **`Result` class**: Container for scan outcomes with enrichment capabilities [user_scanner/core/result.py:54-178]()
- **Factory methods**: `taken()`, `available()`, `error()` for creating Results
- **Output methods**: `to_json()`, `to_csv()`, `get_console_output()` for formatting

```mermaid
graph TB
    subgraph "Result Creation"
        FACTORY["Result.taken()<br/>Result.available()<br/>Result.error()<br/>Result.from_number()"]
    end
    
    subgraph "Result Object"
        RESULT["Result instance<br/>Fields: status, reason, username,<br/>site_name, category, url, is_email"]
    end
    
    subgraph "Result Enrichment"
        UPDATE["result.update()<br/>Adds metadata:<br/>site_name, category, url"]
    end
    
    subgraph "Result Output"
        CONSOLE["get_console_output()<br/>show()"]
        JSON["to_json()"]
        CSV["to_csv()"]
        DICT["as_dict()"]
    end
    
    FACTORY --> RESULT
    RESULT --> UPDATE
    UPDATE --> CONSOLE
    UPDATE --> JSON
    UPDATE --> CSV
    UPDATE --> DICT
```

**Sources:** [user_scanner/core/result.py:1-178](), [user_scanner/core/orchestrator.py:11-30]()

---

## Status Enum and Semantic Mapping

The `Status` enum defines three possible states, with semantic meanings that change based on whether the scan is for email registration or username availability.

### Status Values

| Enum Value | Numeric Value | Username Scan Meaning | Email Scan Meaning |
|------------|---------------|----------------------|-------------------|
| `Status.TAKEN` | 0 | Username is taken/in-use | Email is registered |
| `Status.AVAILABLE` | 1 | Username is available | Email is not registered |
| `Status.ERROR` | 2 | Error occurred | Error occurred |

**Implementation:** [user_scanner/core/result.py:38-42]()

### Status Label Generation

The `to_label()` method generates human-readable labels based on the `is_email` flag:

```mermaid
graph TD
    STATUS["Status.to_label(is_email)"]
    
    ERROR_CHECK{"status == ERROR?"}
    EMAIL_CHECK{"is_email?"}
    
    ERROR_LABEL["Return: 'Error'"]
    EMAIL_TAKEN["Return: 'Registered'"]
    EMAIL_NOT["Return: 'Not Registered'"]
    USER_TAKEN["Return: 'Taken'"]
    USER_AVAIL["Return: 'Available'"]
    
    STATUS --> ERROR_CHECK
    ERROR_CHECK -->|Yes| ERROR_LABEL
    ERROR_CHECK -->|No| EMAIL_CHECK
    
    EMAIL_CHECK -->|Yes + TAKEN| EMAIL_TAKEN
    EMAIL_CHECK -->|Yes + AVAILABLE| EMAIL_NOT
    EMAIL_CHECK -->|No + TAKEN| USER_TAKEN
    EMAIL_CHECK -->|No + AVAILABLE| USER_AVAIL
```

**Implementation:** [user_scanner/core/result.py:43-48]()

**Sources:** [user_scanner/core/result.py:38-52](), [tests/test_result.py:4-7]()

---

## Result Class Structure

The `Result` class contains all information about a scan outcome. It is initialized with a status and optional reason, then enriched with metadata as it flows through the system.

### Field Definitions

| Field | Type | Purpose | Default Value |
|-------|------|---------|---------------|
| `status` | `Status` | Scan outcome state | Required |
| `reason` | `str` or `Exception` | Explanation for status | `None` |
| `username` | `str` | Target username/email | `None` |
| `site_name` | `str` | Platform display name | `None` |
| `category` | `str` | Platform category (dev/social/etc) | `None` |
| `url` | `str` | Platform URL (for verbose output) | `""` |
| `is_email` | `bool` | Email scan vs. username scan | `False` |

**Implementation:** [user_scanner/core/result.py:54-64]()

### Result Object Lifecycle

```mermaid
graph LR
    subgraph "Phase 1: Creation"
        CREATE["Module calls:<br/>Result.taken()<br/>Result.available()<br/>Result.error()"]
    end
    
    subgraph "Phase 2: Enrichment"
        WORKER["_worker_single()<br/>Adds site_name, username"]
        ORCHESTRATOR["run_user_category()<br/>Adds category"]
    end
    
    subgraph "Phase 3: Output"
        DISPLAY["result.show()<br/>result.get_console_output()"]
        EXPORT["result.to_json()<br/>result.to_csv()"]
    end
    
    CREATE --> WORKER
    WORKER --> ORCHESTRATOR
    ORCHESTRATOR --> DISPLAY
    ORCHESTRATOR --> EXPORT
```

**Sources:** [user_scanner/core/result.py:54-91](), [user_scanner/core/orchestrator.py:11-58]()

---

## Result Creation Patterns

Results are created using factory methods that simplify common cases and provide a consistent interface.

### Factory Methods

**1. `Result.taken(reason=None, **kwargs)`**

Used when a username is taken or an email is registered. Returns a `Result` with `Status.TAKEN`.

**Implementation:** [user_scanner/core/result.py:72-74]()

**Example Usage:**
```python
# In a module validation function
if response.status_code == 200:
    return Result.taken()
```

**2. `Result.available(reason=None, **kwargs)`**

Used when a username is available or an email is not registered. Returns a `Result` with `Status.AVAILABLE`.

**Implementation:** [user_scanner/core/result.py:76-78]()

**Example Usage:**
```python
# In a module validation function
if response.status_code == 404:
    return Result.available()
```

**3. `Result.error(reason=None, **kwargs)`**

Used when an error occurs (timeout, rate limit, unexpected response). The `reason` should be an exception or error message.

**Implementation:** [user_scanner/core/result.py:80-82]()

**Example Usage:**
```python
# In exception handling
except httpx.TimeoutException as e:
    return Result.error(e)
```

**4. `Result.from_number(i: int, reason=None)`**

Converts a numeric status code to a `Result`. Used for deserializing or backwards compatibility.

**Implementation:** [user_scanner/core/result.py:84-90]()

| Input | Output Status | Notes |
|-------|--------------|-------|
| `0` | `Status.TAKEN` | - |
| `1` | `Status.AVAILABLE` | - |
| `2` | `Status.ERROR` | - |
| Other | `Status.ERROR` | Invalid values default to ERROR |

**Sources:** [user_scanner/core/result.py:72-91](), [tests/test_result.py:64-79]()

---

## Result Enrichment

Results are created with minimal information in validation modules, then progressively enriched as they flow through the orchestration layer.

### The update() Method

The `update(**kwargs)` method allows setting or modifying specific fields. It returns `self` for method chaining.

**Updateable Fields:** `username`, `site_name`, `category`, `is_email`, `url`

**Implementation:** [user_scanner/core/result.py:65-70]()

### Enrichment Flow

```mermaid
graph TD
    MODULE["Module creates Result<br/>status + reason only"]
    
    WORKER["_worker_single() enrichment<br/>result.update(site_name=..., username=...)"]
    
    CATEGORY["Category orchestrator enrichment<br/>result.update(category=...)"]
    
    URL["Optional URL enrichment<br/>result.update(url=...)"]
    
    COMPLETE["Fully enriched Result<br/>All fields populated"]
    
    MODULE --> WORKER
    WORKER --> CATEGORY
    CATEGORY --> URL
    URL --> COMPLETE
```

**Enrichment Points:**

1. **`_worker_single()`** in [user_scanner/core/orchestrator.py:11-30]()
   - Extracts `site_name` from module using `get_site_name()`
   - Sets `username` from function parameter
   - Wraps validation errors in `Result.error()`

2. **`run_user_category()`** in [user_scanner/core/orchestrator.py:44-58]()
   - Sets `category` based on directory structure
   - Example: `"Dev"`, `"Social"`, `"Creator"`

3. **Module-level enrichment**
   - Modules can add `url` via `generic_validate()` [user_scanner/core/orchestrator.py:100-113]()
   - `url` field used for verbose output (`-v` flag)

**Sources:** [user_scanner/core/result.py:65-70](), [user_scanner/core/orchestrator.py:11-58](), [tests/test_result.py:81-92]()

---

## Reason Handling

The `reason` field provides context for the scan result, especially important for error states.

### Reason Types

**String Reasons:**
- Plain text explanations
- Returned directly via `get_reason()` [user_scanner/core/result.py:98-104]()

**Exception Reasons:**
- Wrapped exceptions from HTTP requests
- Humanized via `humanize_exception()` [user_scanner/core/result.py:29-35]()
- Format: `"{ExceptionType}: {Humanized message}"`

### Exception Humanization

Common exceptions are translated to user-friendly messages:

| Exception Pattern | Humanized Message |
|------------------|-------------------|
| Contains `"10054"` | "Connection closed by remote server" |
| Contains `"11001"` | "Could not resolve hostname" |
| Other | Capitalized exception string |

**Implementation:** [user_scanner/core/result.py:29-35]()

**Example:**
```python
# Exception input
reason = httpx.TimeoutException("timeout exceeded")

# Output from get_reason()
"TimeoutException: Timeout exceeded"
```

**Sources:** [user_scanner/core/result.py:29-35](), [user_scanner/core/result.py:98-104](), [tests/test_result.py:33-44]()

---

## Output Formatting Methods

Results provide multiple output formats for different consumption scenarios: console display, JSON export, CSV export, and programmatic access.

### Console Output

The `get_console_output()` and `show()` methods generate colorized terminal output using colorama.

**Implementation:** [user_scanner/core/result.py:157-177]()

**Output Format:**
```
  {icon} {site_name} [{url}] ({username}): {status} ({reason})
```

**Color Coding:**

| Status | Username Scan Color | Email Scan Color |
|--------|-------------------|-----------------|
| `AVAILABLE` | Green | Red |
| `TAKEN` | Red | Green |
| `ERROR` | Yellow | Yellow |

**Icons:**

| Status | Username Scan | Email Scan |
|--------|--------------|-----------|
| `AVAILABLE` | `[✔]` | `[✘]` |
| `TAKEN` | `[✘]` | `[✔]` |
| `ERROR` | `[!]` | `[!]` |

**Color logic:** [user_scanner/core/result.py:141-147]()  
**Icon logic:** [user_scanner/core/result.py:149-155]()

**Example Output:**
```
  [✔] GitHub (alice): Available
  [✘] Twitter (bob): Taken
  [!] Reddit (charlie): Error (Connection closed by remote server)
```

### JSON Output

The `to_json()` method generates a formatted JSON object string suitable for array aggregation.

**Template:** [user_scanner/core/result.py:16-23]()

**Output Structure:**
```json
{
  "username": "alice",
  "category": "Dev",
  "site_name": "GitHub",
  "status": "Available",
  "url": "https://github.com/alice",
  "reason": ""
}
```

**Email Scan Modification:** The key `"username"` is replaced with `"email"` when `is_email=True` [user_scanner/core/result.py:122-124]()

**Sources:** [user_scanner/core/result.py:120-124](), [user_scanner/core/formatter.py:16-24](), [tests/test_formatter.py:29-31]()

### CSV Output

The `to_csv()` method generates a single CSV row without the header.

**Template:** [user_scanner/core/result.py:26]()

**Header:** [user_scanner/core/formatter.py:5]()
```
username,category,site_name,status,url,reason
```

**Example Row:**
```
alice,Dev,GitHub,Available,https://github.com/alice,
```

**Sources:** [user_scanner/core/result.py:126-127](), [user_scanner/core/formatter.py:27-28](), [tests/test_formatter.py:33-35]()

### Dictionary Output

The `as_dict()` method returns a Python dictionary representation, used internally by other output methods.

**Implementation:** [user_scanner/core/result.py:106-115]()

**Structure:**
```python
{
    "status": "Available",  # or "Taken", "Error", "Registered", "Not Registered"
    "reason": "",
    "username": "alice",
    "site_name": "GitHub",
    "category": "Dev",
    "url": "https://github.com/alice",
    "is_email": False
}
```

**Sources:** [user_scanner/core/result.py:106-115]()

---

## Output Formatter Integration

The `formatter` module aggregates multiple Results into batch outputs for CLI export.

```mermaid
graph TD
    RESULTS["List[Result]<br/>from scan operations"]
    
    JSON_FN["formatter.into_json(results)"]
    CSV_FN["formatter.into_csv(results)"]
    
    JSON_ARRAY["JSON array string<br/>[{...}, {...}, {...}]"]
    CSV_TABLE["CSV table string<br/>header + rows"]
    
    FILE_OUT["Write to output file<br/>-o flag"]
    
    RESULTS --> JSON_FN
    RESULTS --> CSV_FN
    
    JSON_FN --> JSON_ARRAY
    CSV_FN --> CSV_TABLE
    
    JSON_ARRAY --> FILE_OUT
    CSV_TABLE --> FILE_OUT
```

### JSON Formatter

The `into_json()` function converts a list of Results into a JSON array string with proper indentation.

**Implementation:** [user_scanner/core/formatter.py:16-24]()

**Process:**
1. Calls `result.to_json()` on each Result
2. Indents each object with 2 spaces
3. Wraps in array brackets
4. Adds commas between objects

### CSV Formatter

The `into_csv()` function converts a list of Results into a CSV table string.

**Implementation:** [user_scanner/core/formatter.py:27-28]()

**Process:**
1. Writes header row: `"username,category,site_name,status,url,reason"`
2. Calls `result.to_csv()` on each Result
3. Joins rows with newlines

**Sources:** [user_scanner/core/formatter.py:1-29](), [tests/test_formatter.py:1-36]()

---

## Integration with Orchestration Layer

Results flow through the orchestration layer, which handles creation, enrichment, and output.

### Result Creation in Orchestrator

```mermaid
graph TD
    MODULE["Module validation function<br/>Returns Result"]
    
    WORKER["_worker_single(module, username)"]
    
    GET_FUNC["Extract validate_* function<br/>from module"]
    CALL_FUNC["func(username)"]
    
    SUCCESS["Success: Result returned"]
    EXCEPTION["Exception: Wrap in Result.error()"]
    NO_FUNC["No validate_*: Result.error()"]
    
    ENRICH["result.update(<br/>site_name=...,<br/>username=...)"]
    
    RETURN["Return enriched Result"]
    
    WORKER --> GET_FUNC
    GET_FUNC -->|Found| CALL_FUNC
    GET_FUNC -->|Not found| NO_FUNC
    
    CALL_FUNC -->|Success| SUCCESS
    CALL_FUNC -->|Exception| EXCEPTION
    
    SUCCESS --> ENRICH
    EXCEPTION --> ENRICH
    NO_FUNC --> ENRICH
    
    ENRICH --> RETURN
```

**Implementation:** [user_scanner/core/orchestrator.py:11-30]()

**Key Points:**
- Module exceptions are caught and wrapped in `Result.error()`
- Missing validation functions return `Result.error()`
- Site name extracted via `get_site_name()` helper
- Result is always returned, even on failure

### Result Output in Orchestrator

**Single Module:** [user_scanner/core/orchestrator.py:32-41]()
- Calls `result.get_console_output()` and prints immediately
- Returns list with single Result

**Category Scan:** [user_scanner/core/orchestrator.py:44-58]()
- Uses `ThreadPoolExecutor` to parallelize module execution
- Calls `result.show()` for each completed module
- Accumulates Results in list

**Full Scan:** [user_scanner/core/orchestrator.py:61-69]()
- Iterates through all categories
- Delegates to `run_user_category()` for each
- Aggregates all Results

**Sources:** [user_scanner/core/orchestrator.py:11-69](), [tests/test_orchestrator.py:1-48]()

---

## Equality and Comparison

The `Result` class supports equality comparison with multiple types for convenient testing and branching logic.

### Supported Comparisons

| Comparison | Checks | Example |
|-----------|--------|---------|
| `Result == Status` | Status enum equality | `result == Status.TAKEN` |
| `Result == Result` | Status equality only | `result1 == result2` |
| `Result == int` | Numeric status value | `result == 0` |

**Implementation:** [user_scanner/core/result.py:132-139]()

**Example Usage:**
```python
result = Result.taken()

# All these are True:
result == Status.TAKEN
result == Result.taken()
result == 0
```

**Sources:** [user_scanner/core/result.py:132-139](), [tests/test_result.py:10-30]()

---

## Complete Field Reference

### Result Instance Fields

| Field | Type | Set By | Used By | Purpose |
|-------|------|--------|---------|---------|
| `status` | `Status` | Factory methods | All output methods | Primary scan outcome |
| `reason` | `str`/`Exception`/`None` | Factory methods, modules | Output methods | Explanation for status |
| `username` | `str`/`None` | `_worker_single()` | Output methods | Target being scanned |
| `site_name` | `str`/`None` | `_worker_single()` | Output methods | Platform display name |
| `category` | `str`/`None` | Category orchestrators | Output methods | Platform category |
| `url` | `str` | Validation helpers | Console output (verbose) | Platform URL |
| `is_email` | `bool` | Email orchestrators | Label generation, colors | Scan type flag |

### Output Templates

**Debug Template:** [user_scanner/core/result.py:5-13]()
```
Result {
  status: {status},
  reason: "{reason}",
  username: "{username}",
  site_name: "{site_name}",
  category: "{category}",
  url: "{url}",
  is_email: "{is_email}"
}
```

**JSON Template:** [user_scanner/core/result.py:16-23]()
```json
{
  "username": "{username}",
  "category": "{category}",
  "site_name": "{site_name}",
  "status": "{status}",
  "url": "{url}",
  "reason": "{reason}"
}
```

**CSV Template:** [user_scanner/core/result.py:26]()
```
{username},{category},{site_name},{status},{url},{reason}
```

**Sources:** [user_scanner/core/result.py:1-178](), [user_scanner/core/formatter.py:1-29]()

---

# Page: Email Scanning System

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

# Page: Email Validation Patterns

# Email Validation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [user_scanner/core/__init__.py](user_scanner/core/__init__.py)
- [user_scanner/email_scan/dev/codecademy.py](user_scanner/email_scan/dev/codecademy.py)
- [user_scanner/email_scan/dev/codepen.py](user_scanner/email_scan/dev/codepen.py)
- [user_scanner/email_scan/dev/devrant.py](user_scanner/email_scan/dev/devrant.py)
- [user_scanner/email_scan/dev/envato.py](user_scanner/email_scan/dev/envato.py)
- [user_scanner/email_scan/dev/github.py](user_scanner/email_scan/dev/github.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/dev/wordpress.py](user_scanner/email_scan/dev/wordpress.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/pipeline/hubspot.py](user_scanner/email_scan/pipeline/hubspot.py)
- [user_scanner/email_scan/shopping/naturabuy.py](user_scanner/email_scan/shopping/naturabuy.py)
- [user_scanner/email_scan/shopping/vivino.py](user_scanner/email_scan/shopping/vivino.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/email_scan/sports/marca.py](user_scanner/email_scan/sports/marca.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)

</details>



## Purpose and Scope

This page documents the technical validation patterns used by email scanning modules in `user_scanner/email_scan/`. Email validators determine if an email address is registered on a platform by probing signup pages, authentication APIs, or password reset flows. This page covers the multi-step flows, CSRF token extraction, API-based validation, response parsing strategies, and error handling patterns common across the 50+ email scanning modules.

For information about the categories of email scanning platforms, see [Email Platform Categories](#4.2). For detailed walkthroughs of representative email validators, see [Notable Email Modules](#4.3). For username validation patterns (which differ significantly), see [Username Validation Patterns](#5.1).

---

## Validation Pattern Architecture

Email validation modules implement one of four primary patterns depending on the target platform's authentication architecture. All patterns use `httpx.AsyncClient` for HTTP/2 support and return standardized `Result` objects.

```mermaid
graph TB
    subgraph "Email Validation Entry"
        VALIDATE["validate_<platform>(email: str)"]
        INTERNAL["_check(email: str)"]
    end
    
    subgraph "Pattern Selection"
        MULTI["Multi-Step CSRF Pattern"]
        API["Direct API Pattern"]
        LOGIN["Login Probe Pattern"]
        GRAPHQL["GraphQL API Pattern"]
    end
    
    subgraph "HTTP Execution"
        CLIENT["httpx.AsyncClient"]
        CSRF_EXTRACT["CSRF Token Extraction<br/>regex on HTML"]
        FORM_POST["Form Submission<br/>POST with payload"]
        API_CALL["API Request<br/>GET/POST with JSON"]
    end
    
    subgraph "Response Analysis"
        JSON_PARSE["JSON Field Extraction"]
        HTML_PARSE["HTML/Text Pattern Matching"]
        STATUS_CHECK["HTTP Status Code"]
        ERROR_DETECT["Error Message Detection"]
    end
    
    subgraph "Result Generation"
        TAKEN["Result.taken(url=show_url)"]
        AVAILABLE["Result.available(url=show_url)"]
        ERROR["Result.error(reason, url=show_url)"]
    end
    
    VALIDATE --> INTERNAL
    INTERNAL --> MULTI & API & LOGIN & GRAPHQL
    
    MULTI --> CLIENT
    API --> CLIENT
    LOGIN --> CLIENT
    GRAPHQL --> CLIENT
    
    CLIENT --> CSRF_EXTRACT
    CLIENT --> API_CALL
    CSRF_EXTRACT --> FORM_POST
    FORM_POST --> JSON_PARSE & HTML_PARSE
    API_CALL --> JSON_PARSE & STATUS_CHECK
    
    JSON_PARSE --> ERROR_DETECT
    HTML_PARSE --> ERROR_DETECT
    STATUS_CHECK --> ERROR_DETECT
    
    ERROR_DETECT --> TAKEN & AVAILABLE & ERROR
```

**Sources:** [CONTRIBUTING.md:21-119](), [user_scanner/email_scan/social/mastodon.py:1-61]()

---

## Pattern 1: Multi-Step CSRF Flow

The most complex pattern, used for platforms that protect their signup/validation endpoints with CSRF tokens. This pattern requires two HTTP requests: one to fetch the signup page and extract the token, and one to submit the validation payload.

### Flow Diagram

```mermaid
sequenceDiagram
    participant Module as "Email Module"
    participant Client as "httpx.AsyncClient"
    participant Platform as "Platform Signup Page"
    
    Module->>Client: Initialize with headers
    Module->>Platform: GET /signup or /password_reset
    Platform-->>Module: HTML page with CSRF token
    Module->>Module: Extract token via regex
    Module->>Platform: POST /auth with token + email
    Platform-->>Module: Response (JSON/HTML)
    Module->>Module: Parse "already taken" or similar
    Module->>Module: Return Result.taken/available/error
```

### Implementation Example: Mastodon

The Mastodon email validator demonstrates the canonical CSRF flow pattern:

**Step 1: Token Extraction** [user_scanner/email_scan/social/mastodon.py:20-29]()
- Access signup page at `https://mastodon.social/auth/sign_up`
- Extract CSRF token using regex: `name="csrf-token" content="([^"]+)"`
- Store token for subsequent request

**Step 2: Form Submission** [user_scanner/email_scan/social/mastodon.py:31-41]()
- POST to `https://mastodon.social/auth` with payload containing:
  - `authenticity_token`: extracted CSRF token
  - `user[email]`: target email address
  - Dummy username and password (required fields)
  - Agreement checkbox confirmation

**Step 3: Response Analysis** [user_scanner/email_scan/social/mastodon.py:43-54]()
- Parse HTML response for specific strings:
  - `"has already been taken"` → `Result.taken()`
  - `"registration attempt has been blocked"` → `Result.error()` (IP flagged)
  - Status 429 → `Result.error()` (rate limited)
  - Status 200/302 without error → `Result.available()`

**Sources:** [user_scanner/email_scan/social/mastodon.py:6-56](), [CONTRIBUTING.md:29-119]()

### Implementation Example: GitHub

GitHub requires a more sophisticated multi-step flow with authenticity token extraction:

**Step 1: Initial Page Access** [user_scanner/email_scan/dev/github.py:10-30]()
- GET request to `https://github.com/signup` with comprehensive headers
- Extract authenticity token via regex: `data-csrf="true"\s+value="([^"]+)"`

**Step 2: Email Validation Request** [user_scanner/email_scan/dev/github.py:39-60]()
- POST to `https://github.com/email_validity_checks` with:
  - `authenticity_token`: extracted token
  - `value`: target email address

**Step 3: String-Based Response Parsing** [user_scanner/email_scan/dev/github.py:61-68]()
- Check for `"already associated with an account"` → `Result.taken()`
- Check for `"Email is available"` → `Result.available()`

**Sources:** [user_scanner/email_scan/dev/github.py:6-71]()

### Other CSRF Pattern Implementations

| Module | CSRF Source | Token Field Name | Validation Endpoint |
|--------|-------------|------------------|---------------------|
| Instagram | Cookie + HTML | `csrftoken` | `/api/v1/web/accounts/account_recovery_send_ajax/` |
| Codecademy | HTML meta tag | `csrf-token` | `/register/validate` |
| CodePen | HTML meta tag | `csrf-token` | `/accounts/duplicate_check` |

**Sources:** [user_scanner/email_scan/social/instagram.py:12-39](), [user_scanner/email_scan/dev/codecademy.py:19-34](), [user_scanner/email_scan/dev/codepen.py:20-39]()

---

## Pattern 2: Direct API Validation

Simpler pattern for platforms that expose dedicated email validation APIs. These typically return JSON responses with boolean fields or status strings.

### Flow Diagram

```mermaid
sequenceDiagram
    participant Module as "Email Module"
    participant API as "Platform API"
    
    Module->>API: GET/POST /api/validate_email?email=...
    API-->>Module: JSON {"taken": true/false} or {"status": "..."}
    Module->>Module: Parse JSON field
    Module->>Module: Return Result based on field value
```

### Simple Boolean API: X (Twitter)

The X platform provides a straightforward boolean API [user_scanner/email_scan/social/x.py:4-38]():

```python
# API Endpoint
url = "https://api.x.com/i/users/email_available.json"
params = {"email": email}

# Response parsing
data = response.json()
taken_bool = data.get("taken")

if taken_bool is True:
    return Result.taken(url=show_url)
elif taken_bool is False:
    return Result.available(url=show_url)
```

### Status String API: IndiaTime

IndiaTime returns a `status` field with enumerated values [user_scanner/email_scan/news/indiatimes.py:32-42]():

```python
data = response.json()
user_status = data.get("data", {}).get("status", "")

if user_status == "VERIFIED_EMAIL":
    return Result.taken(url=show_url)
elif user_status == "UNREGISTERED_EMAIL":
    return Result.available(url=show_url)
elif user_status == "UNVERIFIED_EMAIL":
    return Result.taken("However email is not verified on the site", url=show_url)
```

### Nested JSON Response: Marca

Marca uses a simple `status` field at the top level [user_scanner/email_scan/sports/marca.py:22-30]():

```python
data = response.json()
status = data.get("status")

if status == "OK":
    return Result.taken(url=show_url)
elif status == "NOK":
    return Result.available(url=show_url)
```

**Sources:** [user_scanner/email_scan/social/x.py:4-38](), [user_scanner/email_scan/news/indiatimes.py:6-49](), [user_scanner/email_scan/sports/marca.py:5-41]()

---

## Pattern 3: Login API Probe

This pattern exploits the behavior of login endpoints, which often return different error messages for "wrong password" versus "user not found". The validator submits a login attempt with an intentionally incorrect password.

### Flow Diagram

```mermaid
graph LR
    subgraph "Login Probe Strategy"
        POST["POST /api/login"]
        EMAIL["email: target@example.com"]
        PASS["password: invalid_password"]
    end
    
    subgraph "Response Differentiation"
        INVALID_PASS["Error: INVALID_PASSWORD"]
        INVALID_USER["Error: INVALID_USER"]
        WRONG_PASS["Error: Wrong password"]
        NOT_EXIST["Error: Email does not exist"]
    end
    
    POST --> EMAIL
    POST --> PASS
    EMAIL --> INVALID_PASS
    EMAIL --> INVALID_USER
    EMAIL --> WRONG_PASS
    EMAIL --> NOT_EXIST
    
    INVALID_PASS --> TAKEN["Result.taken()"]
    WRONG_PASS --> TAKEN
    INVALID_USER --> AVAILABLE["Result.available()"]
    NOT_EXIST --> AVAILABLE
```

### Implementation: HubSpot

HubSpot's login API returns HTTP 400 for both scenarios but differentiates via a `status` field [user_scanner/email_scan/pipeline/hubspot.py:18-42]():

```python
payload = {
    "email": email,
    "password": "",  # Empty or invalid password
    "rememberLogin": False
}

response = await client.post(
    'https://api.hubspot.com/login-api/v1/login',
    headers=headers,
    json=payload
)

if response.status_code == 400:
    data = response.json()
    status = data.get("status")
    
    if status == "INVALID_PASSWORD":
        return Result.taken(url=show_url)  # Email exists
    elif status == "INVALID_USER":
        return Result.available(url=show_url)  # Email not registered
```

### Implementation: Vivino

Vivino returns error messages in a field that differentiate between "email does not exist" and password-related errors [user_scanner/email_scan/shopping/vivino.py:34-42]():

```python
data = response.json()
error_msg = data.get("error", "")

if error_msg == "The supplied email does not exist":
    return Result.available(url=show_url)

if not error_msg or "password" in error_msg.lower():
    return Result.taken(url=show_url)  # Email exists
```

**Sources:** [user_scanner/email_scan/pipeline/hubspot.py:5-49](), [user_scanner/email_scan/shopping/vivino.py:4-50]()

---

## Pattern 4: GraphQL API

Modern platforms using GraphQL expose mutations or queries for email validation. These follow the GraphQL protocol with operation names and variables.

### Implementation: LeetCode

LeetCode uses a GraphQL mutation for password reset requests [user_scanner/email_scan/dev/leetcode.py:5-52]():

**GraphQL Payload Structure** [user_scanner/email_scan/dev/leetcode.py:12-23]():
```python
payload = {
    "query": """
        mutation AuthRequestPasswordResetByEmail($email: String!) {
            authRequestPasswordResetByEmail(email: $email) {
                ok
                error
            }
        }
    """,
    "variables": {"email": email},
    "operationName": "AuthRequestPasswordResetByEmail"
}
```

**Response Parsing** [user_scanner/email_scan/dev/leetcode.py:37-49]():
```python
data = response.json()
result_obj = data.get("data", {}).get("authRequestPasswordResetByEmail", {})
is_ok = result_obj.get("ok")
error_msg = result_obj.get("error")

if is_ok is True:
    return Result.taken(url=show_url)

if is_ok is False and error_msg == "Email does not exist":
    return Result.available(url=show_url)
```

**Note:** LeetCode uses a hardcoded CSRF token that remains valid [user_scanner/email_scan/dev/leetcode.py:9-10](): `static_csrf = "bMwA82bLs7IrhigK19Bu6uDj4DhZnVnE"`

**Sources:** [user_scanner/email_scan/dev/leetcode.py:5-55]()

---

## Response Parsing Strategies

Email validators employ various response parsing strategies depending on the platform's response format. All strategies must handle edge cases and return appropriate `Result` objects.

### Response Type Matrix

```mermaid
graph TB
    subgraph "Response Types"
        JSON["JSON Response"]
        HTML["HTML/Text Response"]
        STATUS["HTTP Status Code Only"]
    end
    
    subgraph "JSON Parsing Strategies"
        BOOL["Boolean Field<br/>taken: true/false"]
        STATUS_STR["Status String<br/>OK/NOK/VERIFIED"]
        ERROR_FIELD["Error Message Field<br/>error: 'message'"]
        NESTED["Nested Object<br/>data.status or body.code"]
    end
    
    subgraph "HTML Parsing Strategies"
        REGEX["Regex Pattern Matching<br/>'already been taken'"]
        SUBSTRING["Substring Search<br/>'Email is available'"]
    end
    
    subgraph "Status Code Strategies"
        S200["200 OK → Logic varies"]
        S400["400/422 → Parse body"]
        S404["404 Not Found → Available"]
        S429["429 → Rate Limited"]
    end
    
    JSON --> BOOL & STATUS_STR & ERROR_FIELD & NESTED
    HTML --> REGEX & SUBSTRING
    STATUS --> S200 & S400 & S404 & S429
```

**Sources:** Multiple email validation modules across `user_scanner/email_scan/`

### JSON Field Extraction Patterns

**Direct Boolean Field** [user_scanner/email_scan/social/x.py:27-35]():
- Extract: `data.get("taken")`
- Logic: `True` → taken, `False` → available

**Status Enum Field** [user_scanner/email_scan/news/indiatimes.py:32-40]():
- Extract: `data.get("data", {}).get("status", "")`
- Logic: String comparison against known values

**Error Message Field** [user_scanner/email_scan/shopping/vivino.py:34-42]():
- Extract: `data.get("error", "")`
- Logic: Check for specific error strings

**Nested HTTP Code** [user_scanner/email_scan/dev/wordpress.py:35-44]():
- Extract: `data.get("code")` and `data.get("body", {})`
- Logic: Inner status code (200/404) determines availability

### HTML/Text Pattern Matching

**String Containment** [user_scanner/email_scan/social/mastodon.py:44-50]():
```python
if "has already been taken" in res_text:
    return Result.taken(url=base_url)
elif "registration attempt has been blocked" in res_text:
    return Result.error("Your IP has been flagged by mastodon", url=base_url)
```

**Multiple Pattern Checks** [user_scanner/email_scan/dev/github.py:63-66]():
```python
if "already associated with an account" in body:
    return Result.taken(url=show_url)
elif response.status_code == 200 and "Email is available" in body:
    return Result.available(url=show_url)
```

**Sources:** [user_scanner/email_scan/social/mastodon.py:44-54](), [user_scanner/email_scan/dev/github.py:63-68]()

### HTTP Status Code Interpretation

Different platforms use status codes differently. Common patterns:

| Status Code | Interpretation | Examples |
|-------------|----------------|----------|
| 200 | Varies by platform | Success + body parsing required |
| 204 | Email available | Envato [user_scanner/email_scan/dev/envato.py:28-29]() |
| 400 | Request validation failed | HubSpot (parse `status` field) |
| 422 | Validation error | Envato (email taken), GitHub (format error) |
| 429 | Rate limited | Return `Result.error()` with retry suggestion |
| 404 | Resource not found | Sometimes indicates available email |

**Sources:** [user_scanner/email_scan/dev/envato.py:25-40](), [user_scanner/email_scan/pipeline/hubspot.py:31-42]()

---

## Error Handling Patterns

All email validators must handle network errors, timeouts, rate limiting, and unexpected responses. The standard pattern wraps all HTTP operations in try-except blocks.

### Standard Exception Handling Structure

```python
async def _check(email: str) -> Result:
    show_url = "https://platform.com"
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Validation logic here
            pass
    
    except httpx.TimeoutException:
        return Result.error("Connection timed out")
    except httpx.ConnectTimeout:
        return Result.error("Connection timed out! maybe region blocks")
    except httpx.ReadTimeout:
        return Result.error("Server took too long to respond (Read Timeout)")
    except Exception as e:
        return Result.error(str(e))
```

**Sources:** [user_scanner/email_scan/social/instagram.py:57-60](), [user_scanner/email_scan/news/indiatimes.py:44-49]()

### Common Error Scenarios

```mermaid
graph TD
    subgraph "Error Detection Points"
        RATE["429 Status Code"]
        TIMEOUT["Timeout Exception"]
        CONNECT["Connection Error"]
        IP_BLOCK["IP Flagged Message"]
        CSRF_FAIL["CSRF Token Missing"]
        UNEXPECTED["Unexpected Response"]
    end
    
    subgraph "Error Messages"
        RATE --> RATE_MSG["Rate limited, use '-d' flag"]
        TIMEOUT --> TIMEOUT_MSG["Connection timed out"]
        CONNECT --> CONNECT_MSG["Connection failed, maybe region block"]
        IP_BLOCK --> IP_MSG["Your IP has been flagged"]
        CSRF_FAIL --> CSRF_MSG["Could not find CSRF token"]
        UNEXPECTED --> UNK_MSG["Unexpected response, report via GitHub"]
    end
    
    RATE_MSG --> ERROR_RESULT["Result.error(message, url=show_url)"]
    TIMEOUT_MSG --> ERROR_RESULT
    CONNECT_MSG --> ERROR_RESULT
    IP_MSG --> ERROR_RESULT
    CSRF_MSG --> ERROR_RESULT
    UNK_MSG --> ERROR_RESULT
```

### Rate Limiting Detection and Messaging

**Explicit 429 Handling** [user_scanner/email_scan/social/x.py:24-25]():
```python
if response.status_code == 429:
    return Result.error("Rate limited wait for few minutes or use '-d' flag")
```

**Rate Limit in Response Body** [user_scanner/email_scan/social/mastodon.py:51-52]():
```python
elif res_status == 429:
    return Result.error("Rate limited, use '-d' flag to avoid bot detection", url=base_url)
```

### IP Blocking Detection

**String-Based Detection** [user_scanner/email_scan/social/mastodon.py:47-48]():
```python
elif "registration attempt has been blocked" in res_text:
    return Result.error("Your IP has been flagged by mastodon, try after some time", url=base_url)
```

**CSRF Token Failure as Indicator** [user_scanner/email_scan/social/instagram.py:21-22]():
```python
if not csrf:
    return Result.error("CSRF token not found (IP may be flagged)")
```

### Timeout Configuration

Different platforms require different timeout values based on their response times:

| Timeout | Use Case | Example |
|---------|----------|---------|
| 4.0s | Fast APIs | Codecademy [user_scanner/email_scan/dev/codecademy.py:18]() |
| 5.0s | Standard APIs | Most modules |
| 7.0s | Slower platforms | Instagram [user_scanner/email_scan/social/instagram.py:11]() |
| 10.0s | Complex flows | LeetCode, CodePen, Vivino |
| 15.0s | Multi-step CSRF | Mastodon [user_scanner/email_scan/social/mastodon.py:20]() |

**Sources:** [user_scanner/email_scan/social/mastodon.py:20](), [user_scanner/email_scan/social/instagram.py:11](), [user_scanner/email_scan/dev/codecademy.py:18]()

---

## HTTP Client Configuration

All email validators use `httpx.AsyncClient` with specific configurations for HTTP/2 support, headers, and connection management.

### Standard Client Configuration

```python
async with httpx.AsyncClient(
    http2=True,                    # Enable HTTP/2 support
    headers=headers,                # Custom headers
    follow_redirects=True,          # Follow redirects automatically
    timeout=10.0                    # Request timeout in seconds
) as client:
    # Make requests
    pass
```

**Sources:** [user_scanner/email_scan/social/mastodon.py:18](), [user_scanner/email_scan/social/instagram.py:11]()

### Required Headers

Most platforms require specific headers to avoid being flagged as bots:

**Minimal Headers Set:**
```python
headers = {
    "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36...",
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9...",
}
```

**API-Specific Headers** [user_scanner/email_scan/social/instagram.py:24-33]():
```python
headers = {
    "x-csrftoken": csrf,
    "x-ig-app-id": "936619743392459",      # Instagram app ID
    "x-requested-with": "XMLHttpRequest",
    "x-asbd-id": "359341",
    "origin": "https://www.instagram.com",
    "referer": "https://www.instagram.com/accounts/password/reset/",
    "content-type": "application/x-www-form-urlencoded"
}
```

**GraphQL Headers** [user_scanner/email_scan/dev/leetcode.py:25-32]():
```python
headers = {
    'User-Agent': "Mozilla/5.0...",
    'Content-Type': "application/json",
    'x-csrftoken': static_csrf,
    'Origin': "https://leetcode.com",
    'Referer': "https://leetcode.com/accounts/password/reset/",
    'Cookie': f"csrftoken={static_csrf}"
}
```

**Sources:** [user_scanner/email_scan/social/instagram.py:24-33](), [user_scanner/email_scan/dev/leetcode.py:25-32]()

---

## Module Structure Convention

All email validators follow a consistent structure defined in the contribution guidelines.

### Required Function Signature

```mermaid
graph LR
    subgraph "Public API"
        PUBLIC["validate_<platform>(email: str) -> Result"]
    end
    
    subgraph "Internal Implementation"
        INTERNAL["_check(email: str) -> Result"]
    end
    
    subgraph "Result Types"
        TAKEN["Result.taken(url=show_url)"]
        AVAIL["Result.available(url=show_url)"]
        ERROR["Result.error(reason, url=show_url)"]
    end
    
    PUBLIC --> INTERNAL
    INTERNAL --> TAKEN & AVAIL & ERROR
```

### Standard Module Template

[CONTRIBUTING.md:21-28]() defines the minimal structure:

```python
import httpx
from user_scanner.core.result import Result

async def _check(email: str) -> Result:
    """
    Internal helper that performs the validation logic.
    Always returns a Result object.
    """
    show_url = "https://platform.com"
    
    # Validation logic here
    # ...
    
    return Result.available(url=show_url)

async def validate_<platform>(email: str) -> Result:
    """
    Public validator used by the email scanning system.
    """
    return await _check(email)
```

### URL Parameter Convention

All validators maintain a `show_url` variable for consistent output [user_scanner/email_scan/social/mastodon.py:7-9]():
```python
base_url = "https://mastodon.social"
signup_url = f"{base_url}/auth/sign_up"
post_url = f"{base_url}/auth"
```

The `show_url` (or `base_url`) is passed to every `Result` constructor to provide users with the platform URL in output.

**Sources:** [CONTRIBUTING.md:21-28](), [user_scanner/email_scan/social/mastodon.py:7-9]()

---

## Summary: Pattern Selection Guide

When implementing a new email validator, select the pattern based on the platform's authentication architecture:

| Platform Characteristic | Recommended Pattern | Example Modules |
|------------------------|---------------------|-----------------|
| Has dedicated email validation API | Direct API Validation | X, Marca, Envato |
| Signup page requires CSRF token | Multi-Step CSRF Flow | Mastodon, GitHub, Instagram |
| Login endpoint differentiates errors | Login API Probe | HubSpot, Vivino |
| Uses GraphQL for authentication | GraphQL API | LeetCode |
| Password reset flow with token | Multi-Step CSRF Flow | GitHub, CodePen |

For implementation guidance and testing, see [Writing Email Validators](#8.2) and [Testing and Validation](#8.4).

**Sources:** [CONTRIBUTING.md:5-28](), all email validation modules in `user_scanner/email_scan/`

---

# Page: Email Platform Categories

# Email Platform Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/email_scan/dev/__init__.py](user_scanner/email_scan/dev/__init__.py)
- [user_scanner/email_scan/dev/envato.py](user_scanner/email_scan/dev/envato.py)
- [user_scanner/email_scan/dev/huggingface.py](user_scanner/email_scan/dev/huggingface.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/dev/replit.py](user_scanner/email_scan/dev/replit.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/pipeline/hubspot.py](user_scanner/email_scan/pipeline/hubspot.py)
- [user_scanner/email_scan/shopping/vivino.py](user_scanner/email_scan/shopping/vivino.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/email_scan/sports/marca.py](user_scanner/email_scan/sports/marca.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This page documents the categorical organization of email scanning modules within the `user_scanner/email_scan/` directory structure. Each category groups platforms by their primary domain or industry, enabling selective scanning via the `-c` flag and providing logical organization for the 50+ email validation modules.

For information about how email validation patterns work (CSRF flows, API-based checks, status code interpretation), see [Email Validation Patterns](#4.1). For details on specific module implementations, see [Notable Email Modules](#4.3).

---

## Category Organization System

The email scanning system organizes modules into category-based subdirectories under [user_scanner/email_scan/](). Each category directory contains platform-specific Python modules that implement email validation logic for sites within that domain.

### Directory Structure

```mermaid
graph TB
    ROOT["user_scanner/email_scan/"]
    
    DEV["dev/<br/>(Developer Platforms)"]
    SOCIAL["social/<br/>(Social Networks)"]
    CREATOR["creator/<br/>(Creator Platforms)"]
    PIPELINE["pipeline/<br/>(CRM/Marketing)"]
    NEWS["news/<br/>(News Media)"]
    SPORTS["sports/<br/>(Sports Sites)"]
    SHOPPING["shopping/<br/>(E-commerce)"]
    ADULT["adult/<br/>(Adult Content)"]
    
    DEV_MODS["github.py<br/>gitlab.py<br/>leetcode.py<br/>huggingface.py<br/>envato.py<br/>replit.py"]
    SOCIAL_MODS["instagram.py<br/>x.py<br/>mastodon.py"]
    PIPELINE_MODS["hubspot.py<br/>zoho.py"]
    NEWS_MODS["indiatimes.py"]
    SPORTS_MODS["marca.py"]
    SHOPPING_MODS["vivino.py"]
    
    ROOT --> DEV
    ROOT --> SOCIAL
    ROOT --> CREATOR
    ROOT --> PIPELINE
    ROOT --> NEWS
    ROOT --> SPORTS
    ROOT --> SHOPPING
    ROOT --> ADULT
    
    DEV --> DEV_MODS
    SOCIAL --> SOCIAL_MODS
    PIPELINE --> PIPELINE_MODS
    NEWS --> NEWS_MODS
    SPORTS --> SPORTS_MODS
    SHOPPING --> SHOPPING_MODS
```

**Sources:** [README.md:185-192](), [user_scanner/email_scan/dev/__init__.py:1-2]()

### Path-Based Category Detection

The system uses file path introspection to determine category membership. When the engine loads a module from `user_scanner/email_scan/<category>/platform.py`, it automatically assigns the category name to result objects. This path-based detection eliminates the need for explicit category registration.

```mermaid
graph LR
    MODULE["Module Path<br/>email_scan/dev/github.py"]
    PARSE["Path Parser<br/>extract 'dev' segment"]
    CATEGORY["Category Assignment<br/>category='Dev'"]
    RESULT["Result Object<br/>category field populated"]
    
    MODULE --> PARSE
    PARSE --> CATEGORY
    CATEGORY --> RESULT
```

**Sources:** [README.md:185-200]()

---

## Available Categories

### Dev (Developer Platforms)

**Purpose:** Developer-focused platforms including code hosting, package registries, technical education sites, and development marketplaces.

**Location:** [user_scanner/email_scan/dev/]()

**Key Platforms:**
- **GitHub** - Code hosting and collaboration ([github.py]())
- **GitLab** - DevOps platform ([gitlab.py]())
- **LeetCode** - Coding practice and interviews ([leetcode.py:1-56]())
- **Hugging Face** - ML model hosting ([huggingface.py:1-40]())
- **Envato** - Digital asset marketplace ([envato.py:1-50]())
- **Replit** - Online IDE and hosting ([replit.py:1-53]())
- **npm** - JavaScript package registry ([npm.py]())

**Typical Validation Methods:**
- API endpoints checking email existence ([huggingface.py:6-7](), [replit.py:6-7]())
- GraphQL queries for password reset flows ([leetcode.py:8-23]())
- Public JSON endpoints ([envato.py:6-7]())

**Sources:** [README.md:194](), [user_scanner/email_scan/dev/leetcode.py:1-56](), [user_scanner/email_scan/dev/huggingface.py:1-40](), [user_scanner/email_scan/dev/envato.py:1-50](), [user_scanner/email_scan/dev/replit.py:1-53]()

---

### Social (Social Networks)

**Purpose:** Social media platforms and community networks where users maintain public profiles and social connections.

**Location:** [user_scanner/email_scan/social/]()

**Key Platforms:**
- **Instagram** - Photo/video sharing ([instagram.py:1-65]())
- **X (Twitter)** - Microblogging platform ([x.py:1-43]())
- **Mastodon** - Federated social network ([mastodon.py:1-61]())

**Typical Validation Methods:**
- Password reset API endpoints ([instagram.py:12-39](), [x.py:5-22]())
- CSRF token extraction and form submission ([mastodon.py:6-56]())
- Account recovery flows with JSON response parsing ([instagram.py:35-49]())

**Complexity Note:** Social platforms often implement aggressive bot detection, requiring CSRF tokens ([mastodon.py:24-29]()), custom headers ([instagram.py:24-33]()), and rate limit handling ([x.py:24-25]()).

**Sources:** [README.md:190](), [user_scanner/email_scan/social/instagram.py:1-65](), [user_scanner/email_scan/social/x.py:1-43](), [user_scanner/email_scan/social/mastodon.py:1-61]()

---

### Creator (Creator Platforms)

**Purpose:** Content creation and monetization platforms for writers, video creators, artists, and other digital creators.

**Location:** [user_scanner/email_scan/creator/]()

**Expected Platforms:**
- **Medium** - Blogging platform ([medium.py]())
- **Patreon** - Creator funding ([patreon.py]())
- **Substack** - Newsletter platform ([substack.py]())

**Characteristics:**
- Often use authentication-based validation
- May require interaction with subscription/payment endpoints
- Typically have creator-focused API structures

**Sources:** [README.md:190]()

---

### Pipeline (CRM and Marketing Automation)

**Purpose:** Customer relationship management, marketing automation, and sales pipeline tools used by businesses for email marketing and customer engagement.

**Location:** [user_scanner/email_scan/pipeline/]()

**Key Platforms:**
- **HubSpot** - Inbound marketing and CRM ([hubspot.py:1-54]())
- **Zoho** - Business software suite ([zoho.py]())

**Validation Pattern:** Pipeline platforms typically use login API endpoints that differentiate between "invalid password" (account exists) and "user not found" (account doesn't exist). Example from HubSpot:

```python
# hubspot.py returns 400 with different status values
if status == "INVALID_PASSWORD":
    return Result.taken(url=show_url)  # Account exists
elif status == "INVALID_USER":
    return Result.available(url=show_url)  # No account
```

**Sources:** [user_scanner/email_scan/pipeline/hubspot.py:1-54](), [hubspot.py:30-42]()

---

### News (News and Media)

**Purpose:** Online news publications, media outlets, and journalism platforms requiring user registration for commenting or subscriptions.

**Location:** [user_scanner/email_scan/news/]()

**Key Platforms:**
- **India Times** - Indian news network ([indiatimes.py:1-54]())

**Validation Characteristics:**
- Use identity management APIs ([indiatimes.py:8]())
- Return granular status values like "VERIFIED_EMAIL", "UNVERIFIED_EMAIL", "UNREGISTERED_EMAIL" ([indiatimes.py:32-40]())
- Often have region-specific implementations

**Example Response Structure:**
```python
# indiatimes.py differentiates three email states
if user_status == "VERIFIED_EMAIL":
    return Result.taken(url=show_url)
elif user_status == "UNREGISTERED_EMAIL":
    return Result.available(url=show_url)
elif user_status == "UNVERIFIED_EMAIL":
    return Result.taken("However email is not verified on the site", url=show_url)
```

**Sources:** [user_scanner/email_scan/news/indiatimes.py:1-54](), [indiatimes.py:8-40]()

---

### Sports (Sports and Athletics)

**Purpose:** Sports news, fantasy sports, fan communities, and athletic platforms.

**Location:** [user_scanner/email_scan/sports/]()

**Key Platforms:**
- **Marca** - Spanish sports journalism ([marca.py:1-42]())

**Validation Pattern:** Sports platforms often use simple status-based JSON responses:

```python
# marca.py uses OK/NOK status pattern
if status == "OK":
    return Result.taken(url=show_url)
elif status == "NOK":
    return Result.available(url=show_url)
```

**Regional Considerations:** Many sports platforms have regional restrictions, requiring proxy usage for access from certain locations ([marca.py:35]()).

**Sources:** [user_scanner/email_scan/sports/marca.py:1-42](), [marca.py:19-28]()

---

### Shopping (E-commerce and Retail)

**Purpose:** Online shopping platforms, marketplaces, and retail sites requiring user accounts for purchases.

**Location:** [user_scanner/email_scan/shopping/]()

**Key Platforms:**
- **Vivino** - Wine marketplace and ratings ([vivino.py:1-51]())

**Validation Method:** Shopping platforms typically use login API endpoints that return specific error messages:

```python
# vivino.py checks login API error messages
error_msg = data.get("error", "")

if error_msg == "The supplied email does not exist":
    return Result.available(url=show_url)

if not error_msg or "password" in error_msg.lower():
    return Result.taken(url=show_url)
```

**Sources:** [user_scanner/email_scan/shopping/vivino.py:1-51](), [vivino.py:34-40]()

---

### Adult (Adult Content Sites)

**Purpose:** Adult content platforms and communities (18+ only).

**Location:** [user_scanner/email_scan/adult/]()

**Status:** Currently in development with modules being added.

**Regional Blocks:** Adult sites frequently implement geographic restrictions. The README troubleshooting section specifically addresses this: "Some sites may return 403 Forbidden or connection timeout errors, especially if they are blocked in your region (this is common with some adult sites)" ([README.md:231]()).

**Access Requirements:**
- Often require VPN usage from blocked regions
- May implement aggressive rate limiting
- Frequently use CAPTCHA protection

**Sources:** [README.md:191](), [README.md:229-236]()

---

## Category Summary Table

| Category | Directory Path | Primary Use Case | Typical Module Count | Example Platforms |
|----------|---------------|------------------|---------------------|-------------------|
| **Dev** | `email_scan/dev/` | Developer tools and code hosting | 10+ | GitHub, GitLab, LeetCode, npm |
| **Social** | `email_scan/social/` | Social networks and communities | 10+ | Instagram, X, Mastodon |
| **Creator** | `email_scan/creator/` | Content creation and monetization | 5+ | Medium, Patreon, Substack |
| **Pipeline** | `email_scan/pipeline/` | CRM and marketing automation | 5+ | HubSpot, Zoho |
| **News** | `email_scan/news/` | News publications and media | 5+ | India Times |
| **Sports** | `email_scan/sports/` | Sports news and fantasy platforms | 5+ | Marca |
| **Shopping** | `email_scan/shopping/` | E-commerce and retail | 5+ | Vivino |
| **Adult** | `email_scan/adult/` | Adult content platforms (18+) | In development | Various |

**Sources:** [README.md:185-200]()

---

## Using Category Selection

### CLI Category Filtering

Users can scan specific categories using the `-c` flag, which accepts category names (case-insensitive):

```bash
# Scan only developer platforms
user-scanner -e john@example.com -c dev

# Scan only social networks
user-scanner -e john@example.com -c social

# Scan CRM/marketing platforms
user-scanner -e john@example.com -c pipeline
```

### Category Loading Flow

```mermaid
graph TD
    CLI["CLI Invocation<br/>-e email -c dev"]
    HELPERS["helpers.load_categories()<br/>scan 'email_scan/' directory"]
    FILTER["Category Filter<br/>match 'dev' category"]
    LOAD["helpers.load_modules()<br/>load email_scan/dev/*.py"]
    DISCOVER["Module Discovery<br/>find validate_* functions"]
    EXEC["Orchestrator Execution<br/>run all dev modules"]
    
    CLI --> HELPERS
    HELPERS --> FILTER
    FILTER --> LOAD
    LOAD --> DISCOVER
    DISCOVER --> EXEC
```

**How It Works:**
1. The CLI passes the category name to the engine
2. `load_categories()` scans `email_scan/` subdirectories
3. Only modules in the matching category directory are loaded
4. Each module's `validate_<platform>()` function is discovered
5. The orchestrator executes only the filtered modules

**Sources:** [README.md:88-94]()

---

## Category vs. Module Scanning

The system supports three granularity levels for email scanning:

```mermaid
graph LR
    FULL["Full Scan<br/>all categories + modules"]
    CATEGORY["Category Scan<br/>-c flag<br/>one category"]
    MODULE["Module Scan<br/>-m flag<br/>single platform"]
    
    FULL -->|"50+ modules"| RESULTS["Result Set"]
    CATEGORY -->|"5-15 modules"| RESULTS
    MODULE -->|"1 module"| RESULTS
```

**Examples:**

```bash
# Full scan: all 50+ email modules
user-scanner -e test@example.com

# Category scan: ~10 modules in 'dev' category
user-scanner -e test@example.com -c dev

# Module scan: only GitHub
user-scanner -e test@example.com -m github
```

**Performance Characteristics:**
- **Full scan:** ~10-30 seconds (15 concurrent requests with semaphore)
- **Category scan:** ~2-10 seconds depending on category size
- **Module scan:** ~0.5-2 seconds (single platform check)

**Sources:** [README.md:88-94]()

---

## Category Naming Conventions

### Directory Naming Rules
- All lowercase
- Single word preferred (e.g., `dev`, `social`)
- Underscore for multi-word categories (e.g., `pipeline` for "CRM/Pipeline")
- Must match exactly when using `-c` flag (case-insensitive match)

### Module Organization
Each category directory contains:
- Platform-specific `.py` files with `validate_<platform>()` functions
- Optional `__init__.py` (can be empty, as in [dev/__init__.py:1-2]())
- No subdirectories within categories (flat structure)

**Sources:** [user_scanner/email_scan/dev/__init__.py:1-2]()

---

## Adding New Categories

To add a new email scanning category:

1. Create a new subdirectory under `user_scanner/email_scan/`
2. Add platform modules following the naming convention
3. Each module must export `validate_<platform>(email: str) -> Result`
4. The category name will be automatically detected from the directory name
5. Update documentation to reflect the new category

**Example Structure:**
```
user_scanner/email_scan/
├── finance/              # New category
│   ├── __init__.py      # Optional, can be empty
│   ├── paypal.py        # Must have validate_paypal()
│   ├── stripe.py        # Must have validate_stripe()
│   └── venmo.py         # Must have validate_venmo()
```

For detailed module development guidelines, see [Module Development Guide](#8).

**Sources:** [README.md:183-202]()

---

# Page: Notable Email Modules

# Notable Email Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_scanner/email_scan/dev/codecademy.py](user_scanner/email_scan/dev/codecademy.py)
- [user_scanner/email_scan/dev/codepen.py](user_scanner/email_scan/dev/codepen.py)
- [user_scanner/email_scan/dev/devrant.py](user_scanner/email_scan/dev/devrant.py)
- [user_scanner/email_scan/dev/envato.py](user_scanner/email_scan/dev/envato.py)
- [user_scanner/email_scan/dev/github.py](user_scanner/email_scan/dev/github.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/dev/wordpress.py](user_scanner/email_scan/dev/wordpress.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/pipeline/axonaut.py](user_scanner/email_scan/pipeline/axonaut.py)
- [user_scanner/email_scan/pipeline/hubspot.py](user_scanner/email_scan/pipeline/hubspot.py)
- [user_scanner/email_scan/pipeline/insightly.py](user_scanner/email_scan/pipeline/insightly.py)
- [user_scanner/email_scan/pipeline/zoho.py](user_scanner/email_scan/pipeline/zoho.py)
- [user_scanner/email_scan/shopping/naturabuy.py](user_scanner/email_scan/shopping/naturabuy.py)
- [user_scanner/email_scan/shopping/vivino.py](user_scanner/email_scan/shopping/vivino.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/email_scan/sports/marca.py](user_scanner/email_scan/sports/marca.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)

</details>



This page provides detailed technical analysis of representative email validation modules, showcasing the diverse approaches used to detect email registration across different platforms. Each module demonstrates specific validation patterns including CSRF token extraction, multi-step authentication flows, API-based checks, and response parsing strategies. For an overview of validation pattern categories, see [Email Validation Patterns](#4.1). For a complete list of all email platforms by category, see [Email Platform Categories](#4.2).

## Overview of Module Patterns

Email validation modules employ distinct strategies depending on the target platform's architecture. The following table categorizes notable modules by their validation approach:

| Module | Pattern Type | Key Technique | Complexity |
|--------|-------------|---------------|------------|
| `mastodon.py` | Multi-step CSRF | Form submission with token extraction | High |
| `github.py` | Multi-step CSRF | Two-stage request with token | High |
| `hubspot.py` | Login API | Direct login attempt with status interpretation | Medium |
| `zoho.py` | Cookie-based CSRF | CSRF cookie extraction before lookup | Medium |
| `instagram.py` | CSRF + API | Password reset API with CSRF headers | Medium |
| `leetcode.py` | GraphQL API | Hardcoded CSRF with GraphQL mutation | Low |
| `x.py` | Simple API | Direct availability check endpoint | Low |
| `wordpress.py` | Nested API | Envelope-wrapped API response | Medium |

**Sources:** [user_scanner/email_scan/social/mastodon.py:1-61](), [user_scanner/email_scan/dev/github.py:1-76](), [user_scanner/email_scan/pipeline/hubspot.py:1-54](), [user_scanner/email_scan/pipeline/zoho.py:1-65]()

## Module Implementation Patterns

The following diagram maps validation patterns to actual implementation functions:

```mermaid
graph TB
    subgraph "Entry Points"
        validate_mastodon["validate_mastodon(email)"]
        validate_github["validate_github(email)"]
        validate_hubspot["validate_hubspot(email)"]
        validate_zoho["validate_zoho(email)"]
        validate_leetcode["validate_leetcode(email)"]
        validate_x["validate_x(email)"]
    end
    
    subgraph "Internal Check Functions"
        _check_mastodon["_check(email)<br/>mastodon.py:6"]
        _check_github["_check(email)<br/>github.py:6"]
        _check_hubspot["_check(email)<br/>hubspot.py:5"]
        _check_zoho["_check(email)<br/>zoho.py:5"]
        _check_leetcode["_check(email)<br/>leetcode.py:5"]
        _check_x["_check(email)<br/>x.py:4"]
    end
    
    subgraph "Validation Steps"
        csrf_extract["CSRF Token Extraction<br/>regex/cookie parsing"]
        form_submit["Form Submission<br/>POST with payload"]
        api_call["API Request<br/>GET/POST"]
        response_parse["Response Parsing<br/>JSON/HTML/status"]
    end
    
    subgraph "Result Generation"
        result_taken["Result.taken()"]
        result_available["Result.available()"]
        result_error["Result.error()"]
    end
    
    validate_mastodon --> _check_mastodon
    validate_github --> _check_github
    validate_hubspot --> _check_hubspot
    validate_zoho --> _check_zoho
    validate_leetcode --> _check_leetcode
    validate_x --> _check_x
    
    _check_mastodon --> csrf_extract
    _check_github --> csrf_extract
    _check_zoho --> csrf_extract
    
    csrf_extract --> form_submit
    csrf_extract --> api_call
    _check_hubspot --> api_call
    _check_leetcode --> api_call
    _check_x --> api_call
    
    form_submit --> response_parse
    api_call --> response_parse
    
    response_parse --> result_taken
    response_parse --> result_available
    response_parse --> result_error
```

**Sources:** [user_scanner/email_scan/social/mastodon.py:59-60](), [user_scanner/email_scan/dev/github.py:74-75](), [user_scanner/email_scan/pipeline/hubspot.py:52-53](), [user_scanner/email_scan/pipeline/zoho.py:63-64]()

## Mastodon: Complete CSRF Flow with Form Submission

The Mastodon module [user_scanner/email_scan/social/mastodon.py:1-61]() demonstrates a full multi-step validation flow requiring CSRF token extraction followed by form submission.

### Mastodon Validation Sequence

```mermaid
sequenceDiagram
    participant Module as _check(email)
    participant SignupPage as mastodon.social/auth/sign_up
    participant AuthEndpoint as mastodon.social/auth
    
    Module->>SignupPage: GET /auth/sign_up
    Note over Module: Extract CSRF token via regex
    SignupPage-->>Module: HTML with csrf-token
    
    Module->>Module: csrf_token = regex.search(r'name="csrf-token"')
    
    Module->>AuthEndpoint: POST /auth with payload<br/>authenticity_token, email, password
    
    alt "has already been taken" in response
        AuthEndpoint-->>Module: 200/302 with error message
        Module->>Module: Result.taken()
    else "registration attempt has been blocked"
        AuthEndpoint-->>Module: Response with IP flag
        Module->>Module: Result.error("IP flagged")
    else Status 200/302 and no error
        AuthEndpoint-->>Module: Success response
        Module->>Module: Result.available()
    else Status 429
        AuthEndpoint-->>Module: Rate limit
        Module->>Module: Result.error("Rate limited")
    end
```

**Sources:** [user_scanner/email_scan/social/mastodon.py:6-56]()

### Implementation Details

The `_check` function [user_scanner/email_scan/social/mastodon.py:6-56]() performs the following steps:

1. **Initial Request**: GET request to `https://mastodon.social/auth/sign_up` [user_scanner/email_scan/social/mastodon.py:20]()
2. **Token Extraction**: Regex pattern `r'name="csrf-token" content="([^"]+)"'` extracts the CSRF token [user_scanner/email_scan/social/mastodon.py:24-25]()
3. **Form Construction**: Builds payload with `authenticity_token`, dummy username, target email, and dummy password [user_scanner/email_scan/social/mastodon.py:31-39]()
4. **Submission**: POST to `https://mastodon.social/auth` [user_scanner/email_scan/social/mastodon.py:41]()
5. **Response Analysis**: Checks for specific error strings:
   - `"has already been taken"` → `Result.taken()` [user_scanner/email_scan/social/mastodon.py:45-46]()
   - `"registration attempt has been blocked"` → IP flagged error [user_scanner/email_scan/social/mastodon.py:47-48]()
   - Success (200/302) without errors → `Result.available()` [user_scanner/email_scan/social/mastodon.py:49-50]()
   - Status 429 → Rate limit error [user_scanner/email_scan/social/mastodon.py:51-52]()

**Sources:** [user_scanner/email_scan/social/mastodon.py:6-56]()

## GitHub: Multi-Step Token Extraction and Validation

The GitHub module [user_scanner/email_scan/dev/github.py:1-76]() implements a two-stage validation process with initial token extraction followed by email validation.

### GitHub Validation Flow

```mermaid
flowchart TD
    Start["_check(email) starts"] --> GetSignup["GET /signup<br/>line 29"]
    GetSignup --> ExtractCSRF["Extract CSRF token<br/>regex: data-csrf='true'<br/>line 32"]
    
    ExtractCSRF --> CheckToken{"Token found?"}
    CheckToken -->|No| ErrorNoToken["Result.error()<br/>'Failed to extract token'<br/>line 35"]
    CheckToken -->|Yes| BuildPayload["Build payload:<br/>authenticity_token + email<br/>line 40-43"]
    
    BuildPayload --> PostValidate["POST /email_validity_checks<br/>line 60"]
    PostValidate --> ParseResponse["Parse response text<br/>line 61"]
    
    ParseResponse --> CheckString{"Check strings"}
    CheckString -->|"already associated"| Taken["Result.taken()<br/>line 64"]
    CheckString -->|"Email is available"| Available["Result.available()<br/>line 66"]
    CheckString -->|Other| UnexpectedError["Result.error()<br/>Unexpected status<br/>line 68"]
```

**Sources:** [user_scanner/email_scan/dev/github.py:6-72]()

### Implementation Details

The GitHub validator requires precise header construction and follows GitHub's actual signup flow:

1. **Stage 1 - Token Acquisition**: GET `https://github.com/signup` with browser-like headers [user_scanner/email_scan/dev/github.py:10-29]()
2. **CSRF Extraction**: Regex `r'data-csrf="true"\s+value="([^"]+)"'` extracts the token from HTML [user_scanner/email_scan/dev/github.py:32]()
3. **Stage 2 - Email Validation**: POST to `https://github.com/email_validity_checks` with `authenticity_token` and email [user_scanner/email_scan/dev/github.py:39-60]()
4. **Response Parsing**: 
   - Contains `"already associated with an account"` → Email registered [user_scanner/email_scan/dev/github.py:63-64]()
   - Status 200 + `"Email is available"` → Email not registered [user_scanner/email_scan/dev/github.py:65-66]()

**Sources:** [user_scanner/email_scan/dev/github.py:6-72]()

## HubSpot: Login API with Status Interpretation

The HubSpot module [user_scanner/email_scan/pipeline/hubspot.py:1-54]() uses a direct login API approach, interpreting failure reasons to determine email existence.

### HubSpot Validation Logic

```mermaid
graph LR
    Start["_check(email)"] --> BuildPayload["Construct payload:<br/>email + empty password<br/>line 18-22"]
    BuildPayload --> PostLogin["POST /login-api/v1/login<br/>line 24-28"]
    
    PostLogin --> Check400{"Status 400?"}
    Check400 -->|Yes| ParseJSON["Parse JSON response<br/>line 32"]
    Check400 -->|No| ErrorStatus["Result.error()<br/>HTTP status<br/>line 44"]
    
    ParseJSON --> CheckStatus{"Check status field"}
    CheckStatus -->|"INVALID_PASSWORD"| Taken["Result.taken()<br/>Email exists<br/>line 36"]
    CheckStatus -->|"INVALID_USER"| Available["Result.available()<br/>Email not found<br/>line 39"]
    CheckStatus -->|Other| ErrorUnknown["Result.error()<br/>line 42"]
```

**Sources:** [user_scanner/email_scan/pipeline/hubspot.py:5-49]()

### Implementation Details

HubSpot's login endpoint returns HTTP 400 for both authentication failures and non-existent users, requiring JSON response parsing:

1. **Direct Login Attempt**: POST to `https://api.hubspot.com/login-api/v1/login` with email and empty password [user_scanner/email_scan/pipeline/hubspot.py:24-28]()
2. **Status Field Interpretation**: 
   - `"INVALID_PASSWORD"` → User exists (wrong password provided) → `Result.taken()` [user_scanner/email_scan/pipeline/hubspot.py:35-36]()
   - `"INVALID_USER"` → User doesn't exist → `Result.available()` [user_scanner/email_scan/pipeline/hubspot.py:38-39]()
3. **No Pre-Validation**: Unlike Mastodon/GitHub, no CSRF token extraction needed [user_scanner/email_scan/pipeline/hubspot.py:5-49]()

**Sources:** [user_scanner/email_scan/pipeline/hubspot.py:5-49]()

## Zoho: Cookie-Based CSRF Extraction

The Zoho module [user_scanner/email_scan/pipeline/zoho.py:1-65]() demonstrates CSRF token extraction from cookies rather than HTML parsing.

### Zoho Validation Sequence

```mermaid
sequenceDiagram
    participant Module as _check(email)
    participant SigninPage as accounts.zoho.com/signin
    participant LookupAPI as accounts.zoho.com/signin/v2/lookup
    
    Module->>SigninPage: GET /signin
    Note over Module: Extract iamcsr cookie
    SigninPage-->>Module: Set-Cookie: iamcsr=...
    
    Module->>Module: csrf_cookie = client.cookies.get("iamcsr")
    Module->>Module: headers['X-ZCSRF-TOKEN'] = f'iamcsrcoo={csrf_cookie}'
    
    Module->>LookupAPI: POST /signin/v2/lookup/{email}<br/>with CSRF header
    
    alt status_code == 201 or message == "User exists"
        LookupAPI-->>Module: JSON with status_code/message
        Module->>Module: Result.taken()
    else status_code == 400
        LookupAPI-->>Module: User not found
        Module->>Module: Result.available()
    else "User exists in another DC"
        LookupAPI-->>Module: DC message
        Module->>Module: Result.taken()
    end
```

**Sources:** [user_scanner/email_scan/pipeline/zoho.py:5-61]()

### Implementation Details

Zoho requires a CSRF token obtained via cookie from an initial page load:

1. **Cookie Acquisition**: GET `https://accounts.zoho.com/signin` to receive `iamcsr` cookie [user_scanner/email_scan/pipeline/zoho.py:18-19]()
2. **Header Construction**: Set `X-ZCSRF-TOKEN` header to `iamcsrcoo={csrf_cookie}` [user_scanner/email_scan/pipeline/zoho.py:24]()
3. **Lookup Request**: POST to `https://accounts.zoho.com/signin/v2/lookup/{email}` [user_scanner/email_scan/pipeline/zoho.py:33-37]()
4. **Response Interpretation**:
   - `status_code == 201` or `message == "User exists"` → Registered [user_scanner/email_scan/pipeline/zoho.py:44-45]()
   - `status_code == 400` → Not registered [user_scanner/email_scan/pipeline/zoho.py:47-48]()
   - `"User exists in another DC"` → Registered on different data center [user_scanner/email_scan/pipeline/zoho.py:50-51]()

**Sources:** [user_scanner/email_scan/pipeline/zoho.py:5-61]()

## Additional Notable Patterns

### LeetCode: Hardcoded CSRF Token

The LeetCode module [user_scanner/email_scan/dev/leetcode.py:1-56]() uses an unconventional approach with a hardcoded CSRF token that LeetCode accepts:

```python
# From leetcode.py:10
static_csrf = "bMwA82bLs7IrhigK19Bu6uDj4DhZnVnE"
```

This token is included in both the `x-csrftoken` header and `Cookie` header [user_scanner/email_scan/dev/leetcode.py:28-31](). The module uses GraphQL mutation `AuthRequestPasswordResetByEmail` [user_scanner/email_scan/dev/leetcode.py:14-23]() and interprets the response:

- `ok: true` → Email registered [user_scanner/email_scan/dev/leetcode.py:43-44]()
- `ok: false` with `error: "Email does not exist"` → Email available [user_scanner/email_scan/dev/leetcode.py:46-47]()

**Sources:** [user_scanner/email_scan/dev/leetcode.py:5-56]()

### X (Twitter): Simple API Endpoint

The X module [user_scanner/email_scan/social/x.py:1-43]() demonstrates the simplest validation pattern using a dedicated availability check endpoint:

```python
# From x.py:5-6
url = "https://api.x.com/i/users/email_available.json"
params = {"email": email}
```

The API returns JSON with a `taken` boolean field [user_scanner/email_scan/social/x.py:28](). The module requires minimal headers but includes platform-specific identifiers like `x-twitter-client-language` and `x-twitter-active-user` [user_scanner/email_scan/social/x.py:13-15]().

**Sources:** [user_scanner/email_scan/social/x.py:4-43]()

### Instagram: CSRF with Specialized Headers

Instagram [user_scanner/email_scan/social/instagram.py:1-65]() combines CSRF token extraction with platform-specific headers:

1. **Token Extraction**: Attempts to get CSRF from `csrftoken` cookie, falls back to regex extraction [user_scanner/email_scan/social/instagram.py:14-19]()
2. **Specialized Headers**: Requires `x-ig-app-id`, `x-asbd-id`, and `x-csrftoken` [user_scanner/email_scan/social/instagram.py:26-28]()
3. **API Endpoint**: POST to password recovery API `account_recovery_send_ajax` [user_scanner/email_scan/social/instagram.py:35-39]()
4. **Status Interpretation**: JSON field `status` with `"ok"` (taken) or `"fail"` (available) [user_scanner/email_scan/social/instagram.py:43-48]()

**Sources:** [user_scanner/email_scan/social/instagram.py:6-61]()

### WordPress: Nested API Response

WordPress [user_scanner/email_scan/dev/wordpress.py:1-54]() uses an envelope-wrapped API where the actual status is nested inside the response:

```python
# From wordpress.py:33-44
data = response.json()
inner_code = data.get("code")  # Inner status code
body = data.get("body", {})

if inner_code == 200:
    return Result.taken()
elif inner_code == 404 and body.get("error") == "unknown_user":
    return Result.available()
```

The outer HTTP response is 200, but the `code` field inside determines the actual result [user_scanner/email_scan/dev/wordpress.py:35-41]().

**Sources:** [user_scanner/email_scan/dev/wordpress.py:5-49]()

## Common Implementation Patterns

### CSRF Token Extraction Approaches

| Approach | Modules | Implementation |
|----------|---------|----------------|
| HTML regex | Mastodon, GitHub, Codecademy, Codepen | `re.search(r'name="csrf-token" content="([^"]+)"')` |
| Cookie extraction | Instagram, Zoho | `client.cookies.get("csrftoken")` or `client.cookies.get("iamcsr")` |
| Hardcoded value | LeetCode | Static string included in headers |
| Not required | X, HubSpot, WordPress, Envato | Direct API access |

**Sources:** [user_scanner/email_scan/social/mastodon.py:24-25](), [user_scanner/email_scan/dev/github.py:32](), [user_scanner/email_scan/pipeline/zoho.py:19](), [user_scanner/email_scan/dev/leetcode.py:10]()

### Response Interpretation Strategies

| Strategy | Detection Method | Example Modules |
|----------|-----------------|-----------------|
| String matching | Search for specific phrases in response text | Mastodon, GitHub, Instagram |
| JSON status field | Parse JSON and check status/error fields | X, HubSpot, LeetCode, Zoho |
| HTTP status codes | Use different status codes for different outcomes | Envato, Axonaut |
| Redirect detection | Check Location header for redirects | Axonaut |

**Sources:** [user_scanner/email_scan/social/mastodon.py:45-50](), [user_scanner/email_scan/social/x.py:28-33](), [user_scanner/email_scan/dev/envato.py:28-36](), [user_scanner/email_scan/pipeline/axonaut.py:22-27]()

## Error Handling Patterns

All modules implement consistent error handling following these patterns:

1. **Rate Limiting**: Detect 429 status or specific error messages and return `Result.error("Rate limited")` [user_scanner/email_scan/social/x.py:24-25]()
2. **Timeout Handling**: Catch `httpx.TimeoutException` and return descriptive errors [user_scanner/email_scan/pipeline/hubspot.py:46-47]()
3. **IP Flagging**: Detect region blocks or IP restrictions [user_scanner/email_scan/social/mastodon.py:47-48]()
4. **Unexpected Responses**: Catch generic exceptions and return `Result.error(str(e))` [user_scanner/email_scan/pipeline/hubspot.py:48-49]()

All modules use `httpx.AsyncClient` with HTTP/2 support and appropriate timeouts (typically 5-10 seconds) [user_scanner/email_scan/social/mastodon.py:18](), [user_scanner/email_scan/pipeline/hubspot.py:17]().

**Sources:** [user_scanner/email_scan/social/mastodon.py:51-56](), [user_scanner/email_scan/pipeline/hubspot.py:46-49](), [user_scanner/email_scan/dev/github.py:70-71]()

---

# Page: Username Scanning System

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

# Page: Username Validation Patterns

# Username Validation Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [user_scanner/core/__init__.py](user_scanner/core/__init__.py)
- [user_scanner/user_scan/creator/twitch.py](user_scanner/user_scan/creator/twitch.py)
- [user_scanner/user_scan/gaming/battlenet.py](user_scanner/user_scan/gaming/battlenet.py)
- [user_scanner/user_scan/gaming/roblox.py](user_scanner/user_scan/gaming/roblox.py)
- [user_scanner/user_scan/social/instagram.py](user_scanner/user_scan/social/instagram.py)
- [user_scanner/user_scan/social/soundcloud.py](user_scanner/user_scan/social/soundcloud.py)
- [user_scanner/user_scan/social/threads.py](user_scanner/user_scan/social/threads.py)

</details>



## Purpose and Scope

This document covers the validation patterns used by username scanning modules in the `user_scan/` directory. Username validators determine whether a username is available (free to register) or taken (already in use) on various platforms. For email validation patterns, see [Email Validation Patterns](#4.1). For information on writing new username validators, see [Writing Username Validators](#8.3).

The username validation system provides two primary orchestrator helper functions that handle HTTP requests, error handling, and result formatting: `status_validate` for simple status code checks and `generic_validate` for custom response processing. Most validators also implement input validation before making network requests to catch invalid usernames early.

**Sources:** [CONTRIBUTING.md:124-246](), [user_scanner/user_scan/gaming/battlenet.py:1-72]()

---

## Core Validation Patterns

### Status Validate Pattern

The `status_validate` pattern handles platforms where username availability can be determined purely from HTTP status codes. This is the simplest validation pattern and should be used when possible.

**Typical Status Code Mappings:**
- `404` → Username available (profile not found)
- `200` → Username taken (profile exists)
- `403` → Access blocked (regional restriction or rate limit)
- `429` → Rate limited

**Function Signature:**
```python
status_validate(
    url: str,
    available_status: int,
    taken_status: int,
    show_url: str = None,
    headers: dict = None,
    params: dict = None,
    timeout: float = 5.0,
    follow_redirects: bool = False,
    http2: bool = False
) -> Result
```

**Example: Threads Username Validation**

The Threads validator demonstrates the simplest form of status validation using an API endpoint:

[user_scanner/user_scan/social/threads.py:1-18]()

```mermaid
graph TD
    Input["validate_threads(user)"]
    URL["Build API URL:<br/>threads.net/api/v1/users/web_profile_info/"]
    Headers["Set Headers:<br/>User-Agent, X-IG-App-ID, etc."]
    StatusVal["status_validate()"]
    HTTP["HTTP GET Request"]
    
    Status404["HTTP 404"]
    Status200["HTTP 200"]
    StatusOther["HTTP 4xx/5xx"]
    
    Available["Result.available()"]
    Taken["Result.taken()"]
    Error["Result.error()"]
    
    Input --> URL
    URL --> Headers
    Headers --> StatusVal
    StatusVal --> HTTP
    
    HTTP --> Status404
    HTTP --> Status200
    HTTP --> StatusOther
    
    Status404 --> Available
    Status200 --> Taken
    StatusOther --> Error
```

**Example: Instagram Username Validation**

Instagram uses a similar pattern but includes query parameters:

[user_scanner/user_scan/social/instagram.py:1-32]()

Key differences:
- Uses `params` dictionary for query parameters
- Enables HTTP/2 with `http2=True` flag
- Includes extensive security headers (`sec-ch-ua-*`, `x-ig-app-id`)

**Sources:** [CONTRIBUTING.md:220-244](), [user_scanner/user_scan/social/threads.py:1-18](), [user_scanner/user_scan/social/instagram.py:1-32]()

---

### Generic Validate Pattern

The `generic_validate` pattern enables custom response processing through a processor callback function. Use this pattern when:
- Response body inspection is required
- Status codes alone are insufficient
- Multiple conditions determine availability
- API responses need JSON parsing

**Function Signature:**
```python
generic_validate(
    url: str,
    processor: Callable[[httpx.Response], Result],
    show_url: str = None,
    headers: dict = None,
    params: dict = None,
    method: str = 'GET',
    content: str = None,
    timeout: float = 5.0,
    follow_redirects: bool = False
) -> Result
```

**Processor Function Requirements:**
- Must accept `httpx.Response` as single parameter
- Must return `Result.available()`, `Result.taken()`, or `Result.error(msg)`
- Should handle unexpected status codes gracefully

**Example: Battle.net Username Validation**

Battle.net demonstrates JSON API parsing with input validation:

[user_scanner/user_scan/gaming/battlenet.py:1-59]()

```mermaid
graph TD
    Input["validate_battlenet(user)"]
    
    ValidateLen["Length Check:<br/>3-12 characters"]
    ValidateRegex["Regex Check:<br/>^[a-zA-Z][a-zA-Z0-9]*$"]
    
    BuildURL["Build Overwatch API URL"]
    SetHeaders["Set Headers"]
    
    GenericVal["generic_validate()"]
    HTTP["HTTP GET Request"]
    
    Processor["process(response)<br/>callback function"]
    ParseJSON["Parse JSON Response"]
    
    EmptyArray["data = []"]
    NonEmptyArray["data = [...]"]
    BadStatus["status != 200"]
    
    Available["Result.available()"]
    Taken["Result.taken()<br/>with match count"]
    Error["Result.error()"]
    
    Input --> ValidateLen
    ValidateLen -->|Invalid| Error
    ValidateLen -->|Valid| ValidateRegex
    ValidateRegex -->|Invalid| Error
    ValidateRegex -->|Valid| BuildURL
    
    BuildURL --> SetHeaders
    SetHeaders --> GenericVal
    GenericVal --> HTTP
    HTTP --> Processor
    
    Processor --> ParseJSON
    ParseJSON --> EmptyArray
    ParseJSON --> NonEmptyArray
    ParseJSON --> BadStatus
    
    EmptyArray --> Available
    NonEmptyArray --> Taken
    BadStatus --> Error
```

**Example: SoundCloud Username Validation**

SoundCloud requires HTML content inspection for username detection:

[user_scanner/user_scan/social/soundcloud.py:1-30]()

The processor function checks multiple patterns in the HTML response:
- `soundcloud://users:{user}` in text
- `"username":"{user}"` in JSON-LD data
- Generic presence of username-related strings

**Example: Twitch Username Validation**

Twitch uses a GraphQL API requiring POST requests with JSON payloads:

[user_scanner/user_scan/creator/twitch.py:1-69]()

Notable patterns:
- GraphQL query with persisted query hash
- POST method with JSON content
- Response inspection of `__typename` field (`"User"` vs `"UserDoesNotExist"`)

**Sources:** [CONTRIBUTING.md:145-218](), [user_scanner/user_scan/gaming/battlenet.py:1-59](), [user_scanner/user_scan/social/soundcloud.py:1-30](), [user_scanner/user_scan/creator/twitch.py:1-69]()

---

## Input Validation Strategies

Username validators should validate input before making network requests to fail fast on invalid usernames. Common validation checks include length constraints, character restrictions, and format requirements.

### Length Validation

Most platforms enforce minimum and maximum username lengths:

| Platform | Minimum Length | Maximum Length | Reference |
|----------|----------------|----------------|-----------|
| Twitch | 4 | 25 | [user_scanner/user_scan/creator/twitch.py:8-9]() |
| Battle.net | 3 | 12 | [user_scanner/user_scan/gaming/battlenet.py:25-26]() |

Implementation pattern:
```python
if not (min_len <= len(username) <= max_len):
    return Result.error("Length must be X-Y characters")
```

### Regex Pattern Validation

Platforms enforce character restrictions using regular expressions:

**Twitch Pattern** [user_scanner/user_scan/creator/twitch.py:11-12]():
```python
if not re.match(r"^[a-zA-Z0-9]+$", user):
    return Result.error("Username can only contain alphanumeric characters (a-z, 0-9)")
```
- Alphanumeric only (no special characters)
- No underscores, hyphens, or spaces

**Battle.net Pattern** [user_scanner/user_scan/gaming/battlenet.py:28-29]():
```python
if not re.match(r"^[a-zA-Z][a-zA-Z0-9]*$", username):
    return Result.error("Must start with letter, only letters and numbers allowed")
```
- Must start with a letter
- Subsequent characters can be letters or numbers
- BattleTags use discriminator numbers (Username#1234) which are stripped before validation

### Special Format Handling

Some platforms have unique username formats requiring preprocessing:

**Battle.net BattleTags** [user_scanner/user_scan/gaming/battlenet.py:22-23]():
```python
# Strip discriminator if present: Username#1234 -> Username
username = user.split("#")[0]
```

**Sources:** [user_scanner/user_scan/creator/twitch.py:7-12](), [user_scanner/user_scan/gaming/battlenet.py:21-29]()

---

## Validation Pattern Decision Flow

```mermaid
graph TD
    Start["Start: New Username Validator"]
    
    InputVal["Does platform have<br/>username format rules?"]
    AddValidation["Add regex/length<br/>validation"]
    SkipValidation["Skip input validation"]
    
    StatusQuestion["Can availability be determined<br/>solely by HTTP status code?"]
    
    UseStatus["Use status_validate()"]
    StatusImpl["Identify status codes:<br/>404=available, 200=taken"]
    
    UseGeneric["Use generic_validate()"]
    
    ResponseType["What type of response<br/>processing is needed?"]
    
    JSONParse["JSON API Response"]
    HTMLParse["HTML Content Inspection"]
    MultiCondition["Multiple Conditions"]
    
    WriteProcessor["Write processor(response)<br/>callback function"]
    
    TestModule["Test against<br/>real platform"]
    
    Start --> InputVal
    InputVal -->|Yes| AddValidation
    InputVal -->|No| SkipValidation
    
    AddValidation --> StatusQuestion
    SkipValidation --> StatusQuestion
    
    StatusQuestion -->|Yes| UseStatus
    StatusQuestion -->|No| UseGeneric
    
    UseStatus --> StatusImpl
    StatusImpl --> TestModule
    
    UseGeneric --> ResponseType
    ResponseType --> JSONParse
    ResponseType --> HTMLParse
    ResponseType --> MultiCondition
    
    JSONParse --> WriteProcessor
    HTMLParse --> WriteProcessor
    MultiCondition --> WriteProcessor
    WriteProcessor --> TestModule
```

**Sources:** [CONTRIBUTING.md:258-263]()

---

## Advanced Validation Patterns

### Fallback Strategies

Some validators implement fallback mechanisms when the primary method fails. Roblox demonstrates this pattern:

[user_scanner/user_scan/gaming/roblox.py:5-43]()

```mermaid
graph LR
    Start["validate_roblox(user)"]
    
    API["Primary: Search API<br/>generic_validate()"]
    ParseJSON["Parse JSON results"]
    
    CheckMatch["Match found in<br/>search results?"]
    RateLimit["Rate limited?<br/>429 status"]
    
    Fallback["Fallback: Profile URL<br/>status_validate()"]
    
    Success["Return Result"]
    
    Start --> API
    API --> ParseJSON
    ParseJSON --> CheckMatch
    
    CheckMatch -->|Yes| Success
    CheckMatch -->|No| RateLimit
    
    RateLimit -->|Yes| Fallback
    RateLimit -->|No| Success
    
    Fallback --> Success
```

The Roblox validator:
1. Attempts API search with JSON parsing (preferred method)
2. If rate limited (429), falls back to simple profile URL status check
3. Returns appropriate result from whichever method succeeds

This pattern is useful when:
- API endpoints have stricter rate limits than web pages
- Multiple detection methods exist with different reliability
- Graceful degradation is needed

### GraphQL API Pattern

Modern platforms increasingly use GraphQL APIs requiring structured queries. The Twitch validator demonstrates this:

[user_scanner/user_scan/creator/twitch.py:14-44]()

**Key GraphQL Patterns:**
- POST request to GQL endpoint
- JSON payload with `operationName`, `variables`, and `persistedQuery`
- Client ID and version headers for API authentication
- Response parsing of nested data structures (`data[0].data.user.__typename`)

**GraphQL Response Handling:**
```python
def process(response: httpx.Response) -> Result:
    data = response.json()
    user_data = data[0].get('data', {}).get('user', {})
    typename = user_data.get('__typename')
    
    if typename == "User":
        return Result.taken()
    elif typename == "UserDoesNotExist":
        return Result.available()
    else:
        return Result.error("Unexpected GraphQL response")
```

### Error Condition Handling

Robust validators handle platform-specific error conditions. SoundCloud demonstrates 403 handling:

[user_scanner/user_scan/social/soundcloud.py:9-11]()
```python
if response.status_code == 403:
    return Result.error("[403] Request forbidden try using proxy or VPN")
```

Roblox handles API-specific error codes:

[user_scanner/user_scan/gaming/roblox.py:16-24]()
```python
if response.status_code == 400:
    error = search_results["errors"][0]
    if error["code"] == 6:
        return Result.error("Username is too short")
    if error["code"] == 5:
        return Result.error("Username was filtered")
```

**Sources:** [user_scanner/user_scan/gaming/roblox.py:5-43](), [user_scanner/user_scan/creator/twitch.py:14-69](), [user_scanner/user_scan/social/soundcloud.py:9-28]()

---

## Pattern Implementation Summary

| Pattern | Use Case | HTTP Method | Response Processing | Example Modules |
|---------|----------|-------------|---------------------|-----------------|
| **status_validate** | Simple status code mapping | GET | Status code only | threads, instagram |
| **generic_validate (JSON)** | API responses requiring parsing | GET/POST | JSON extraction | battlenet, roblox, twitch |
| **generic_validate (HTML)** | Web pages requiring content inspection | GET | HTML/text matching | soundcloud |
| **generic_validate (Multi-step)** | Complex conditional logic | GET/POST | Multiple checks | roblox (fallback) |

**Common Headers:**
- `User-Agent`: Required by most platforms to appear as browser traffic
- `Accept`: Specify expected content type (e.g., `application/json`)
- `Referer`: Some platforms require origin/referrer headers
- Platform-specific: API keys (`X-IG-App-ID`), client IDs, security tokens

**Common Parameters:**
- `timeout`: Default 5-15 seconds depending on platform reliability
- `follow_redirects`: Enable for platforms with redirect chains
- `http2`: Enable for modern platforms supporting HTTP/2

**Sources:** [CONTRIBUTING.md:1-296](), [user_scanner/user_scan/social/threads.py:1-18](), [user_scanner/user_scan/gaming/battlenet.py:1-59](), [user_scanner/user_scan/gaming/roblox.py:1-43]()

---

# Page: Username Platform Categories

# Username Platform Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/user_scan/community/hackernews.py](user_scanner/user_scan/community/hackernews.py)
- [user_scanner/user_scan/community/stackoverflow.py](user_scanner/user_scan/community/stackoverflow.py)
- [user_scanner/user_scan/creator/devto.py](user_scanner/user_scan/creator/devto.py)
- [user_scanner/user_scan/creator/hashnode.py](user_scanner/user_scan/creator/hashnode.py)
- [user_scanner/user_scan/creator/itch_io.py](user_scanner/user_scan/creator/itch_io.py)
- [user_scanner/user_scan/creator/kaggle.py](user_scanner/user_scan/creator/kaggle.py)
- [user_scanner/user_scan/creator/medium.py](user_scanner/user_scan/creator/medium.py)
- [user_scanner/user_scan/creator/producthunt.py](user_scanner/user_scan/creator/producthunt.py)
- [user_scanner/user_scan/creator/substack.py](user_scanner/user_scan/creator/substack.py)
- [user_scanner/user_scan/creator/twitch.py](user_scanner/user_scan/creator/twitch.py)
- [user_scanner/user_scan/gaming/battlenet.py](user_scanner/user_scan/gaming/battlenet.py)
- [user_scanner/user_scan/gaming/roblox.py](user_scanner/user_scan/gaming/roblox.py)
- [user_scanner/user_scan/social/instagram.py](user_scanner/user_scan/social/instagram.py)
- [user_scanner/user_scan/social/soundcloud.py](user_scanner/user_scan/social/soundcloud.py)
- [user_scanner/user_scan/social/threads.py](user_scanner/user_scan/social/threads.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This document catalogs the organizational structure of username scanning modules within the `user_scan/` directory. It lists all platform categories, the platforms within each category, and their corresponding module file paths. This page focuses on the **categorization and directory structure** of username validators.

For information about how username validation patterns work (e.g., `status_validate`, `generic_validate`), see [Username Validation Patterns](#5.1). For detailed analysis of specific module implementations, see [Notable Username Modules](#5.3).

**Sources**: [README.md:185-200]()

---

## Category Organization System

Username scanning modules are organized into category subdirectories under `user_scanner/user_scan/`. Each category represents a logical grouping of platforms that serve similar purposes or target similar user communities. This organization enables:

- **Selective scanning**: Users can scan only relevant categories using the `-c` flag
- **Easy module discovery**: Developers can quickly locate where to add new platform support
- **Logical grouping**: Related platforms are co-located for maintenance and testing

Categories are detected automatically by the module loading system in [user_scanner/core/helpers.py](). The category name is derived from the directory name and is exposed in `Result` objects as the `category` field.

**Sources**: [README.md:185-200](), [README.md:89-94]()

---

## Directory Structure

The following diagram shows the file system organization of username scanning modules:

**Diagram: user_scan Directory Tree**

```mermaid
graph TB
    ROOT["user_scanner/user_scan/"]
    
    DEV["dev/"]
    SOCIAL["social/"]
    CREATOR["creator/"]
    GAMING["gaming/"]
    COMMUNITY["community/"]
    
    ROOT --> DEV
    ROOT --> SOCIAL
    ROOT --> CREATOR
    ROOT --> GAMING
    ROOT --> COMMUNITY
    
    DEV --> DEV_GH["github.py"]
    DEV --> DEV_GL["gitlab.py"]
    DEV --> DEV_NPM["npm.py"]
    DEV --> DEV_ETC["..."]
    
    SOCIAL --> SOC_INS["instagram.py"]
    SOCIAL --> SOC_THR["threads.py"]
    SOCIAL --> SOC_SND["soundcloud.py"]
    SOCIAL --> SOC_ETC["..."]
    
    CREATOR --> CRE_TWI["twitch.py"]
    CREATOR --> CRE_MED["medium.py"]
    CREATOR --> CRE_HSH["hashnode.py"]
    CREATOR --> CRE_DEV["devto.py"]
    CREATOR --> CRE_SUB["substack.py"]
    CREATOR --> CRE_KAG["kaggle.py"]
    CREATOR --> CRE_ITCH["itch_io.py"]
    CREATOR --> CRE_PROD["producthunt.py"]
    CREATOR --> CRE_ETC["..."]
    
    GAMING --> GAM_ROB["roblox.py"]
    GAMING --> GAM_BTL["battlenet.py"]
    GAMING --> GAM_ETC["..."]
    
    COMMUNITY --> COM_SO["stackoverflow.py"]
    COMMUNITY --> COM_HN["hackernews.py"]
    COMMUNITY --> COM_ETC["..."]
```

Each `.py` file contains a `validate_<platform>` function that returns a `Result` object indicating username availability status.

**Sources**: [README.md:185-200](), [user_scanner/user_scan/gaming/battlenet.py:1-72](), [user_scanner/user_scan/social/threads.py:1-30](), [user_scanner/user_scan/creator/twitch.py:1-83](), [user_scanner/user_scan/community/stackoverflow.py:1-36]()

---

## Category Reference

The table below lists all username scanning categories with representative platforms. The "Module Count" reflects the number of validators in each category as of version 1.3.0.

| Category | Directory Path | Primary Focus | Example Platforms |
|----------|---------------|---------------|-------------------|
| **Developer Platforms** | `user_scan/dev/` | Software development, code hosting, package registries | GitHub, GitLab, npm, Replit, Huggingface |
| **Social Platforms** | `user_scan/social/` | Social networking, microblogging, messaging | Instagram, Threads, SoundCloud, Twitter/X, Reddit, Discord |
| **Creator Platforms** | `user_scan/creator/` | Content creation, blogging, streaming, patronage | Twitch, Medium, Hashnode, Dev.to, Substack, Kaggle, Itch.io, ProductHunt |
| **Gaming Platforms** | `user_scan/gaming/` | Video games, gaming communities, esports | Roblox, Battle.net, Chess.com, Lichess, Minecraft |
| **Community Platforms** | `user_scan/community/` | Forums, Q&A sites, discussion boards | StackOverflow, HackerNews, Lemmy |

**Sources**: [README.md:194-199]()

---

## Developer Platforms (dev/)

**Directory**: `user_scanner/user_scan/dev/`

Developer platforms encompass software development ecosystems including code repositories, package registries, developer forums, and technical documentation sites. These platforms typically have strict username requirements (alphanumeric, hyphens, underscores) to ensure compatibility with URLs, package names, and Git remotes.

**Representative Platforms**:
- **GitHub**: Code hosting, version control
- **GitLab**: DevOps lifecycle platform
- **npm**: JavaScript package registry
- **Replit**: Online IDE and collaboration
- **Huggingface**: ML model repository
- **Xda-developers**: Mobile development forum

**Typical Validation Characteristics**:
- Username length: 3-39 characters (GitHub), 1-255 characters (GitLab)
- Allowed characters: Alphanumeric, hyphens, underscores
- Reserved names: Common in package registries (e.g., `admin`, `root`, `npm`)
- Case sensitivity: Usually case-insensitive

**Sources**: [README.md:194](), [README.md:80-84]()

---

## Social Platforms (social/)

**Directory**: `user_scanner/user_scan/social/`

Social platforms include general-purpose social networks, microblogging services, photo/video sharing platforms, and messaging applications. These platforms often have complex validation logic due to high traffic, anti-bot measures, and regional restrictions.

**Representative Platforms**:
- **Instagram**: Photo/video sharing ([user_scanner/user_scan/social/instagram.py:1-44]())
- **Threads**: Text-based microblogging ([user_scanner/user_scan/social/threads.py:1-30]())
- **SoundCloud**: Music streaming and sharing ([user_scanner/user_scan/social/soundcloud.py:1-43]())
- **Twitter/X**: Microblogging platform
- **Reddit**: Discussion forums
- **Discord**: Chat and community platform
- **Mastodon**: Federated social network

**Typical Validation Characteristics**:
- Username length: 1-30 characters (Twitter), variable per platform
- Allowed characters: Alphanumeric, underscores, periods, hyphens
- API complexity: Many require custom headers (X-IG-App-ID for Instagram/Threads)
- Rate limiting: Aggressive protection requiring proxy rotation

**Example: Instagram Validation**

The Instagram validator uses the internal API endpoint `/api/v1/users/web_profile_info/` with platform-specific headers including `x-ig-app-id` for authentication:

[user_scanner/user_scan/social/instagram.py:4-32]()

**Sources**: [README.md:195](), [user_scanner/user_scan/social/instagram.py:1-44](), [user_scanner/user_scan/social/threads.py:1-30](), [user_scanner/user_scan/social/soundcloud.py:1-43]()

---

## Creator Platforms (creator/)

**Directory**: `user_scanner/user_scan/creator/`

Creator platforms serve content producers including writers, streamers, artists, and educators. These platforms monetize through subscriptions, patronage, or ad revenue. Username validation often includes input sanitization to prevent URL collisions with subdomain-based profile systems.

**Representative Platforms**:
- **Twitch**: Live streaming ([user_scanner/user_scan/creator/twitch.py:1-83]())
- **Medium**: Long-form blogging ([user_scanner/user_scan/creator/medium.py:1-49]())
- **Hashnode**: Technical blogging ([user_scanner/user_scan/creator/hashnode.py:1-48]())
- **Dev.to**: Developer blogging ([user_scanner/user_scan/creator/devto.py:1-20]())
- **Substack**: Newsletter platform ([user_scanner/user_scan/creator/substack.py:1-38]())
- **Kaggle**: Data science competitions ([user_scanner/user_scan/creator/kaggle.py:1-20]())
- **Itch.io**: Indie game distribution ([user_scanner/user_scan/creator/itch_io.py:1-31]())
- **ProductHunt**: Product discovery ([user_scanner/user_scan/creator/producthunt.py:1-35]())
- **Patreon**: Creator patronage

**Typical Validation Characteristics**:
- Username length: 4-25 characters (Twitch), 4-32 characters (Substack)
- Allowed characters: Often restricted to lowercase alphanumeric for subdomain compatibility
- Subdomain profiles: Platforms like Substack use `{username}.substack.com` format
- API complexity: Twitch uses GraphQL with persisted queries

**Example: Twitch GraphQL Validation**

Twitch uses a GraphQL API with a persisted query hash for the `ChannelLayout` operation. The validator checks the `__typename` field to distinguish between `User` (taken) and `UserDoesNotExist` (available):

[user_scanner/user_scan/creator/twitch.py:14-62]()

**Example: Substack Subdomain Validation**

Substack enforces lowercase-only usernames because each profile exists at `{username}.substack.com`. The validator returns specific error messages for uppercase characters:

[user_scanner/user_scan/creator/substack.py:9-12]()

**Sources**: [README.md:196](), [user_scanner/user_scan/creator/twitch.py:1-83](), [user_scanner/user_scan/creator/medium.py:1-49](), [user_scanner/user_scan/creator/hashnode.py:1-48](), [user_scanner/user_scan/creator/devto.py:1-20](), [user_scanner/user_scan/creator/substack.py:1-38](), [user_scanner/user_scan/creator/kaggle.py:1-20](), [user_scanner/user_scan/creator/itch_io.py:1-31](), [user_scanner/user_scan/creator/producthunt.py:1-35]()

---

## Gaming Platforms (gaming/)

**Directory**: `user_scanner/user_scan/gaming/`

Gaming platforms include video game launchers, gaming social networks, esports platforms, and game-specific services. Username formats vary widely—some use simple usernames while others implement discriminator systems (e.g., BattleTags).

**Representative Platforms**:
- **Roblox**: Game platform and creation system ([user_scanner/user_scan/gaming/roblox.py:1-55]())
- **Battle.net**: Blizzard gaming network ([user_scanner/user_scan/gaming/battlenet.py:1-72]())
- **Chess.com**: Online chess platform
- **Lichess**: Open-source chess server
- **Minecraft**: Username availability for Java Edition

**Typical Validation Characteristics**:
- Username length: 3-20 characters (Minecraft), 3-12 characters (BattleTags)
- Special formats: Battle.net uses `Username#1234` BattleTag system
- API availability: Roblox provides official search API, others require scraping
- Fallback strategies: Multiple validation methods for rate limit mitigation

**Example: Battle.net BattleTag Handling**

Battle.net uses a BattleTag system where usernames are followed by `#1234` discriminators. The validator strips the discriminator and searches the Overwatch player database. Note that this checks Overwatch profiles specifically, not all Battle.net accounts:

[user_scanner/user_scan/gaming/battlenet.py:7-23]()

The validator also implements input validation for BattleTag username rules:
[user_scanner/user_scan/gaming/battlenet.py:25-29]()

**Example: Roblox API with Fallback**

Roblox provides an official API but implements aggressive rate limiting (HTTP 429). The validator first attempts the API endpoint, then falls back to status code validation if rate-limited:

[user_scanner/user_scan/gaming/roblox.py:33-42]()

**Sources**: [README.md:198](), [user_scanner/user_scan/gaming/roblox.py:1-55](), [user_scanner/user_scan/gaming/battlenet.py:1-72]()

---

## Community Platforms (community/)

**Directory**: `user_scanner/user_scan/community/`

Community platforms encompass Q&A sites, discussion forums, and collaborative knowledge bases. These platforms often use search-based validation since they lack dedicated availability APIs.

**Representative Platforms**:
- **StackOverflow**: Programming Q&A ([user_scanner/user_scan/community/stackoverflow.py:1-36]())
- **HackerNews**: Tech news aggregator ([user_scanner/user_scan/community/hackernews.py:1-34]())
- **Lemmy**: Federated link aggregator

**Typical Validation Characteristics**:
- Username length: 2-15 characters (HackerNews), variable per platform
- Allowed characters: Alphanumeric, underscores, hyphens
- Validation method: Search-based or profile page parsing (no dedicated APIs)
- Response parsing: Text-based pattern matching in HTML responses

**Example: StackOverflow Search-Based Validation**

StackOverflow lacks a username availability API. The validator uses the user search endpoint and parses HTML for the exact username match pattern `>{username}<`:

[user_scanner/user_scan/community/stackoverflow.py:4-23]()

**Example: HackerNews Profile Parsing**

HackerNews validation checks the profile page for the "No such user." message or profile metadata:

[user_scanner/user_scan/community/hackernews.py:15-20]()

**Sources**: [README.md:197](), [user_scanner/user_scan/community/stackoverflow.py:1-36](), [user_scanner/user_scan/community/hackernews.py:1-34]()

---

## Category-to-Module Mapping

The following diagram shows how CLI category selection (`-c` flag) maps to physical module files:

**Diagram: Category Selection Flow**

```mermaid
graph LR
    CLI["CLI: -c dev"]
    HELPERS["helpers.load_categories()"]
    DEV_DIR["user_scan/dev/"]
    MODULES["Module Discovery"]
    
    CLI --> HELPERS
    HELPERS --> DEV_DIR
    DEV_DIR --> MODULES
    
    MODULES --> MOD1["github.py<br/>validate_github()"]
    MODULES --> MOD2["gitlab.py<br/>validate_gitlab()"]
    MODULES --> MOD3["npm.py<br/>validate_npm()"]
    MODULES --> MOD4["..."]
    
    MOD1 --> RESULT1["Result(category='Dev')"]
    MOD2 --> RESULT2["Result(category='Dev')"]
    MOD3 --> RESULT3["Result(category='Dev')"]
```

When a user specifies `-c dev`, the engine loads all modules from `user_scan/dev/`, executes their `validate_*` functions, and enriches each `Result` with `category='Dev'`.

**Sources**: [README.md:89-94](), [README.md:185-200]()

---

## Module Naming Convention

All username scanning modules follow a strict naming convention that enables automatic discovery:

| Component | Convention | Example |
|-----------|-----------|---------|
| **File name** | `{platform}.py` (lowercase, underscores for spaces) | `battlenet.py`, `itch_io.py` |
| **Function name** | `validate_{platform}(user: str) -> Result` | `validate_battlenet(user)` |
| **Parameter** | `user` (string representing username to check) | `"john_doe"` |
| **Return type** | `Result` object from `user_scanner.core.result` | `Result.available()` |
| **Optional attribute** | `SITE_NAME = "Platform Name"` (for display formatting) | `SITE_NAME = "Battle.net"` |

The module loading system in `helpers.py` uses introspection to find all functions matching the `validate_*` pattern and dynamically imports them.

**Sources**: [user_scanner/user_scan/gaming/battlenet.py:7](), [user_scanner/user_scan/social/threads.py:3](), [user_scanner/user_scan/creator/twitch.py:7]()

---

## Cross-Category Platform Examples

Some platforms appear in multiple categories based on their multifaceted nature:

| Platform | Primary Category | Also Found In | Rationale |
|----------|-----------------|---------------|-----------|
| **Medium** | creator/ | social/ | Serves both content creators and social readers |
| **Mastodon** | social/ | community/ | Federated social network with strong community aspects |
| **Kaggle** | creator/ | dev/ | Data science platform bridging technical and creative work |

Currently, the system implements each platform in its primary category only to avoid duplicate checks. Future enhancements may support category aliasing.

**Sources**: [user_scanner/user_scan/creator/medium.py:1-49](), [user_scanner/user_scan/creator/kaggle.py:1-20]()

---

# Page: Notable Username Modules

# Notable Username Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_scanner/user_scan/community/hackernews.py](user_scanner/user_scan/community/hackernews.py)
- [user_scanner/user_scan/community/lemmy.py](user_scanner/user_scan/community/lemmy.py)
- [user_scanner/user_scan/community/stackoverflow.py](user_scanner/user_scan/community/stackoverflow.py)
- [user_scanner/user_scan/creator/devto.py](user_scanner/user_scan/creator/devto.py)
- [user_scanner/user_scan/creator/gumroad.py](user_scanner/user_scan/creator/gumroad.py)
- [user_scanner/user_scan/creator/hashnode.py](user_scanner/user_scan/creator/hashnode.py)
- [user_scanner/user_scan/creator/itch_io.py](user_scanner/user_scan/creator/itch_io.py)
- [user_scanner/user_scan/creator/kaggle.py](user_scanner/user_scan/creator/kaggle.py)
- [user_scanner/user_scan/creator/medium.py](user_scanner/user_scan/creator/medium.py)
- [user_scanner/user_scan/creator/producthunt.py](user_scanner/user_scan/creator/producthunt.py)
- [user_scanner/user_scan/creator/substack.py](user_scanner/user_scan/creator/substack.py)
- [user_scanner/user_scan/creator/twitch.py](user_scanner/user_scan/creator/twitch.py)
- [user_scanner/user_scan/gaming/battlenet.py](user_scanner/user_scan/gaming/battlenet.py)
- [user_scanner/user_scan/gaming/roblox.py](user_scanner/user_scan/gaming/roblox.py)
- [user_scanner/user_scan/social/instagram.py](user_scanner/user_scan/social/instagram.py)
- [user_scanner/user_scan/social/soundcloud.py](user_scanner/user_scan/social/soundcloud.py)
- [user_scanner/user_scan/social/threads.py](user_scanner/user_scan/social/threads.py)

</details>



This page provides detailed technical analysis of representative username validation modules that demonstrate different validation patterns and HTTP request strategies used throughout the user-scanner system. For an overview of validation patterns and the distinction between `status_validate` and `generic_validate`, see [Username Validation Patterns](#5.1). For a complete inventory of supported platforms organized by category, see [Username Platform Categories](#5.2).

The modules examined here were selected to illustrate key implementation techniques:

- **BattleTag discriminator handling** - stripping numeric suffixes (Battle.net)
- **API with rate-limit fallback** - dual-strategy validation (Roblox)
- **HTML search result parsing** - extracting usernames from search pages (StackOverflow)
- **GraphQL with persisted queries** - modern API patterns (Twitch)
- **Dedicated username check endpoints** - POST-based validation APIs (Hashnode)
- **HTML meta tag extraction** - Open Graph profile detection (Medium)
- **Multi-pattern HTML matching** - compound string searches (SoundCloud)

Each section details the validation logic, HTTP request construction, response parsing strategies, and error handling approaches.

## Battle.net: BattleTag Discriminator Handling

Battle.net uses a BattleTag system where usernames include a numeric discriminator (e.g., `Username#1234`) to allow duplicate base usernames. The `validate_battlenet` function validates against the Overwatch player database, automatically handling discriminator stripping.

### Implementation Architecture

[user_scanner/user_scan/gaming/battlenet.py:7-59]()

The validator strips any discriminator suffix before validation:

```python
username = user.split("#")[0]
```

This occurs at [user_scanner/user_scan/gaming/battlenet.py:23](), allowing users to input either `Username` or `Username#1234` formats.

### Input Validation Rules

| Constraint | Validation Check | Error Message | Line Reference |
|------------|------------------|---------------|----------------|
| Length | `3 <= len(username) <= 12` | "Length must be 3-12 characters" | [user_scanner/user_scan/gaming/battlenet.py:25-26]() |
| Start character | Must begin with letter | "Must start with letter, only letters and numbers allowed" | [user_scanner/user_scan/gaming/battlenet.py:28-29]() |
| Character set | `^[a-zA-Z][a-zA-Z0-9]*$` | Same as above | [user_scanner/user_scan/gaming/battlenet.py:28-29]() |

### HTTP Request Pattern

```
GET https://overwatch.blizzard.com/en-us/search/account-by-name/{username}
Accept: application/json
```

Headers configured at [user_scanner/user_scan/gaming/battlenet.py:34-38]() include a mobile User-Agent and JSON Accept header to ensure proper API response format.

### Response Processing Logic

The processor function [user_scanner/user_scan/gaming/battlenet.py:40-55]() interprets JSON array responses:

| Response Structure | Interpretation | Result Object |
|-------------------|----------------|---------------|
| `[]` (empty array) | No matching players | `Result.available()` with discriminator note |
| Array with N items | Username exists with N matches | `Result.taken(f"{N} match{'es' if N > 1 else ''}")` |
| Non-200 status | API error | `Result.error(f"Unexpected status: {code}")` |
| JSON parse failure | Response error | `Result.error("Failed to parse response")` |

The availability message explicitly states: "Battle.net allows duplicate usernames and distinguishes accounts with a numeric tag" [user_scanner/user_scan/gaming/battlenet.py:48](), informing users that the base username may still be usable with a different discriminator.

### Validation Flow Diagram

```mermaid
graph TD
    INPUT["Input: user string"]
    STRIP["Strip discriminator:<br/>user.split('#')[0]"]
    LEN_VAL{"Length validation:<br/>3 <= len <= 12?"}
    FORMAT_VAL{"Format validation:<br/>regex match?"}
    BUILD_REQ["Build HTTP request:<br/>overwatch.blizzard.com"]
    EXECUTE["generic_validate call"]
    PROCESSOR["process function"]
    PARSE_JSON["response.json"]
    CHECK_ARRAY{"isinstance(data, list)?"}
    CHECK_EMPTY{"len(data) == 0?"}
    
    INPUT --> STRIP
    STRIP --> LEN_VAL
    LEN_VAL -->|No| ERR_LEN["Result.error:<br/>Length must be 3-12 characters"]
    LEN_VAL -->|Yes| FORMAT_VAL
    FORMAT_VAL -->|No| ERR_FMT["Result.error:<br/>Must start with letter"]
    FORMAT_VAL -->|Yes| BUILD_REQ
    BUILD_REQ --> EXECUTE
    EXECUTE --> PROCESSOR
    PROCESSOR --> PARSE_JSON
    PARSE_JSON --> CHECK_ARRAY
    CHECK_ARRAY -->|No| ERR_STRUCT["Result.error:<br/>Unexpected response format"]
    CHECK_ARRAY -->|Yes| CHECK_EMPTY
    CHECK_EMPTY -->|Yes| AVAIL["Result.available:<br/>with discriminator note"]
    CHECK_EMPTY -->|No| TAKEN["Result.taken:<br/>N matches"]
    
    style STRIP fill:#f9f9f9
    style EXECUTE fill:#f9f9f9
    style PARSE_JSON fill:#f9f9f9
```

**Sources:** [user_scanner/user_scan/gaming/battlenet.py:1-72]()

## Roblox: API with Rate-Limit Fallback Strategy

The Roblox validator implements a sophisticated two-tier validation approach: it attempts the official API for precise results, then automatically falls back to status code validation when encountering rate limiting.

### Primary Strategy: Official Search API

The primary method queries the Roblox user search endpoint:

```
GET https://users.roblox.com/v1/users/search?keyword={user}&limit=10
```

Configured at [user_scanner/user_scan/gaming/roblox.py:7-8]().

### API Response Processing

The processor function [user_scanner/user_scan/gaming/roblox.py:10-31]() handles multiple status codes and error structures:

| HTTP Status | API Error Code | Interpretation | Result |
|-------------|---------------|----------------|--------|
| 200 | N/A | Search results returned | Iterate and match |
| 400 | `code: 6` | Username too short | `Result.error("Username is too short")` |
| 400 | `code: 5` | Username filtered by profanity | `Result.error("Username was filtered")` |
| 400 | Other | Generic validation error | `Result.error("Invalid username")` |
| 429 | N/A | Rate limit exceeded | Trigger fallback strategy |

### Username Matching Logic

When the API returns search results, the processor performs case-insensitive matching [user_scanner/user_scan/gaming/roblox.py:27-30]():

```python
for entry in search_results["data"]:
    if entry["name"].lower() == user.lower():
        return Result.taken()
return Result.available()
```

This prevents false negatives due to case mismatches in the API response.

### Fallback Strategy: Status Validation

When rate-limited, the module switches to a simplified approach [user_scanner/user_scan/gaming/roblox.py:36-42]():

```python
if result.get_reason() != "Too many requests":
    return result

url = f"https://www.roblox.com/user.aspx?username={user}"
return status_validate(url, 404, [200, 302], show_url=show_url, follow_redirects=True)
```

The fallback URL returns:
- **404**: Username available
- **200 or 302**: Username taken (profile exists)

### Dual-Strategy Validation Flow

```mermaid
graph TD
    INPUT["Input: username"]
    PRIMARY_REQ["Primary: generic_validate<br/>users.roblox.com/v1/users/search"]
    PROCESS_FUNC["process function"]
    CHECK_STATUS{"HTTP status?"}
    
    HANDLE_429["Check reason:<br/>get_reason"]
    REASON_CHECK{"Reason ==<br/>'Too many requests'?"}
    FALLBACK_REQ["Fallback: status_validate<br/>roblox.com/user.aspx"]
    FALLBACK_RESULT["404=available<br/>200/302=taken"]
    
    PARSE_JSON["response.json"]
    CHECK_ERROR{"Has error code?"}
    ERROR_CODES["Check error.code:<br/>6=too short<br/>5=filtered"]
    
    ITERATE["Iterate data array"]
    MATCH{"entry['name'].lower<br/>== user.lower?"}
    
    INPUT --> PRIMARY_REQ
    PRIMARY_REQ --> PROCESS_FUNC
    PROCESS_FUNC --> CHECK_STATUS
    
    CHECK_STATUS -->|200| PARSE_JSON
    CHECK_STATUS -->|400| CHECK_ERROR
    CHECK_STATUS -->|429| ERR_429["Result.error:<br/>Too many requests"]
    
    CHECK_ERROR -->|Yes| ERROR_CODES
    ERROR_CODES --> ERR_SPECIFIC["Result.error:<br/>Specific message"]
    CHECK_ERROR -->|No| ERR_INVALID["Result.error:<br/>Invalid username"]
    
    PARSE_JSON --> ITERATE
    ITERATE --> MATCH
    MATCH -->|Yes| TAKEN_PRIMARY["Result.taken"]
    MATCH -->|No| AVAIL_PRIMARY["Result.available"]
    
    ERR_429 --> HANDLE_429
    TAKEN_PRIMARY --> HANDLE_429
    AVAIL_PRIMARY --> HANDLE_429
    ERR_SPECIFIC --> HANDLE_429
    
    HANDLE_429 --> REASON_CHECK
    REASON_CHECK -->|No| RETURN_PRIMARY["Return primary result"]
    REASON_CHECK -->|Yes| FALLBACK_REQ
    FALLBACK_REQ --> FALLBACK_RESULT
    
    style PRIMARY_REQ fill:#f9f9f9
    style PROCESS_FUNC fill:#f9f9f9
    style FALLBACK_REQ fill:#f9f9f9
```

**Sources:** [user_scanner/user_scan/gaming/roblox.py:1-55]()

## StackOverflow: HTML Search Result Parsing

The StackOverflow validator uses a search-based approach without a dedicated API, parsing HTML responses to detect exact username matches within search results.

### Search Endpoint Pattern

[user_scanner/user_scan/community/stackoverflow.py:5-6]()

```
GET https://stackoverflow.com/users/filter?search={user}
```

This endpoint returns an HTML page containing user search results.

### HTML Pattern Matching Logic

The processor function [user_scanner/user_scan/community/stackoverflow.py:8-21]() implements text-based pattern detection:

| Pattern in `response.text` | Interpretation | Result |
|----------------------------|----------------|--------|
| `"No users matched your search."` | Zero results | `Result.available()` |
| `>{user}<` | Exact username in HTML tag | `Result.taken()` |
| Neither pattern found | Partial matches only | `Result.available()` |

The exact match pattern `>{user}<` [user_scanner/user_scan/community/stackoverflow.py:15]() looks for the username enclosed in HTML tags:

```python
pattern = f'>{user}<'
if pattern in text:
    return Result.taken()
```

This indicates the username appears as an exact match in the search results, not merely as a substring in a longer username.

### Pattern Detection Flow

```mermaid
graph TD
    INPUT["Input: username"]
    BUILD_URL["Construct URL:<br/>users/filter?search={user}"]
    EXECUTE["generic_validate call"]
    PROCESSOR["process function"]
    STATUS_CHECK{"response.status_code<br/>== 200?"}
    EXTRACT_TEXT["text = response.text"]
    CHECK_NO_MATCH{"Contains:<br/>'No users matched'?"}
    CHECK_EXACT{"Contains:<br/>'>{user}<'<br/>pattern?"}
    
    INPUT --> BUILD_URL
    BUILD_URL --> EXECUTE
    EXECUTE --> PROCESSOR
    PROCESSOR --> STATUS_CHECK
    STATUS_CHECK -->|No| ERR_STATUS["Result.error:<br/>Unexpected status code"]
    STATUS_CHECK -->|Yes| EXTRACT_TEXT
    EXTRACT_TEXT --> CHECK_NO_MATCH
    CHECK_NO_MATCH -->|Yes| AVAIL_NO_MATCH["Result.available:<br/>No users found"]
    CHECK_NO_MATCH -->|No| CHECK_EXACT
    CHECK_EXACT -->|Yes| TAKEN["Result.taken:<br/>Exact match found"]
    CHECK_EXACT -->|No| AVAIL_PARTIAL["Result.available:<br/>Only partial matches"]
    
    style EXECUTE fill:#f9f9f9
    style PROCESSOR fill:#f9f9f9
    style EXTRACT_TEXT fill:#f9f9f9
```

### Implementation Pattern

Uses `generic_validate` [user_scanner/user_scan/community/stackoverflow.py:23]() with a custom processor callback, typical for platforms lacking dedicated availability APIs:

```python
return generic_validate(url, process, show_url=show_url)
```

**Sources:** [user_scanner/user_scan/community/stackoverflow.py:1-36]()

## Twitch: GraphQL with Persisted Queries

The Twitch validator demonstrates modern GraphQL API patterns, using persisted queries with SHA-256 hashes for query identification and typename checking for availability detection.

### GraphQL Request Structure

[user_scanner/user_scan/creator/twitch.py:14-43]()

```
POST https://gql.twitch.tv/gql
Content-Type: application/json
```

The payload structure:

```json
[{
  "operationName": "ChannelLayout",
  "variables": {"channelLogin": user, "includeIsDJ": true},
  "extensions": {
    "persistedQuery": {
      "version": 1,
      "sha256Hash": "4c361fa1874dc8f6a49e62b56aa1032eccb31311bdb653918a924f96a8b2d1a6"
    }
  }
}]
```

The persisted query hash identifies a pre-registered GraphQL query on the Twitch server [user_scanner/user_scan/creator/twitch.py:24-29]().

### Input Validation Constraints

| Rule | Check | Error Message | Line |
|------|-------|---------------|------|
| Length | `4 <= len(user) <= 25` | "Username must be between 4 and 25 characters long" | [user_scanner/user_scan/creator/twitch.py:8-9]() |
| Characters | `^[a-zA-Z0-9]+$` | "Username can only contain alphanumeric characters (a-z, 0-9)" | [user_scanner/user_scan/creator/twitch.py:11-12]() |

### GraphQL Response Processing

The processor extracts the `__typename` field from nested response data [user_scanner/user_scan/creator/twitch.py:45-62]():

```python
data = response.json()
user_data = data[0].get('data', {}).get('user', {})
typename = user_data.get('__typename')
```

| `__typename` Value | Meaning | Result |
|-------------------|---------|--------|
| `"User"` | User object returned | `Result.taken()` |
| `"UserDoesNotExist"` | Explicit non-existence type | `Result.available()` |
| Other or missing | Unexpected structure | `Result.error("Unexpected GraphQL response structure or type.")` |

### GraphQL Validation Architecture

```mermaid
graph TD
    INPUT["Input: username"]
    LEN_CHECK{"Length check:<br/>4 <= len <= 25?"}
    ALPHA_CHECK{"Alphanumeric check:<br/>regex match?"}
    BUILD_PAYLOAD["Construct payload:<br/>operationName: ChannelLayout<br/>persistedQuery hash"]
    BUILD_HEADERS["Build headers:<br/>client-id, client-version"]
    EXECUTE["generic_validate<br/>method=POST"]
    PROCESSOR["process function"]
    PARSE_JSON["response.json"]
    EXTRACT_PATH["Navigate:<br/>data[0].data.user.__typename"]
    CHECK_TYPE{"typename value?"}
    
    INPUT --> LEN_CHECK
    LEN_CHECK -->|No| ERR_LEN["Result.error:<br/>Length must be 4-25"]
    LEN_CHECK -->|Yes| ALPHA_CHECK
    ALPHA_CHECK -->|No| ERR_ALPHA["Result.error:<br/>Alphanumeric only"]
    ALPHA_CHECK -->|Yes| BUILD_PAYLOAD
    BUILD_PAYLOAD --> BUILD_HEADERS
    BUILD_HEADERS --> EXECUTE
    EXECUTE --> PROCESSOR
    PROCESSOR --> PARSE_JSON
    PARSE_JSON --> EXTRACT_PATH
    EXTRACT_PATH --> CHECK_TYPE
    
    CHECK_TYPE -->|"User"| TAKEN["Result.taken"]
    CHECK_TYPE -->|"UserDoesNotExist"| AVAIL["Result.available"]
    CHECK_TYPE -->|Other/None| ERR_TYPE["Result.error:<br/>Unexpected structure"]
    
    style BUILD_PAYLOAD fill:#f9f9f9
    style EXECUTE fill:#f9f9f9
    style PARSE_JSON fill:#f9f9f9
```

### Request Configuration

The module uses `generic_validate` with POST method [user_scanner/user_scan/creator/twitch.py:64-69]():

```python
return generic_validate(
    url, process, show_url=show_url, headers=headers,
    method='POST',
    content=json.dumps(payload),
    follow_redirects=False
)
```

**Sources:** [user_scanner/user_scan/creator/twitch.py:1-83]()

## Hashnode: Dedicated Username Check Endpoint

Hashnode provides a specialized AJAX endpoint for username availability checking during signup, demonstrating a simple POST-based validation API pattern.

### API Endpoint Specification

[user_scanner/user_scan/creator/hashnode.py:6-20]()

```
POST https://hashnode.com/utility/ajax/check-username
Content-Type: application/json
```

Payload structure:

```python
payload = {
    "username": user,
    "name": "Dummy Dummy"
}
```

The `name` field is required by the API but does not affect availability checking.

### Response Format

The API returns a simple JSON object [user_scanner/user_scan/creator/hashnode.py:22-35]():

| Response JSON | Interpretation | Result |
|---------------|----------------|--------|
| `{"status": 1}` | Username is available | `Result.available()` |
| `{"status": 0}` | Username is taken | `Result.taken()` |
| Missing `status` field | Unexpected API response | `Result.error("Status not found")` |
| Non-200 status code | API error | `Result.error("Invalid status code")` |

### Implementation Pattern

Uses `generic_validate` with POST method [user_scanner/user_scan/creator/hashnode.py:37]():

```python
return generic_validate(url, process, show_url=show_url, 
                       method="POST", json=payload, headers=headers, timeout=3.0)
```

The `json=payload` parameter automatically serializes the payload and sets `Content-Type: application/json`.

**Sources:** [user_scanner/user_scan/creator/hashnode.py:1-48]()

## Medium: HTML Meta Tag Extraction

Medium's validator demonstrates Open Graph meta tag parsing for username verification, as the platform lacks a dedicated availability API.

### URL Pattern

[user_scanner/user_scan/creator/medium.py:6-7]()

```
GET https://medium.com/@{user}
```

### Meta Tag Detection Strategy

The processor searches for a specific Open Graph profile meta tag [user_scanner/user_scan/creator/medium.py:25-34]():

```python
def process(response):
    if response.status_code == 200:
        html_text = response.text
        username_tag = f'property="profile:username" content="{user}"'
        
        if username_tag in html_text:
            return Result.taken()
        else:
            return Result.available()
```

| HTML Contains | Interpretation | Result |
|---------------|----------------|--------|
| `property="profile:username" content="{user}"` | Profile meta tag with exact username | `Result.taken()` |
| Tag absent or different username | No matching profile | `Result.available()` |
| Non-200 status | Request error | `Result.error()` |

Medium includes Open Graph metadata in profile HTML when a user exists, making this tag a reliable availability indicator.

### Headers Configuration

Extensive browser-like headers [user_scanner/user_scan/creator/medium.py:9-23]() mimic a real Chrome browser to avoid anti-bot measures:

```python
headers = {
    'User-Agent': "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36...",
    'sec-ch-ua': "\"Google Chrome\";v=\"143\"...",
    'sec-fetch-site': "none",
    'sec-fetch-mode': "navigate",
    ...
}
```

**Sources:** [user_scanner/user_scan/creator/medium.py:1-49]()

## SoundCloud: Multi-Pattern HTML Matching

SoundCloud requires compound HTML content parsing with multiple string pattern checks for accurate username availability detection.

### URL Pattern

[user_scanner/user_scan/social/soundcloud.py:6-7]()

```
GET https://soundcloud.com/{user}
```

### Multi-Pattern Detection Logic

The processor checks for three possible patterns in the HTML response [user_scanner/user_scan/social/soundcloud.py:9-28]():

| Pattern | Format | Purpose |
|---------|--------|---------|
| User URI | `f'soundcloud://users:{user}'` | Direct URI scheme match |
| JSON-LD username | `f'"username":"{user}"'` | Structured data username field |
| Generic profile indicators | `'soundcloud://users:' + '"username":"'` | Presence of user profile structure |

The validator returns `Result.taken()` if **any** pattern matches [user_scanner/user_scan/social/soundcloud.py:19-24]():

```python
if f'soundcloud://users:{user}' in text:
    return Result.taken()
if f'"username":"{user}"' in text:
    return Result.taken()
if 'soundcloud://users:' in text and '"username":"' in text:
    return Result.taken()
```

### Status Code Handling

| HTTP Status | Interpretation | Result |
|-------------|----------------|--------|
| 403 | Regional blocking or anti-bot | `Result.error("[403] Request forbidden try using proxy or VPN")` |
| 404 | Username available | `Result.available()` |
| 200 | Requires content parsing | Apply multi-pattern logic |
| Other | Unexpected error | `Result.error("Unknown Error report it via GitHub issues")` |

The specific 403 error message [user_scanner/user_scan/social/soundcloud.py:11]() advises users to use proxies for regional restrictions.

**Sources:** [user_scanner/user_scan/social/soundcloud.py:1-43]()

## Validation Pattern Comparison

The following table summarizes implementation patterns across notable modules:

| Module | Core Function | Fallback Strategy | Input Validation | API Type | Response Format |
|--------|--------------|-------------------|------------------|----------|-----------------|
| Battle.net | `generic_validate` | None | Regex + length | REST GET | JSON array |
| Roblox | `generic_validate` | `status_validate` | None (API validates) | REST GET | JSON + status codes |
| StackOverflow | `generic_validate` | None | None | HTML GET | HTML text |
| Twitch | `generic_validate` | None | Regex + length | GraphQL POST | JSON (typename) |
| Hashnode | `generic_validate` | None | None | REST POST | JSON (status field) |
| Medium | `generic_validate` | None | None | HTML GET | HTML meta tags |
| SoundCloud | `generic_validate` | None | None | HTML GET | HTML text patterns |

## Code-Level Architecture Mapping

```mermaid
graph TB
    subgraph "Module Functions (user_scan/...)"
        VB["validate_battlenet<br/>gaming/battlenet.py:7"]
        VR["validate_roblox<br/>gaming/roblox.py:5"]
        VS["validate_stackoverflow<br/>community/stackoverflow.py:4"]
        VT["validate_twitch<br/>creator/twitch.py:7"]
        VH["validate_hashnode<br/>creator/hashnode.py:5"]
        VM["validate_medium<br/>creator/medium.py:5"]
        VSC["validate_soundcloud<br/>social/soundcloud.py:5"]
    end
    
    subgraph "Core Orchestrator Functions"
        GV["generic_validate<br/>core/orchestrator.py"]
        SV["status_validate<br/>core/orchestrator.py"]
    end
    
    subgraph "Result Constructors (core/result.py)"
        RA["Result.available"]
        RT["Result.taken"]
        RE["Result.error"]
    end
    
    subgraph "Processor Callbacks"
        PB["process_battlenet:<br/>JSON array check"]
        PR["process_roblox:<br/>iterate search results"]
        PS["process_stackoverflow:<br/>HTML pattern match"]
        PT["process_twitch:<br/>typename extraction"]
        PH["process_hashnode:<br/>status field check"]
        PM["process_medium:<br/>meta tag search"]
        PSC["process_soundcloud:<br/>multi-pattern match"]
    end
    
    VB -->|"calls with callback"| GV
    VR -->|"calls with callback"| GV
    VS -->|"calls with callback"| GV
    VT -->|"calls with callback"| GV
    VH -->|"calls with callback"| GV
    VM -->|"calls with callback"| GV
    VSC -->|"calls with callback"| GV
    
    VR -.->|"fallback when 429"| SV
    
    GV -->|"invokes"| PB
    GV -->|"invokes"| PR
    GV -->|"invokes"| PS
    GV -->|"invokes"| PT
    GV -->|"invokes"| PH
    GV -->|"invokes"| PM
    GV -->|"invokes"| PSC
    
    PB --> RA
    PB --> RT
    PB --> RE
    
    PR --> RA
    PR --> RT
    PR --> RE
    
    PS --> RA
    PS --> RT
    PS --> RE
    
    PT --> RA
    PT --> RT
    PT --> RE
    
    PH --> RA
    PH --> RT
    PH --> RE
    
    PM --> RA
    PM --> RT
    PM --> RE
    
    PSC --> RA
    PSC --> RT
    PSC --> RE
    
    SV --> RA
    SV --> RT
    SV --> RE
    
    style GV fill:#f9f9f9
    style SV fill:#f9f9f9
```

**Sources:** All module files referenced throughout this document

## Processor Callback Patterns

All modules using `generic_validate` implement a `process(response)` callback function with consistent patterns:

| Module | Processor Location | Primary Logic | Return Conditions |
|--------|-------------------|---------------|-------------------|
| Battle.net | [user_scanner/user_scan/gaming/battlenet.py:40-55]() | Check JSON array length | Empty array → available |
| Roblox | [user_scanner/user_scan/gaming/roblox.py:10-31]() | Iterate search results | Case-insensitive name match → taken |
| StackOverflow | [user_scanner/user_scan/community/stackoverflow.py:8-21]() | HTML text pattern search | `>{user}<` pattern → taken |
| Twitch | [user_scanner/user_scan/creator/twitch.py:45-62]() | Extract `__typename` | typename=="User" → taken |
| Hashnode | [user_scanner/user_scan/creator/hashnode.py:22-35]() | Parse JSON status field | status==1 → available |
| Medium | [user_scanner/user_scan/creator/medium.py:25-35]() | Search for meta tag | Meta tag present → taken |
| SoundCloud | [user_scanner/user_scan/social/soundcloud.py:9-28]() | Multi-pattern HTML check | Any pattern match → taken |

### Common Processor Structure

```python
def process(response):
    if response.status_code != expected:
        return Result.error(f"Unexpected status: {response.status_code}")
    
    # Parse response (JSON, HTML, etc.)
    data = extract_data(response)
    
    # Apply validation logic
    if condition_for_taken:
        return Result.taken()
    elif condition_for_available:
        return Result.available()
    else:
        return Result.error("Unexpected response structure")
```

**Sources:** All processor functions cited in table above

## Best Practices Demonstrated

These modules exemplify established patterns for robust username validation:

### Input Validation

| Practice | Modules | Implementation |
|----------|---------|----------------|
| Pre-flight validation | Battle.net, Twitch | Regex and length checks before HTTP request |
| Platform-specific constraints | Lemmy, Substack | Enforce exact character sets and length limits |
| Discriminator handling | Battle.net | Strip suffixes before validation |

### Error Handling

| Practice | Modules | Implementation |
|----------|---------|----------------|
| Specific error messages | Battle.net, Roblox, Twitch | Actionable messages for specific failure modes |
| Rate limit detection | Roblox | Check error reason and trigger fallback |
| Regional blocking awareness | SoundCloud | Explicit proxy recommendation for 403 errors |

### Response Processing

| Practice | Modules | Implementation |
|----------|---------|----------------|
| Case-insensitive matching | Roblox | `.lower()` comparison to avoid false negatives |
| Multi-pattern validation | SoundCloud | Check multiple HTML patterns for robustness |
| Typename checking | Twitch | Use GraphQL type system for explicit states |

### HTTP Configuration

| Practice | Modules | Implementation |
|----------|---------|----------------|
| Browser-like headers | Medium, Instagram | Comprehensive header sets to avoid detection |
| Appropriate timeouts | Hashnode | Platform-specific timeout values (3.0s) |
| Follow redirects | Multiple | Enable redirect following where appropriate |

**Sources:** [user_scanner/user_scan/gaming/battlenet.py:1-72](), [user_scanner/user_scan/gaming/roblox.py:1-55](), [user_scanner/user_scan/creator/twitch.py:1-83](), [user_scanner/user_scan/social/soundcloud.py:1-43]()

---

# Page: Support Systems

# Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/email_orchestrator.py](user_scanner/core/email_orchestrator.py)
- [user_scanner/core/helpers.py](user_scanner/core/helpers.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This document provides an overview of the auxiliary systems that enhance the core scanning functionality of user-scanner. These systems operate independently from the scanning modules and can be enabled or disabled based on user requirements.

**Scope**: This page covers the architecture and integration of three support systems: proxy management for rate limit mitigation, auto-update functionality for version management, and output formatting for result consumption. For detailed implementation of each system, see:
- Proxy Management: [#6.1](#6.1)
- Auto-Update System: [#6.2](#6.2)  
- Output Formatting: [#6.3](#6.3)

For the core scanning architecture that these systems support, see [Core Architecture](#3).

---

## System Overview

The user-scanner includes three independent support systems that operate orthogonally to the core scanning logic:

| System | Purpose | Key Components | CLI Flags |
|--------|---------|----------------|-----------|
| **Proxy Management** | Rotate HTTP proxies to bypass rate limits and regional restrictions | `ProxyManager`, `validate_proxies()`, `get_proxy()` | `-P`, `--validate-proxies` |
| **Auto-Update** | Check PyPI for new versions and offer interactive upgrades | `check_for_updates()`, `update_self()`, `config.json` | `-U`, `config.json` settings |
| **Output Formatting** | Transform Result objects into consumable formats | `formatter.into_json()`, `formatter.into_csv()`, `Result.to_*()` | `-f`, `-o`, `-v` |

Each system can be used independently. For example, you can use proxy rotation without auto-updates, or export to JSON without using proxies.

**Sources**: [user_scanner/__main__.py:1-331](), [README.md:21-31](), [user_scanner/core/helpers.py:126-201]()

---

## System Architecture

### Support Systems Integration Points

```mermaid
graph TB
    subgraph CLI["CLI Entry Point (__main__.py)"]
        ARGS["argparse<br/>parse_args()"]
        BANNER["print_banner()"]
        EXEC["Execution Loop<br/>for target in targets"]
    end
    
    subgraph ProxySys["Proxy Management System"]
        PROXY_FILE["proxies.txt<br/>user input"]
        VALIDATE["validate_proxies()<br/>helpers.py:102"]
        PMANAGER["ProxyManager<br/>helpers.py:126"]
        GET_PROXY["get_proxy()<br/>helpers.py:189"]
        VALIDATED["validated_proxies.txt<br/>filtered output"]
    end
    
    subgraph UpdateSys["Auto-Update System"]
        VERSION_JSON["version.json<br/>local: 1.3.0"]
        CHECK_UPDATE["check_for_updates()<br/>updater_logic.py"]
        UPDATE_SELF["update_self()<br/>update.py"]
        CONFIG["config.json<br/>auto_update_status"]
    end
    
    subgraph Scanning["Scanning Layer"]
        ORCHESTRATOR["orchestrator.py<br/>email_orchestrator.py"]
        MAKE_REQUEST["make_request()<br/>orchestrator.py:72"]
        MODULES["Platform Modules<br/>validate_* functions"]
    end
    
    subgraph OutputSys["Output Formatting System"]
        RESULT["Result objects<br/>result.py:54"]
        SHOW["result.show()<br/>result.py:173"]
        TO_JSON["result.to_json()<br/>result.py:120"]
        TO_CSV["result.to_csv()<br/>result.py:126"]
        FORMATTER["formatter.into_json()<br/>formatter.into_csv()"]
    end
    
    ARGS --> PROXY_FILE
    PROXY_FILE --> VALIDATE
    VALIDATE --> VALIDATED
    VALIDATED --> PMANAGER
    PMANAGER --> GET_PROXY
    
    ARGS --> CHECK_UPDATE
    CHECK_UPDATE --> CONFIG
    CHECK_UPDATE --> VERSION_JSON
    CHECK_UPDATE --> UPDATE_SELF
    
    ARGS --> EXEC
    CHECK_UPDATE --> BANNER
    BANNER --> EXEC
    
    EXEC --> ORCHESTRATOR
    ORCHESTRATOR --> MODULES
    MODULES --> MAKE_REQUEST
    GET_PROXY --> MAKE_REQUEST
    
    MODULES --> RESULT
    RESULT --> SHOW
    RESULT --> TO_JSON
    RESULT --> TO_CSV
    TO_JSON --> FORMATTER
    TO_CSV --> FORMATTER
    
    FORMATTER --> OUTPUT["File Output<br/>-o flag"]
```

**Sources**: [user_scanner/__main__.py:46-327](), [user_scanner/core/helpers.py:126-201](), [user_scanner/core/result.py:54-178]()

---

## Proxy Management Integration

The proxy system provides thread-safe proxy rotation to mitigate rate limiting and bypass regional restrictions. The system follows this workflow:

```mermaid
graph LR
    subgraph Input["User Input"]
        PFILE["proxies.txt<br/>format: http://host:port"]
    end
    
    subgraph Validation["Validation Phase (Optional)"]
        TEMP_MGR["Temporary ProxyManager<br/>load all proxies"]
        VAL_FUNC["validate_proxies()<br/>test vs google.com<br/>timeout=5s"]
        WORKERS["ThreadPoolExecutor<br/>max_workers=50"]
        VFILE["validated_proxies.txt<br/>working proxies only"]
    end
    
    subgraph Runtime["Runtime Phase"]
        GLOBAL_MGR["Global _proxy_manager<br/>set_proxy_manager()"]
        ROUND_ROBIN["get_next_proxy()<br/>round-robin rotation"]
        LOCK["threading.Lock<br/>thread-safe access"]
    end
    
    subgraph Usage["Request Layer"]
        REQ["make_request()<br/>orchestrator.py:72"]
        HTTPX["httpx.Client<br/>with proxy param"]
    end
    
    PFILE --> TEMP_MGR
    TEMP_MGR --> VAL_FUNC
    VAL_FUNC --> WORKERS
    WORKERS --> VFILE
    
    VFILE --> GLOBAL_MGR
    PFILE -.no validation.-> GLOBAL_MGR
    
    GLOBAL_MGR --> ROUND_ROBIN
    ROUND_ROBIN --> LOCK
    LOCK --> REQ
    REQ --> HTTPX
```

The `ProxyManager` class [user_scanner/core/helpers.py:126-173]() maintains a list of proxies and provides thread-safe rotation. The `get_proxy()` function [user_scanner/core/helpers.py:189-193]() is called by `make_request()` [user_scanner/core/orchestrator.py:72-98]() to inject proxies into HTTP requests.

**Key Implementation Details**:
- Proxy validation runs in parallel using `ThreadPoolExecutor` with 50 workers [user_scanner/core/helpers.py:116]()
- Each proxy is tested against `https://www.google.com` with a 5-second timeout [user_scanner/core/helpers.py:102-123]()
- Rotation uses round-robin with atomic index increment [user_scanner/core/helpers.py:155-163]()
- Global proxy manager is initialized via `set_proxy_manager()` [user_scanner/core/helpers.py:180-186]()

**Sources**: [user_scanner/core/helpers.py:102-201](), [user_scanner/__main__.py:140-178](), [user_scanner/core/orchestrator.py:88-91]()

---

## Auto-Update Integration

The auto-update system checks PyPI for new versions on every CLI execution and offers interactive upgrade prompts. The system respects user preferences stored in `config.json`.

```mermaid
graph TD
    subgraph Startup["CLI Startup Sequence"]
        MAIN_START["main()<br/>__main__.py:46"]
        PARSE["argparse.parse_args()"]
        UPDATE_FLAG["--update flag?"]
    end
    
    subgraph VersionCheck["Version Check Flow"]
        LOAD_LOCAL["load_local_version()<br/>reads version.json"]
        CHECK_FUNC["check_for_updates()<br/>updater_logic.py"]
        PYPI_API["PyPI JSON API<br/>pypi.org/pypi/user-scanner/json"]
        CONFIG_CHECK["config.json<br/>auto_update_status"]
    end
    
    subgraph UpdateExec["Update Execution"]
        PROMPT["Interactive prompt<br/>y/n/d choices"]
        UPDATE_FUNC["update_self()<br/>update.py"]
        PIP_UNINSTALL["pip uninstall user-scanner"]
        PIP_INSTALL["pip install --upgrade user-scanner"]
        RESTART["Exit with message<br/>Please restart"]
    end
    
    MAIN_START --> PARSE
    PARSE --> UPDATE_FLAG
    
    UPDATE_FLAG -->|Yes| UPDATE_FUNC
    UPDATE_FLAG -->|No| CHECK_FUNC
    
    CHECK_FUNC --> LOAD_LOCAL
    CHECK_FUNC --> CONFIG_CHECK
    CHECK_FUNC --> PYPI_API
    
    PYPI_API -->|Newer version| PROMPT
    CONFIG_CHECK -.opt-out.-> BANNER["print_banner()<br/>skip update"]
    
    PROMPT -->|y| UPDATE_FUNC
    PROMPT -->|n| BANNER
    PROMPT -->|d| CONFIG_SAVE["Save opt-out to config.json"]
    
    UPDATE_FUNC --> PIP_UNINSTALL
    PIP_UNINSTALL --> PIP_INSTALL
    PIP_INSTALL --> RESTART
    CONFIG_SAVE --> BANNER
```

The version check executes before the banner prints [user_scanner/__main__.py:180-181](), ensuring users are notified of updates before scanning begins. The local version is stored in `version.json` [user_scanner/version.json:1-4]() with format:

```json
{
  "version": "1.3.0",
  "version_type": "pypi"
}
```

**Sources**: [user_scanner/__main__.py:105-113](), [user_scanner/__main__.py:180](), [user_scanner/version.json:1-4](), [README.md:31]()

---

## Output Formatting Architecture

The output system transforms `Result` objects into three consumable formats: console output (with colorization), JSON, and CSV. The architecture separates result generation from formatting.

```mermaid
graph TB
    subgraph ResultGen["Result Generation"]
        MODULE["Platform module<br/>validate_*() returns Result"]
        RESULT_OBJ["Result object<br/>result.py:54"]
        STATUS["Status enum<br/>AVAILABLE/TAKEN/ERROR"]
        FIELDS["Fields: username, site_name,<br/>category, url, reason, is_email"]
    end
    
    subgraph InstanceMethods["Result Instance Methods"]
        AS_DICT["as_dict()<br/>result.py:106"]
        TO_JSON_INST["to_json()<br/>result.py:120"]
        TO_CSV_INST["to_csv()<br/>result.py:126"]
        SHOW_METHOD["show()<br/>result.py:173"]
        GET_CONSOLE["get_console_output()<br/>result.py:157"]
    end
    
    subgraph FormatterModule["Formatter Module (formatter.py)"]
        INTO_JSON["into_json(results)<br/>batch JSON array"]
        INTO_CSV["into_csv(results)<br/>batch CSV rows"]
    end
    
    subgraph Output["Output Destinations"]
        CONSOLE["Console stdout<br/>colorama formatted"]
        JSON_FILE["JSON file<br/>-f json -o output.json"]
        CSV_FILE["CSV file<br/>-f csv -o output.csv"]
    end
    
    MODULE --> RESULT_OBJ
    RESULT_OBJ --> STATUS
    RESULT_OBJ --> FIELDS
    
    RESULT_OBJ --> AS_DICT
    AS_DICT --> TO_JSON_INST
    AS_DICT --> TO_CSV_INST
    AS_DICT --> GET_CONSOLE
    
    TO_JSON_INST --> INTO_JSON
    TO_CSV_INST --> INTO_CSV
    GET_CONSOLE --> SHOW_METHOD
    
    INTO_JSON --> JSON_FILE
    INTO_CSV --> CSV_FILE
    SHOW_METHOD --> CONSOLE
```

**Format Templates**:

The `Result` class [user_scanner/core/result.py:54-178]() defines three output templates:

| Format | Template Variable | Location | Content |
|--------|------------------|----------|---------|
| JSON | `JSON_TEMPLATE` | [user_scanner/core/result.py:16-23]() | `{"username": "...", "category": "...", "site_name": "...", "status": "...", "url": "...", "reason": "..."}` |
| CSV | `CSV_TEMPLATE` | [user_scanner/core/result.py:26]() | `username,category,site_name,status,url,reason` |
| Console | `get_console_output()` | [user_scanner/core/result.py:157-171]() | `[icon] site_name [url] (username): status (reason)` with colorama colors |

**Batch Processing**:

The `formatter` module provides batch conversion for lists of results:
- `formatter.into_json(results)` - converts list to JSON array
- `formatter.into_csv(results)` - converts list to CSV rows with header

The CLI handles file output with merge logic [user_scanner/__main__.py:293-326]():
- **JSON**: Reads existing file, appends new results to array, writes complete array
- **CSV**: Appends new rows directly to file (adds newline if file has content)

**Sources**: [user_scanner/core/result.py:16-178](), [user_scanner/__main__.py:293-326](), [user_scanner/core/formatter.py]()

---

## Cross-System Data Flow

The following diagram shows how all three support systems interact during a complete scan operation:

```mermaid
sequenceDiagram
    participant CLI as __main__.main()
    participant ProxySys as ProxyManager
    participant UpdateSys as check_for_updates()
    participant Scanner as orchestrator
    participant Module as validate_*()
    participant Output as formatter/Result
    
    CLI->>ProxySys: set_proxy_manager(proxy_file)
    ProxySys-->>CLI: Proxies loaded
    
    CLI->>UpdateSys: check_for_updates()
    UpdateSys->>UpdateSys: Compare version.json vs PyPI
    UpdateSys-->>CLI: Update prompt (if newer version)
    
    CLI->>CLI: print_banner()
    
    loop For each target
        CLI->>Scanner: run_*_full(target)
        
        loop For each module
            Scanner->>ProxySys: get_proxy()
            ProxySys-->>Scanner: Next proxy (round-robin)
            
            Scanner->>Module: validate_*(target)
            Module->>Module: make_request(url, proxy=proxy)
            Module-->>Scanner: Result object
            
            Scanner->>Output: result.show(show_url=verbose)
            Output-->>CLI: Console output
        end
        
        Scanner-->>CLI: List[Result]
    end
    
    alt Output file specified
        CLI->>Output: formatter.into_json(results) or into_csv(results)
        Output-->>CLI: Formatted content
        CLI->>CLI: Write to file with merge logic
    end
```

**Key Integration Points**:

1. **Proxy → Request Layer**: `get_proxy()` is called by `make_request()` before every HTTP request [user_scanner/core/orchestrator.py:88-89]()
2. **Update → Banner**: Version check completes before banner prints, ensuring update prompts appear first [user_scanner/__main__.py:180-181]()
3. **Result → Formatter**: Individual `Result` objects accumulate in a list, then batch-formatted via `formatter` module [user_scanner/__main__.py:254-291]()
4. **Verbose Flag → URL Display**: The `-v` flag passes through the call stack to `Result.get_console_output(show_url=True)` [user_scanner/core/result.py:165]()

**Sources**: [user_scanner/__main__.py:46-327](), [user_scanner/core/orchestrator.py:72-98](), [user_scanner/core/result.py:157-177]()

---

## Independence and Modularity

Each support system operates independently:

**Proxy System**:
- Can be completely disabled by omitting `-P` flag
- Uses global `_proxy_manager` singleton [user_scanner/core/helpers.py:177]()
- Returns `None` from `get_proxy()` when not initialized [user_scanner/core/helpers.py:189-193]()

**Update System**:
- Runs once at startup before scanning begins
- Can be disabled via `config.json` setting
- Does not affect scan execution if declined or skipped

**Output System**:
- Always generates `Result` objects regardless of output mode
- Console output via `result.show()` is independent of file export
- File export is optional and controlled by `-o` and `-f` flags

This modular design allows users to mix and match features based on their needs, e.g., proxy rotation without file export, or JSON export without proxy usage.

**Sources**: [user_scanner/__main__.py:140-178](), [user_scanner/__main__.py:180-181](), [user_scanner/__main__.py:293-326]()

---

# Page: Proxy Management

# Proxy Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/core/email_orchestrator.py](user_scanner/core/email_orchestrator.py)
- [user_scanner/core/helpers.py](user_scanner/core/helpers.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This document covers the proxy management system in user-scanner, which provides validation, loading, rotation, and thread-safe access to HTTP/SOCKS5 proxies. The proxy system enables rate limit mitigation and bypasses regional restrictions when scanning platforms.

For information about how proxies are used during actual scanning operations, see [Advanced CLI Options](#2.2) and [Troubleshooting](#9).

**Sources:** [README.md:145-157](), [user_scanner/core/helpers.py:126-201]()

---

## System Architecture

The proxy management system consists of three main components: validation, storage/rotation, and global access.

### Component Overview

```mermaid
graph TB
    subgraph "Input"
        PROXY_FILE["proxies.txt<br/>User-provided proxy list"]
    end
    
    subgraph "Validation Layer"
        VALIDATE_FN["validate_proxies()<br/>helpers.py:102-123"]
        GOOGLE_TEST["Google.com Test<br/>HTTP GET request"]
        THREAD_POOL["ThreadPoolExecutor<br/>max_workers=50"]
    end
    
    subgraph "Storage & Rotation"
        PROXY_MANAGER["ProxyManager<br/>helpers.py:126-174"]
        LOAD_METHOD["_load_proxies()<br/>File parsing"]
        ROTATION["get_next_proxy()<br/>Round-robin index"]
        RANDOM_METHOD["get_random_proxy()<br/>Random selection"]
    end
    
    subgraph "Global Access"
        GLOBAL_INSTANCE["_proxy_manager<br/>Global singleton"]
        SET_FUNC["set_proxy_manager()"]
        GET_FUNC["get_proxy()"]
        COUNT_FUNC["get_proxy_count()"]
    end
    
    subgraph "Output"
        VALIDATED_FILE["validated_proxies.txt<br/>Working proxies only"]
        SCAN_MODULES["Scan Modules<br/>httpx.AsyncClient"]
    end
    
    PROXY_FILE --> VALIDATE_FN
    VALIDATE_FN --> THREAD_POOL
    THREAD_POOL --> GOOGLE_TEST
    GOOGLE_TEST --> VALIDATED_FILE
    
    PROXY_FILE --> LOAD_METHOD
    VALIDATED_FILE --> LOAD_METHOD
    LOAD_METHOD --> PROXY_MANAGER
    
    PROXY_MANAGER --> ROTATION
    PROXY_MANAGER --> RANDOM_METHOD
    
    PROXY_MANAGER --> SET_FUNC
    SET_FUNC --> GLOBAL_INSTANCE
    GLOBAL_INSTANCE --> GET_FUNC
    GLOBAL_INSTANCE --> COUNT_FUNC
    
    GET_FUNC --> SCAN_MODULES
    
    style PROXY_MANAGER fill:#f9f9f9
    style GLOBAL_INSTANCE fill:#f9f9f9
```

**Sources:** [user_scanner/core/helpers.py:102-201](), [tests/test_helpers.py:193-327]()

---

## ProxyManager Class

The `ProxyManager` class is the core component responsible for loading, storing, and rotating proxies.

### Class Structure

```mermaid
classDiagram
    class ProxyManager {
        -List~str~ proxies
        -int current_index
        -Lock lock
        +__init__(proxy_file: str)
        -_load_proxies(proxy_file: str) None
        +get_next_proxy() Optional~str~
        +get_random_proxy() Optional~str~
        +count() int
    }
    
    class threading_Lock {
        +acquire()
        +release()
    }
    
    ProxyManager --> threading_Lock : uses for thread safety
    
    note for ProxyManager "Thread-safe proxy rotation\nRound-robin or random selection\nSupports HTTP/HTTPS/SOCKS5"
```

### Initialization

The `ProxyManager` constructor takes a single parameter: the path to a proxy file. It initializes the internal state and loads proxies.

| Field | Type | Purpose |
|-------|------|---------|
| `proxies` | `list[str]` | Stores loaded proxy URLs |
| `current_index` | `int` | Tracks position for round-robin rotation |
| `lock` | `threading.Lock` | Ensures thread-safe access to rotation index |

**Sources:** [user_scanner/core/helpers.py:126-133]()

### Proxy Loading

The `_load_proxies()` method [user_scanner/core/helpers.py:135-153]() handles file parsing with the following behavior:

- Reads proxy file line by line
- Skips blank lines and comments (lines starting with `#`)
- Auto-adds `http://` protocol if no protocol specified
- Raises `FileNotFoundError` if file doesn't exist
- Raises `ValueError` if no valid proxies found

**Protocol Detection:**
```python
# If line doesn't start with http://, https://, or socks5://
# Automatically prepends http://
# Example: "proxy.com:8080" → "http://proxy.com:8080"
```

**Sources:** [user_scanner/core/helpers.py:135-153](), [tests/test_helpers.py:252-274]()

---

## Proxy File Format

### Supported Formats

Proxy files must be plain text with one proxy per line. The system supports three proxy protocols:

| Protocol | Format | Example |
|----------|--------|---------|
| HTTP | `http://host:port` | `http://proxy1.example.com:8080` |
| HTTPS | `https://host:port` | `https://proxy2.example.com:3128` |
| SOCKS5 | `socks5://host:port` | `socks5://socks-proxy.example.com:1080` |
| Auto-HTTP | `host:port` | `proxy3.example.com:8080` |

### File Example

```text
# Working proxies
http://proxy1.example.com:8080
https://proxy2.example.com:3128
socks5://socks-proxy.example.com:1080

# These lines are ignored
# Another comment

# Auto-protocol (adds http://)
proxy4.example.com:8080
```

### Parsing Rules

- Lines starting with `#` are treated as comments and ignored
- Blank lines are skipped
- Leading/trailing whitespace is stripped
- If no protocol prefix detected, `http://` is automatically prepended
- Empty files or files with only comments raise an exception

**Sources:** [user_scanner/core/helpers.py:135-148](), [tests/test_helpers.py:252-274]()

---

## Proxy Validation

The `validate_proxies()` function tests each proxy against `google.com` to filter out non-working proxies before use.

### Validation Flow

```mermaid
sequenceDiagram
    participant CLI as CLI/Main
    participant VF as validate_proxies()
    participant TP as ThreadPoolExecutor
    participant TPW as test_proxy() workers
    participant HTTPX as httpx.Client
    participant Google as google.com
    
    CLI->>VF: validate_proxies(proxy_list)
    VF->>TP: Create ThreadPoolExecutor(max_workers=50)
    
    loop For each proxy
        VF->>TP: Submit test_proxy(proxy)
        TP->>TPW: Execute in thread
        TPW->>HTTPX: Create Client(proxy=proxy)
        HTTPX->>Google: GET https://www.google.com
        Google-->>HTTPX: Status 200 (or error)
        HTTPX-->>TPW: Response
        
        alt Status == 200
            TPW-->>TP: Return proxy
        else Error or non-200
            TPW-->>TP: Return None
        end
    end
    
    TP-->>VF: Collect all futures
    VF->>VF: Filter out None values
    VF-->>CLI: List of working proxies
```

### Function Signature

The `validate_proxies()` function [user_scanner/core/helpers.py:102-123]() accepts three parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `proxy_list` | `List[str]` | Required | List of proxy URLs to validate |
| `timeout` | `int` | `5` | Timeout in seconds for each test |
| `max_workers` | `int` | `50` | Number of concurrent validation threads |

### Validation Logic

Each proxy is tested with the following steps:

1. Create `httpx.Client` with proxy configuration
2. Send GET request to `https://www.google.com`
3. Check if `status_code == 200`
4. Return proxy string if valid, `None` if invalid

Validation occurs concurrently using `ThreadPoolExecutor` to speed up testing of large proxy lists.

### Error Handling

All exceptions during validation are caught and treated as proxy failure:
- Connection timeouts
- Connection refused
- Invalid proxy format
- DNS resolution failures
- HTTP errors (non-200 status)

**Sources:** [user_scanner/core/helpers.py:102-123](), [tests/test_helpers.py:193-250]()

---

## Proxy Rotation Strategies

The `ProxyManager` supports two rotation strategies: round-robin (default) and random selection.

### Round-Robin Rotation

The `get_next_proxy()` method [user_scanner/core/helpers.py:155-163]() implements round-robin rotation:

```mermaid
stateDiagram-v2
    [*] --> Index0: First call
    Index0 --> Index1: Second call
    Index1 --> Index2: Third call
    Index2 --> Index0: Fourth call (wrap around)
    
    note right of Index0
        current_index = 0
        Returns proxies[0]
    end note
    
    note right of Index1
        current_index = 1
        Returns proxies[1]
    end note
    
    note right of Index2
        current_index = 2
        Returns proxies[2]
    end note
```

**Algorithm:**
```python
# Current proxy: proxies[current_index]
# Next index: (current_index + 1) % len(proxies)
# Modulo ensures wrap-around to 0 after last proxy
```

### Random Selection

The `get_random_proxy()` method [user_scanner/core/helpers.py:165-169]() provides random proxy selection using Python's `random.choice()`.

### Rotation Comparison

| Method | Use Case | Distribution | Predictability |
|--------|----------|--------------|----------------|
| `get_next_proxy()` | Default scanning | Even across all proxies | Sequential, deterministic |
| `get_random_proxy()` | High-concurrency scenarios | Random, may repeat | Non-deterministic |

**Sources:** [user_scanner/core/helpers.py:155-169](), [tests/test_helpers.py:276-293]()

---

## Thread Safety

The `ProxyManager` implements thread-safe rotation to support concurrent scanning operations.

### Thread Safety Implementation

```mermaid
graph TB
    subgraph "Thread 1"
        T1["Request proxy"]
    end
    
    subgraph "Thread 2"
        T2["Request proxy"]
    end
    
    subgraph "Thread 3"
        T3["Request proxy"]
    end
    
    subgraph "ProxyManager"
        LOCK["threading.Lock"]
        ACQUIRE["lock.acquire()"]
        INDEX["Read & increment<br/>current_index"]
        RELEASE["lock.release()"]
    end
    
    T1 & T2 & T3 --> LOCK
    LOCK --> ACQUIRE
    ACQUIRE --> INDEX
    INDEX --> RELEASE
    RELEASE --> T1 & T2 & T3
    
    note1["Only one thread can access<br/>current_index at a time"]
```

### Lock Usage

The thread lock [user_scanner/core/helpers.py:160-163]() ensures atomic read-modify-write operations on `current_index`:

```python
with self.lock:
    proxy = self.proxies[self.current_index]
    self.current_index = (self.current_index + 1) % len(self.proxies)
    return proxy
```

### Concurrent Access Pattern

Under high concurrency (e.g., 50 simultaneous scan modules), the lock prevents:
- Race conditions on index updates
- Duplicate proxy assignments
- Index corruption

The `random.choice()` method in `get_random_proxy()` doesn't require locking since it's a read-only operation.

**Sources:** [user_scanner/core/helpers.py:155-163](), [tests/test_helpers.py:308-327]()

---

## Global Proxy Access

The system provides module-level functions for global proxy access, enabling any scan module to retrieve proxies without directly managing a `ProxyManager` instance.

### Global Access Pattern

```mermaid
graph LR
    subgraph "Application Lifecycle"
        INIT["Application Start"]
        SET["set_proxy_manager(file)"]
        GLOBAL["_proxy_manager: ProxyManager"]
    end
    
    subgraph "Scan Modules"
        M1["github.py"]
        M2["twitter.py"]
        M3["reddit.py"]
    end
    
    subgraph "Access Functions"
        GET["get_proxy()"]
        COUNT["get_proxy_count()"]
    end
    
    INIT --> SET
    SET --> GLOBAL
    
    M1 & M2 & M3 --> GET
    M1 & M2 & M3 --> COUNT
    
    GET --> GLOBAL
    COUNT --> GLOBAL
    
    GLOBAL -.-> M1
    GLOBAL -.-> M2
    GLOBAL -.-> M3
```

### Global Functions

| Function | Signature | Purpose |
|----------|-----------|---------|
| `set_proxy_manager()` | `(proxy_file: Optional[str]) -> None` | Initialize global proxy manager |
| `get_proxy()` | `() -> Optional[str]` | Get next proxy via round-robin |
| `get_proxy_count()` | `() -> int` | Get total number of loaded proxies |

**Function Details:**

**`set_proxy_manager(proxy_file)`** [user_scanner/core/helpers.py:180-186]():
- Initializes the global `_proxy_manager` singleton
- Pass `None` to disable proxy usage
- Must be called before any scan operations that need proxies

**`get_proxy()`** [user_scanner/core/helpers.py:189-193]():
- Returns next proxy from global manager (round-robin)
- Returns `None` if no proxy manager initialized
- Thread-safe through `ProxyManager.get_next_proxy()`

**`get_proxy_count()`** [user_scanner/core/helpers.py:196-200]():
- Returns number of loaded proxies
- Returns `0` if no proxy manager initialized

### Usage in Scan Modules

Scan modules can use proxies via:

```python
from user_scanner.core.helpers import get_proxy

async def validate_platform(username: str):
    proxy = get_proxy()  # Get next proxy from global pool
    async with httpx.AsyncClient(proxy=proxy) as client:
        response = await client.get(f"https://api.example.com/users/{username}")
        # ... validation logic
```

**Sources:** [user_scanner/core/helpers.py:176-200](), [tests/test_helpers.py:295-306]()

---

## CLI Integration

The proxy system integrates with the CLI through two primary flags: `-P` for specifying proxy files and `--validate-proxies` for pre-scan validation.

### CLI Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as __main__.py
    participant Validate as validate_proxies()
    participant SetMgr as set_proxy_manager()
    participant Scan as Scan Orchestrator
    participant Modules as Scan Modules
    
    User->>CLI: user-scanner -u john -P proxies.txt --validate-proxies
    
    alt --validate-proxies flag present
        CLI->>CLI: Load proxies from file
        CLI->>Validate: validate_proxies(proxy_list)
        Validate->>Validate: Test each against google.com
        Validate-->>CLI: working_proxies
        CLI->>CLI: Save to validated_proxies.txt
        CLI->>CLI: Print validation summary
        CLI->>SetMgr: set_proxy_manager("validated_proxies.txt")
    else No validation
        CLI->>SetMgr: set_proxy_manager("proxies.txt")
    end
    
    SetMgr-->>CLI: Global manager initialized
    
    CLI->>Scan: Start scanning
    
    loop For each platform
        Scan->>Modules: Call validate_*()
        Modules->>Modules: get_proxy()
        Modules->>Modules: httpx.AsyncClient(proxy=proxy)
        Modules-->>Scan: Result
    end
    
    Scan-->>CLI: All results
    CLI->>User: Display results
```

### Command Examples

**Basic proxy usage:**
```bash
user-scanner -u john_doe -P proxies.txt
```

**With validation (recommended):**
```bash
user-scanner -u john_doe -P proxies.txt --validate-proxies
```

**Output during validation:**
```
Validating proxies...
✓ http://proxy1.example.com:8080
✓ http://proxy2.example.com:3128
✗ http://proxy3.example.com:8080 (timeout)
✓ socks5://socks-proxy.example.com:1080

3 out of 4 proxies are working
Saved working proxies to: validated_proxies.txt
Using 3 validated proxies for scanning
```

### Validated Proxy File

When `--validate-proxies` is used, the CLI:
1. Loads proxies from the specified file
2. Validates each proxy against `google.com`
3. Writes working proxies to `validated_proxies.txt`
4. Uses the validated file for actual scanning

This ensures no time is wasted attempting to use non-working proxies during scans.

**Sources:** [README.md:145-157](), [user_scanner/core/helpers.py:102-123]()

---

## Rate Limit Mitigation

Proxies are essential for bypassing rate limits imposed by platforms during bulk scanning operations.

### Rate Limit Scenario

| Scenario | Without Proxies | With Proxy Rotation |
|----------|-----------------|---------------------|
| Single target, 100 modules | Single IP → 100 requests | Rotates through N proxies |
| Risk of rate limiting | High (all from one IP) | Low (distributed across IPs) |
| Typical rate limit response | 429 Too Many Requests | Rarely triggered |

### Distribution Pattern

With 10 proxies and 100 modules:
- Each proxy handles ~10 requests
- Requests appear to originate from 10 different IPs
- Platforms are less likely to rate limit

### Concurrent Requests

The system limits concurrent requests to 15 via semaphore [user_scanner/core/email_orchestrator.py:12]():

```python
MAX_CONCURRENT_REQUESTS = 15
sem = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
```

Combined with proxy rotation:
- Up to 15 concurrent requests
- Each potentially using a different proxy
- Further reduces per-IP request rate

**Sources:** [user_scanner/core/email_orchestrator.py:12-52](), [README.md:229-236]()

---

## Regional Restrictions

Proxies enable scanning platforms that implement geographic blocking.

### Geo-Blocking Detection

Common geo-blocking responses:
- `403 Forbidden` status codes
- Connection timeouts
- DNS resolution failures

### Workaround Strategy

1. Use proxies located in regions where the platform is accessible
2. Validate proxies before scanning to ensure they work
3. If a scan fails with 403, try a different geographic region

### Example Scenario

```
Platform: example-adult-site.com
User Location: Region A (blocked)
Proxy Location: Region B (accessible)

Without proxy: 403 Forbidden
With proxy: 200 OK, successful scan
```

**Sources:** [README.md:229-236]()

---

## Error Handling

The proxy system implements robust error handling at multiple levels.

### ProxyManager Exceptions

| Exception | Condition | Raised By |
|-----------|-----------|-----------|
| `FileNotFoundError` | Proxy file doesn't exist | `_load_proxies()` |
| `ValueError` | No valid proxies in file | `_load_proxies()` |
| `Exception` | General loading error | `_load_proxies()` |

### Validation Error Handling

The `validate_proxies()` function catches all exceptions during testing:
- Network timeouts
- Connection errors
- Invalid proxy formats
- HTTP errors

All failures result in the proxy being excluded from the working list, with no exception propagation.

### Graceful Degradation

If `get_proxy()` is called but no proxy manager is initialized:
- Returns `None` instead of raising exception
- Scan modules should handle `None` by proceeding without proxy
- Allows scans to continue even if proxy setup fails

**Sources:** [user_scanner/core/helpers.py:135-153](), [user_scanner/core/helpers.py:102-123]()

---

## Testing

The proxy management system includes comprehensive test coverage.

### Test Coverage Summary

| Test Category | Test Count | File |
|---------------|------------|------|
| Proxy validation | 5 | [tests/test_helpers.py:193-250]() |
| ProxyManager loading | 3 | [tests/test_helpers.py:252-274]() |
| Proxy rotation | 3 | [tests/test_helpers.py:276-293]() |
| Global access | 1 | [tests/test_helpers.py:295-306]() |
| Thread safety | 1 | [tests/test_helpers.py:308-327]() |

### Key Test Cases

**Validation Tests:**
- All proxies invalid: returns empty list
- Partially invalid: returns only working proxies
- Empty input: returns empty list
- Timeout handling: excludes timed-out proxies
- Single worker mode: validates sequentially

**Loading Tests:**
- Auto-add protocol to bare `host:port` entries
- File not found handling
- Empty file with only comments: raises exception
- Skip comments and blank lines

**Rotation Tests:**
- Round-robin wraps after last proxy
- Single proxy returns same proxy repeatedly
- Thread-safe concurrent access

**Sources:** [tests/test_helpers.py:193-327]()

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_formatter.py](tests/test_formatter.py)
- [tests/test_update.py](tests/test_update.py)
- [user_scanner/config.json](user_scanner/config.json)
- [user_scanner/core/formatter.py](user_scanner/core/formatter.py)
- [user_scanner/core/version.py](user_scanner/core/version.py)
- [user_scanner/utils/__init__.py](user_scanner/utils/__init__.py)
- [user_scanner/utils/update.py](user_scanner/utils/update.py)
- [user_scanner/utils/updater_logic.py](user_scanner/utils/updater_logic.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



## Purpose and Scope

This document describes the auto-update system that checks for new versions of user-scanner on PyPI and provides interactive upgrade prompts. The system compares the local version (stored in `version.json`) against the latest PyPI release and offers users the option to upgrade via pip. Users can permanently disable update checks through the configuration system.

For information about proxy management, see [Proxy Management](#6.1). For output formatting, see [Output Formatting](#6.3).

---

## System Overview

The auto-update system operates as a pre-scan check during CLI initialization. It queries the PyPI API, compares versions, and presents an interactive prompt if a newer version is available.

```mermaid
graph TD
    CLI_START["CLI Entry Point<br/>__main__.py:main()"]
    CHECK["check_for_updates()<br/>updater_logic.py:54"]
    LOAD_CFG["load_config()<br/>updater_logic.py:34"]
    CFG_CHECK{"auto_update_status<br/>== True?"}
    
    GET_LOCAL["load_local_version()<br/>version.py:9"]
    GET_PYPI["get_pypi_version()<br/>version.py:21"]
    VERSION_FILE["version.json<br/>{'version': '1.3.0'}"]
    PYPI_API["PyPI API<br/>pypi.org/pypi/user-scanner/json"]
    
    COMPARE{"current_ver<br/>!= latest_ver?"}
    PROMPT["Interactive Prompt<br/>y/n/d choices"]
    
    UPDATE_YES["update_self()<br/>update.py:12"]
    PIP_UNINSTALL["pip uninstall<br/>user-scanner -y"]
    PIP_INSTALL["pip install<br/>user-scanner"]
    EXIT["sys.exit(0)"]
    
    UPDATE_NO["Continue to<br/>main scan"]
    
    DISABLE["save_config_change(False)<br/>updater_logic.py:46"]
    CONFIG_FILE["config.json<br/>{'auto_update_status': false}"]
    
    CLI_START --> CHECK
    CHECK --> LOAD_CFG
    LOAD_CFG --> CFG_CHECK
    
    CFG_CHECK -->|"False"| UPDATE_NO
    CFG_CHECK -->|"True"| GET_LOCAL
    
    GET_LOCAL --> VERSION_FILE
    VERSION_FILE --> GET_PYPI
    GET_PYPI --> PYPI_API
    PYPI_API --> COMPARE
    
    COMPARE -->|"Equal"| UPDATE_NO
    COMPARE -->|"Different"| PROMPT
    
    PROMPT -->|"y"| UPDATE_YES
    PROMPT -->|"n"| UPDATE_NO
    PROMPT -->|"d"| DISABLE
    
    UPDATE_YES --> PIP_UNINSTALL
    PIP_UNINSTALL --> PIP_INSTALL
    PIP_INSTALL --> EXIT
    
    DISABLE --> CONFIG_FILE
    CONFIG_FILE --> UPDATE_NO
```

**Sources**: [user_scanner/utils/updater_logic.py:54-83](), [user_scanner/utils/update.py:12-23](), [user_scanner/core/version.py:9-27]()

---

## Version Detection Mechanism

The system maintains version information in two locations and compares them to detect updates.

### Local Version Storage

The local version is stored in `version.json` at the package root:

| Field | Value | Purpose |
|-------|-------|---------|
| `version` | `"1.3.0"` | Current installed version |
| `version_type` | `"pypi"` | Version source identifier |

The `load_local_version()` function reads this file and returns a tuple `(version, version_type)`:

[user_scanner/core/version.py:9-18]()

```python
def load_local_version():
    data = json.loads(VERSION_FILE.read_text())
    return data.get("version", "error_report_via_gh_issues"), 
           data.get("version_type", "local")
```

### PyPI Version Query

The `get_pypi_version()` function queries the PyPI JSON API to fetch the latest published version:

[user_scanner/core/version.py:21-27]()

```python
def get_pypi_version(pypi_url):
    pypi_version = httpx.get(pypi_url, timeout=7).json()["info"]["version"]
    return pypi_version
```

The PyPI endpoint used is `https://pypi.org/pypi/user-scanner/json`.

```mermaid
graph LR
    subgraph "Local System"
        VER_FILE["version.json<br/>{version: '1.3.0',<br/>version_type: 'pypi'}"]
        LOAD_FN["load_local_version()"]
        CURRENT["current_ver<br/>'1.3.0'"]
    end
    
    subgraph "Remote System"
        PYPI_EP["https://pypi.org/pypi/<br/>user-scanner/json"]
        GET_FN["get_pypi_version()"]
        LATEST["latest_ver<br/>'1.4.0' (example)"]
    end
    
    subgraph "Comparison"
        CMP_LOGIC["updater_logic.py:63<br/>current_ver != latest_ver"]
        RESULT{"Update<br/>Available?"}
    end
    
    VER_FILE --> LOAD_FN
    LOAD_FN --> CURRENT
    
    PYPI_EP --> GET_FN
    GET_FN --> LATEST
    
    CURRENT --> CMP_LOGIC
    LATEST --> CMP_LOGIC
    CMP_LOGIC --> RESULT
```

**Sources**: [user_scanner/core/version.py:9-27](), [user_scanner/version.json:1-4](), [user_scanner/utils/updater_logic.py:58-63]()

---

## Interactive Upgrade Prompt

When a version mismatch is detected, the system displays a colored prompt with three options:

```
[!] New version available: 1.3.0 -> 1.4.0

Do you want to update? (y/n/d: don't ask again):
```

The prompt logic is implemented in [user_scanner/utils/updater_logic.py:64-80]():

| Input | Action | Function Called | Outcome |
|-------|--------|-----------------|---------|
| `y` | Update now | `update_self()` | Executes pip upgrade, then exits with `sys.exit(0)` |
| `n` | Skip update | None | Continues to main scan |
| `d` | Disable checks | `save_config_change(False)` | Sets `auto_update_status` to `false` in config, continues to main scan |

The color scheme uses colorama constants defined at [user_scanner/utils/updater_logic.py:10-14]():
- `R` (Red): Current version
- `C` (Cyan): Latest version  
- `Y` (Yellow): Prompt text
- `X` (Reset): Color reset

**Sources**: [user_scanner/utils/updater_logic.py:64-80]()

---

## Configuration Management

The auto-update system respects a user-configurable flag stored in `config.json`.

### Configuration File Structure

[user_scanner/config.json:1-3]()

```json
{
  "auto_update_status": true
}
```

### Configuration Path Resolution

The system supports three configuration path sources in priority order:

```mermaid
graph TD
    GET_PATH["_get_config_path(path)"]
    ARG_PATH{"path<br/>argument<br/>provided?"}
    ENV_VAR{"USER_SCANNER_CONFIG<br/>env var set?"}
    DEFAULT["CONFIG_PATH constant<br/>user_scanner/config.json"]
    
    RESULT["Resolved Path"]
    
    GET_PATH --> ARG_PATH
    ARG_PATH -->|"Yes"| RESULT
    ARG_PATH -->|"No"| ENV_VAR
    ENV_VAR -->|"Yes"| RESULT
    ENV_VAR -->|"No"| DEFAULT
    DEFAULT --> RESULT
```

[user_scanner/utils/updater_logic.py:19-31]()

This design enables testing via environment variable override without modifying the installed package.

### Configuration Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `load_config()` | Read config, create with defaults if missing | [updater_logic.py:34-43]() |
| `save_config_change()` | Update `auto_update_status` flag | [updater_logic.py:46-51]() |
| `_get_config_path()` | Resolve config file path | [updater_logic.py:19-31]() |

When the user selects `d` (don't ask again), the system calls:

```python
save_config_change(False)  # Sets auto_update_status to false
```

Subsequent runs will skip update checks due to the guard clause at [user_scanner/utils/updater_logic.py:55-56]():

```python
if not load_config().get("auto_update_status", False):
    return
```

**Sources**: [user_scanner/utils/updater_logic.py:19-51](), [user_scanner/config.json:1-3](), [tests/test_update.py:9-29]()

---

## Update Execution

The `update_self()` function performs the actual package upgrade using pip subprocess calls.

### Update Process

```mermaid
graph TD
    START["update_self()"]
    UNINSTALL["subprocess.check_call()<br/>pip uninstall user-scanner -y"]
    INSTALL["subprocess.check_call()<br/>pip install user-scanner"]
    VERSION["get_version('user-scanner')<br/>using importlib.metadata"]
    DISPLAY["Print installed version"]
    
    ERROR{"CalledProcessError<br/>raised?"}
    HANDLE["Print error message<br/>return early"]
    
    START --> UNINSTALL
    UNINSTALL --> ERROR
    ERROR -->|"No"| INSTALL
    ERROR -->|"Yes"| HANDLE
    INSTALL --> ERROR
    ERROR -->|"No"| VERSION
    VERSION --> DISPLAY
```

[user_scanner/utils/update.py:12-29]()

The function uses `subprocess.check_call()` to execute pip commands with the current Python interpreter:

```python
subprocess.check_call([
    sys.executable, "-m", "pip", "uninstall", "user-scanner", "-y"
])
subprocess.check_call([
    sys.executable, "-m", "pip", "install", "user-scanner"
])
```

This approach ensures:
- Uses the same Python interpreter as the running script
- Respects the current virtual environment
- Uninstall runs in non-interactive mode (`-y` flag)
- Fetches the latest version from PyPI (no version pinning)

After successful upgrade, the CLI exits with [user_scanner/utils/updater_logic.py:75-76]():

```python
print(f"[{G}+{X}] {G}Update successful. Please restart the tool.{X}")
sys.exit(0)
```

**Sources**: [user_scanner/utils/update.py:12-29](), [user_scanner/utils/updater_logic.py:73-76]()

---

## CLI Integration

The update check is invoked early in the CLI lifecycle, before argument parsing and scanning operations.

```mermaid
graph TD
    MAIN["__main__.py:main()"]
    CHECK_UPDATE["check_for_updates()<br/>updater_logic.py:54"]
    ARG_PARSE["Parse CLI arguments<br/>argparse"]
    
    UPDATE_FLOW{"Update triggered?"}
    EXIT["sys.exit(0)"]
    CONTINUE["Continue to scanning"]
    
    MAIN --> CHECK_UPDATE
    CHECK_UPDATE --> UPDATE_FLOW
    UPDATE_FLOW -->|"Yes (user chose y)"| EXIT
    UPDATE_FLOW -->|"No"| ARG_PARSE
    ARG_PARSE --> CONTINUE
```

The `check_for_updates()` function is called from `__main__.py:main()` before any scanning logic executes. This ensures:

1. Users are notified of updates before potentially long-running scans
2. The tool can exit cleanly after update without disrupting partial results
3. Update checks don't interfere with programmatic library usage (since library mode doesn't call `main()`)

**Sources**: [user_scanner/utils/updater_logic.py:54-83](), [README.md:31]()

---

## Error Handling

The system implements error handling at multiple levels:

### Version Loading Errors

[user_scanner/core/version.py:9-18]()

| Exception | Return Value | Meaning |
|-----------|--------------|---------|
| `FileNotFoundError` | `("N/A", "file_missing")` | `version.json` not found |
| `json.JSONDecodeError` | `("N/A", "json_error")` | Invalid JSON in `version.json` |
| `Exception` (catch-all) | `("N/A", "error")` | Unexpected error |

### PyPI Query Errors

[user_scanner/core/version.py:21-27]()

```python
def get_pypi_version(pypi_url):
    try:
        pypi_version = httpx.get(pypi_url, timeout=7).json()["info"]["version"]
    except Exception as e:
        print(e)
        return None
    return pypi_version
```

The timeout is set to 7 seconds. If the request fails, `None` is returned.

### Update Check Errors

[user_scanner/utils/updater_logic.py:82-83]()

```python
except Exception as e:
    print(f"[{Y}!{X}] {R}Update check failed{X}: {e}")
```

All exceptions during update checking are caught and logged but don't prevent the tool from continuing to scan operations.

### Pip Update Errors

[user_scanner/utils/update.py:21-23]()

```python
except subprocess.CalledProcessError as e:
    print(f"{Fore.RED}Failed to update user-scanner: {e}{Fore.reset}")
    return
```

If pip operations fail, the error is printed and the function returns early without calling `sys.exit()`.

**Error Handling Strategy**:
- Update failures are non-fatal
- Users can continue scanning with the current version
- Network errors don't block tool usage
- Graceful degradation when version files are corrupted

**Sources**: [user_scanner/core/version.py:9-27](), [user_scanner/utils/updater_logic.py:82-83](), [user_scanner/utils/update.py:12-23]()

---

## Testing

The update system is tested through [tests/test_update.py:1-29]():

| Test Function | Purpose | Verification |
|---------------|---------|--------------|
| `test_default_config()` | Verify default config has correct structure | Checks `auto_update_status` key exists and is `True` |
| `test_config_json()` | Test config loading with custom path | Uses `monkeypatch` to set `USER_SCANNER_CONFIG` env var |
| `test_config_set()` | Test config modification | Toggles `auto_update_status` and verifies persistence |

The tests use pytest fixtures:
- `tmp_path`: Creates temporary directory for test config files
- `monkeypatch`: Sets environment variables without affecting other tests

**Sources**: [tests/test_update.py:1-29]()

---

# Page: Output Formatting

# Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_formatter.py](tests/test_formatter.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_update.py](tests/test_update.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/__main__.py](user_scanner/__main__.py)
- [user_scanner/core/formatter.py](user_scanner/core/formatter.py)
- [user_scanner/core/orchestrator.py](user_scanner/core/orchestrator.py)
- [user_scanner/core/result.py](user_scanner/core/result.py)

</details>



## Purpose and Scope

This document describes the output formatting subsystem that converts `Result` objects into human-readable and machine-readable formats. The system supports three output modes: colorized console output for interactive use, JSON for programmatic consumption, and CSV for data analysis. For information about the Result object structure itself, see [Result Model and Status System](#3.3).

---

## Output Format Architecture

The formatting system operates through a dual-path architecture where `Result` objects can be rendered individually (for streaming console output) or in batches (for file export).

```mermaid
graph TB
    subgraph "Result Sources"
        ORCH["Orchestrator Functions<br/>(run_user_*, run_email_*)"]
        ENGINE["Engine Functions<br/>(check, check_category)"]
    end
    
    subgraph "Individual Result Formatting"
        RESULT["Result Object"]
        GET_CONSOLE["get_console_output()"]
        SHOW["show()"]
        TO_JSON["to_json()"]
        TO_CSV["to_csv()"]
    end
    
    subgraph "Batch Result Formatting"
        RESULTS_LIST["List[Result]"]
        INTO_JSON["formatter.into_json()"]
        INTO_CSV["formatter.into_csv()"]
    end
    
    subgraph "Output Destinations"
        CONSOLE["Console<br/>(colorama formatted)"]
        JSON_FILE["JSON File<br/>(merge strategy: array append)"]
        CSV_FILE["CSV File<br/>(merge strategy: row append)"]
    end
    
    ORCH --> RESULTS_LIST
    ENGINE --> RESULT
    
    RESULT --> GET_CONSOLE
    RESULT --> SHOW
    RESULT --> TO_JSON
    RESULT --> TO_CSV
    
    GET_CONSOLE --> CONSOLE
    SHOW --> CONSOLE
    
    RESULTS_LIST --> INTO_JSON
    RESULTS_LIST --> INTO_CSV
    
    INTO_JSON --> JSON_FILE
    INTO_CSV --> CSV_FILE
```

**Sources**: [user_scanner/core/result.py:120-177](), [user_scanner/core/formatter.py:1-29](), [user_scanner/__main__.py:293-326]()

---

## Console Output Format

Console output is designed for real-time feedback during scanning operations. Each result is printed immediately after validation completes, using colorama for cross-platform ANSI color support.

### Output Components

The console output format consists of five components rendered by `get_console_output()`:

| Component | Description | Example |
|-----------|-------------|---------|
| Icon | Status indicator (`[✔]`, `[✘]`, `[!]`) | `[✔]` |
| Site Name | Platform name from module | `GitHub` |
| URL | Optional platform URL (when `-v` flag set) | `[https://github.com/username]` |
| Username/Email | Target being checked | `(john.doe@example.com)` |
| Status Label | Context-aware status text | `Registered` or `Available` |
| Reason | Optional error/additional info | `(ConnectTimeout: Connection timeout)` |

### Color Coding System

Colors are determined by status and scan type (email vs username) via `get_output_color()`:

```mermaid
graph LR
    STATUS_CHECK{"Check Status"}
    
    STATUS_CHECK -->|"Status.ERROR"| YELLOW["Fore.YELLOW<br/>(warnings)"]
    STATUS_CHECK -->|"is_email=True"| EMAIL_LOGIC{"Check Status"}
    STATUS_CHECK -->|"is_email=False"| USER_LOGIC{"Check Status"}
    
    EMAIL_LOGIC -->|"Status.TAKEN"| GREEN_EMAIL["Fore.GREEN<br/>(email registered)"]
    EMAIL_LOGIC -->|"Status.AVAILABLE"| RED_EMAIL["Fore.RED<br/>(email not found)"]
    
    USER_LOGIC -->|"Status.AVAILABLE"| GREEN_USER["Fore.GREEN<br/>(username available)"]
    USER_LOGIC -->|"Status.TAKEN"| RED_USER["Fore.RED<br/>(username taken)"]
```

**Implementation**: The color logic inverts between email and username scanning because "success" differs—for emails, finding a registration is the positive outcome; for usernames, availability is desired.

**Sources**: [user_scanner/core/result.py:141-177]()

### Icon Selection

Icons are context-aware via `get_output_icon()`:

- **`[!]`**: Error state (rate limits, network failures, unexpected responses)
- **`[✔]`**: Success state (email registered OR username available)
- **`[✘]`**: Failure state (email not registered OR username taken)

**Sources**: [user_scanner/core/result.py:149-156]()

### Status Label Translation

The `Status.to_label()` method provides context-appropriate text:

| Status | is_email=False | is_email=True |
|--------|----------------|---------------|
| `Status.AVAILABLE` | `"Available"` | `"Not Registered"` |
| `Status.TAKEN` | `"Taken"` | `"Registered"` |
| `Status.ERROR` | `"Error"` | `"Error"` |

**Sources**: [user_scanner/core/result.py:43-51]()

### Verbose Mode

When the `-v` / `--verbose` flag is provided, URLs are included in console output. This is controlled by the `show_url` parameter propagated through orchestrator functions:

```mermaid
graph LR
    CLI["CLI: -v flag<br/>args.verbose"]
    ORCH_CALL["orchestrator call<br/>show_url=args.verbose"]
    GET_CONSOLE["get_console_output()<br/>show_url parameter"]
    URL_DISPLAY["url_display variable<br/>f' [{self.url}]'"]
    
    CLI --> ORCH_CALL
    ORCH_CALL --> GET_CONSOLE
    GET_CONSOLE --> URL_DISPLAY
```

**Sources**: [user_scanner/__main__.py:74-76](), [user_scanner/core/result.py:157-171](), [user_scanner/core/orchestrator.py:32-42]()

---

## JSON Export Format

JSON output produces a structured array of result objects suitable for programmatic parsing and data pipelines.

### JSON Structure

Each result is serialized via `to_json()` using the `JSON_TEMPLATE`:

```json
{
  "username": "target_value",
  "category": "social",
  "site_name": "GitHub",
  "status": "Available",
  "url": "https://github.com/target_value",
  "reason": ""
}
```

For email scans, the `"username"` key is replaced with `"email"` via string substitution [user_scanner/core/result.py:122-124]().

**Sources**: [user_scanner/core/result.py:16-23](), [user_scanner/core/result.py:120-124]()

### Batch JSON Formatting

The `formatter.into_json()` function converts a list of results into a valid JSON array:

```mermaid
graph TD
    INPUT["List[Result]"]
    OPEN["Open array: '['"]
    LOOP["Iterate results with index"]
    INDENT["indentate(result.to_json(), 1)"]
    COMMA{"is_last?"}
    APPEND_COMMA["Append ',' + newline"]
    APPEND_NO_COMMA["Append newline only"]
    CLOSE["Close array: ']'"]
    OUTPUT["JSON string"]
    
    INPUT --> OPEN
    OPEN --> LOOP
    LOOP --> INDENT
    INDENT --> COMMA
    COMMA -->|No| APPEND_COMMA
    COMMA -->|Yes| APPEND_NO_COMMA
    APPEND_COMMA --> LOOP
    APPEND_NO_COMMA --> CLOSE
    CLOSE --> OUTPUT
```

The `indentate()` helper replaces tab characters with configurable spacing (default: 2 spaces) and prefixes each line with indentation [user_scanner/core/formatter.py:9-13]().

**Sources**: [user_scanner/core/formatter.py:16-24]()

### JSON File Merge Strategy

When outputting to a file with `-o` and `-f json`, the CLI implements an append-merge strategy [user_scanner/__main__.py:297-312]():

1. **Read existing file**: Attempt to load and parse as JSON array
2. **Validate structure**: Ensure it's a list of dictionaries
3. **Merge new results**: Extend array with new items from `json.loads(content)`
4. **Write atomically**: Dump merged array with `indent=2` and `ensure_ascii=False`
5. **Error handling**: If file doesn't exist or is malformed, treat as empty array

This strategy allows multiple scan runs to accumulate results in a single JSON file.

**Sources**: [user_scanner/__main__.py:297-312]()

---

## CSV Export Format

CSV output provides tabular data suitable for spreadsheet applications and data analysis tools.

### CSV Structure

The CSV format uses a fixed header defined by `CSV_HEADER` [user_scanner/core/formatter.py:5]():

```
username,category,site_name,status,url,reason
```

Each result is serialized via `to_csv()` using `CSV_TEMPLATE` [user_scanner/core/result.py:26]():

```
john_doe,social,GitHub,Available,https://github.com/john_doe,
```

Note: CSV values are not quoted by default. Fields containing commas, quotes, or newlines in the `reason` field may break parsing. This is a known limitation.

**Sources**: [user_scanner/core/result.py:26-27](), [user_scanner/core/formatter.py:5]()

### Batch CSV Formatting

The `formatter.into_csv()` function concatenates header and rows:

```python
CSV_HEADER + "\n" + "\n".join(result.to_csv() for result in results)
```

**Sources**: [user_scanner/core/formatter.py:27-28]()

### CSV File Merge Strategy

The CSV merge strategy differs from JSON [user_scanner/__main__.py:314-324]():

1. **Check existing content**: Read file to determine if it has content
2. **Conditional newline**: If file has content, prepend newline to new rows
3. **Append mode**: Open file in append mode (`"a"`)
4. **Write rows**: Write CSV content (which includes header on first write)

This approach avoids duplicate headers when appending to existing files. However, **the header is written on every append**, meaning manual cleanup may be needed if multiple appends occur.

**Sources**: [user_scanner/__main__.py:314-324]()

---

## Result Object Output Methods

The `Result` class provides four output methods:

### `to_json() -> str`

Returns JSON representation of single result using `JSON_TEMPLATE`. Automatically replaces `"username"` with `"email"` when `is_email=True`.

**Sources**: [user_scanner/core/result.py:120-124]()

### `to_csv() -> str`

Returns CSV row representation using `CSV_TEMPLATE`. Does not include header.

**Sources**: [user_scanner/core/result.py:126-127]()

### `get_console_output(show_url: bool = False) -> str`

Returns formatted console string with ANSI color codes. Includes URL if `show_url=True`.

**Sources**: [user_scanner/core/result.py:157-171]()

### `show(show_url: bool = False) -> Result`

Prints console output and returns `self` for method chaining. Used extensively in orchestrators for streaming output.

**Sources**: [user_scanner/core/result.py:173-177]()

### `as_dict() -> dict`

Returns dictionary representation used internally by output methods. Contains all fields including status label, reason, and URL.

**Sources**: [user_scanner/core/result.py:106-115]()

---

## Formatter Module Functions

The `formatter` module [user_scanner/core/formatter.py]() provides batch formatting utilities.

### `into_json(results: List[Result]) -> str`

Converts result list into JSON array string. Uses `indentate()` for pretty-printing with 2-space indentation.

**Sources**: [user_scanner/core/formatter.py:16-24]()

### `into_csv(results: List[Result]) -> str`

Converts result list into CSV string with header row followed by data rows.

**Sources**: [user_scanner/core/formatter.py:27-28]()

### `indentate(msg: str, indent: int) -> str`

Helper function that prefixes each line with `INDENT * indent` spaces (where `INDENT = "  "`). Used for JSON formatting.

**Sources**: [user_scanner/core/formatter.py:9-13]()

---

## File Output Workflow

The CLI coordinates file output through a multi-step process [user_scanner/__main__.py:293-326]():

```mermaid
graph TD
    CHECK_OUTPUT{"args.output<br/>specified?"}
    SELECT_FORMAT["Select formatter:<br/>into_csv() or into_json()"]
    FORMAT_CONTENT["content = formatter(results)"]
    CHECK_JSON{"args.format<br/>== 'json'?"}
    JSON_MERGE["JSON merge logic:<br/>read existing, extend array"]
    JSON_WRITE["json.dump() with indent=2"]
    CHECK_CSV{"args.format<br/>== 'csv'?"}
    CSV_CHECK["Check file has content"]
    CSV_APPEND["Append with conditional newline"]
    SUCCESS["Print success message"]
    
    CHECK_OUTPUT -->|No| END["End"]
    CHECK_OUTPUT -->|Yes| SELECT_FORMAT
    SELECT_FORMAT --> FORMAT_CONTENT
    FORMAT_CONTENT --> CHECK_JSON
    CHECK_JSON -->|Yes| JSON_MERGE
    JSON_MERGE --> JSON_WRITE
    JSON_WRITE --> SUCCESS
    CHECK_JSON -->|No| CHECK_CSV
    CHECK_CSV -->|Yes| CSV_CHECK
    CSV_CHECK --> CSV_APPEND
    CSV_APPEND --> SUCCESS
```

**Sources**: [user_scanner/__main__.py:293-326]()

### Format Selection

Format is determined by `-f`/`--format` argument with choices `["csv", "json"]` [user_scanner/__main__.py:87]():

```python
content = formatter.into_csv(results) if args.format == "csv" else formatter.into_json(results)
```

**Sources**: [user_scanner/__main__.py:294-295]()

---

## Templates and Constants

All output templates are defined as module-level constants for consistency:

| Constant | Location | Purpose |
|----------|----------|---------|
| `JSON_TEMPLATE` | [user_scanner/core/result.py:16-23]() | Single result JSON format |
| `CSV_TEMPLATE` | [user_scanner/core/result.py:26]() | Single result CSV row format |
| `CSV_HEADER` | [user_scanner/core/formatter.py:5]() | CSV file header row |
| `DEBUG_MSG` | [user_scanner/core/result.py:5-13]() | Debug output format (not used in normal operation) |
| `INDENT` | [user_scanner/core/formatter.py:4]() | Indentation unit for JSON formatting |

**Sources**: [user_scanner/core/result.py:5-27](), [user_scanner/core/formatter.py:4-5]()

---

## Error Message Humanization

The `humanize_exception()` function [user_scanner/core/result.py:29-35]() converts technical exception messages into user-friendly text:

- Windows error 10054 → `"Connection closed by remote server"`
- Windows error 11001 → `"Could not resolve hostname"`
- All others → Exception string as-is

This humanization is applied in `get_reason()` when the reason is an Exception instance [user_scanner/core/result.py:98-104]().

**Sources**: [user_scanner/core/result.py:29-35](), [user_scanner/core/result.py:98-104]()

---

# Page: Library Mode (Programmatic Usage)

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

# Page: Engine API Reference

# Engine API Reference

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



This document provides a comprehensive reference for the `user_scanner.core.engine` module, which exposes the programmatic API for scanning platforms in library mode. The engine provides three primary functions (`check`, `check_category`, `check_all`) that enable single-module, category-level, and full-system scans respectively.

For information about working with the `Result` objects returned by these functions, see [Working with Result Objects](#7.2). For CLI usage patterns, see [Command Line Interface](#2).

**Sources**: [README.md:106-141](), [docs/USAGE.md:1-238](), [tests/test_engine.py:1-312]()

---

## Function Overview

The engine provides three levels of scanning granularity, all returning standardized `Result` objects:

| Function | Scope | Returns | Use Case |
|----------|-------|---------|----------|
| `check(module, target)` | Single module scan | `Result` | Validate one platform |
| `check_category(category, target, is_email=True)` | Category-level scan | `list[Result]` | Scan all platforms in a category (e.g., "dev", "social") |
| `check_all(target, is_email=True)` | Full system scan | `list[Result]` | Comprehensive OSINT across all categories |

**Sources**: [docs/USAGE.md:7-66](), [tests/test_engine.py:50-312]()

---

## Function Call Hierarchy

```mermaid
graph TD
    check["engine.check(module, target)"]
    check_category["engine.check_category(category, target, is_email)"]
    check_all["engine.check_all(target, is_email)"]
    
    load_categories["helpers.load_categories(is_email)"]
    load_modules["helpers.load_modules(category_path)"]
    find_category["helpers.find_category(module)"]
    
    validate_func["module.validate_&lt;name&gt;(target)"]
    result["Result object"]
    
    check_all --> load_categories
    check_all --> check_category
    
    check_category --> load_categories
    check_category --> load_modules
    check_category --> check
    
    check --> find_category
    check --> validate_func
    validate_func --> result
    
    check --> result
    check_category --> result
    check_all --> result
```

**Diagram**: Engine function hierarchy showing how higher-level functions delegate to lower-level primitives.

**Sources**: [tests/test_engine.py:152-312](), [user_scanner/core/engine.py]()

---

## engine.check()

Executes a single module's validation function against a target email or username. This is the lowest-level engine function and is called by both `check_category` and `check_all`.

### Signature

```python
async def check(module: ModuleType, target: str) -> Result
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `module` | `ModuleType` | Imported module object (e.g., `from user_scanner.user_scan.dev import github`) |
| `target` | `str` | Email address or username to validate |

### Return Value

Returns a single `Result` object with enriched metadata:
- `username` or `email` field populated with the target
- `site_name` extracted from module name (e.g., "github" → "Github")
- `category` determined from module file path (e.g., "dev", "social", "creator")
- `is_email` automatically detected from path (`email_scan/` vs `user_scan/`)
- `status` from the module's validation logic (AVAILABLE/TAKEN/ERROR)
- `url`, `reason` from the module's Result return value

### Behavior

1. **Function Discovery**: Locates `validate_<modulename>` function in the module ([tests/test_engine.py:90-97]())
2. **Async Handling**: Automatically awaits async functions or directly calls sync functions ([tests/test_engine.py:52-75]())
3. **Mode Detection**: Determines email vs username mode by inspecting `module.__file__` for "email_scan" or "user_scan" ([tests/test_engine.py:100-123]())
4. **Metadata Enrichment**: Adds site name, category, and is_email fields to the result ([tests/test_engine.py:138-150]())
5. **Error Wrapping**: Catches exceptions and returns `Result.error()` with exception details ([tests/test_engine.py:77-88]())

### Example Usage

```python
import asyncio
from user_scanner.core import engine
from user_scanner.user_scan.dev import github

async def main():
    result = await engine.check(github, "johndoe")
    print(result.to_json())

asyncio.run(main())
```

**Output**:
```json
{
    "username": "johndoe",
    "category": "Dev",
    "site_name": "Github",
    "status": "Taken",
    "url": "https://github.com",
    "reason": ""
}
```

**Sources**: [README.md:113-128](), [docs/USAGE.md:41-66](), [tests/test_engine.py:52-150]()

---

## engine.check_category()

Scans all modules within a specified category directory. Internally loads all modules from the category path and calls `check()` for each concurrently using `asyncio.gather`.

### Signature

```python
async def check_category(
    category: str,
    target: str,
    is_email: bool = True
) -> list[Result]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `category` | `str` | - | Category name (e.g., "dev", "social", "creator", "gaming") |
| `target` | `str` | - | Email address or username to validate |
| `is_email` | `bool` | `True` | If `True`, searches `email_scan/<category>/`; if `False`, searches `user_scan/<category>/` |

### Return Value

Returns a `list[Result]` containing one result per module in the category. Empty list if category contains no modules.

### Behavior

1. **Category Lookup**: Calls `load_categories(is_email)` to get available category paths ([tests/test_engine.py:158-163]())
2. **Case Insensitivity**: Matches category names case-insensitively ([tests/test_engine.py:191-206]())
3. **Module Loading**: Uses `load_modules(category_path)` to discover all Python modules in the directory ([tests/test_engine.py:161-163]())
4. **Concurrent Execution**: Executes all module checks concurrently using `asyncio.gather` with semaphore limiting to 15 concurrent requests
5. **Error Handling**: Raises `ValueError` if category not found, with helpful message indicating whether it searched `email_scan` or `user_scan` ([tests/test_engine.py:219-237]())

### Example Usage

```python
import asyncio
from user_scanner.core import engine
from user_scanner.core.formatter import into_json

async def main():
    # Scan all developer platforms for username
    results = await engine.check_category("dev", "johndoe", is_email=False)
    print(f"Scanned {len(results)} platforms")
    print(into_json(results))

asyncio.run(main())
```

### Error Conditions

```python
# Raises ValueError if category doesn't exist
try:
    results = await engine.check_category("unknown", "test@example.com")
except ValueError as e:
    print(e)  # "Category 'unknown' not found in email_scan"
```

**Sources**: [docs/USAGE.md:69-90](), [tests/test_engine.py:152-237]()

---

## engine.check_all()

Performs a comprehensive scan across all available categories. This is the highest-level engine function, equivalent to running `check_category()` for every discovered category and flattening the results.

### Signature

```python
async def check_all(target: str, is_email: bool = True) -> list[Result]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target` | `str` | - | Email address or username to validate |
| `is_email` | `bool` | `True` | If `True`, scans all `email_scan/` categories; if `False`, scans all `user_scan/` categories |

### Return Value

Returns a flattened `list[Result]` containing results from all modules across all categories. The list is flattened from nested lists returned by each `check_category()` call ([tests/test_engine.py:280-293]()).

### Behavior

1. **Category Discovery**: Calls `load_categories(is_email)` to discover all available categories ([tests/test_engine.py:244-256]())
2. **Parallel Category Scans**: Calls `check_category()` for each discovered category concurrently
3. **Result Flattening**: Flattens nested list structure `[[Result, Result], [Result]]` into `[Result, Result, Result]` ([tests/test_engine.py:280-293]())
4. **Exception Propagation**: If any category scan raises an exception, it propagates to the caller ([tests/test_engine.py:295-312]())

### Example Usage

```python
import asyncio
from user_scanner.core import engine
from user_scanner.core.formatter import into_json

async def main():
    email = "target@example.com"
    
    # Comprehensive OSINT scan across all email_scan categories
    results = await engine.check_all(email, is_email=True)
    
    # Save to file
    with open("full_scan_results.json", "w") as f:
        f.write(into_json(results))
    
    print(f"Total platforms scanned: {len(results)}")

asyncio.run(main())
```

### Performance Characteristics

- **Concurrency**: Uses `asyncio.gather` with semaphore limiting to 15 concurrent HTTP requests per target
- **Typical Scan Time**: For 100+ modules, expect 30-90 seconds depending on network conditions
- **Memory Usage**: All results accumulate in memory; for bulk operations, consider batch processing

**Sources**: [docs/USAGE.md:201-218](), [tests/test_engine.py:240-312]()

---

## Automatic Mode Detection

The engine automatically determines whether a module is for email scanning or username scanning by inspecting the module's file path. This eliminates the need for manual configuration and ensures correct result formatting.

```mermaid
graph LR
    module["Module Object"]
    file_attr["module.__file__"]
    path_check{"Path contains<br/>'email_scan'?"}
    
    result_email["Result.is_email = True<br/>Field: 'email'<br/>Status: 'Registered'/'Not Registered'"]
    result_user["Result.is_email = False<br/>Field: 'username'<br/>Status: 'Available'/'Taken'"]
    
    module --> file_attr
    file_attr --> path_check
    path_check -->|Yes| result_email
    path_check -->|No| result_user
```

**Diagram**: Path-based mode detection logic that determines result field names and status labels.

### Detection Rules

| Module Path Contains | is_email Value | Result Field | Status Values |
|---------------------|----------------|--------------|---------------|
| `email_scan/` | `True` | `email` | "Registered" / "Not Registered" / "Error" |
| `user_scan/` | `False` | `username` | "Available" / "Taken" / "Error" |
| Neither | `False` | `username` | "Available" / "Taken" / "Error" |

### Path Examples

```python
# Email module detection
github_email.__file__ = "/path/user_scanner/email_scan/dev/github.py"
# Result: is_email=True, category="Dev"

# Username module detection  
github_user.__file__ = "/path/user_scanner/user_scan/dev/github.py"
# Result: is_email=False, category="Dev"

# Edge case: no subdirectory
module.__file__ = "/path/user_scanner/email_scan/github.py"
# Result: is_email=True, category="Email" (default)
```

**Sources**: [tests/test_engine.py:100-123](), [docs/USAGE.md:9-39]()

---

## Result Enrichment Process

The engine enriches raw `Result` objects returned by module validation functions with additional metadata before returning them to the caller.

```mermaid
graph TD
    module_result["Module returns Result<br/>(status, url, reason)"]
    
    enrich_target["Populate target field<br/>result.username or result.email"]
    enrich_site["Extract site_name from module<br/>SITE_NAME attribute or module name"]
    enrich_cat["Determine category<br/>find_category(module)"]
    enrich_email["Set is_email flag<br/>path-based detection"]
    
    final["Enriched Result object"]
    
    module_result --> enrich_target
    enrich_target --> enrich_site
    enrich_site --> enrich_cat
    enrich_cat --> enrich_email
    enrich_email --> final
```

**Diagram**: Result enrichment pipeline showing metadata additions to raw validation results.

### Enrichment Steps

1. **Target Population**: Sets `result.username` or `result.email` based on `is_email` flag
2. **Site Name Extraction**: 
   - First checks for `module.SITE_NAME` attribute
   - Falls back to capitalizing the module name (e.g., "github" → "Github")
3. **Category Detection**: Calls `find_category(module)` which extracts category from file path:
   - `/email_scan/dev/github.py` → "Dev"
   - `/user_scan/social/reddit.py` → "Social"
   - Falls back to "Email" or "Username" if no subdirectory found
4. **Email Flag**: Sets `result.is_email` based on path inspection

### Code Example

```python
# Raw result from module
raw = Result.taken()
raw.url = "https://github.com"

# After engine.check() enrichment
enriched = await engine.check(github_module, "johndoe")
# enriched.username = "johndoe"
# enriched.site_name = "Github" 
# enriched.category = "Dev"
# enriched.is_email = False
# enriched.status = Status.TAKEN
```

**Sources**: [tests/test_engine.py:125-150](), [user_scanner/core/engine.py]()

---

## Error Handling

The engine implements defensive error handling to ensure scan operations never crash, even when individual modules fail. All exceptions are caught and converted to `Result.error()` objects.

### Exception Wrapping

```python
# If a module raises any exception
async def validate_platform(target):
    raise ValueError("API key missing")

# Engine catches it and returns
result = await engine.check(module, "test@example.com")
# result.status = Status.ERROR
# result.reason = "ValueError: API key missing"
```

### Common Error Scenarios

| Error Type | Cause | Result Status | Example Reason |
|------------|-------|---------------|----------------|
| Missing Function | Module lacks `validate_<name>` function | ERROR | "Function validate_github not found" |
| Network Timeout | HTTP request exceeds timeout | ERROR | "ConnectTimeout: Timed out" |
| Rate Limiting | HTTP 429 response | ERROR | "[429] Rate limit exceeded" |
| Regional Block | HTTP 403 response | ERROR | "[403] Request forbidden try using proxy or VPN" |
| Module Exception | Any unhandled exception in validation logic | ERROR | "Exception: <message>" |

### Error Handling Example

```python
import asyncio
from user_scanner.core import engine
from user_scanner.user_scan.social import soundcloud

async def main():
    result = await engine.check(soundcloud, "johndoe")
    
    if result.status == Status.ERROR:
        print(f"Scan failed: {result.reason}")
        # Output: "Scan failed: [403] Request forbidden try using proxy or VPN"
    else:
        print(f"Status: {result.status}")

asyncio.run(main())
```

### Batch Error Handling

When using `check_category()` or `check_all()`, individual module failures do not stop the overall scan. Each failed module produces an ERROR result in the returned list, allowing successful scans to proceed.

```python
results = await engine.check_all("target@example.com")

successful = [r for r in results if r.status != Status.ERROR]
failed = [r for r in results if r.status == Status.ERROR]

print(f"Successful: {len(successful)}, Failed: {len(failed)}")
for failure in failed:
    print(f"{failure.site_name}: {failure.reason}")
```

**Sources**: [tests/test_engine.py:77-97](), [docs/USAGE.md:153-157](), [docs/USAGE.md:177-181]()

---

## Async Usage Patterns

All engine functions are async coroutines and must be awaited. The engine supports both sync and async validation functions in modules, automatically detecting and handling each appropriately.

### Basic Async Pattern

```python
import asyncio
from user_scanner.core import engine
from user_scanner.user_scan.dev import github

async def main():
    result = await engine.check(github, "username")
    print(result.to_json())

# Run the coroutine
asyncio.run(main())
```

### Concurrent Multiple Targets

```python
import asyncio
from user_scanner.core import engine
from user_scanner.user_scan.dev import github

async def scan_multiple_targets(targets):
    tasks = [engine.check(github, target) for target in targets]
    results = await asyncio.gather(*tasks)
    return results

async def main():
    targets = ["alice", "bob", "charlie"]
    results = await scan_multiple_targets(targets)
    for result in results:
        print(f"{result.username}: {result.status}")

asyncio.run(main())
```

### Integration with Existing Async Code

```python
import asyncio
from user_scanner.core import engine

class UserValidator:
    def __init__(self):
        self.engine = engine
    
    async def validate_username(self, username):
        # Can be called from any async context
        results = await self.engine.check_all(username, is_email=False)
        return results

async def main():
    validator = UserValidator()
    results = await validator.validate_username("testuser")
    print(f"Checked {len(results)} platforms")

asyncio.run(main())
```

### Module Async Support

The engine handles both sync and async module validation functions:

```python
# Async module function (awaited)
async def validate_github(target):
    async with httpx.AsyncClient() as client:
        response = await client.get(f"https://github.com/{target}")
        return Result.taken() if response.status_code == 200 else Result.available()

# Sync module function (called directly)
def validate_reddit(target):
    response = requests.get(f"https://reddit.com/user/{target}")
    return Result.taken() if response.status_code == 200 else Result.available()

# Engine handles both automatically
result1 = await engine.check(github_module, "user")  # awaits async function
result2 = await engine.check(reddit_module, "user")  # calls sync function directly
```

**Sources**: [tests/test_engine.py:52-75](), [README.md:115-127](), [docs/USAGE.md:13-27]()

---

## Import Reference

### Core Engine Import

```python
from user_scanner.core import engine

# Available functions:
# - engine.check(module, target) -> Result
# - engine.check_category(category, target, is_email=True) -> list[Result]  
# - engine.check_all(target, is_email=True) -> list[Result]
```

### Module Imports

```python
# Email scan modules
from user_scanner.email_scan.dev import github, gitlab, npm
from user_scanner.email_scan.social import instagram, mastodon, x
from user_scanner.email_scan.creator import medium, patreon

# Username scan modules  
from user_scanner.user_scan.dev import github, gitlab, replit
from user_scanner.user_scan.social import twitter, reddit, discord
from user_scanner.user_scan.creator import twitch, hashnode
from user_scanner.user_scan.gaming import chess, roblox
```

### Supporting Imports

```python
# For result formatting
from user_scanner.core.formatter import into_json, into_csv

# For status checking
from user_scanner.core.result import Result, Status

# Status enum values:
# - Status.AVAILABLE
# - Status.TAKEN  
# - Status.ERROR
```

**Sources**: [README.md:113-128](), [docs/USAGE.md:13-90]()

---

## Parameter Validation

The engine performs minimal input validation, delegating most validation to individual modules. However, certain parameter constraints apply:

### Module Parameter

- Must be a valid Python `ModuleType` object
- Must contain a function named `validate_<modulename>` 
- Module name is extracted from `module.__name__`

### Target Parameter

- Type: `str`
- No built-in validation for format (email regex, username length)
- Empty strings are passed through to modules
- Module-level validators are responsible for format validation

### Category Parameter

- Type: `str`
- Case-insensitive matching
- Must exist in the scan type's category directory (`email_scan/` or `user_scan/`)
- Raises `ValueError` if not found

### is_email Parameter

- Type: `bool`
- Default: `True`
- Determines which directory tree to search (`email_scan/` vs `user_scan/`)
- Passed through to `load_categories()` helper

**Sources**: [tests/test_engine.py:173-237]()

---

## Performance Considerations

### Concurrency Limits

- **Per-Target Concurrency**: 15 concurrent module requests via semaphore
- **Multiple Targets**: Sequential processing per target (no cross-target concurrency by default)
- **Category Scans**: All modules in a category execute concurrently within the 15-request limit

### Typical Execution Times

| Operation | Module Count | Typical Time | Notes |
|-----------|--------------|--------------|-------|
| `check()` | 1 | 0.5-3s | Single HTTP request |
| `check_category("dev")` | ~15 | 2-5s | Concurrent execution |
| `check_category("social")` | ~15 | 2-5s | Concurrent execution |
| `check_all()` | 100+ | 30-90s | All categories, 15 concurrent per batch |

### Memory Usage

- Each `Result` object: ~500 bytes
- 100 results: ~50 KB
- Bulk operations accumulate all results in memory before returning

### Optimization Strategies

1. **Selective Scanning**: Use `check()` or `check_category()` instead of `check_all()` when possible
2. **Batch Processing**: For bulk targets, process in batches and write results incrementally
3. **Proxy Rotation**: Use proxy manager to distribute requests and avoid rate limiting
4. **Delay Between Targets**: Use delay flag (`-d`) in CLI mode to pace requests

**Sources**: [user_scanner/__main__.py](), [user_scanner/core/engine.py]()

---

# Page: Working with Result Objects

# Working with Result Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/FLAGS.md](docs/FLAGS.md)
- [docs/USAGE.md](docs/USAGE.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_formatter.py](tests/test_formatter.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_update.py](tests/test_update.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/core/formatter.py](user_scanner/core/formatter.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This page explains how to consume and work with `Result` objects returned by the engine API when using user-scanner in library mode. For information on calling the engine API itself, see [Engine API Reference](#7.1). For details on the Result model's internal architecture, see [Result Model and Status System](#3.3).

---

## Overview

The `Result` class is the standardized output contract for all scan operations. Every module validation function returns a `Result` object, and the engine API (`engine.check`, `engine.check_category`, `engine.check_all`) returns either a single `Result` or a list of `Result` objects. These objects encapsulate the scan outcome (available/taken/error), target information, and metadata about the platform checked.

**Sources:** [README.md:106-141](), [docs/USAGE.md:1-238]()

---

## Result Object Structure

### Core Fields

A `Result` object contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `username` | `str \| None` | The target username or email that was scanned |
| `site_name` | `str \| None` | Human-readable platform name (e.g., "Github", "Instagram") |
| `category` | `str \| None` | Category of the platform (e.g., "Dev", "Social", "Creator") |
| `url` | `str \| None` | Base URL of the platform (e.g., "https://github.com") |
| `reason` | `str \| Exception \| None` | Error message or explanation for the result status |
| `status` | `Status` | The scan outcome (AVAILABLE, TAKEN, or ERROR) |
| `is_email` | `bool` | Whether the scan was for an email (True) or username (False) |

**Sources:** [docs/USAGE.md:30-66](), [user_scanner/core/formatter.py:5]()

### Status Enum

The `Status` enum defines three possible scan outcomes:

```mermaid
graph LR
    subgraph "Status Enum Values"
        AVAILABLE["Status.AVAILABLE<br/>(numeric: 1)"]
        TAKEN["Status.TAKEN<br/>(numeric: 0)"]
        ERROR["Status.ERROR<br/>(numeric: 2)"]
    end
    
    subgraph "Email Scan Interpretation"
        AVAILABLE -.-> NOT_REG["Not Registered"]
        TAKEN -.-> REG["Registered"]
        ERROR -.-> ERR_EMAIL["Error"]
    end
    
    subgraph "Username Scan Interpretation"
        AVAILABLE -.-> AVAIL["Available"]
        TAKEN -.-> TAKEN_USER["Taken"]
        ERROR -.-> ERR_USER["Error"]
    end
```

**Status String Representations:**
- `Status.AVAILABLE` → `"Available"` (for usernames) or `"Not Registered"` (for emails)
- `Status.TAKEN` → `"Taken"` (for usernames) or `"Registered"` (for emails)
- `Status.ERROR` → `"Error"` (for both)

The status interpretation changes based on the `is_email` field, allowing the same enum to serve both scanning modes.

**Sources:** [tests/test_result.py:4-8](), [docs/USAGE.md:9-66]()

---

## Factory Methods for Creating Results

The `Result` class provides three static factory methods for creating result instances:

```python
# Create an available/not-registered result
result = Result.available(
    username="johndoe",
    site_name="Github", 
    category="Dev",
    url="https://github.com",
    is_email=False
)

# Create a taken/registered result
result = Result.taken(
    username="johndoe@example.com",
    site_name="Instagram",
    category="Social",
    url="https://instagram.com",
    is_email=True
)

# Create an error result with reason
result = Result.error(
    "Connection timeout",
    username="target",
    site_name="Platform"
)
```

The first argument to factory methods can be a reason string or Exception object. All other fields are passed as keyword arguments.

**Sources:** [tests/test_result.py:11-44](), [tests/test_orchestrator.py:10-20]()

---

## Consuming Single Results

### Output Methods

Each `Result` object provides four methods for extracting data in different formats:

```mermaid
graph TB
    RESULT["Result Object"]
    
    TO_JSON["result.to_json()<br/>Returns formatted JSON string"]
    TO_CSV["result.to_csv()<br/>Returns CSV row string"]
    AS_DICT["result.as_dict()<br/>Returns Python dict"]
    SHOW["result.show()<br/>Prints colorized console output"]
    GET_CONSOLE["result.get_console_output()<br/>Returns console string"]
    
    RESULT --> TO_JSON
    RESULT --> TO_CSV
    RESULT --> AS_DICT
    RESULT --> SHOW
    RESULT --> GET_CONSOLE
    
    TO_JSON -.-> JSON_STR["'{\"username\": \"...\", ...}'"]
    TO_CSV -.-> CSV_STR["'username,category,site,...'"]
    AS_DICT -.-> DICT["{'username': '...', ...}"]
    SHOW -.-> STDOUT["Prints to stdout with colors"]
    GET_CONSOLE -.-> CONSOLE_STR["'[✔] Site (username): Status'"]
```

**Sources:** [docs/USAGE.md:222-232](), [tests/test_formatter.py:20-36]()

### Example: JSON Output

```python
import asyncio
from user_scanner.core import engine
from user_scanner.email_scan.dev import github

async def main():
    result = await engine.check(github, "test@gmail.com")
    
    # Get JSON string
    json_output = result.to_json()
    print(json_output)

asyncio.run(main())
```

**Output:**
```json
{
    "email": "test@gmail.com",
    "category": "Dev",
    "site_name": "Github",
    "status": "Registered",
    "url": "https://github.com",
    "reason": ""
}
```

**Sources:** [README.md:114-141](), [docs/USAGE.md:12-39]()

### Example: CSV Output

```python
result = await engine.check(github, "johndoe")
csv_row = result.to_csv()
print(csv_row)
# Output: johndoe,Dev,Github,Taken,https://github.com,
```

CSV format: `username,category,site_name,status,url,reason`

**Sources:** [user_scanner/core/formatter.py:5](), [README.md:123]()

### Example: Dictionary Access

```python
result = await engine.check(github, "alice")
data = result.as_dict()

# Access fields programmatically
print(f"Platform: {data['site_name']}")
print(f"Status: {data['status']}")
print(f"URL: {data['url']}")
```

**Sources:** [docs/USAGE.md:230]()

### Example: Console Display

```python
result = await engine.check(github, "bob")
result.show()  # Prints colorized output to console
# Example output: [✔] Github (bob): Taken
```

**Sources:** [docs/USAGE.md:231](), [tests/test_formatter.py:24-27]()

---

## Working with Result Lists

When using `engine.check_category()` or `engine.check_all()`, the engine returns a list of `Result` objects. The `formatter` module provides functions to convert these lists into structured output formats.

```mermaid
graph TB
    subgraph "Engine API Returns"
        CHECK["engine.check()"]
        CHECK_CAT["engine.check_category()"]
        CHECK_ALL["engine.check_all()"]
    end
    
    subgraph "Return Types"
        SINGLE["Single Result"]
        LIST["List[Result]"]
    end
    
    subgraph "Formatter Functions"
        INTO_JSON["formatter.into_json(results)"]
        INTO_CSV["formatter.into_csv(results)"]
    end
    
    CHECK --> SINGLE
    CHECK_CAT --> LIST
    CHECK_ALL --> LIST
    
    SINGLE -.-> METHODS["result.to_json()<br/>result.to_csv()"]
    LIST --> INTO_JSON
    LIST --> INTO_CSV
    
    INTO_JSON -.-> JSON_ARRAY["'[{...}, {...}]'<br/>Valid JSON array"]
    INTO_CSV -.-> CSV_TABLE["'username,category,...<br/>row1<br/>row2'<br/>With header"]
```

**Sources:** [user_scanner/core/formatter.py:1-29](), [docs/USAGE.md:73-89]()

### Example: Category Scan with JSON Output

```python
import asyncio
from user_scanner.core import engine
from user_scanner.core.formatter import into_json

async def main():
    target = "johndoe123"
    
    # Scans all modules in user_scan/social/
    results = await engine.check_category("social", target, is_email=False)
    
    # Format as JSON array
    json_output = into_json(results)
    print(json_output)

asyncio.run(main())
```

**Output:**
```json
[
  {
    "username": "johndoe123",
    "category": "Social",
    "site_name": "Instagram",
    "status": "Taken",
    "url": "https://instagram.com",
    "reason": ""
  },
  {
    "username": "johndoe123",
    "category": "Social",
    "site_name": "Reddit",
    "status": "Taken",
    "url": "https://reddit.com",
    "reason": ""
  }
]
```

**Sources:** [docs/USAGE.md:73-199]()

### Example: CSV Export

```python
from user_scanner.core.formatter import into_csv

results = await engine.check_category("dev", "alice", is_email=False)

# Format as CSV with header
csv_output = into_csv(results)

# Save to file
with open("results.csv", "w") as f:
    f.write(csv_output)
```

**CSV Output:**
```
username,category,site_name,status,url,reason
alice,Dev,Github,Taken,https://github.com,
alice,Dev,Gitlab,Available,https://gitlab.com,
alice,Dev,npm,Error,https://npmjs.com,Connection timeout
```

**Sources:** [user_scanner/core/formatter.py:27-28](), [docs/USAGE.md:235]()

---

## Checking Result Status

Results support multiple methods for checking their status programmatically:

### Equality Comparisons

```python
result = await engine.check(github, "target")

# Compare with Status enum
if result == Status.TAKEN:
    print("Username is taken")

# Compare with numeric values
if result == 0:  # TAKEN = 0
    print("Taken")
elif result == 1:  # AVAILABLE = 1
    print("Available")
elif result == 2:  # ERROR = 2
    print("Error")

# Compare with other Results
if result == Result.taken():
    print("Status matches")
```

**Sources:** [tests/test_result.py:10-30]()

### Numeric Conversions

```python
# Convert status to number
status_code = result.to_number()
# Returns: 0 (TAKEN), 1 (AVAILABLE), or 2 (ERROR)

# Convert number back to Status
status = Result.from_number(1)
assert status == Status.AVAILABLE
```

**Sources:** [tests/test_result.py:58-79]()

### Status Interpretation Table

| Numeric Value | Status Enum | Username Scan | Email Scan |
|--------------|-------------|---------------|------------|
| 0 | `Status.TAKEN` | "Taken" | "Registered" |
| 1 | `Status.AVAILABLE` | "Available" | "Not Registered" |
| 2 | `Status.ERROR` | "Error" | "Error" |

**Sources:** [tests/test_result.py:58-70]()

---

## Error Handling and Reasons

### Reason Field

The `reason` field provides context for scan outcomes, especially errors:

```python
result = await engine.check(module, "target")

# Check if reason exists
if result.has_reason():
    reason_text = result.get_reason()
    print(f"Reason: {reason_text}")
```

**Sources:** [tests/test_result.py:33-56]()

### Reason Format Examples

Results can include various reason types:

```python
# Empty reason (successful scan)
result = Result.available()
assert result.get_reason() == ""

# String reason
result = Result.error("Connection timeout")
assert result.get_reason() == "Connection timeout"

# Exception reason (automatically formatted)
result = Result.error(Exception("Network error"))
assert result.get_reason() == "Exception: Network Error"
```

**Sources:** [tests/test_result.py:33-44]()

### Common Error Reasons

| Reason Pattern | Meaning |
|---------------|---------|
| `"[403] Request forbidden try using proxy or VPN"` | Regional block or access restriction |
| `"ConnectTimeout: Timed out"` | Network timeout |
| `"[429] Rate limit exceeded"` | Too many requests |
| `"Invalid response format"` | Unexpected API response |
| `""` (empty) | No error, successful scan |

**Sources:** [docs/USAGE.md:154-180]()

---

## Result Enrichment

The `update()` method allows modifying Result fields after creation, which is used internally by the engine to enrich results with metadata:

```python
result = Result.available()

# Initially fields are None
assert result.username is None
assert result.site_name is None

# Update fields
result.update(
    username="alice",
    site_name="Github",
    category="Dev",
    url="https://github.com"
)

# Fields now populated
assert result.username == "alice"
assert result.site_name == "Github"
```

**Module developers typically don't call `update()` directly**—the engine handles enrichment automatically by inspecting module attributes and file paths.

**Sources:** [tests/test_result.py:81-92]()

---

## Result Flow Diagram

```mermaid
graph TB
    subgraph "Module Validation"
        MODULE["validate_platform(target)"]
        FACTORY["Result.available()<br/>Result.taken()<br/>Result.error()"]
    end
    
    subgraph "Engine Processing"
        ENGINE["engine.check()"]
        ENRICH["result.update()<br/>site_name, category, url, is_email"]
    end
    
    subgraph "Consumer Code"
        CHECK_STATUS["Check status:<br/>result == Status.TAKEN"]
        TO_JSON["result.to_json()"]
        TO_CSV["result.to_csv()"]
        AS_DICT["result.as_dict()"]
        SHOW["result.show()"]
    end
    
    subgraph "Bulk Processing"
        LIST["List[Result]"]
        INTO_JSON["formatter.into_json(results)"]
        INTO_CSV["formatter.into_csv(results)"]
    end
    
    MODULE --> FACTORY
    FACTORY --> ENGINE
    ENGINE --> ENRICH
    ENRICH --> CHECK_STATUS
    ENRICH --> TO_JSON
    ENRICH --> TO_CSV
    ENRICH --> AS_DICT
    ENRICH --> SHOW
    
    ENRICH -.multiple modules.-> LIST
    LIST --> INTO_JSON
    LIST --> INTO_CSV
```

**Sources:** [docs/USAGE.md:1-238](), [user_scanner/core/formatter.py:1-29]()

---

# Page: Module Development Guide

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

# Page: Module Structure and Conventions

# Module Structure and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/test_engine.py](tests/test_engine.py)
- [user_scanner/core/__init__.py](user_scanner/core/__init__.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)

</details>



## Purpose and Scope

This page defines the structural requirements and conventions that all platform modules in user-scanner must follow. It covers file naming, function signatures, directory placement, and the discovery mechanism that enables the plugin-style architecture. This information is essential for contributors adding new platform support.

For implementation details on writing email validators, see [Writing Email Validators](#8.2). For username validator implementation, see [Writing Username Validators](#8.3). For the broader module loading system, see [Module Discovery and Loading](#3.2).

---

## File Naming and Placement Rules

All platform modules must follow strict naming and placement conventions to enable automatic discovery by the engine.

### File Naming Requirements

| Rule | Description | Examples |
|------|-------------|----------|
| **Lowercase only** | File name must be platform name in lowercase | `github.py`, `reddit.py`, `x.py` |
| **No spaces** | Use underscores or no separation | `battlenet.py`, `stack_overflow.py` |
| **No special characters** | Alphanumeric and underscores only | ❌ `linkedin-in.py` ✅ `linkedin.py` |
| **`.py` extension** | Must be a Python module file | `instagram.py` |

### Directory Placement Rules

Modules must be placed in category subdirectories under either `email_scan/` or `user_scan/` depending on their purpose:

```
user_scanner/
├── email_scan/
│   ├── dev/          # Developer platforms
│   ├── social/       # Social media platforms
│   ├── creator/      # Content creator platforms
│   ├── pipeline/     # Marketing/CRM platforms
│   ├── news/         # News platforms
│   ├── adult/        # Adult platforms
│   ├── sports/       # Sports platforms
│   └── shopping/     # E-commerce platforms
└── user_scan/
    ├── dev/          # Developer platforms
    ├── social/       # Social media platforms
    ├── creator/      # Content creator platforms
    ├── gaming/       # Gaming platforms
    └── community/    # Community platforms
```

**Sources:** [CONTRIBUTING.md:1-18](), [CONTRIBUTING.md:24]()

---

## Required Function Signature

Every module must export exactly one validator function following the naming pattern `validate_<platform_name>`.

### Function Naming Pattern

```mermaid
graph LR
    FILENAME["File: github.py"]
    FUNCNAME["Function: validate_github()"]
    PLATFORM["Platform: github"]
    
    FILENAME -->|"derives"| PLATFORM
    PLATFORM -->|"determines"| FUNCNAME
    
    FILENAME -.->|"must match"| FUNCNAME
```

**Diagram: Function name must match file name**

### Email Scan Function Signature

```python
async def validate_<platform>(email: str) -> Result:
    """
    Validate email registration status on <platform>.
    
    Args:
        email: The email address to check
        
    Returns:
        Result object with status AVAILABLE, TAKEN, or ERROR
    """
```

**Key characteristics:**
- **Async function** (`async def`)
- Single parameter: `email` (str)
- Returns `Result` object
- Located under `email_scan/` directory tree

**Example:** [user_scanner/email_scan/social/mastodon.py:109-116]()

### Username Scan Function Signature

```python
def validate_<platform>(user: str) -> Result:
    """
    Check username availability on <platform>.
    
    Args:
        user: The username to check
        
    Returns:
        Result object with status AVAILABLE, TAKEN, or ERROR
    """
```

**Key characteristics:**
- **Synchronous function** (`def`, not `async def`)
- Single parameter: `user` (str)
- Returns `Result` object
- Located under `user_scan/` directory tree

**Example:** [user_scanner/user_scan/social/mastodon.py:5-18]()

**Sources:** [CONTRIBUTING.md:13-18](), [CONTRIBUTING.md:25](), [CONTRIBUTING.md:129-139]()

---

## Module Attributes and Metadata

### Optional SITE_NAME Attribute

Modules may define a `SITE_NAME` string attribute to specify the display name for the platform. If not provided, the engine derives it from the module name.

```python
# Optional: explicit site name
SITE_NAME = "GitHub"

async def validate_github(email: str) -> Result:
    ...
```

**Metadata Enrichment Flow:**

```mermaid
graph TD
    MODULE["Module Object"]
    CHECK["engine.check()"]
    SITE_NAME_ATTR["Module has SITE_NAME?"]
    MODULE_NAME["getattr(module, '__name__')"]
    TITLE_CASE["str.title()"]
    RESULT["Result.site_name = ..."]
    
    MODULE --> CHECK
    CHECK --> SITE_NAME_ATTR
    SITE_NAME_ATTR -->|"Yes"| RESULT
    SITE_NAME_ATTR -->|"No"| MODULE_NAME
    MODULE_NAME --> TITLE_CASE
    TITLE_CASE --> RESULT
```

**Diagram: Site name resolution logic**

**Sources:** [tests/test_engine.py:138-150]()

---

## Email vs Username Module Structural Differences

The system maintains two parallel module trees with different conventions:

| Aspect | Email Modules | Username Modules |
|--------|---------------|------------------|
| **Base Path** | `user_scanner/email_scan/` | `user_scanner/user_scan/` |
| **Function Type** | `async def` | `def` (sync) |
| **Parameter Name** | `email: str` | `user: str` |
| **Common Pattern** | Multi-step CSRF flows | Status code validation |
| **HTTP Client** | `httpx.AsyncClient` | Orchestrator helpers |
| **Typical Timeout** | 7-15 seconds | 5-10 seconds |
| **Categories** | dev, social, creator, pipeline, news, adult, sports, shopping | dev, social, creator, gaming, community |

### Detection Mechanism

The engine determines scan type by inspecting the module's `__file__` path:

```mermaid
graph TD
    MODULE_FILE["module.__file__"]
    PATH_CHECK{"'email_scan' in path?"}
    IS_EMAIL_TRUE["is_email = True"]
    IS_EMAIL_FALSE["is_email = False"]
    CATEGORY_EMAIL["category = 'Email' or find_category()"]
    CATEGORY_USER["category = 'Username' or find_category()"]
    
    MODULE_FILE --> PATH_CHECK
    PATH_CHECK -->|"Yes"| IS_EMAIL_TRUE
    PATH_CHECK -->|"No"| IS_EMAIL_FALSE
    IS_EMAIL_TRUE --> CATEGORY_EMAIL
    IS_EMAIL_FALSE --> CATEGORY_USER
```

**Diagram: Path-based is_email detection in engine.check()**

**Code Implementation:** [tests/test_engine.py:99-123]()

**Sources:** [CONTRIBUTING.md:5-9](), [tests/test_engine.py:52-74](), [tests/test_engine.py:100-123]()

---

## Category Organization System

### Email Scan Categories

| Category | Path | Purpose | Example Platforms |
|----------|------|---------|-------------------|
| **dev** | `email_scan/dev/` | Developer platforms and tools | GitHub, GitLab, npm, LeetCode |
| **social** | `email_scan/social/` | Social media networks | Instagram, X (Twitter), Mastodon |
| **creator** | `email_scan/creator/` | Content creation platforms | Medium, Patreon |
| **pipeline** | `email_scan/pipeline/` | Marketing/CRM tools | HubSpot, Zoho |
| **news** | `email_scan/news/` | News and media sites | India Times |
| **adult** | `email_scan/adult/` | Adult content platforms | (various) |
| **sports** | `email_scan/sports/` | Sports platforms | (various) |
| **shopping** | `email_scan/shopping/` | E-commerce platforms | (various) |

### Username Scan Categories

| Category | Path | Purpose | Example Platforms |
|----------|------|---------|-------------------|
| **dev** | `user_scan/dev/` | Developer platforms | GitHub, GitLab, Replit |
| **social** | `user_scan/social/` | Social media networks | Twitter, Reddit, Discord, Mastodon |
| **creator** | `user_scan/creator/` | Content creator platforms | Twitch, Medium, Hashnode |
| **gaming** | `user_scan/gaming/` | Gaming platforms | Roblox, Battle.net, Chess.com |
| **community** | `user_scan/community/` | Forum and Q&A sites | Stack Overflow, Lemmy |

**Category Selection Guidelines:**
1. Choose the category that best represents the platform's primary purpose
2. If a platform spans multiple categories, choose the most prominent use case
3. Follow existing examples when ambiguous

**Sources:** [CONTRIBUTING.md:8](), [tests/test_engine.py:139-150](), [tests/test_engine.py:154-171]()

---

## Module Discovery and Loading

The engine uses dynamic introspection to discover and load modules at runtime without requiring central registration.

### Discovery Flow

```mermaid
graph TB
    CLI["CLI or Library Entry"]
    ENGINE["engine.check_category() or engine.check_all()"]
    LOAD_CATS["helpers.load_categories(is_email)"]
    SCAN_DIR["Scan email_scan/ or user_scan/"]
    GET_CATS["Dict of {category_name: path}"]
    LOAD_MODS["helpers.load_modules(category_path)"]
    IMPORT_PY["importlib.import_module()"]
    MODULE_LIST["List of module objects"]
    GET_FUNC["getattr(module, 'validate_<name>')"]
    INVOKE["await/call validate function"]
    
    CLI --> ENGINE
    ENGINE --> LOAD_CATS
    LOAD_CATS --> SCAN_DIR
    SCAN_DIR --> GET_CATS
    GET_CATS --> LOAD_MODS
    LOAD_MODS --> IMPORT_PY
    IMPORT_PY --> MODULE_LIST
    MODULE_LIST --> GET_FUNC
    GET_FUNC --> INVOKE
```

**Diagram: Module discovery and loading pipeline**

### Key Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `load_categories(is_email)` | Discover all category directories | `Dict[str, str]` mapping category name to path |
| `load_modules(category_path)` | Import all Python modules in category | `List[ModuleType]` of imported modules |
| `engine.check(module, target)` | Execute validator and enrich result | `Result` with metadata |

### Function Name Resolution

The engine derives the validator function name from the module name:

```python
# Example module: user_scanner/email_scan/dev/github.py
module_name = "github"  # Extracted from module.__name__
func_name = f"validate_{module_name}"  # "validate_github"
validator = getattr(module, func_name)  # Get function reference
```

**Error Handling:** If the expected function name is not found, `engine.check()` returns `Result.error(f"Function validate_{name} not found in module")`.

**Example:** [tests/test_engine.py:91-96]()

**Sources:** [tests/test_engine.py:52-96](), [tests/test_engine.py:154-171]()

---

## Metadata Enrichment Process

The engine automatically enriches Result objects with metadata derived from the module:

```mermaid
graph TD
    RAW_RESULT["Result from validate_<name>()"]
    SET_USERNAME["result.username = target"]
    CHECK_FILE["Check module.__file__ path"]
    SET_IS_EMAIL["result.is_email = 'email_scan' in path"]
    FIND_CAT["find_category(module.__file__)"]
    SET_CATEGORY["result.category = category_name.title()"]
    CHECK_SITE["Check module.SITE_NAME"]
    SET_SITE["result.site_name = SITE_NAME or module.__name__.title()"]
    ENRICHED["Enriched Result"]
    
    RAW_RESULT --> SET_USERNAME
    SET_USERNAME --> CHECK_FILE
    CHECK_FILE --> SET_IS_EMAIL
    SET_IS_EMAIL --> FIND_CAT
    FIND_CAT --> SET_CATEGORY
    SET_CATEGORY --> CHECK_SITE
    CHECK_SITE --> SET_SITE
    SET_SITE --> ENRICHED
```

**Diagram: Result metadata enrichment in engine.check()**

### Enriched Fields

| Field | Source | Example Value | Purpose |
|-------|--------|---------------|---------|
| `username` | Function parameter | `"test@example.com"` | The target being checked |
| `is_email` | Module file path | `True` or `False` | Determines scan type |
| `category` | Directory structure | `"Dev"`, `"Social"` | Logical grouping |
| `site_name` | `SITE_NAME` attribute or module name | `"GitHub"`, `"Mastodon"` | Display name |
| `url` | Returned by validator | `"https://github.com"` | Platform URL |

**Implementation:** [tests/test_engine.py:100-150]()

**Sources:** [tests/test_engine.py:52-61](), [tests/test_engine.py:125-150]()

---

## Minimal Module Template

### Email Scan Module Template

```python
# user_scanner/email_scan/<category>/<platform>.py
import httpx
from user_scanner.core.result import Result

SITE_NAME = "Platform Name"  # Optional

async def _check(email: str) -> Result:
    """Internal helper implementing the validation logic."""
    show_url = "https://platform.com"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Implement platform-specific logic
            response = await client.get(f"{show_url}/api/check?email={email}")
            
            # Return appropriate Result
            if response.status_code == 200:
                return Result.taken(url=show_url)
            elif response.status_code == 404:
                return Result.available(url=show_url)
            else:
                return Result.error(f"HTTP {response.status_code}", url=show_url)
                
    except Exception as e:
        return Result.error(str(e), url=show_url)

async def validate_<platform>(email: str) -> Result:
    """Public validator function called by the engine."""
    return await _check(email)
```

### Username Scan Module Template

```python
# user_scanner/user_scan/<category>/<platform>.py
from user_scanner.core.orchestrator import status_validate
from user_scanner.core.result import Result

SITE_NAME = "Platform Name"  # Optional

def validate_<platform>(user: str) -> Result:
    """Check username availability on <platform>."""
    url = f"https://platform.com/users/{user}"
    show_url = "https://platform.com"
    
    return status_validate(
        url=url,
        available=404,
        taken=200,
        show_url=show_url,
        timeout=5.0
    )
```

**Sources:** [CONTRIBUTING.md:29-119](), [CONTRIBUTING.md:157-244]()

---

## Common Patterns and Best Practices

### Pattern Naming Conventions

| Pattern | When to Use | File Structure |
|---------|-------------|----------------|
| **Internal `_check()` helper** | Email modules with complex logic | Public `validate_<name>()` calls private `_check()` |
| **Direct implementation** | Simple username validators | Single `validate_<name>()` function |
| **Orchestrator helpers** | Standard HTTP status checking | Use `status_validate()` or `generic_validate()` |

### Common Structure Elements

**Email Modules:**
- Define `show_url` for consistent URL display
- Use `httpx.AsyncClient` with explicit timeouts
- Handle CSRF tokens when needed
- Parse response bodies (JSON or HTML)
- Always pass `url=show_url` to Result constructors

**Username Modules:**
- Perform input validation (length, character restrictions)
- Use orchestrator helpers (`status_validate`, `generic_validate`)
- Define custom processor callbacks for complex logic
- Keep functions synchronous unless async is required

**Sources:** [user_scanner/email_scan/social/mastodon.py:6-61](), [user_scanner/user_scan/social/mastodon.py:5-18]()

---

## Module Checklist

Before submitting a new module, verify:

- [ ] File name is lowercase with no spaces or special characters
- [ ] File is placed in appropriate `email_scan/<category>/` or `user_scan/<category>/` directory
- [ ] Function named `validate_<platform>` exactly matches file name
- [ ] Function signature matches conventions (async for email, sync for username)
- [ ] Returns `Result` object in all code paths
- [ ] Includes docstring explaining the validation logic
- [ ] Uses sensible timeouts (5-15 seconds)
- [ ] Passes `url=show_url` to all Result constructors
- [ ] Handles common errors (timeouts, rate limits, network failures)
- [ ] Optional `SITE_NAME` attribute defined if platform name differs from file name

**Sources:** [CONTRIBUTING.md:23-28]()

---

# Page: Writing Email Validators

# Writing Email Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [user_scanner/core/__init__.py](user_scanner/core/__init__.py)
- [user_scanner/email_scan/dev/codecademy.py](user_scanner/email_scan/dev/codecademy.py)
- [user_scanner/email_scan/dev/codepen.py](user_scanner/email_scan/dev/codepen.py)
- [user_scanner/email_scan/dev/devrant.py](user_scanner/email_scan/dev/devrant.py)
- [user_scanner/email_scan/dev/github.py](user_scanner/email_scan/dev/github.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/dev/wordpress.py](user_scanner/email_scan/dev/wordpress.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/shopping/naturabuy.py](user_scanner/email_scan/shopping/naturabuy.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)

</details>



This page provides a step-by-step guide for contributors who want to add email OSINT modules to user-scanner. Email validators are asynchronous functions that check whether an email address is registered on a specific platform by probing signup pages, password reset flows, or dedicated APIs.

For username availability checking, see [Writing Username Validators](#8.3). For general module structure conventions, see [Module Structure and Conventions](#8.1).

---

## Purpose and Scope

Email validators live in the `user_scanner/email_scan/` directory tree and are automatically discovered by the module loading system. Each validator implements a platform-specific strategy to determine if an email is registered, returning standardized `Result` objects that the orchestrator aggregates and formats for output.

This guide covers:
- Required module structure and naming conventions
- Common validation patterns (CSRF flows, API calls, multi-step processes)
- Request construction and response parsing strategies
- Error handling and timeout management
- Complete working examples from the codebase

**Sources:** [CONTRIBUTING.md:1-296]()

---

## Module Structure Requirements

### File Placement and Naming

Email validators must be placed in category subdirectories under `user_scanner/email_scan/`:

```
user_scanner/email_scan/
├── dev/          # Developer platforms (GitHub, GitLab, npm, etc.)
├── social/       # Social networks (Instagram, X, Mastodon, etc.)
├── creator/      # Creator platforms (Medium, Patreon, etc.)
├── pipeline/     # Marketing/CRM (HubSpot, Zoho, etc.)
├── news/         # News sites (IndianTimes, etc.)
├── shopping/     # E-commerce platforms
└── ...
```

The filename must be the lowercase platform name with no spaces or special characters (e.g., `github.py`, `mastodon.py`, `indiatimes.py`).

**Sources:** [CONTRIBUTING.md:5-8](), [CONTRIBUTING.md:13-17]()

### Required Function Signature

Each module must export an async function following this naming pattern:

```python
async def validate_<platform>(email: str) -> Result:
    ...
```

The function must:
- Accept a single `email` parameter of type `str`
- Be asynchronous (use `async def`)
- Return a `Result` object from `user_scanner.core.result`
- Handle all exceptions internally and return appropriate error Results

**Sources:** [CONTRIBUTING.md:23-27](), [mastodon.py:59-60]()

### Internal Helper Pattern

Most validators follow a pattern of defining an internal `_check()` function that contains the validation logic, with the public `validate_<platform>()` function serving as a thin wrapper:

```python
async def _check(email: str) -> Result:
    # Implementation here
    ...

async def validate_<platform>(email: str) -> Result:
    return await _check(email)
```

This pattern keeps the public interface clean while allowing the internal function to be more complex.

**Sources:** [mastodon.py:6-60](), [github.py:6-75](), [instagram.py:6-64]()

---

## Email Validation Flow Architecture

### Validation Pattern Overview

```mermaid
graph TD
    START["validate_<platform>(email)"] --> INTERNAL["_check(email)<br/>Internal implementation"]
    
    INTERNAL --> PATTERN_CHOICE{Select Pattern}
    
    PATTERN_CHOICE --> CSRF_FLOW["CSRF Token Flow"]
    PATTERN_CHOICE --> API_CALL["Direct API Call"]
    PATTERN_CHOICE --> MULTI_STEP["Multi-Step Signup Probe"]
    
    CSRF_FLOW --> GET_PAGE["GET signup/reset page"]
    GET_PAGE --> EXTRACT_TOKEN["Extract CSRF token<br/>via regex or cookies"]
    EXTRACT_TOKEN --> POST_FORM["POST with email + token"]
    
    API_CALL --> CONSTRUCT_REQ["Construct API request<br/>headers + payload"]
    CONSTRUCT_REQ --> SEND_API["Send GET/POST to API"]
    
    MULTI_STEP --> STEP1["Step 1: GET initial page"]
    STEP1 --> STEP2["Step 2: Extract tokens/cookies"]
    STEP2 --> STEP3["Step 3: POST validation request"]
    
    POST_FORM --> PARSE_RESP["Parse Response"]
    SEND_API --> PARSE_RESP
    STEP3 --> PARSE_RESP
    
    PARSE_RESP --> CHECK_TAKEN{Response indicates<br/>email taken?}
    CHECK_TAKEN -->|Yes| RESULT_TAKEN["Result.taken(url=show_url)"]
    CHECK_TAKEN -->|No| RESULT_AVAIL["Result.available(url=show_url)"]
    CHECK_TAKEN -->|Error/Unclear| RESULT_ERROR["Result.error(msg, url=show_url)"]
    
    RESULT_TAKEN --> RETURN["Return Result"]
    RESULT_AVAIL --> RETURN
    RESULT_ERROR --> RETURN
```

**Sources:** [CONTRIBUTING.md:29-119](), [mastodon.py:6-60](), [x.py:4-42]()

---

## Common Validation Patterns

### Pattern 1: CSRF Token Extraction and Form Submission

This pattern is common for platforms that protect signup/password reset pages with CSRF tokens. The validator must:
1. GET the initial page to retrieve CSRF tokens
2. Extract the token from HTML or cookies
3. POST the form with the email and extracted token
4. Parse the response to determine registration status

**Example: Mastodon**

The Mastodon validator demonstrates the complete CSRF flow:

```mermaid
sequenceDiagram
    participant V as "validate_mastodon()"
    participant C as "httpx.AsyncClient"
    participant M as "mastodon.social"
    
    V->>C: GET /auth/sign_up
    C->>M: Request signup page
    M-->>C: HTML with csrf-token
    C-->>V: Response (status 200/302)
    
    V->>V: Extract token via regex:<br/>name="csrf-token" content="([^"]+)"
    
    V->>C: POST /auth with payload:<br/>{authenticity_token, email, password, etc}
    C->>M: Submit probe form
    M-->>C: Response with result
    C-->>V: HTML response
    
    alt "has already been taken" in text
        V->>V: Return Result.taken()
    else "registration attempt has been blocked"
        V->>V: Return Result.error("IP flagged")
    else Status 200/302 and no "taken"
        V->>V: Return Result.available()
    else Status 429
        V->>V: Return Result.error("Rate limited")
    end
```

**Sources:** [mastodon.py:6-60](), [CONTRIBUTING.md:29-119]()

**Key Implementation Details:**

[mastodon.py:6-60]() demonstrates:
- Setting up headers with user-agent, referer, and origin [mastodon.py:11-16]()
- Creating an `httpx.AsyncClient` with HTTP/2 and redirect following [mastodon.py:18]()
- Using regex to extract CSRF tokens: `re.search(r'name="csrf-token" content="([^"]+)"', html)` [mastodon.py:24-27]()
- Constructing a payload with dummy username/password and the target email [mastodon.py:31-39]()
- Checking for specific error strings in the response [mastodon.py:45-52]()

Similar patterns appear in:
- [instagram.py:6-64]() - extracts `csrftoken` from cookies or response text [instagram.py:14-19]()
- [github.py:6-75]() - uses `data-csrf="true" value="([^"]+)"` pattern [github.py:32-37]()
- [codecademy.py:6-50]() - extracts CSRF and sends to validation endpoint [codecademy.py:21-34]()
- [codepen.py:6-55]() - finds CSRF for duplicate check API [codepen.py:22-38]()

### Pattern 2: Direct API Calls

Simpler platforms expose dedicated APIs for checking email availability. These require minimal setup and parse JSON responses.

**Example: X (Twitter)**

[x.py:4-42]() shows a straightforward API call:

```mermaid
graph LR
    START["validate_x(email)"] --> PREPARE["Prepare request<br/>URL: api.x.com/i/users/email_available.json<br/>Params: {email: email}"]
    PREPARE --> SEND["AsyncClient.get(url, params, headers)"]
    SEND --> PARSE["Parse JSON response"]
    PARSE --> CHECK_TAKEN{data.get('taken')}
    CHECK_TAKEN -->|True| TAKEN["Result.taken()"]
    CHECK_TAKEN -->|False| AVAIL["Result.available()"]
    CHECK_TAKEN -->|429 status| RATE["Result.error('Rate limited')"]
```

**Sources:** [x.py:4-42]()

The implementation is minimal [x.py:4-42]():
- Single GET request to the API endpoint [x.py:22]()
- Headers include mobile user-agent and Twitter-specific headers [x.py:8-18]()
- JSON response has a boolean `taken` field [x.py:27-35]()

Similar simple API patterns:
- [wordpress.py:5-53]() - REST API with nested status codes [wordpress.py:28-44]()
- [devrant.py:5-50]() - POST to `/api/users` and check error field [devrant.py:30-41]()

### Pattern 3: GraphQL APIs

Some platforms use GraphQL for validation requests.

**Example: LeetCode**

[leetcode.py:5-55]() demonstrates GraphQL mutation usage:

```mermaid
graph TD
    START["validate_leetcode(email)"] --> BUILD_PAYLOAD["Build GraphQL payload:<br/>mutation AuthRequestPasswordResetByEmail"]
    BUILD_PAYLOAD --> SET_HEADERS["Set headers:<br/>x-csrftoken (static value)<br/>Cookie: csrftoken=..."]
    SET_HEADERS --> POST["POST /graphql/<br/>with JSON payload"]
    POST --> PARSE_NESTED["Parse nested response:<br/>data.authRequestPasswordResetByEmail"]
    PARSE_NESTED --> CHECK_OK{ok field}
    CHECK_OK -->|true| TAKEN["Result.taken()"]
    CHECK_OK -->|false + 'Email does not exist'| AVAIL["Result.available()"]
    CHECK_OK -->|other| ERROR["Result.error(error_msg)"]
```

**Sources:** [leetcode.py:5-55]()

LeetCode's implementation shows [leetcode.py:5-55]():
- GraphQL mutation structure with query string and variables [leetcode.py:13-23]()
- Hardcoded CSRF token (unusual but functional) [leetcode.py:10]()
- Nested response structure requiring careful parsing [leetcode.ly:39-49]()

### Pattern 4: Multi-Step Flows with Token Chaining

Complex platforms may require multiple sequential requests.

**Example: GitHub**

[github.py:6-75]() implements a two-step process:

1. **Step 1:** GET `/signup` to extract authenticity token [github.py:29-37]()
2. **Step 2:** POST `/email_validity_checks` with token and email [github.py:39-68]()

```mermaid
sequenceDiagram
    participant V as "validate_github()"
    participant C as "httpx.AsyncClient"
    participant G as "github.com"
    
    Note over V: Step 1: Get CSRF token
    V->>C: GET /signup
    C->>G: Request with referer
    G-->>C: HTML with data-csrf attribute
    C-->>V: Response text
    V->>V: Extract: data-csrf="true" value="([^"]+)"
    
    Note over V: Step 2: Validate email
    V->>C: POST /email_validity_checks<br/>{authenticity_token, value: email}
    C->>G: Submit validation request
    G-->>C: Response body
    C-->>V: Text response
    
    alt "already associated with an account"
        V->>V: Result.taken()
    else "Email is available"
        V->>V: Result.available()
    else Unexpected status
        V->>V: Result.error()
    end
```

**Sources:** [github.py:6-75]()

---

## HTTP Client Configuration

### AsyncClient Setup

All email validators use `httpx.AsyncClient` for asynchronous HTTP requests. Common configurations:

```python
async with httpx.AsyncClient(
    http2=True,              # Enable HTTP/2
    headers=headers,         # Custom headers dict
    follow_redirects=True,   # Auto-follow 3xx redirects
    timeout=10.0            # Total timeout in seconds
) as client:
    # Make requests
```

**Sources:** [mastodon.py:18](), [github.py:8](), [instagram.py:11]()

### Header Construction

Headers typically include:

| Header | Purpose | Example Value |
|--------|---------|---------------|
| `User-Agent` | Browser identification | `"Mozilla/5.0 (X11; Linux x86_64)..."` |
| `Referer` | Previous page (for CSRF) | `"https://platform.com/signup"` |
| `Origin` | Request origin domain | `"https://platform.com"` |
| `Accept` | Expected response type | `"application/json"` or `"text/html"` |
| `Content-Type` | Request body format | `"application/json"` or `"application/x-www-form-urlencoded"` |
| `X-CSRF-Token` | CSRF protection | Extracted token value |

**Sources:** [mastodon.py:11-16](), [instagram.py:24-33](), [leetcode.py:25-32]()

### Timeout Management

Different timeout strategies:

- **Short timeouts (5s):** For fast APIs [wordpress.py:27](), [indiatimes.py:26]()
- **Medium timeouts (7-10s):** For CSRF flows [instagram.py:11](), [leetcode.py:35]()
- **Long timeouts (15s):** For slow multi-step processes [mastodon.py:20]()

**Sources:** [CONTRIBUTING.md:26]()

---

## Response Parsing Strategies

### JSON Response Parsing

For API endpoints returning JSON:

```python
data = response.json()
status_value = data.get("status")  # or data["key"]

if status_value == "ok":
    return Result.taken(url=show_url)
elif status_value == "fail":
    return Result.available(url=show_url)
```

**Examples:**
- [x.py:27-35]() - Boolean `taken` field
- [wordpress.py:33-44]() - Nested `code` and `body.error` fields
- [indiatimes.py:30-42]() - `data.status` enum values (`VERIFIED_EMAIL`, `UNREGISTERED_EMAIL`)
- [naturabuy.py:32-39]() - Boolean `free` field

**Sources:** [x.py:27-35](), [wordpress.py:33-44](), [indiatimes.py:30-42]()

### HTML/Text Parsing

For HTML responses, search for specific strings:

```python
response_text = response.text

if "has already been taken" in response_text:
    return Result.taken(url=show_url)
elif "Email is available" in response_text:
    return Result.available(url=show_url)
```

**Examples:**
- [mastodon.py:45-52]() - Checks for "has already been taken" and "registration attempt has been blocked"
- [github.py:63-68]() - Searches for "already associated with an account" and "Email is available"
- [codecademy.py:36-41]() - Looks for "has already been taken" with status 400

**Sources:** [mastodon.py:45-52](), [github.py:63-68](), [codecademy.py:36-41]()

### Status Code Interpretation

Some platforms rely on HTTP status codes:

```python
if response.status_code == 200:
    return Result.available(url=show_url)
elif response.status_code == 400:
    return Result.taken(url=show_url)
elif response.status_code == 429:
    return Result.error("Rate limited", url=show_url)
```

**Sources:** [instagram.py:41-55]()

---

## Error Handling Patterns

### Exception Handling Structure

All validators must catch exceptions and return `Result.error()` instead of raising:

```python
try:
    async with httpx.AsyncClient(...) as client:
        # Make requests
        response = await client.get(url)
        # Parse and return result
        
except httpx.TimeoutException:
    return Result.error("Connection timed out", url=show_url)
except httpx.ConnectTimeout:
    return Result.error("Connection timed out! maybe region blocks", url=show_url)
except httpx.ReadTimeout:
    return Result.error("Server took too long to respond", url=show_url)
except Exception as e:
    return Result.error(str(e), url=show_url)
```

**Sources:** [indiatimes.py:44-49](), [mastodon.py:55-56](), [instagram.py:57-60]()

### Common Error Conditions

| Error Type | Detection | Return Value |
|------------|-----------|--------------|
| Rate limiting | Status 429 or specific message | `Result.error("Rate limited; try using '-d' flag")` |
| IP blocking | "blocked" or "flagged" in response | `Result.error("Your IP has been flagged")` |
| CSRF token missing | Regex match fails | `Result.error("Could not find CSRF token")` |
| Network timeout | `httpx.TimeoutException` | `Result.error("Connection timed out")` |
| Unexpected response | Unrecognized status/body | `Result.error("Unexpected response")` |

**Sources:** [mastodon.py:47-52](), [instagram.py:15-22](), [codecademy.py:24]()

### Always Include URL Parameter

All `Result` methods support an optional `url` parameter that should always be set to the display URL:

```python
show_url = "https://platform.com"  # Define once at top

return Result.taken(url=show_url)
return Result.available(url=show_url)
return Result.error("message", url=show_url)
```

This ensures consistent output display and error reporting.

**Sources:** [mastodon.py:7](), [github.py:7](), [instagram.py:7]()

---

## Complete Implementation Example

### Full Walkthrough: Instagram Validator

[instagram.py:1-64]() provides a complete example demonstrating CSRF extraction, API calls, and JSON parsing:

**Module Structure:**

```
user_scanner/email_scan/social/instagram.py
```

**Step-by-step breakdown:**

1. **Define the internal check function** [instagram.py:6]()
   - Sets `show_url` for display [instagram.py:7]()
   - Configures user-agent [instagram.py:8]()

2. **Create AsyncClient and get initial page** [instagram.py:11-12]()
   - Accesses password reset page to trigger cookie/token generation
   - Enables HTTP/2 and sets timeout to 7 seconds

3. **Extract CSRF token (dual strategy)** [instagram.py:14-22]()
   - First, try to get from `csrftoken` cookie [instagram.py:14]()
   - If not found, search HTML with regex [instagram.py:16-19]()
   - Return error if token extraction fails [instagram.py:21-22]()

4. **Construct API request headers** [instagram.py:24-33]()
   - Include extracted CSRF token as `x-csrftoken` header
   - Add Instagram-specific headers (`x-ig-app-id`, `x-asbd-id`)
   - Set proper referer and origin

5. **Submit validation request** [instagram.py:35-39]()
   - POST to `/api/v1/web/accounts/account_recovery_send_ajax/`
   - Send email as `email_or_username` form field

6. **Parse JSON response** [instagram.py:41-50]()
   - Extract `status` field from response
   - `"ok"` means email is registered → `Result.taken()`
   - `"fail"` means email not found → `Result.available()`

7. **Handle errors** [instagram.py:52-60]()
   - Check for rate limiting (429)
   - Catch timeout exceptions
   - Catch all other exceptions

8. **Export public interface** [instagram.py:63-64]()
   - Simple wrapper calling internal `_check()`

**Sources:** [instagram.py:1-64]()

---

## Token Extraction Techniques

### Regex Patterns for CSRF Tokens

Different platforms embed tokens differently:

| Platform | Pattern | Location |
|----------|---------|----------|
| Mastodon | `name="csrf-token" content="([^"]+)"` | HTML meta tag |
| GitHub | `data-csrf="true"\s+value="([^"]+)"` | HTML input attribute |
| Codecademy | `name="csrf-token" content="([^"]+)"` | HTML meta tag |
| CodePen | `name="csrf-token" content="([^"]+)"` | HTML meta tag |

**Sources:** [mastodon.py:24-27](), [github.py:32-37](), [codecademy.py:21-26](), [codepen.py:22-27]()

### Cookie-Based Token Extraction

Some platforms set tokens in cookies:

```python
csrf = client.cookies.get("csrftoken")
```

Instagram uses this approach as primary method [instagram.py:14]().

**Sources:** [instagram.py:14]()

### Hardcoded Tokens (Rare)

LeetCode accepts a static CSRF token [leetcode.py:10]():

```python
static_csrf = "bMwA82bLs7IrhigK19Bu6uDj4DhZnVnE"
```

This is unusual but demonstrates that platforms vary widely in their security implementations.

**Sources:** [leetcode.py:10]()

---

## Payload Construction

### Form-Encoded Payloads

Most CSRF flows use form-encoded data:

```python
payload = {
    "authenticity_token": csrf_token,
    "user[email]": email,
    "user[password]": "dummy_password",
    "user[agreement]": "1"
}

response = await client.post(url, data=payload, headers=headers)
```

**Sources:** [mastodon.py:31-41](), [github.py:40-60]()

### JSON Payloads

API endpoints typically expect JSON:

```python
payload = {"email": email}

response = await client.post(
    url,
    json=payload,  # Automatically sets Content-Type
    headers=headers
)
```

**Sources:** [codecademy.py:28-34](), [indiatimes.py:26-27]()

### Multipart Form Data

Some platforms require file-like multipart encoding:

```python
files = {
    'jsref': (None, 'email'),
    'jsvalue': (None, email),
    'registerMode': (None, 'full')
}

response = await client.post(url, headers=headers, files=files)
```

**Sources:** [naturabuy.py:15-27]()

---

## Result Object Usage

### Creating Result Objects

The `Result` class from `user_scanner.core.result` provides three factory methods:

```python
from user_scanner.core.result import Result

# Email is registered on platform
Result.taken(url=show_url)

# Email is not registered
Result.available(url=show_url)

# Error occurred during check
Result.error("Rate limited", url=show_url)
Result.error(str(exception), url=show_url)
```

All methods accept an optional `url` parameter that should be set to the platform's display URL for consistent output formatting.

**Sources:** [mastodon.py:46-52](), [x.py:31-35](), [github.py:64-68]()

### Error Messages

Error messages should be:
- **Concise:** Short, diagnostic strings
- **Actionable:** Suggest solutions when possible (e.g., "try using '-d' flag")
- **Specific:** Indicate the failure reason (e.g., "Could not find CSRF token")

Good examples from the codebase:
- `"Rate limited; try using the '-d' flag"` [mastodon.py:52]()
- `"Your IP has been flagged by Mastodon"` [mastodon.py:48]()
- `"Could not find CSRF token"` [codecademy.py:24]()
- `"Connection timed out! maybe region blocks"` [indiatimes.py:45]()

**Sources:** [mastodon.py:47-54](), [codecademy.py:24](), [indiatimes.py:45]()

---

## Testing Your Validator

### Manual Testing

Each validator can be tested independently:

```python
# At end of module file
if __name__ == "__main__":
    import asyncio
    
    async def test():
        email = input("Email to test: ").strip()
        result = await validate_platform(email)
        
        if result.is_taken():
            print(f"Taken! {result.url}")
        elif result.is_available():
            print(f"Available! {result.url}")
        else:
            print(f"Error: {result.get_reason()}")
    
    asyncio.run(test())
```

### Integration Testing

Once the module is placed in the correct category directory, it will be automatically discovered and available through the CLI:

```bash
# Test single email
user-scanner -e test@example.com -m platform

# Test with category
user-scanner -e test@example.com -c social

# Test with full scan
user-scanner -e test@example.com
```

**Sources:** [CONTRIBUTING.md:23-27]()

---

## Best Practices Checklist

Before submitting a new email validator:

- [ ] File is placed in `user_scanner/email_scan/<category>/platform.py`
- [ ] Function is named `async def validate_<platform>(email: str) -> Result`
- [ ] Uses `httpx.AsyncClient` with reasonable timeout (5-15s)
- [ ] Sets `http2=True` for modern platforms
- [ ] Includes realistic user-agent and other headers
- [ ] Defines `show_url` variable for display URL
- [ ] All `Result` objects include `url=show_url` parameter
- [ ] Handles common errors (timeouts, rate limits, missing tokens)
- [ ] Returns `Result.error()` instead of raising exceptions
- [ ] Response parsing checks for expected fields/strings
- [ ] Rate limit errors suggest using `-d` flag
- [ ] Code includes brief docstring explaining any special requirements

**Sources:** [CONTRIBUTING.md:23-27]()

---

## Reference: Email Validation Patterns by Platform

### Pattern Distribution

```mermaid
graph TB
    EMAIL_VALIDATORS["Email Validators<br/>(email_scan/*/*)"]
    
    EMAIL_VALIDATORS --> CSRF_PATTERN["CSRF Token Pattern"]
    EMAIL_VALIDATORS --> API_PATTERN["Direct API Pattern"]
    EMAIL_VALIDATORS --> MULTI_PATTERN["Multi-Step Pattern"]
    
    CSRF_PATTERN --> MASTODON["mastodon.py<br/>social/"]
    CSRF_PATTERN --> INSTAGRAM["instagram.py<br/>social/"]
    CSRF_PATTERN --> CODECADEMY["codecademy.py<br/>dev/"]
    CSRF_PATTERN --> CODEPEN["codepen.py<br/>dev/"]
    
    API_PATTERN --> X["x.py<br/>social/"]
    API_PATTERN --> WORDPRESS["wordpress.py<br/>dev/"]
    API_PATTERN --> DEVRANT["devrant.py<br/>dev/"]
    API_PATTERN --> NATURABUY["naturabuy.py<br/>shopping/"]
    
    MULTI_PATTERN --> GITHUB["github.py<br/>dev/"]
    MULTI_PATTERN --> LEETCODE["leetcode.py<br/>dev/ (GraphQL)"]
    MULTI_PATTERN --> INDIATIMES["indiatimes.py<br/>news/"]
```

**Sources:** [mastodon.py:1-61](), [instagram.py:1-64](), [x.py:1-42](), [github.py:1-75](), [leetcode.py:1-55]()

---

## Summary

Email validators in user-scanner follow a consistent async pattern with platform-specific implementations. The key requirements are:

1. **Async function signature:** `async def validate_<platform>(email: str) -> Result`
2. **HTTP client usage:** `httpx.AsyncClient` with appropriate configuration
3. **Result objects:** Always return `Result.taken()`, `Result.available()`, or `Result.error()`
4. **Error handling:** Catch all exceptions and return error Results
5. **URL parameter:** Include `url=show_url` in all Result calls

Choose the appropriate validation pattern based on the platform's authentication requirements:
- Simple APIs → Direct GET/POST with JSON parsing
- CSRF-protected forms → Multi-step token extraction
- Complex flows → Sequential requests with token chaining

For more information on testing and contribution workflow, see [Testing and Validation](#8.4).

**Sources:** [CONTRIBUTING.md:21-119](), [mastodon.py:1-61](), [github.py:1-75]()

---

# Page: Writing Username Validators

# Writing Username Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [user_scanner/core/__init__.py](user_scanner/core/__init__.py)
- [user_scanner/user_scan/community/lemmy.py](user_scanner/user_scan/community/lemmy.py)
- [user_scanner/user_scan/creator/gumroad.py](user_scanner/user_scan/creator/gumroad.py)
- [user_scanner/user_scan/creator/twitch.py](user_scanner/user_scan/creator/twitch.py)
- [user_scanner/user_scan/gaming/battlenet.py](user_scanner/user_scan/gaming/battlenet.py)
- [user_scanner/user_scan/gaming/roblox.py](user_scanner/user_scan/gaming/roblox.py)

</details>



This page provides a comprehensive guide for implementing username availability validators in the `user_scanner/user_scan/` directory structure. Username validators check whether a username is available for registration on a platform, returning `Result.available()`, `Result.taken()`, or `Result.error()` states.

For information about writing email validators (which use async patterns and CSRF flows), see [Writing Email Validators](#8.2). For general module conventions and the `Result` object contract, see [Module Structure and Conventions](#8.1).

---

## Purpose and Scope

Username validators are synchronous functions that determine if a username is available on a specific platform. Unlike email validators that probe registration flows, username validators typically query public profile endpoints or APIs. This document covers:

- Choosing between `status_validate` and `generic_validate` patterns
- Implementing input validation (regex, length checks)
- Writing custom processor callbacks
- Handling API-based validation
- Error handling strategies

All username validators must:
1. Export a function named `validate_<platform>(user: str) -> Result`
2. Be placed in `user_scanner/user_scan/<category>/<platform>.py`
3. Return a `Result` object from `user_scanner.core.result`
4. Be synchronous (not async)

---

## Validator Architecture

### Orchestrator Helper Pattern

Username validators leverage two orchestrator helper functions to maintain consistency and reduce code duplication. Both are imported from `user_scanner.core.orchestrator`:

| Helper Function | Use Case | Decision Logic |
|----------------|----------|----------------|
| `status_validate` | Availability determined by HTTP status codes | 404 = available, 200 = taken |
| `generic_validate` | Custom response inspection required | Callback processes response body |

**Diagram: Validator Pattern Decision Flow**

```mermaid
flowchart TD
    START["validate_<platform>(user: str)"]
    INPUT_VAL["Input Validation<br/>(length, regex, format)"]
    DECISION{"Can availability be<br/>determined from<br/>HTTP status alone?"}
    
    STATUS_PATH["Use status_validate()<br/>Simple status code mapping"]
    GENERIC_PATH["Use generic_validate()<br/>Custom processor callback"]
    
    STATUS_CALL["status_validate(url, 404, 200)"]
    GENERIC_CALL["generic_validate(url, process)"]
    
    PROCESS_FUNC["def process(response)<br/>Parse JSON/HTML<br/>Return Result"]
    
    RESULT["Return Result<br/>(available/taken/error)"]
    
    START --> INPUT_VAL
    INPUT_VAL --> DECISION
    DECISION -->|"Yes: 404/200 status"| STATUS_PATH
    DECISION -->|"No: need body parsing"| GENERIC_PATH
    
    STATUS_PATH --> STATUS_CALL
    GENERIC_PATH --> GENERIC_CALL
    GENERIC_CALL --> PROCESS_FUNC
    
    STATUS_CALL --> RESULT
    PROCESS_FUNC --> RESULT
```

**Sources:** [CONTRIBUTING.md:127-141](), [CONTRIBUTING.md:220-224](), [CONTRIBUTING.md:148-156]()

---

## Input Validation Patterns

Before making HTTP requests, validators should verify the username meets platform-specific rules. This prevents unnecessary network calls and provides clear error messages.

### Common Validation Patterns

```mermaid
graph TB
    subgraph "Input Validation Flow"
        INPUT["User Input: username string"]
        
        LENGTH_CHECK["Length Validation<br/>min/max character count"]
        REGEX_CHECK["Pattern Validation<br/>allowed characters"]
        FORMAT_CHECK["Format Validation<br/>special rules (e.g., no trailing hyphen)"]
        
        ERROR_RESULT["Result.error('descriptive message')"]
        PROCEED["Proceed to HTTP validation"]
    end
    
    INPUT --> LENGTH_CHECK
    LENGTH_CHECK -->|"Invalid"| ERROR_RESULT
    LENGTH_CHECK -->|"Valid"| REGEX_CHECK
    REGEX_CHECK -->|"Invalid"| ERROR_RESULT
    REGEX_CHECK -->|"Valid"| FORMAT_CHECK
    FORMAT_CHECK -->|"Invalid"| ERROR_RESULT
    FORMAT_CHECK -->|"Valid"| PROCEED
```

### Example: Lemmy Length and Character Validation

[user_scanner/user_scan/community/lemmy.py:9-14]() demonstrates standard validation:

```python
if not (3 <= len(user) <= 20):
    return Result.error("Length must be 3-20 characters")

if not re.match(r'^[a-zA-Z0-9_]+$', user):
    return Result.error("Only letters, numbers, and underscores allowed")
```

### Example: Battle.net Complex Rules

[user_scanner/user_scan/gaming/battlenet.py:22-29]() shows validation for BattleTags:

```python
username = user.split("#")[0]  # Strip discriminator

if not (3 <= len(username) <= 12):
    return Result.error("Length must be 3-12 characters")

if not re.match(r"^[a-zA-Z][a-zA-Z0-9]*$", username):
    return Result.error("Must start with letter, only letters and numbers allowed")
```

**Sources:** [user_scanner/user_scan/community/lemmy.py:9-14](), [user_scanner/user_scan/gaming/battlenet.py:22-29](), [user_scanner/user_scan/creator/gumroad.py:5-6]()

---

## Using `status_validate`

The `status_validate` helper is appropriate when platforms return distinct HTTP status codes for available vs. taken usernames (typically 404 vs 200).

**Diagram: status_validate Flow**

```mermaid
sequenceDiagram
    participant Validator as "validate_platform()"
    participant Helper as "status_validate()"
    participant HTTP as "httpx Request"
    participant Platform as "Platform Server"
    
    Validator->>Helper: status_validate(url, 404, 200, show_url, headers)
    Helper->>HTTP: GET url with headers
    HTTP->>Platform: HTTP Request
    Platform-->>HTTP: Status 404/200/other
    HTTP-->>Helper: response.status_code
    
    alt Status matches available_status (404)
        Helper-->>Validator: Result.available()
    else Status matches taken_status (200)
        Helper-->>Validator: Result.taken()
    else Unexpected status
        Helper-->>Validator: Result.error("message")
    end
```

### Function Signature

The `status_validate` function signature from [user_scanner/core/orchestrator.py]():

```python
status_validate(
    url: str,                          # Target URL with username
    available_status: int | list,      # Status code(s) indicating available
    taken_status: int | list,          # Status code(s) indicating taken
    show_url: str = None,              # Display URL for results
    headers: dict = None,              # Custom HTTP headers
    timeout: float = 5.0,              # Request timeout
    follow_redirects: bool = False     # Follow HTTP redirects
) -> Result
```

### Step-by-Step Implementation

**Step 1: Define URL and display URL**

```python
url = f"https://platform.com/~{user}"
show_url = "https://platform.com"
```

**Step 2: (Optional) Set custom headers**

```python
headers = {
    'User-Agent': "Mozilla/5.0 (Linux; Android 10; K) ...",
    'Accept': "text/html,application/xhtml+xml,application/xml;q=0.9",
}
```

**Step 3: Call `status_validate`**

```python
return status_validate(url, 404, 200, show_url=show_url, headers=headers, follow_redirects=True)
```

### Complete Example: Lemmy

[user_scanner/user_scan/community/lemmy.py:6-19]() shows a complete implementation:

```python
def validate_lemmy(user: str) -> Result:
    """Check username availability on Lemmy (lemmy.world instance)"""
    
    # Input validation
    if not (3 <= len(user) <= 20):
        return Result.error("Length must be 3-20 characters")
    
    if not re.match(r'^[a-zA-Z0-9_]+$', user):
        return Result.error("Only letters, numbers, and underscores allowed")
    
    # API endpoint returns 400/404 for not found, 200 for found
    url = f"https://lemmy.world/api/v3/user?username={user}"
    show_url = "https://lemmy.world"
    
    return status_validate(url, [400, 404], 200, show_url=show_url, timeout=5.0)
```

**Note:** Multiple status codes can be passed as lists for both `available_status` and `taken_status` parameters.

**Sources:** [CONTRIBUTING.md:220-244](), [user_scanner/user_scan/community/lemmy.py:6-19](), [user_scanner/user_scan/creator/gumroad.py:4-10]()

---

## Using `generic_validate`

The `generic_validate` helper is required when availability cannot be determined from status codes alone. It accepts a callback function (processor) that inspects the HTTP response and returns a `Result`.

**Diagram: generic_validate with Processor Callback**

```mermaid
sequenceDiagram
    participant Validator as "validate_platform()"
    participant Helper as "generic_validate()"
    participant Processor as "process(response)"
    participant HTTP as "httpx.Client"
    
    Validator->>Validator: Define process() callback
    Validator->>Helper: generic_validate(url, process, headers, show_url)
    Helper->>HTTP: Request with headers/timeout
    HTTP-->>Helper: response object
    Helper->>Processor: process(response)
    
    alt JSON API Response
        Processor->>Processor: response.json()
        Processor->>Processor: Parse data fields
    else HTML Response
        Processor->>Processor: Search response.text
        Processor->>Processor: Regex matching
    else Status Code Check
        Processor->>Processor: response.status_code
    end
    
    Processor-->>Helper: Result (available/taken/error)
    Helper-->>Validator: Result with url attached
```

### Function Signature

The `generic_validate` function signature from [user_scanner/core/orchestrator.py]():

```python
generic_validate(
    url: str,                               # Target URL
    processor: Callable[[Response], Result], # Callback function
    headers: dict = None,                   # Custom headers
    show_url: str = None,                   # Display URL
    timeout: float = 5.0,                   # Request timeout
    follow_redirects: bool = False,         # Follow redirects
    method: str = 'GET',                    # HTTP method
    content: str = None                     # Request body (for POST)
) -> Result
```

### Step-by-Step Implementation

**Step 1: Define the processor callback**

The processor receives an `httpx.Response` object and must return a `Result`:

```python
def process(response):
    # Inspect response and return Result
    if response.status_code == 200:
        return Result.available()
    elif response.status_code == 422:
        return Result.taken()
    else:
        return Result.error(f"Unexpected status: {response.status_code}")
```

**Step 2: Call `generic_validate` with the processor**

```python
return generic_validate(url, process, headers=headers, show_url=show_url)
```

### Example: Battle.net JSON API Processing

[user_scanner/user_scan/gaming/battlenet.py:40-59]() demonstrates JSON response parsing:

```python
def process(response):
    if response.status_code != 200:
        return Result.error(f"Unexpected status: {response.status_code}")
    
    try:
        data = response.json()
        
        if isinstance(data, list) and len(data) == 0:
            return Result.available("Battle.net allows duplicate usernames...")
        elif isinstance(data, list) and len(data) > 0:
            end = "es" if len(data) > 1 else ""
            return Result.taken(f"{len(data)} match{end}")
        else:
            return Result.error("Unexpected response format")
    except Exception:
        return Result.error("Failed to parse response")

return generic_validate(
    url, process, show_url=show_url, headers=headers, timeout=15.0, follow_redirects=True
)
```

### Example: Twitch GraphQL API with POST

[user_scanner/user_scan/creator/twitch.py:45-69]() shows POST requests with JSON payloads:

```python
def process(response: httpx.Response) -> Result:
    if response.status_code != 200:
        return Result.error(f"Unexpected status code: {response.status_code}")
    
    try:
        data = response.json()
    except json.JSONDecodeError as e:
        return Result.error(f"Failed to decode JSON response: {e}")
    
    user_data = data[0].get('data', {}).get('user', {})
    typename = user_data.get('__typename')
    
    if typename == "User":
        return Result.taken()
    elif typename == "UserDoesNotExist":
        return Result.available()
    else:
        return Result.error("Unexpected GraphQL response structure or type.")

return generic_validate(
    url, process, show_url=show_url, headers=headers,
    method='POST',
    content=json.dumps(payload),
    follow_redirects=False
)
```

**Sources:** [CONTRIBUTING.md:148-217](), [user_scanner/user_scan/gaming/battlenet.py:40-59](), [user_scanner/user_scan/creator/twitch.py:45-69]()

---

## Advanced Patterns

### Fallback Strategy: API with Status Validate Backup

Some platforms rate-limit their APIs but have fallback endpoints. [user_scanner/user_scan/gaming/roblox.py:5-42]() demonstrates this pattern:

```python
def validate_roblox(user: str) -> Result:
    # Primary method: API with detailed error handling
    url = f"https://users.roblox.com/v1/users/search?keyword={user}&limit=10"
    show_url = "https://roblox.com"
    
    def process(response):
        search_results = response.json()
        
        if response.status_code == 429:
            return Result.error("Too many requests")
        
        if response.status_code == 400:
            error = search_results["errors"][0]
            if error["code"] == 6:
                return Result.error("Username is too short")
            if error["code"] == 5:
                return Result.error("Username was filtered")
            return Result.error("Invalid username")
        
        for entry in search_results["data"]:
            if entry["name"].lower() == user.lower():
                return Result.taken()
        return Result.available()
    
    result = generic_validate(url, process, show_url=show_url, follow_redirects=True)
    
    # Fallback if rate limited
    if result.get_reason() != "Too many requests":
        return result
    
    # Secondary method: Simple status check
    url = f"https://www.roblox.com/user.aspx?username={user}"
    return status_validate(url, 404, [200, 302], show_url=show_url, follow_redirects=True)
```

### Handling Multiple Status Codes

Both helpers accept lists for status parameters. Example from [user_scanner/user_scan/community/lemmy.py:19]():

```python
# Multiple status codes indicate "not found"
return status_validate(url, [400, 404], 200, show_url=show_url, timeout=5.0)
```

**Sources:** [user_scanner/user_scan/gaming/roblox.py:5-42](), [user_scanner/user_scan/community/lemmy.py:19]()

---

## Complete Module Structure

**Diagram: Username Validator Component Mapping**

```mermaid
graph TB
    subgraph "File: user_scan/category/platform.py"
        IMPORTS["Imports<br/>from orchestrator import status_validate, generic_validate<br/>from result import Result<br/>import re (for validation)"]
        
        VALIDATE_FUNC["validate_<platform>(user: str) -> Result<br/>(public API, must be exported)"]
        
        INPUT_VAL["Input Validation Block<br/>length checks, regex patterns<br/>return Result.error() if invalid"]
        
        URL_SETUP["URL Construction<br/>url = f'https://...'<br/>show_url = 'https://...'<br/>headers = {...}"]
        
        PATTERN_CHOICE{"Pattern Choice"}
        
        STATUS_PATH["status_validate(url, 404, 200, ...)"]
        
        GENERIC_PATH["def process(response):<br/>    parse and return Result"]
        GENERIC_CALL["generic_validate(url, process, ...)"]
        
        RETURN["return Result"]
        
        MAIN_GUARD["if __name__ == '__main__':<br/>    CLI test harness"]
    end
    
    IMPORTS --> VALIDATE_FUNC
    VALIDATE_FUNC --> INPUT_VAL
    INPUT_VAL --> URL_SETUP
    URL_SETUP --> PATTERN_CHOICE
    
    PATTERN_CHOICE -->|"Simple status"| STATUS_PATH
    PATTERN_CHOICE -->|"Custom logic"| GENERIC_PATH
    
    STATUS_PATH --> RETURN
    GENERIC_PATH --> GENERIC_CALL
    GENERIC_CALL --> RETURN
    
    RETURN -.-> MAIN_GUARD
```

### Minimal Template: Status Validate Pattern

```python
import re
from user_scanner.core.orchestrator import status_validate
from user_scanner.core.result import Result

def validate_<platform>(user: str) -> Result:
    """Check username availability on <Platform>"""
    
    # Input validation
    if not (min_len <= len(user) <= max_len):
        return Result.error("Length must be X-Y characters")
    
    if not re.match(r'<pattern>', user):
        return Result.error("Only <allowed chars> allowed")
    
    # URL construction
    url = f"https://<platform>.com/user/{user}"
    show_url = "https://<platform>.com"
    
    # Optional headers
    headers = {
        'User-Agent': "Mozilla/5.0 ...",
    }
    
    return status_validate(url, 404, 200, show_url=show_url, headers=headers)

if __name__ == "__main__":
    user = input("Username?: ").strip()
    result = validate_<platform>(user)
    
    if result == 1:
        print("Available!")
    elif result == 0:
        print("Unavailable!")
    else:
        print(f"Error occurred! Reason: {result.get_reason()}")
```

### Minimal Template: Generic Validate Pattern

```python
import re
from user_scanner.core.orchestrator import generic_validate
from user_scanner.core.result import Result

def validate_<platform>(user: str) -> Result:
    """Check username availability on <Platform>"""
    
    # Input validation
    if not (min_len <= len(user) <= max_len):
        return Result.error("Length must be X-Y characters")
    
    if not re.match(r'<pattern>', user):
        return Result.error("Only <allowed chars> allowed")
    
    url = f"https://<platform>.com/api/check?username={user}"
    show_url = "https://<platform>.com"
    
    headers = {
        'User-Agent': "Mozilla/5.0 ...",
        'Accept': "application/json",
    }
    
    def process(response):
        if response.status_code != 200:
            return Result.error(f"Unexpected status: {response.status_code}")
        
        try:
            data = response.json()
            # Parse API response
            if data.get('available'):
                return Result.available()
            elif data.get('taken'):
                return Result.taken()
            else:
                return Result.error("Unexpected response format")
        except Exception as e:
            return Result.error(f"Parse error: {e}")
    
    return generic_validate(url, process, show_url=show_url, headers=headers)

if __name__ == "__main__":
    user = input("Username?: ").strip()
    result = validate_<platform>(user)
    
    if result == 1:
        print("Available!")
    elif result == 0:
        print("Unavailable!")
    else:
        print(f"Error occurred! Reason: {result.get_reason()}")
```

**Sources:** [CONTRIBUTING.md:127-217](), [user_scanner/user_scan/community/lemmy.py:1-31](), [user_scanner/user_scan/gaming/battlenet.py:1-72]()

---

## Error Handling Best Practices

### Return Meaningful Error Messages

Always provide diagnostic information in `Result.error()` calls:

```python
# Bad: Generic message
return Result.error("Error")

# Good: Specific diagnostic
return Result.error("API returned 429: Rate limited; try using '-d' flag")
```

### Handle Platform-Specific Error Codes

Extract and interpret platform error messages [user_scanner/user_scan/gaming/roblox.py:16-24]():

```python
if response.status_code == 400:
    error = search_results["errors"][0]
    if error["code"] == 6:
        return Result.error("Username is too short")
    if error["code"] == 5:
        return Result.error("Username was filtered")
    return Result.error("Invalid username")
```

### Exception Handling in Processors

Always catch exceptions when parsing responses [user_scanner/user_scan/gaming/battlenet.py:54-55]():

```python
try:
    data = response.json()
    # ... parsing logic
except Exception:
    return Result.error("Failed to parse response")
```

### Common Error Scenarios

| Scenario | Error Message Example | HTTP Status |
|----------|----------------------|-------------|
| Rate limiting | "Rate limited; try using '-d' flag" | 429 |
| Invalid format | "Username must be alphanumeric" | N/A (validation) |
| Network timeout | Handled by orchestrator | N/A (exception) |
| IP block | "Your IP has been flagged" | 403 |
| Unexpected status | "Unexpected status: 500" | 500 |
| Parse failure | "Failed to parse JSON response" | N/A (exception) |

**Sources:** [CONTRIBUTING.md:267-283](), [user_scanner/user_scan/gaming/roblox.py:13-24](), [user_scanner/user_scan/gaming/battlenet.py:54-55]()

---

## Testing Your Validator

Before submitting a pull request, test your validator using the `if __name__ == "__main__"` block:

```bash
python user_scanner/user_scan/<category>/<platform>.py
```

This runs the module in standalone mode for interactive testing. For integration testing patterns, see [Testing and Validation](#8.4).

**Expected test cases:**
1. **Available username**: Should return `Result.available()`
2. **Taken username**: Should return `Result.taken()`
3. **Invalid input**: Should return `Result.error()` with clear message
4. **Edge cases**: Test minimum/maximum lengths, special characters

**Sources:** [CONTRIBUTING.md:207-217](), [user_scanner/user_scan/community/lemmy.py:22-31]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_orchestrator.py](tests/test_orchestrator.py)
- [tests/test_result.py](tests/test_result.py)
- [tests/test_version.py](tests/test_version.py)
- [user_scanner/core/__init__.py](user_scanner/core/__init__.py)

</details>



This document provides a comprehensive guide to the testing infrastructure in user-scanner. It covers test organization, patterns for validating new modules, mocking strategies for external APIs, and integration testing approaches. This guide is essential for contributors adding new platform support and for understanding the quality assurance mechanisms that ensure reliable scanning across 100+ platforms.

For information about writing new modules, see [Module Structure and Conventions](#8.1). For email-specific validation patterns, see [Writing Email Validators](#8.2). For username-specific patterns, see [Writing Username Validators](#8.3).

---

## Test Suite Organization

The test suite is located in the `tests/` directory and follows pytest conventions. Tests are organized by the component they validate, with each test file targeting a specific core module.

### Test File Structure

| Test File | Target Module | Purpose |
|-----------|---------------|---------|
| `test_engine.py` | `core/engine.py` | Core orchestration logic, mode detection, metadata enrichment |
| `test_helpers.py` | `core/helpers.py` | Bulk file parsing, permutations, proxy management |
| `test_orchestrator.py` | `core/orchestrator.py` | Status/generic validate patterns, module execution |
| `test_result.py` | `core/result.py` | Result object behavior, status conversion, equality |
| `test_version.py` | `core/version.py` | Version checking and PyPI integration |

**Sources:** [tests/test_engine.py:1-312](), [tests/test_helpers.py:1-327](), [tests/test_orchestrator.py:1-48](), [tests/test_result.py:1-92](), [tests/test_version.py:1-21]()

---

## Testing Architecture

```mermaid
graph TB
    subgraph "Test Layer"
        TEST_ENGINE["test_engine.py<br/>Tests engine.check()<br/>engine.check_category()<br/>engine.check_all()"]
        TEST_HELPERS["test_helpers.py<br/>Tests generate_permutations()<br/>ProxyManager<br/>validate_proxies()"]
        TEST_ORCH["test_orchestrator.py<br/>Tests status_validate()<br/>generic_validate()<br/>run_user_module()"]
        TEST_RESULT["test_result.py<br/>Tests Result.available()<br/>Result.taken()<br/>Result.error()"]
    end
    
    subgraph "Mocking Strategy"
        MOCK_MODULE["ModuleType Stubs<br/>github_stub, patreon_stub"]
        MOCK_HTTP["httpx.Client Mocks<br/>unittest.mock.MagicMock"]
        ASYNC_MOCK["AsyncMock<br/>for async validators"]
        MONKEYPATCH["pytest monkeypatch<br/>setattr for dependency injection"]
    end
    
    subgraph "Core Components Under Test"
        ENGINE["core/engine.py"]
        HELPERS["core/helpers.py"]
        ORCH["core/orchestrator.py"]
        RESULT["core/result.py"]
    end
    
    TEST_ENGINE --> MOCK_MODULE
    TEST_ENGINE --> ASYNC_MOCK
    TEST_ENGINE --> MONKEYPATCH
    
    TEST_HELPERS --> MOCK_HTTP
    TEST_HELPERS --> MONKEYPATCH
    
    TEST_ORCH --> MOCK_MODULE
    TEST_ORCH --> MONKEYPATCH
    
    MOCK_MODULE -.isolates.-> ENGINE
    ASYNC_MOCK -.isolates.-> ENGINE
    MONKEYPATCH -.isolates.-> ENGINE
    MONKEYPATCH -.isolates.-> HELPERS
    MOCK_HTTP -.isolates.-> HELPERS
    MONKEYPATCH -.isolates.-> ORCH
```

**Diagram: Test Suite Architecture and Mocking Boundaries**

This architecture isolates core components from network dependencies and filesystem operations using pytest's `monkeypatch` fixture and `unittest.mock` utilities. All tests execute without making real HTTP requests.

**Sources:** [tests/test_engine.py:1-22](), [tests/test_helpers.py:40-61](), [tests/test_orchestrator.py:1-7]()

---

## Module Stub Pattern

New module validators are tested using the `ModuleType` stub pattern, which creates in-memory Python modules with controlled file paths and validator functions.

### Creating Module Stubs

Module stubs simulate real platform modules with specific `__file__` paths to trigger email/username mode detection:

```python
# Email module stub (path contains "email_scan")
@pytest.fixture
def github_stub():
    module = ModuleType("github")
    module.__file__ = "/some/path/email_scan/dev/github.py"
    return module

# Username module stub (path contains "user_scan")
@pytest.fixture
def patreon_stub():
    module = ModuleType("patreon")
    module.__file__ = "/some/path/user_scan/creator/patreon.py"
    return module
```

The engine uses file path inspection to determine `is_email` mode automatically [user_scanner/core/engine.py:check]().

**Sources:** [tests/test_engine.py:29-48](), [tests/test_engine.py:100-123]()

---

## Testing Async and Sync Validators

The engine supports both synchronous and asynchronous validator functions. Tests verify both execution paths using `AsyncMock` and regular `Mock` objects.

### Async Validator Test Pattern

```mermaid
graph LR
    TEST["test_async_module_func()"] --> STUB["github_stub fixture"]
    STUB --> MOCK["AsyncMock validator"]
    MOCK --> ENGINE["engine.check()"]
    ENGINE --> ASSERT["assert_awaited_once_with()"]
    
    TEST2["test_sync_module_func()"] --> STUB2["github_stub fixture"]
    STUB2 --> MOCK2["Mock validator"]
    MOCK2 --> ENGINE2["engine.check()"]
    ENGINE2 --> ASSERT2["assert_called_once_with()"]
```

**Diagram: Async vs Sync Validator Testing Flow**

Example async validator test:

```python
@pytest.mark.anyio
async def test_async_module_func(monkeypatch, github_stub):
    async_mock = AsyncMock()
    async_mock.return_value = Result.taken()
    github_stub.validate_github = async_mock
    
    result = await engine.check(github_stub, "some_email")
    
    assert result.username == "some_email"
    assert result.is_email is True
    async_mock.assert_awaited_once_with("some_email")
```

The `@pytest.mark.anyio` decorator enables async test execution, and `AsyncMock.assert_awaited_once_with()` verifies the async call pattern.

**Sources:** [tests/test_engine.py:51-62](), [tests/test_engine.py:65-75]()

---

## Metadata Enrichment Testing

The engine enriches `Result` objects with metadata: `site_name`, `category`, `is_email`, and `username`. Tests verify this enrichment pipeline.

### Metadata Enrichment Flow

```mermaid
graph TD
    MODULE["Module Stub<br/>__file__ path<br/>SITE_NAME attribute"] --> CHECK["engine.check()"]
    TARGET["Target String<br/>email or username"] --> CHECK
    
    CHECK --> DETECT["is_email Detection<br/>email_scan vs user_scan path"]
    CHECK --> EXTRACT_NAME["Site Name Extraction<br/>helpers.get_site_name()"]
    CHECK --> FIND_CAT["Category Extraction<br/>engine.find_category()"]
    
    DETECT --> RESULT["Result Object"]
    EXTRACT_NAME --> RESULT
    FIND_CAT --> RESULT
    TARGET --> RESULT
    
    RESULT --> FIELDS["result.username<br/>result.site_name<br/>result.category<br/>result.is_email"]
```

**Diagram: Metadata Enrichment Pipeline in engine.check()**

Test verifying enrichment:

```python
@pytest.mark.anyio
async def test_metadata_enrichment(patreon_stub):
    async_mock = AsyncMock()
    async_mock.return_value = Result.taken()
    patreon_stub.validate_patreon = async_mock
    
    result = await engine.check(patreon_stub, "some_username")
    
    assert result.username == "some_username"
    assert result.is_email is False
    assert result.site_name == "Patreon"
    assert result.category == "Creator"
```

The site name "Patreon" is derived from the module name, and category "Creator" from the path segment [user_scanner/core/engine.py:find_category]().

**Sources:** [tests/test_engine.py:138-151](), [tests/test_engine.py:100-136]()

---

## Mocking HTTP Requests

Tests for components that make HTTP requests use `unittest.mock.patch` to intercept `httpx.Client` calls, preventing actual network traffic.

### Proxy Validation Test Pattern

The `validate_proxies()` function tests proxies against google.com. Tests mock the HTTP client to simulate various response scenarios:

| Test Case | Mock Behavior | Expected Result |
|-----------|---------------|-----------------|
| All invalid | status_code = 302 | Empty list `[]` |
| Partially invalid | Exception for some proxies | List of valid proxies only |
| Timeout | `httpx.TimeoutException` | Empty list `[]` |
| All valid | status_code = 200 | Full proxy list |

Example test with mock:

```python
@patch('httpx.Client')
def test_validate_proxy_all_invalid(mock_client):
    instance = mock_client.return_value.__enter__.return_value
    response = MagicMock()
    response.status_code = 302  # Not 200, considered invalid
    instance.get.return_value = response
    
    proxies = ["http://proxy1.example.com:8080",
               "http://proxy2.example.com:3128"]
    result = helpers.validate_proxies(proxies)
    assert result == []
```

The `@patch('httpx.Client')` decorator replaces the real HTTP client with a mock that never touches the network.

**Sources:** [tests/test_helpers.py:193-238](), [user_scanner/core/helpers.py:validate_proxies]()

---

## Bulk File Processing Tests

The `test_helpers.py` suite validates bulk email/username file parsing, including format validation, comment skipping, and error handling.

### File Parsing Test Coverage

```mermaid
graph TB
    subgraph "Input Scenarios"
        VALID["All valid entries"]
        PARTIAL["Mix valid + invalid"]
        SINGLE["Single valid entry"]
        INVALID["All invalid entries"]
        EMPTY["Empty file"]
        MISSING["File not found"]
        UNREADABLE["Permission denied"]
        COMMENTS["Comments + blank lines"]
    end
    
    subgraph "Test Assertions"
        COUNT["Loaded X emails/usernames"]
        SKIP["Skipping invalid format"]
        EXIT_0["exit_code == 0"]
        EXIT_1["exit_code == 1"]
    end
    
    VALID --> COUNT
    VALID --> EXIT_0
    
    PARTIAL --> SKIP
    PARTIAL --> COUNT
    PARTIAL --> EXIT_0
    
    SINGLE --> COUNT
    SINGLE --> EXIT_0
    
    INVALID --> EXIT_1
    EMPTY --> EXIT_1
    MISSING --> EXIT_1
    UNREADABLE --> EXIT_1
    
    COMMENTS --> COUNT
    COMMENTS --> EXIT_0
```

**Diagram: Bulk File Processing Test Matrix**

Example test verifying partial validation:

```python
def test_bulk_emails_partially_valid(tmp_path, run_main, capsys):
    email_file = tmp_path / "test_emails.txt"
    email_file.write_text("""user1@example.com
    invalid-email
    user3@domain.org""")
    
    exit_code = run_main(["-ef", str(email_file), "-m", "github"])
    out = capsys.readouterr().out
    
    assert "Skipping invalid email format: invalid-email" in out
    assert "Loaded 2 emails" in out
    assert exit_code == 0
```

The test uses pytest's `tmp_path` fixture to create temporary files and `capsys` to capture console output.

**Sources:** [tests/test_helpers.py:63-133](), [tests/test_helpers.py:141-191]()

---

## ProxyManager Thread Safety Tests

The `ProxyManager` class provides thread-safe proxy rotation using a lock. Tests verify concurrent access patterns.

### Thread Safety Verification

```python
def test_thread_safe_rotation(tmp_path):
    proxy_file = tmp_path / "test_proxy.txt"
    proxy_file.write_text("""http://1
http://2
http://3""")
    manager = helpers.ProxyManager(str(proxy_file))
    results = []
    
    def worker():
        results.append(manager.get_next_proxy())
    
    threads = [threading.Thread(target=worker) for _ in range(50)]
    
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    
    assert len(results) == 50
```

This test spawns 50 threads simultaneously calling `get_next_proxy()` and verifies no race conditions occur. The manager's internal lock [user_scanner/core/helpers.py:ProxyManager]() prevents concurrent modification.

**Sources:** [tests/test_helpers.py:308-327](), [user_scanner/core/helpers.py:ProxyManager.get_next_proxy]()

---

## Result Object Testing

The `Result` class provides factory methods (`available()`, `taken()`, `error()`) and supports equality comparisons with `Status` enum values and integers.

### Result Status Conversions

| Method | Status Enum | Integer | String |
|--------|-------------|---------|--------|
| `Result.available()` | `Status.AVAILABLE` | `1` | `"Available"` |
| `Result.taken()` | `Status.TAKEN` | `0` | `"Taken"` |
| `Result.error()` | `Status.ERROR` | `2` | `"Error"` |

Example equality tests:

```python
def test_equality():
    taken = Result.taken()
    assert taken == taken
    assert taken == Result.taken()
    assert taken == Status.TAKEN
    assert taken == 0  # Integer comparison
    
    available = Result.available()
    assert available == Status.AVAILABLE
    assert available == 1  # Integer comparison
```

The `to_number()` and `from_number()` methods provide bidirectional conversion for serialization [user_scanner/core/result.py:to_number]().

**Sources:** [tests/test_result.py:10-31](), [tests/test_result.py:58-79]()

---

## Exception Handling Tests

Tests verify graceful error handling when validators raise exceptions or modules are missing required functions.

### Error Handling Test Patterns

```mermaid
graph TD
    TEST_MISSING["test_missing_validate_func()"] --> NO_FUNC["Module has no validate_X()"]
    NO_FUNC --> ERROR_RESULT["Result.error()<br/>Function not found"]
    
    TEST_EXCEPTION["test_module_func_raise_exception()"] --> RAISES["Validator raises Exception"]
    RAISES --> CAUGHT["engine.check() catches"]
    CAUGHT --> ERROR_WITH_MSG["Result.error(str(exc))"]
    
    TEST_CAT_ERROR["test_check_all_category_exception()"] --> CAT_FAIL["check_category() raises"]
    CAT_FAIL --> PROPAGATE["Exception propagates"]
    PROPAGATE --> VERIFY["with pytest.raises()"]
```

**Diagram: Exception Handling in Tests**

Example exception test:

```python
@pytest.mark.anyio
async def test_module_func_raise_exception(github_stub):
    async_mock = AsyncMock()
    async_mock.side_effect = Exception("Exception")
    github_stub.validate_github = async_mock
    
    result = await engine.check(github_stub, "some_email")
    
    assert result.username == "some_email"
    assert "Exception" in str(result.reason)
    async_mock.assert_awaited_once()
```

The engine wraps validator execution in try-except and converts exceptions to `Result.error()` objects [user_scanner/core/engine.py:check]().

**Sources:** [tests/test_engine.py:78-97](), [tests/test_engine.py:296-312]()

---

## Category and Module Loading Tests

Tests verify the dynamic module discovery system, including category matching (case-insensitive) and module loading from filesystem paths.

### Module Loading Test Flow

```python
@pytest.mark.anyio
async def test_check_category(monkeypatch, patreon_stub, medium_stub):
    async_mock = AsyncMock()
    async_mock.return_value = Result.taken()
    
    # Mock load_categories to return fake category dict
    monkeypatch.setattr(engine, "load_categories", lambda is_email: {
        "creator": "/fake/path"
    })
    # Mock load_modules to return stub modules
    monkeypatch.setattr(engine, "load_modules",
                        lambda x: [patreon_stub, medium_stub])
    # Mock the check function itself
    monkeypatch.setattr(engine, "check", async_mock)
    
    result = await engine.check_category("creator", "some_username", is_email=False)
    
    assert len(result) == 2  # Both modules called
    async_mock.assert_has_calls([
        call(patreon_stub, "some_username"),
        call(medium_stub, "some_username")
    ])
```

This test verifies that `check_category()` correctly loads all modules from a category directory and executes them concurrently [user_scanner/core/engine.py:check_category]().

**Sources:** [tests/test_engine.py:153-171](), [tests/test_engine.py:192-216]()

---

## Integration Testing with CLI

The `run_main` fixture provides integration-level testing of the CLI interface by mocking the orchestrator layer while exercising argument parsing and file I/O.

### CLI Integration Test Setup

```python
@pytest.fixture
def run_main(monkeypatch):
    def _run(args):
        monkeypatch.setattr(sys, "argv", ["user-scanner"] + args)
        monkeypatch.setattr("user_scanner.__main__.check_for_updates", lambda: None)
        monkeypatch.setattr("user_scanner.__main__.print_banner", lambda: None)
        monkeypatch.setattr(
            "user_scanner.__main__.run_email_module_batch",
            lambda m, t, **kwargs: [Result.taken(username=t, site_name=m, is_email=True)])
        monkeypatch.setattr(
            "user_scanner.__main__.run_user_module",
            lambda module, target, **kwargs: [Result.taken(username=target, site_name=module, is_email=False)]
        )
        try:
            main()
            return 0
        except SystemExit as exc:
            return exc.code
    return _run
```

This fixture allows testing complete CLI workflows without making network requests. Example usage:

```python
def test_bulk_emails_valid(tmp_path, run_main, capsys):
    email_file = tmp_path / "test_emails.txt"
    email_file.write_text("""user1@example.com
    user2@test.com
    user3@domain.org""")
    
    exit_code = run_main(["-ef", str(email_file), "-m", "github"])
    out = capsys.readouterr().out
    
    assert "Loaded 3 emails" in out
    assert exit_code == 0
```

**Sources:** [tests/test_helpers.py:40-61](), [tests/test_helpers.py:63-73]()

---

## Running the Test Suite

Execute tests using pytest from the repository root:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_engine.py

# Run with verbose output
pytest -v

# Run tests matching pattern
pytest -k "test_async"

# Run with coverage report
pytest --cov=user_scanner
```

### Test Markers

The test suite uses pytest markers:

| Marker | Purpose | Example |
|--------|---------|---------|
| `@pytest.mark.anyio` | Async test execution | [tests/test_engine.py:51]() |
| `@pytest.fixture` | Reusable test setup | [tests/test_engine.py:29-33]() |
| `@patch` | Mock external dependencies | [tests/test_helpers.py:193]() |

**Sources:** [tests/test_engine.py:24-27](), [tests/test_helpers.py:193-203]()

---

## Best Practices for Module Testing

When contributing new platform modules, follow these testing guidelines from the repository's contributing documentation:

### Testing Checklist for New Modules

- [ ] Create a module stub with correct file path (`email_scan/` or `user_scan/`)
- [ ] Mock the HTTP client to avoid network calls
- [ ] Test successful validation (available/taken detection)
- [ ] Test error scenarios (rate limits, invalid responses)
- [ ] Test input validation (invalid usernames/emails)
- [ ] Verify Result metadata (site_name, category)
- [ ] Test both sync and async variants if applicable

### Mock HTTP Response Patterns

For `status_validate` modules:

```python
def test_status_validate_available(monkeypatch):
    monkeypatch.setattr(orchestrator, "make_request",
                        lambda url, **kwargs: SimpleNamespace(status_code=200))
    
    res = orchestrator.status_validate("http://example.com", 
                                       available=200, taken=404)
    assert res.to_number() == 1  # AVAILABLE
```

For `generic_validate` modules, mock the response content:

```python
def mock_response(status_code, text=""):
    response = MagicMock()
    response.status_code = status_code
    response.text = text
    return response
```

**Sources:** [tests/test_orchestrator.py:7-12](), [CONTRIBUTING.md:220-244]()

---

## Continuous Integration

The test suite runs automatically on pull requests to verify module compatibility and prevent regressions. All tests must pass before code can be merged.

**Sources:** [tests/test_engine.py:1-14](), [CONTRIBUTING.md:1-296]()

---

# Page: Troubleshooting

# Troubleshooting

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



This page provides diagnostic guidance and solutions for common issues encountered when using user-scanner. It covers HTTP errors, rate limiting, regional restrictions, proxy failures, and platform-specific problems. For information about the Result status system and error propagation, see [Result Model and Status System](#3.3). For proxy configuration and management, see [Proxy Management](#6.1).

## Overview of Error Types

The user-scanner system can encounter errors at multiple stages: HTTP transport, response parsing, rate limiting, and platform-specific validation. All errors are captured in the `Result` object with a `Status.ERROR` value and a descriptive reason string.

### Error Classification Table

| Error Category | Common Causes | Status Code | Typical Reason String |
|---|---|---|---|
| **Rate Limiting** | Too many requests from same IP | 429 | "Rate limited" |
| **Regional Blocks** | Geographic restrictions | 403, timeout | "Connection timed out! maybe region blocks" |
| **CSRF Failures** | Missing/invalid tokens | 200 (unexpected) | "CSRF token not found", "Could not find authenticity token" |
| **Network Errors** | Connectivity issues | N/A | "Connection timed out", "Unexpected Exception" |
| **Platform Changes** | API modifications | 200 (unexpected) | "Unexpected response body, report it via GitHub issues" |
| **Input Validation** | Invalid username format | N/A | "Length must be 3-30 characters", "Username must start and end with a letter or number" |

**Sources:** [user_scanner/email_scan/social/mastodon.py:22-56](), [user_scanner/email_scan/social/instagram.py:52-60](), [user_scanner/email_scan/news/indiatimes.py:44-49]()

---

## Error Flow Architecture

This diagram shows how errors propagate from HTTP requests through the validation layer to the final Result object:

```mermaid
graph TD
    REQ["HTTP Request<br/>(httpx.AsyncClient)"]
    RESPONSE["Response Processing"]
    
    subgraph "Error Detection Points"
        HTTP_ERR["HTTP Errors<br/>429, 403, 500, etc."]
        TIMEOUT["Timeout Exceptions<br/>ConnectTimeout, ReadTimeout"]
        PARSE_ERR["Parse Failures<br/>JSON decode, CSRF missing"]
        LOGIC_ERR["Business Logic<br/>unexpected status/fields"]
    end
    
    subgraph "Result Generation"
        ERROR_RESULT["Result.error(reason)<br/>Status.ERROR"]
        ERROR_UPDATE["result.update(params)<br/>add site_name, category"]
        ERROR_SHOW["result.show()<br/>console output"]
    end
    
    REQ --> RESPONSE
    RESPONSE --> HTTP_ERR
    RESPONSE --> TIMEOUT
    RESPONSE --> PARSE_ERR
    RESPONSE --> LOGIC_ERR
    
    HTTP_ERR --> ERROR_RESULT
    TIMEOUT --> ERROR_RESULT
    PARSE_ERR --> ERROR_RESULT
    LOGIC_ERR --> ERROR_RESULT
    
    ERROR_RESULT --> ERROR_UPDATE
    ERROR_UPDATE --> ERROR_SHOW
```

**Sources:** [user_scanner/core/email_orchestrator.py:35-41](), [user_scanner/core/result.py]()

---

## Rate Limiting (429 Errors)

Rate limiting occurs when platforms detect too many requests from a single IP address. This is the most common error during bulk scanning operations.

### Symptoms

- Console output shows: `[!] Platform (target): Error - Rate limited`
- Multiple platforms return 429 status codes simultaneously
- Error messages include "Rate limited" or "use '-d' flag"

### Code Manifestation

```python
# Example from x.py
if response.status_code == 429:
    return Result.error("Rate limited wait for few minutes or use '-d' flag")
```

**Sources:** [user_scanner/email_scan/social/x.py:24-25](), [user_scanner/email_scan/social/mastodon.py:51-52]()

### Solutions

| Solution | Command | Effectiveness |
|---|---|---|
| **Add delays between targets** | `user-scanner -ef emails.txt -d 3` | High - prevents burst detection |
| **Use proxy rotation** | `user-scanner -u john -P proxies.txt` | Very High - distributes requests |
| **Validate proxies first** | `user-scanner -u john -P proxies.txt --validate-proxies` | Very High - ensures working proxies |
| **Reduce concurrency** | Modify `MAX_CONCURRENT_REQUESTS` in orchestrator | Medium - slows overall scanning |
| **Scan specific modules** | `user-scanner -e test@email.com -m github` | Medium - reduces total requests |

The `-d` flag adds delays between **targets** (different emails/usernames), while the semaphore in `_async_worker` controls concurrent **module** execution per target.

**Sources:** [user_scanner/core/email_orchestrator.py:11-12](), [user_scanner/__main__.py]()

---

## Regional Blocks and Timeouts

Some platforms implement geographic restrictions or are blocked by ISPs in certain regions. This manifests as 403 Forbidden errors or connection timeouts.

### Regional Block Detection Flowchart

```mermaid
graph LR
    REQUEST["Execute Request"]
    STATUS_CHECK{"Check Status"}
    TIMEOUT_CHECK{"Timeout?"}
    
    REQUEST --> STATUS_CHECK
    STATUS_CHECK -->|"403"| REGION_BLOCK["Regional Block<br/>Result.error('region blocks')"]
    STATUS_CHECK -->|"Timeout"| TIMEOUT_CHECK
    TIMEOUT_CHECK -->|"ConnectTimeout"| CONNECT_FAIL["Connection Failed<br/>Result.error('Connection timed out')"]
    TIMEOUT_CHECK -->|"ReadTimeout"| READ_FAIL["Server Slow<br/>Result.error('Server took too long')"]
    
    STATUS_CHECK -->|"200/404"| PROCESS["Process Response"]
```

**Sources:** [user_scanner/email_scan/news/indiatimes.py:44-47]()

### Platform-Specific Timeout Handling

Different modules implement different timeout strategies:

| Module | Timeout Value | Error Message | File Reference |
|---|---|---|---|
| `instagram.py` | 7.0s | "Connection timed out" | [user_scanner/email_scan/social/instagram.py:11]() |
| `indiatimes.py` | 5.0s | "Connection timed out! maybe region blocks" | [user_scanner/email_scan/news/indiatimes.py:26]() |
| `leetcode.py` | 10.0s | Generic exception message | [user_scanner/email_scan/dev/leetcode.py:35]() |

### Solutions

1. **Use VPN**: Connect to a region where the platform is accessible
2. **Proxy routing**: Use proxies from allowed regions
3. **Increase timeouts**: Modify timeout values in specific modules (requires code changes)
4. **Report persistent issues**: Open GitHub issue if platform consistently fails

**Example from README:**

> If a site is blocked in your region, use a VPN and select a region where you know the site is accessible.

**Sources:** [README.md:229-237]()

---

## CSRF Token Extraction Failures

Many platforms use CSRF tokens for form submission. Token extraction can fail due to IP flagging, page structure changes, or anti-bot detection.

### CSRF Token Flow

```mermaid
graph TD
    INITIAL["GET signup/password-reset page<br/>(httpx.AsyncClient.get)"]
    EXTRACT["Extract CSRF Token<br/>(re.search for csrf-token)"]
    TOKEN_CHECK{"Token Found?"}
    
    INITIAL --> EXTRACT
    EXTRACT --> TOKEN_CHECK
    
    TOKEN_CHECK -->|"Yes"| POST_REQ["POST with Token<br/>(client.post with payload)"]
    TOKEN_CHECK -->|"No"| ERROR1["Result.error<br/>'Could not find authenticity token'"]
    
    POST_REQ --> RESPONSE_CHECK{"Check Response"}
    RESPONSE_CHECK -->|"'already been taken'"| TAKEN["Result.taken"]
    RESPONSE_CHECK -->|"'blocked'"| ERROR2["Result.error<br/>'Your IP has been flagged'"]
    RESPONSE_CHECK -->|"200/302"| AVAILABLE["Result.available"]
```

**Sources:** [user_scanner/email_scan/social/mastodon.py:19-56](), [user_scanner/email_scan/social/instagram.py:14-22]()

### Instagram CSRF Handling

Instagram uses multiple CSRF extraction strategies as a fallback mechanism:

```python
# Primary: Cookie extraction
csrf = client.cookies.get("csrftoken")

# Fallback: Regex from page source
if not csrf:
    match = re.search(r'["\']csrf_token["\']\s*:\s*["\']([^"\']+)["\']', res.text)
    if match:
        csrf = match.group(1)

if not csrf:
    return Result.error("CSRF token not found (IP may be flagged)")
```

**Sources:** [user_scanner/email_scan/social/instagram.py:14-22]()

### Troubleshooting Steps

1. **IP flagging**: Error message "CSRF token not found (IP may be flagged)" indicates your IP is blocked
   - Solution: Use proxy with `-P` flag
2. **Page structure changed**: "Could not find authenticity token" may indicate site update
   - Solution: Report issue on GitHub
3. **Bot detection**: "Your IP has been flagged by mastodon" indicates anti-bot systems
   - Solution: Add delays with `-d` flag and use residential proxies

---

## Proxy-Related Issues

The proxy system in user-scanner has two main components: validation and rotation. Issues can occur at either stage.

### Proxy System Architecture

```mermaid
graph TB
    PROXY_FILE["proxies.txt<br/>(user input)"]
    
    subgraph "Validation Phase"
        VALIDATE["validate_proxies()<br/>helpers.py:102"]
        TEST["test_proxy()<br/>httpx.Client + google.com"]
        THREAD_POOL["ThreadPoolExecutor<br/>(max_workers=50)"]
    end
    
    subgraph "Usage Phase"
        PROXY_MGR["ProxyManager<br/>helpers.py:126"]
        GET_PROXY["get_next_proxy()<br/>(round-robin)"]
        LOCK["threading.Lock<br/>(thread-safe)"]
    end
    
    RESULT_FILE["validated_proxies.txt<br/>(working proxies)"]
    
    PROXY_FILE --> VALIDATE
    VALIDATE --> THREAD_POOL
    THREAD_POOL --> TEST
    TEST --> RESULT_FILE
    
    RESULT_FILE --> PROXY_MGR
    PROXY_MGR --> GET_PROXY
    GET_PROXY --> LOCK
```

**Sources:** [user_scanner/core/helpers.py:102-123](), [user_scanner/core/helpers.py:126-174]()

### Common Proxy Errors

| Error Message | Cause | Solution |
|---|---|---|
| "Proxy file not found: proxies.txt" | File doesn't exist | Verify file path, ensure file exists in current directory |
| "No valid proxies found in file" | Empty file or all commented | Check file contents, remove `#` comments |
| "Error loading proxies: ..." | File format issues | Ensure format: `protocol://ip:port` or `ip:port` |
| All proxies fail validation | Dead proxies or network issue | Test proxies manually, check internet connectivity |

### Proxy File Format

The `ProxyManager._load_proxies()` method supports multiple formats:

```python
# Supported formats in proxies.txt
http://proxy.example.com:8080
https://proxy.example.com:8080
socks5://proxy.example.com:1080
proxy.example.com:8080  # Automatically prefixed with http://

# Invalid (will be skipped)
# This is a comment
                         # Blank lines are ignored
```

**Sources:** [user_scanner/core/helpers.py:135-153]()

### Debugging Proxy Issues

1. **Enable verbose mode**: `user-scanner -v -u john -P proxies.txt`
2. **Validate before using**: `user-scanner -u john -P proxies.txt --validate-proxies`
3. **Check validated output**: Examine `validated_proxies.txt` for working proxies
4. **Test proxy manually**: Use `curl --proxy http://proxy:port https://www.google.com`

---

## Platform-Specific Errors

### Unexpected Response Errors

When platforms return successful HTTP status codes (200, 302) but with unexpected content:

```python
# Common pattern across modules
if status_val == "ok":
    return Result.taken(url=show_url)
elif status_val == "fail":
    return Result.available(url=show_url)

return Result.error("Unexpected response body, report it via GitHub issues")
```

This typically indicates:
- Platform API has changed
- New response fields added/removed
- Different error structure

**Action**: Report on GitHub with verbose output showing the URL being checked.

**Sources:** [user_scanner/email_scan/social/instagram.py:44-50](), [user_scanner/email_scan/social/x.py:28-35]()

### Input Validation Errors

Username validators implement format checks before making HTTP requests:

```python
# Example from mastodon.py
if not (3 <= len(user) <= 30):
    return Result.error("Length must be 3-30 characters")

if not re.match(r'^[a-zA-Z0-9_-]+$', user):
    return Result.error("Usernames can only contain letters, numbers, underscores and hyphens")

if not re.match(r'^[a-zA-Z0-9].*[a-zA-Z0-9]$', user):
    return Result.error("Username must start and end with a letter or number")
```

These errors occur **before** HTTP requests and indicate the target doesn't meet platform requirements.

**Sources:** [user_scanner/user_scan/social/mastodon.py:6-13]()

---

## Debugging Techniques

### Using Verbose Mode

The `-v` flag enables URL display for each check:

```bash
user-scanner -v -e john@example.com -m github
# Output shows:
# [✔] Github [https://github.com] (john@example.com): Registered
```

This helps identify:
- Which exact endpoint is being checked
- Which modules are failing consistently
- Whether URL construction is correct

**Sources:** [README.md:72-85]()

### Module Execution Flow

```mermaid
graph TD
    MAIN["__main__.py<br/>CLI entry point"]
    ORCH["email_orchestrator.py<br/>_run_batch()"]
    WORKER["_async_worker()<br/>orchestrator.py:15"]
    
    subgraph "Error Capture"
        HASATTR["hasattr(module, func_name)"]
        TRY_EXCEPT["try/except block"]
        RESULT_ERROR["Result.error()"]
    end
    
    VALIDATOR["validate_<platform>()<br/>(module function)"]
    RESULT_UPDATE["result.update(**params)"]
    RESULT_SHOW["result.show(show_url)"]
    
    MAIN --> ORCH
    ORCH --> WORKER
    WORKER --> HASATTR
    HASATTR -->|"Missing"| RESULT_ERROR
    HASATTR -->|"Found"| TRY_EXCEPT
    TRY_EXCEPT -->|"Exception"| RESULT_ERROR
    TRY_EXCEPT -->|"Success"| VALIDATOR
    
    VALIDATOR --> RESULT_UPDATE
    RESULT_UPDATE --> RESULT_SHOW
```

**Sources:** [user_scanner/core/email_orchestrator.py:15-41]()

### Checking Module Function Names

Each module must export `validate_<module_name>` function. Missing functions trigger:

```python
if not hasattr(module, func_name):
    return Result.error(f"Function {func_name} not found").update(**params).show(show_url=show_url)
```

To verify module structure:
1. Check file name matches function name: `github.py` → `validate_github()`
2. Ensure function is exported (no leading underscore at module level)
3. Verify function signature accepts target parameter

**Sources:** [user_scanner/core/email_orchestrator.py:28-31]()

### Result Object Inspection

When debugging programmatically (library mode), inspect Result fields:

```python
result = await engine.check(github, "test@gmail.com")

print(f"Status: {result.status}")        # Status.ERROR, Status.TAKEN, etc.
print(f"Reason: {result.get_reason()}")  # Error message
print(f"Site: {result.site_name}")       # Platform name
print(f"URL: {result.url}")              # Show URL
print(f"Category: {result.category}")    # Platform category
```

**Sources:** [README.md:119-141]()

---

## Auto-Update Issues

The auto-update system checks PyPI on startup and may encounter errors.

### Update System Error Cases

| Scenario | Behavior | Solution |
|---|---|---|
| PyPI unreachable | Silent failure, continues with local version | Check network connectivity |
| Version comparison fails | No update prompt shown | Verify `version.json` format |
| pip upgrade fails | Error displayed, program exits | Run `pip install --upgrade user-scanner` manually |
| Config file missing | Creates default `config.json` | Normal behavior, no action needed |

### Disabling Auto-Updates

Modify `config.json` in the user-scanner installation directory:

```json
{
  "auto_update_status": "disabled"
}
```

For detailed update system documentation, see [Auto-Update System](#6.2).

**Sources:** [user_scanner/utils/updater_logic.py]()

---

## Reporting Issues

When reporting errors on GitHub, include:

1. **Full command used**: `user-scanner -v -e test@example.com -m platform`
2. **Verbose output**: Run with `-v` flag to show URLs
3. **Error message**: Copy exact error text including reason
4. **Platform/module**: Specify which module failed
5. **Environment**: OS, Python version, user-scanner version
6. **Proxy usage**: Whether proxies were used

### Error Reproduction Template

```bash
# Version
user-scanner --version  # or check version.json

# Command that failed
user-scanner -v -e test@example.com -m github

# Expected behavior
[✔] Github (test@example.com): Registered

# Actual output
[!] Github (test@example.com): Error - Unexpected response body
```

**Sources:** [README.md:236-237]()

---

# Page: Platform Coverage Reference

# Platform Coverage Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [user_scanner/email_scan/dev/__init__.py](user_scanner/email_scan/dev/__init__.py)
- [user_scanner/email_scan/dev/huggingface.py](user_scanner/email_scan/dev/huggingface.py)
- [user_scanner/email_scan/dev/leetcode.py](user_scanner/email_scan/dev/leetcode.py)
- [user_scanner/email_scan/dev/replit.py](user_scanner/email_scan/dev/replit.py)
- [user_scanner/email_scan/news/indiatimes.py](user_scanner/email_scan/news/indiatimes.py)
- [user_scanner/email_scan/social/instagram.py](user_scanner/email_scan/social/instagram.py)
- [user_scanner/email_scan/social/mastodon.py](user_scanner/email_scan/social/mastodon.py)
- [user_scanner/email_scan/social/x.py](user_scanner/email_scan/social/x.py)
- [user_scanner/user_scan/creator/twitch.py](user_scanner/user_scan/creator/twitch.py)
- [user_scanner/user_scan/gaming/battlenet.py](user_scanner/user_scan/gaming/battlenet.py)
- [user_scanner/user_scan/gaming/roblox.py](user_scanner/user_scan/gaming/roblox.py)
- [user_scanner/user_scan/social/mastodon.py](user_scanner/user_scan/social/mastodon.py)
- [user_scanner/version.json](user_scanner/version.json)

</details>



This document provides a comprehensive listing of all platforms supported by user-scanner, organized by scan type (email/username) and category. Each platform is represented by a module file that exports a validation function following standardized naming conventions.

For implementation details on how to write new platform modules, see [Module Development Guide](#8). For information on how these modules are discovered and loaded at runtime, see [Module Discovery and Loading](#3.2).

---

## Organization Structure

The user-scanner codebase organizes platform modules into a hierarchical directory structure that separates email scanning from username scanning, with each further divided into logical categories.

### Directory Layout

```mermaid
graph TB
    ROOT["user_scanner/"]
    
    subgraph EMAIL["Email Scan Modules"]
        E_DEV["email_scan/dev/"]
        E_SOCIAL["email_scan/social/"]
        E_CREATOR["email_scan/creator/"]
        E_PIPELINE["email_scan/pipeline/"]
        E_NEWS["email_scan/news/"]
        E_ADULT["email_scan/adult/"]
        E_SHOPPING["email_scan/shopping/"]
        E_SPORTS["email_scan/sports/"]
    end
    
    subgraph USER["Username Scan Modules"]
        U_DEV["user_scan/dev/"]
        U_SOCIAL["user_scan/social/"]
        U_CREATOR["user_scan/creator/"]
        U_GAMING["user_scan/gaming/"]
        U_COMMUNITY["user_scan/community/"]
        U_MUSIC["user_scan/music/"]
        U_ADULT["user_scan/adult/"]
    end
    
    ROOT --> EMAIL
    ROOT --> USER
    
    EMAIL --> E_DEV & E_SOCIAL & E_CREATOR & E_PIPELINE & E_NEWS & E_ADULT & E_SHOPPING & E_SPORTS
    USER --> U_DEV & U_SOCIAL & U_CREATOR & U_GAMING & U_COMMUNITY & U_MUSIC & U_ADULT
```

**Sources:** [README.md:187-200](), [user_scanner/email_scan/dev/__init__.py:1-2]()

---

## Module Naming Convention

Each platform module must export a validation function following a strict naming pattern. The system uses dynamic introspection to discover these functions at runtime.

```mermaid
graph LR
    FILE["Module File<br/>platform.py"]
    FUNC["validate_platform()"]
    RESULT["Result Object"]
    
    FILE -->|"exports"| FUNC
    FUNC -->|"returns"| RESULT
    
    subgraph "Naming Pattern"
        PATTERN["validate_{platform_name}"]
    end
    
    FUNC -.->|"must follow"| PATTERN
    
    subgraph "Examples"
        EX1["validate_github()"]
        EX2["validate_mastodon()"]
        EX3["validate_battlenet()"]
    end
    
    PATTERN --> EX1 & EX2 & EX3
```

**Function Signature:**
- **Email modules:** `async def validate_{platform}(email: str) -> Result`
- **Username modules:** `def validate_{platform}(user: str) -> Result`

**Sources:** [user_scanner/email_scan/social/mastodon.py:59-60](), [user_scanner/user_scan/gaming/battlenet.py:7-59]()

---

## Email Scan Platforms

Email scanning modules check whether a given email address is registered on a platform. They return `Result.taken()` if the email is registered, `Result.available()` if not registered, or `Result.error()` on validation failures.

### Dev Category

Developer platforms including version control, package managers, and developer communities.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| GitHub | `email_scan/dev/github.py` | `validate_github()` |
| GitLab | `email_scan/dev/gitlab.py` | `validate_gitlab()` |
| npm | `email_scan/dev/npm.py` | `validate_npm()` |
| Huggingface | `email_scan/dev/huggingface.py` | `validate_huggingface()` |
| LeetCode | `email_scan/dev/leetcode.py` | `validate_leetcode()` |
| Replit | `email_scan/dev/replit.py` | `validate_replit()` |
| PyPI | `email_scan/dev/pypi.py` | `validate_pypi()` |
| Docker Hub | `email_scan/dev/dockerhub.py` | `validate_dockerhub()` |
| SourceForge | `email_scan/dev/sourceforge.py` | `validate_sourceforge()` |
| Bitbucket | `email_scan/dev/bitbucket.py` | `validate_bitbucket()` |
| Stack Overflow | `email_scan/dev/stackoverflow.py` | `validate_stackoverflow()` |
| Codeberg | `email_scan/dev/codeberg.py` | `validate_codeberg()` |
| Envato | `email_scan/dev/envato.py` | `validate_envato()` |
| XDA Developers | `email_scan/dev/xda.py` | `validate_xda()` |

**Sources:** [user_scanner/email_scan/dev/huggingface.py:1-40](), [user_scanner/email_scan/dev/leetcode.py:1-56](), [user_scanner/email_scan/dev/replit.py:1-53]()

### Social Category

Social networking and microblogging platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Instagram | `email_scan/social/instagram.py` | `validate_instagram()` |
| X (Twitter) | `email_scan/social/x.py` | `validate_x()` |
| Mastodon | `email_scan/social/mastodon.py` | `validate_mastodon()` |
| Facebook | `email_scan/social/facebook.py` | `validate_facebook()` |
| LinkedIn | `email_scan/social/linkedin.py` | `validate_linkedin()` |
| Pinterest | `email_scan/social/pinterest.py` | `validate_pinterest()` |
| Reddit | `email_scan/social/reddit.py` | `validate_reddit()` |
| Tumblr | `email_scan/social/tumblr.py` | `validate_tumblr()` |
| Snapchat | `email_scan/social/snapchat.py` | `validate_snapchat()` |
| Discord | `email_scan/social/discord.py` | `validate_discord()` |
| Telegram | `email_scan/social/telegram.py` | `validate_telegram()` |

**Sources:** [user_scanner/email_scan/social/instagram.py:1-65](), [user_scanner/email_scan/social/x.py:1-43](), [user_scanner/email_scan/social/mastodon.py:1-61]()

### Creator Category

Content creator and publishing platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Medium | `email_scan/creator/medium.py` | `validate_medium()` |
| Patreon | `email_scan/creator/patreon.py` | `validate_patreon()` |
| Substack | `email_scan/creator/substack.py` | `validate_substack()` |
| YouTube | `email_scan/creator/youtube.py` | `validate_youtube()` |
| Vimeo | `email_scan/creator/vimeo.py` | `validate_vimeo()` |
| DeviantArt | `email_scan/creator/deviantart.py` | `validate_deviantart()` |
| Behance | `email_scan/creator/behance.py` | `validate_behance()` |
| Dribbble | `email_scan/creator/dribbble.py` | `validate_dribbble()` |

**Sources:** [README.md:187-200]()

### Pipeline Category

Marketing automation and CRM platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| HubSpot | `email_scan/pipeline/hubspot.py` | `validate_hubspot()` |
| Zoho | `email_scan/pipeline/zoho.py` | `validate_zoho()` |
| Salesforce | `email_scan/pipeline/salesforce.py` | `validate_salesforce()` |
| Mailchimp | `email_scan/pipeline/mailchimp.py` | `validate_mailchimp()` |

**Sources:** [README.md:187-200]()

### News Category

News and media platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| India Times | `email_scan/news/indiatimes.py` | `validate_indiatimes()` |
| The Guardian | `email_scan/news/guardian.py` | `validate_guardian()` |
| Medium | `email_scan/news/medium.py` | `validate_medium()` |

**Sources:** [user_scanner/email_scan/news/indiatimes.py:1-54]()

### Shopping Category

E-commerce and retail platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Amazon | `email_scan/shopping/amazon.py` | `validate_amazon()` |
| eBay | `email_scan/shopping/ebay.py` | `validate_ebay()` |
| Etsy | `email_scan/shopping/etsy.py` | `validate_etsy()` |

**Sources:** [README.md:187-200]()

### Sports Category

Sports and fitness platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Strava | `email_scan/sports/strava.py` | `validate_strava()` |
| Nike | `email_scan/sports/nike.py` | `validate_nike()` |

**Sources:** [README.md:187-200]()

### Adult Category

Adult content platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| OnlyFans | `email_scan/adult/onlyfans.py` | `validate_onlyfans()` |
| Pornhub | `email_scan/adult/pornhub.py` | `validate_pornhub()` |

**Sources:** [README.md:187-200]()

---

## Username Scan Platforms

Username scanning modules check whether a given username is available for registration. They return `Result.available()` if the username is free, `Result.taken()` if already in use, or `Result.error()` for validation failures or input errors.

### Dev Category

Developer platforms and coding communities.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| GitHub | `user_scan/dev/github.py` | `validate_github()` |
| GitLab | `user_scan/dev/gitlab.py` | `validate_gitlab()` |
| npm | `user_scan/dev/npm.py` | `validate_npm()` |
| Replit | `user_scan/dev/replit.py` | `validate_replit()` |
| CodePen | `user_scan/dev/codepen.py` | `validate_codepen()` |
| Dev.to | `user_scan/dev/devto.py` | `validate_devto()` |
| Hashnode | `user_scan/dev/hashnode.py` | `validate_hashnode()` |
| Docker Hub | `user_scan/dev/dockerhub.py` | `validate_dockerhub()` |
| SourceForge | `user_scan/dev/sourceforge.py` | `validate_sourceforge()` |
| PyPI | `user_scan/dev/pypi.py` | `validate_pypi()` |
| Bitbucket | `user_scan/dev/bitbucket.py` | `validate_bitbucket()` |

**Sources:** [README.md:187-200]()

### Social Category

Social networks, forums, and communication platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Twitter/X | `user_scan/social/twitter.py` | `validate_twitter()` |
| Reddit | `user_scan/social/reddit.py` | `validate_reddit()` |
| Instagram | `user_scan/social/instagram.py` | `validate_instagram()` |
| Discord | `user_scan/social/discord.py` | `validate_discord()` |
| Mastodon | `user_scan/social/mastodon.py` | `validate_mastodon()` |
| Telegram | `user_scan/social/telegram.py` | `validate_telegram()` |
| Pinterest | `user_scan/social/pinterest.py` | `validate_pinterest()` |
| LinkedIn | `user_scan/social/linkedin.py` | `validate_linkedin()` |
| Snapchat | `user_scan/social/snapchat.py` | `validate_snapchat()` |
| TikTok | `user_scan/social/tiktok.py` | `validate_tiktok()` |

**Sources:** [user_scanner/user_scan/social/mastodon.py:1-31](), [README.md:187-200]()

### Creator Category

Content creation and streaming platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Twitch | `user_scan/creator/twitch.py` | `validate_twitch()` |
| Medium | `user_scan/creator/medium.py` | `validate_medium()` |
| Hashnode | `user_scan/creator/hashnode.py` | `validate_hashnode()` |
| YouTube | `user_scan/creator/youtube.py` | `validate_youtube()` |
| Patreon | `user_scan/creator/patreon.py` | `validate_patreon()` |
| Substack | `user_scan/creator/substack.py` | `validate_substack()` |
| Dev.to | `user_scan/creator/devto.py` | `validate_devto()` |
| Vimeo | `user_scan/creator/vimeo.py` | `validate_vimeo()` |

**Sources:** [user_scanner/user_scan/creator/twitch.py:1-83](), [README.md:187-200]()

### Gaming Category

Gaming platforms, services, and communities.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Roblox | `user_scan/gaming/roblox.py` | `validate_roblox()` |
| Battle.net | `user_scan/gaming/battlenet.py` | `validate_battlenet()` |
| Chess.com | `user_scan/gaming/chess.py` | `validate_chess()` |
| Lichess | `user_scan/gaming/lichess.py` | `validate_lichess()` |
| Steam | `user_scan/gaming/steam.py` | `validate_steam()` |
| Minecraft | `user_scan/gaming/minecraft.py` | `validate_minecraft()` |
| Epic Games | `user_scan/gaming/epic.py` | `validate_epic()` |
| Xbox Live | `user_scan/gaming/xbox.py` | `validate_xbox()` |
| PlayStation Network | `user_scan/gaming/psn.py` | `validate_psn()` |

**Sources:** [user_scanner/user_scan/gaming/roblox.py:1-55](), [user_scanner/user_scan/gaming/battlenet.py:1-72](), [README.md:187-200]()

### Community Category

Forums, Q&A sites, and community platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Stack Overflow | `user_scan/community/stackoverflow.py` | `validate_stackoverflow()` |
| Hacker News | `user_scan/community/hackernews.py` | `validate_hackernews()` |
| Lemmy | `user_scan/community/lemmy.py` | `validate_lemmy()` |
| Quora | `user_scan/community/quora.py` | `validate_quora()` |

**Sources:** [README.md:187-200]()

### Music Category

Music streaming and production platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| Spotify | `user_scan/music/spotify.py` | `validate_spotify()` |
| SoundCloud | `user_scan/music/soundcloud.py` | `validate_soundcloud()` |
| Bandcamp | `user_scan/music/bandcamp.py` | `validate_bandcamp()` |

**Sources:** [README.md:187-200]()

### Adult Category

Adult content platforms.

| Platform | Module Path | Function Name |
|----------|-------------|---------------|
| OnlyFans | `user_scan/adult/onlyfans.py` | `validate_onlyfans()` |
| Pornhub | `user_scan/adult/pornhub.py` | `validate_pornhub()` |

**Sources:** [README.md:187-200]()

---

## Validation Function Patterns

The codebase employs different validation patterns depending on the complexity of the platform's API.

```mermaid
graph TD
    MODULE["Module File"]
    
    subgraph "Email Modules (Async)"
        ASYNC_INTERNAL["async def _check(email)"]
        ASYNC_PUBLIC["async def validate_platform(email)"]
        
        ASYNC_INTERNAL -->|"called by"| ASYNC_PUBLIC
    end
    
    subgraph "Username Modules (Sync)"
        STATUS["status_validate()"]
        GENERIC["generic_validate()"]
        CUSTOM["Custom logic"]
        
        VALIDATE_USER["def validate_platform(user)"]
        
        STATUS -->|"option 1"| VALIDATE_USER
        GENERIC -->|"option 2"| VALIDATE_USER
        CUSTOM -->|"option 3"| VALIDATE_USER
    end
    
    MODULE -->|"email scan"| ASYNC_PUBLIC
    MODULE -->|"user scan"| VALIDATE_USER
```

### Email Module Pattern

Email modules use an internal async `_check()` function wrapped by the public `validate_*()` function:

- **Internal function:** `async def _check(email: str) -> Result`
- **Public function:** `async def validate_{platform}(email: str) -> Result`

Example from [user_scanner/email_scan/social/x.py:4-42]():
```python
async def _check(email):
    # Implementation logic
    ...

async def validate_x(email: str) -> Result:
    return await _check(email)
```

### Username Module Pattern

Username modules typically use helper functions from `orchestrator` or implement custom logic:

- **status_validate:** For simple HTTP status code checks (404=available, 200=taken)
- **generic_validate:** For custom response processing via processor callbacks
- **Custom logic:** For complex multi-step validation flows

Example from [user_scanner/user_scan/social/mastodon.py:5-18]():
```python
def validate_mastodon(user: str) -> Result:
    # Input validation
    if not (3 <= len(user) <= 30):
        return Result.error("Length must be 3-30 characters")
    
    url = f"https://mastodon.social/api/v1/accounts/lookup?acct={user}"
    return status_validate(url, available=404, taken=200, ...)
```

**Sources:** [user_scanner/email_scan/social/x.py:4-42](), [user_scanner/user_scan/social/mastodon.py:5-18](), [user_scanner/user_scan/gaming/battlenet.py:7-59]()

---

## Category-to-Code Mapping

The following diagram shows how CLI category flags map to filesystem directories and how the module loading system discovers them.

```mermaid
graph TB
    CLI_FLAG["-c dev<br/>CLI Category Flag"]
    
    subgraph "helpers.load_categories()"
        LOAD_CAT["load_categories(is_email)"]
        PATH_DETECT["Detects 'email_scan'<br/>or 'user_scan' in path"]
    end
    
    subgraph "Filesystem"
        EMAIL_DEV["email_scan/dev/"]
        USER_DEV["user_scan/dev/"]
        
        EMAIL_MODS["github.py<br/>gitlab.py<br/>leetcode.py"]
        USER_MODS["github.py<br/>gitlab.py<br/>replit.py"]
        
        EMAIL_DEV --> EMAIL_MODS
        USER_DEV --> USER_MODS
    end
    
    subgraph "Module Loading"
        LOAD_MODS["helpers.load_modules()"]
        INSPECT["Introspects for<br/>validate_* functions"]
    end
    
    CLI_FLAG --> LOAD_CAT
    LOAD_CAT --> PATH_DETECT
    PATH_DETECT -->|"is_email=True"| EMAIL_DEV
    PATH_DETECT -->|"is_email=False"| USER_DEV
    
    EMAIL_DEV --> LOAD_MODS
    USER_DEV --> LOAD_MODS
    LOAD_MODS --> INSPECT
    
    INSPECT -->|"returns"| FUNC_LIST["List of module objects<br/>with validate_* functions"]
```

**Sources:** [README.md:187-200]()

---

## Platform Count Summary

The following table summarizes the approximate number of supported platforms by category and scan type as of version 1.3.0:

| Category | Email Scan | Username Scan | Total |
|----------|------------|---------------|-------|
| Dev | 14 | 11 | 25 |
| Social | 11 | 10 | 21 |
| Creator | 8 | 8 | 16 |
| Gaming | 0 | 9 | 9 |
| Community | 0 | 4 | 4 |
| Pipeline | 4 | 0 | 4 |
| News | 3 | 0 | 3 |
| Music | 0 | 3 | 3 |
| Shopping | 3 | 0 | 3 |
| Sports | 2 | 0 | 2 |
| Adult | 2 | 2 | 4 |
| **Total** | **~47** | **~47** | **~94** |

**Note:** The exact count varies as new modules are continuously added. The README references "100+ platforms" to account for ongoing development.

**Sources:** [README.md:15-19](), [pyproject.toml:7]()

---

## Module Discovery Process

The engine uses Python's introspection capabilities to discover and load modules dynamically without requiring manual registration.

```mermaid
graph LR
    START["Scan Request"]
    
    subgraph "Discovery Phase"
        CATEGORY["helpers.load_categories()"]
        ITERATE["Iterate category directories"]
        IMPORT["Import .py files"]
        INSPECT["Inspect for validate_* functions"]
    end
    
    subgraph "Validation Phase"
        CHECK["Check callable"]
        SIGNATURE["Verify signature"]
        COLLECT["Collect into list"]
    end
    
    subgraph "Execution Phase"
        ENGINE["engine.check_category()"]
        GATHER["asyncio.gather()"]
        RESULTS["List of Results"]
    end
    
    START --> CATEGORY
    CATEGORY --> ITERATE
    ITERATE --> IMPORT
    IMPORT --> INSPECT
    
    INSPECT --> CHECK
    CHECK --> SIGNATURE
    SIGNATURE --> COLLECT
    
    COLLECT --> ENGINE
    ENGINE --> GATHER
    GATHER --> RESULTS
```

**Key Functions:**
- `helpers.load_categories()` - Discovers category directories
- `helpers.load_modules()` - Loads all modules in a category
- Function naming convention: `validate_{platform_name}`

**Sources:** [README.md:187-200]()

---

## Usage Examples

### Scan All Platforms in Dev Category

```bash
user-scanner -u john_doe -c dev
```

This loads all modules in `user_scan/dev/` and executes each `validate_*()` function concurrently.

### Scan Single Platform

```bash
user-scanner -e test@example.com -m github
```

This loads only `email_scan/dev/github.py` and executes `validate_github()`.

### List Available Categories

Categories are automatically discovered from the directory structure. To see which categories contain modules:

```bash
user-scanner --list-categories  # (if implemented)
```

**Sources:** [README.md:63-94]()

---

## Adding New Platforms

To add support for a new platform:

1. Create a new `.py` file in the appropriate category directory
2. Implement `validate_{platform}(target: str) -> Result`
3. Follow the async pattern for email modules or sync pattern for username modules
4. No registration or configuration required—the module is automatically discovered

For detailed implementation guidance, see [Module Development Guide](#8).

**Sources:** [README.md:183-203]()