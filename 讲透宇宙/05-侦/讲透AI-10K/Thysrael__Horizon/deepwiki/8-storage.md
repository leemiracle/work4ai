<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 8 Storage · fetched 2026-11-19 -->

# Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/storage/manager.py](src/storage/manager.py)
- [tests/test_storage.py](tests/test_storage.py)

</details>



The `StorageManager` class, located in `src/storage/manager.py`, is the central authority for file-based persistence in Horizon. It handles the lifecycle of the application's configuration, generated Markdown summaries, and email subscriber state.

---

## Role in the System

`StorageManager` is typically instantiated early in the application lifecycle (e.g., within `src/main.py`) and passed as a dependency to the `HorizonOrchestrator`. It ensures that all data-related operations follow consistent pathing and safety rules.

**Diagram: StorageManager in the Horizon lifecycle**

```mermaid
sequenceDiagram
    participant CLI as "src/main.py"
    participant SM as "StorageManager"
    participant ORCH as "HorizonOrchestrator"
    participant SUM as "DailySummarizer"
    participant EMAIL as "EmailManager"

    CLI->>SM: "StorageManager(data_dir='data')"
    Note over SM: creates data/ and data/summaries/
    CLI->>SM: "load_config()"
    SM-->>CLI: "Config (Pydantic model + Env expansion)"
    CLI->>ORCH: "HorizonOrchestrator(config, storage)"
    ORCH->>SUM: "generate_summary(items, date, lang)"
    SUM-->>ORCH: "markdown: str"
    ORCH->>SM: "save_daily_summary(date, markdown, language)"
    SM-->>ORCH: "filepath: Path"
    ORCH->>EMAIL: "send_daily_summary(...)"
    EMAIL->>SM: "load_subscribers()"
    SM-->>EMAIL: "list[str]"
```

Sources: [src/storage/manager.py:63-72](), [src/storage/manager.py:74-100](), [src/storage/manager.py:124-130]()

---

## Constructor and Initialization

The `StorageManager` constructor establishes the base directories required for operation.

- **`data_dir`**: Defaults to `"data"`. This is the root for all persistent state [src/storage/manager.py:66-67]().
- **`config_path`**: Defaults to `data/config.json` unless explicitly overridden [src/storage/manager.py:68-68]().
- **Directory Creation**: It automatically creates `data/` and `data/summaries/` using `mkdir(parents=True, exist_ok=True)` [src/storage/manager.py:71-72]().

Sources: [src/storage/manager.py:66-72]()

---

## Configuration Management

### Environment Variable Expansion
Before the configuration is validated by Pydantic, `StorageManager` performs a recursive expansion of environment variables using the internal `_expand_env_vars` helper [src/storage/manager.py:92-92]().

- **Pattern**: It identifies variables using the `${VAR_NAME}` syntax via the `_ENV_VAR_PATTERN` regex [src/storage/manager.py:18-18]().
- **Recursion**: The function traverses nested dictionaries, lists, and tuples to find string leaves [src/storage/manager.py:43-53]().
- **Safety**: If a variable is not found in the environment, the placeholder is left unchanged (e.g., `${MISSING}`) to ensure clear error messages during downstream validation rather than silent failures [src/storage/manager.py:35-37]().

### `load_config()`
1. **File Loading**: Reads the JSON file from `self.config_path` [src/storage/manager.py:82-83]().
2. **Expansion**: Applies `_expand_env_vars` to the raw dictionary [src/storage/manager.py:92-92]().
3. **Validation**: Uses `Config.model_validate(data)` to convert the dictionary into a type-safe Pydantic model [src/storage/manager.py:95-95]().
4. **Error Handling**: Raises `ConfigError` for both `JSONDecodeError` and Pydantic `ValidationError` [src/storage/manager.py:85-87](), [src/storage/manager.py:97-100]().

### `save_config()`
Persists a `Config` object back to disk, primarily used by the `horizon-wizard`.
- **Backup**: If `backup=True` and the file exists, it creates a `config.json.bak` copy using `shutil.copy2` [src/storage/manager.py:114-115]().
- **Atomic Write**: Uses `_atomic_write_text` to prevent file corruption during power failures or crashes [src/storage/manager.py:120-120]().

Sources: [src/storage/manager.py:18-54](), [src/storage/manager.py:74-122]()

---

## Summary and Subscriber Persistence

### Daily Summaries
The `save_daily_summary()` method enforces a strict naming convention for output files.
- **Filename**: `horizon-{date}-{language}.md` [src/storage/manager.py:125-125]().
- **Path Security**: It uses `safe_output_path()` to ensure that the provided filename does not use directory traversal (e.g., `../../`) to escape the `summaries/` directory [src/storage/manager.py:21-27](), [src/storage/manager.py:126-126]().

### Subscriber Management
Used by the `EmailManager` to track subscription requests received via IMAP.
- **Data Format**: Subscribers are stored as a simple JSON list of email strings in `data/subscribers.json` [src/storage/manager.py:134-134]().
- **`load_subscribers()`**: Returns the list or an empty list if the file is missing or corrupted [src/storage/manager.py:132-142]().
- **`add_subscriber()` / `remove_subscriber()`**: Idempotent operations that modify the list and trigger an atomic save via `_save_subscribers()` [src/storage/manager.py:144-156]().

Sources: [src/storage/manager.py:21-27](), [src/storage/manager.py:124-130](), [src/storage/manager.py:132-161]()

---

## Data Entity Mapping

**Diagram: Mapping Storage entities to Code symbols**

```mermaid
graph TD
    subgraph "File System (Natural Space)"
        D_DIR["data/"]
        S_DIR["data/summaries/"]
        C_FILE["config.json"]
        SUB_FILE["subscribers.json"]
    end

    subgraph "Code Entities (Logic Space)"
        SM["StorageManager Class"]
        CONF_MOD["Config Pydantic Model"]
        EXP_FN["_expand_env_vars()"]
        SAVE_SUM["save_daily_summary()"]
        SUB_MGT["add_subscriber() / remove_subscriber()"]
        SAFE_P["safe_output_path()"]
    end

    SM -- "initializes" --> D_DIR
    SM -- "initializes" --> S_DIR
    SM -- "invokes" --> EXP_FN
    EXP_FN -- "populates" --> CONF_MOD
    CONF_MOD -- "serializes to" --> C_FILE
    SAVE_SUM -- "uses" --> SAFE_P
    SAFE_P -- "writes to" --> S_DIR
    SUB_MGT -- "manages" --> SUB_FILE
```

Sources: [src/storage/manager.py:63-72](), [src/storage/manager.py:124-130](), [src/storage/manager.py:144-161]()

---

## Public API Summary

| Method | Parameters | Return | Description |
|:---|:---|:---|:---|
| `load_config` | None | `Config` | Loads, expands `${VAR}`, and validates `config.json` [src/storage/manager.py:74-100](). |
| `save_config` | `config, backup=True` | `Path` | Saves config with optional `.bak` creation [src/storage/manager.py:102-122](). |
| `save_daily_summary` | `date, markdown, language` | `Path` | Saves MD file with standardized naming [src/storage/manager.py:124-130](). |
| `load_subscribers` | None | `list[str]` | Loads email list from `subscribers.json` [src/storage/manager.py:132-142](). |
| `add_subscriber` | `email_addr` | None | Idempotently adds email to persistence [src/storage/manager.py:144-150](). |
| `remove_subscriber` | `email_addr` | None | Removes email from persistence [src/storage/manager.py:151-157](). |

Sources: [src/storage/manager.py:74-161]()

---

