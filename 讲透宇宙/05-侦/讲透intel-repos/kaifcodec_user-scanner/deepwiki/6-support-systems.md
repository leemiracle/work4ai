<!-- source: DeepWiki mcp.deepwiki.com · repo kaifcodec/user-scanner · page 6 Support Systems · fetched 2026-11-19 -->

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

