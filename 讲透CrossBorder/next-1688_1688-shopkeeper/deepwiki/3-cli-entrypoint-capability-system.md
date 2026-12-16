<!-- source: DeepWiki mcp.deepwiki.com · repo next-1688/1688-shopkeeper · page 3 CLI Entrypoint & Capability System · fetched 2026-11-17 -->

# CLI Entrypoint & Capability System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli.py](cli.py)
- [scripts/_auth.py](scripts/_auth.py)
- [scripts/capabilities/__init__.py](scripts/capabilities/__init__.py)

</details>



The `1688-shopkeeper` system is designed as a modular command-line interface where `cli.py` acts as a unified entrypoint. It utilizes a dynamic discovery mechanism to register capabilities (sub-commands) from the filesystem, ensuring that new features can be added by simply placing them in the designated directory structure.

### Unified Entrypoint: cli.py

`cli.py` is the primary interface for both human users and AI agents. It handles the initial environment setup, including adding the `scripts/` directory to the Python path [cli.py:32-33](), and routes execution to specific capability modules.

#### Dynamic Capability Discovery
The system does not hardcode its list of commands. Instead, it uses `_discover_capabilities()` to scan the `scripts/capabilities/` directory [cli.py:36-56](). 

1.  **Scanning**: It iterates through subdirectories in `scripts/capabilities/` [cli.py:44]().
2.  **Validation**: It looks for a `cmd.py` file within each subdirectory [cli.py:45-46]().
3.  **Registration**: It imports the module and registers the command name, defaulting to the directory name unless a `COMMAND_NAME` attribute is explicitly defined in the module [cli.py:48-52]().

#### Command Routing & Execution
When a command is invoked (e.g., `python3 cli.py search`), `cli.py` performs the following:
1.  Discovers available modules.
2.  Validates that the requested command exists in the discovered map [cli.py:80-83]().
3.  Adjusts `sys.argv` to strip the entrypoint script name and passes control to the `main()` function of the discovered module [cli.py:87-90]().

**Sources:** [cli.py:1-95]()

---

### Standardized Output Schema

All capabilities are required to return a standardized JSON object to ensure consistency when consumed by AI agents or downstream UI components [cli.py:23-25]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `success` | `bool` | Indicates if the operation completed without fatal errors. |
| `markdown` | `str` | A human-readable summary of the result, used for direct display. |
| `data` | `dict` | Structured machine-readable data for further processing or agent analysis. |

**Sources:** [cli.py:23-25](), [cli.py:70-74]()

---

### System Flow: From Command to Capability

The following diagram illustrates how a natural language intent or CLI command is translated into a specific code execution path.

**Capability Routing Logic**
```mermaid
graph TD
    User["User/Agent Command"] -- "python3 cli.py <cmd>" --> Entry["cli.py (Main Entry)"]
    Entry -- "Scan scripts/capabilities/" --> Discovery["_discover_capabilities()"]
    Discovery -- "Import cmd.py" --> Registry["Command Registry Map"]
    
    Entry -- "Route sys.argv[1]" --> Registry
    Registry -- "search" --> SearchCmd["capabilities.search.cmd:main()"]
    Registry -- "publish" --> PublishCmd["capabilities.publish.cmd:main()"]
    Registry -- "shops" --> ShopsCmd["capabilities.shops.cmd:main()"]
    
    SearchCmd --> Output["Standard JSON Output"]
    PublishCmd --> Output
    ShopsCmd --> Output
```
**Sources:** [cli.py:36-56](), [cli.py:77-93]()

---

### Registered Capabilities

The system currently supports the following core capabilities. Each is implemented as a standalone module within `scripts/capabilities/`.

*   **[Search Capability](#3.1)**: Search for products on 1688 with channel-specific filtering (e.g., Douyin, Pinduoduo).
*   **[Product Detail Capability](#3.2)**: Retrieve deep metadata for specific items, including SKUs and pricing.
*   **[Publish (铺货) Capability](#3.3)**: A two-phase pipeline to list 1688 products to downstream stores.
*   **[Shops Capability](#3.4)**: Manage and check the status of authorized downstream store bindings.
*   **[Opportunities Capability](#3.5)**: Access the "Business Opportunity Hotlist" for trending products.
*   **[Trend Capability](#3.6)**: Analyze category trends, supply/demand ratios, and price distributions.
*   **[Shop Daily Report Capability](#3.7)**: Generate comprehensive performance reports and health scores for stores.
*   **[Configure & Check Capabilities](#3.8)**: Manage Access Key (AK) authentication and system connectivity.

---

### Authentication Integration

Capabilities do not handle authentication individually. Instead, they rely on the core infrastructure in `scripts/_auth.py`. When a capability makes an API request, it utilizes `get_auth_headers()` to generate the necessary `x-csk-*` headers [scripts/_auth.py:180-204]().

**Authentication Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        AK["Access Key / Credentials"]
        Sign["Request Signing"]
    end

    subgraph "Code Entity Space"
        ENV["ALI_1688_AK (Env Var)"]
        AuthMod["scripts/_auth.py"]
        SignFunc["build_signature()"]
        Config["openclaw.json"]
    end

    AK -.-> ENV
    AK -.-> Config
    ENV --> AuthMod
    Config --> AuthMod
    AuthMod --> SignFunc
    SignFunc -.-> Sign
```
**Sources:** [scripts/_auth.py:62-67](), [scripts/_auth.py:110-177](), [scripts/_auth.py:180-204]()

---

