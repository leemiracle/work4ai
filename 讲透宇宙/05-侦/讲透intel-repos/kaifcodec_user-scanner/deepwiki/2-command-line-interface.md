<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 2 Command Line Interface · fetched 2026-11-19 -->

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

