<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nvidia-retimer · page 4 Inventory Subsystem · fetched 2026-11-22 -->

# Inventory Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inventory/retimer.hpp](inventory/retimer.hpp)
- [inventory/rt_manager.cpp](inventory/rt_manager.cpp)

</details>



The inventory subsystem (`inventory/`) is responsible for dynamically discovering and instantiating OpenBMC D-Bus inventory objects for NVIDIA PCIe retimers. By parsing configuration files and querying underlying hardware metrics, the subsystem populates the D-Bus object tree with standard OpenBMC inventory interfaces, asset data, and operational statuses.

For details on individual child topics, see:
- [RtManager and Retimer Objects](#4.1)
- [Hardware Query Utilities (rt_util.hpp)](#4.2)

---

## 4.1. RtManager and Retimer Objects

The `RtManager` class acts as the orchestrator for inventory creation, reading configuration parameters from `rt_config.json` to map physical retimer bus and address locations [inventory/rt_manager.cpp:35-44](). For each entry defined in the JSON file, `RtManager` constructs a `Retimer` object mapped to a unique D-Bus path under the base inventory namespace [inventory/rt_manager.cpp:45-70]().

The `Retimer` class inherits from a composite D-Bus server object type (`RtInherit`) which implements multiple standard OpenBMC D-Bus interfaces including `OperationalStatus`, `Item`, `Chassis`, `Asset`, and `Definitions` [inventory/retimer.hpp:38-44](). It also inherits from the `Util` class to query physical hardware properties during initialization [inventory/retimer.hpp:49]().

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
        A["rt_config.json"] -->|parsed by| B["RtManager::RtManager() [inventory/rt_manager.cpp:35]"]
        B -->|iterates 'RT' array| C["Retimer Instance [inventory/retimer.hpp:59]"]
        C -->|inherits| D["RtInherit [inventory/retimer.hpp:38]"]
        D -->|implements| E["OperationalStatus / Item / Chassis / Asset / Definitions"]
        C -->|invokes| F["Util [inventory/retimer.hpp:49]"]
    end
```

Sources: `inventory/rt_manager.cpp:35-76`, `inventory/retimer.hpp:38-88`

For detailed information on `rt_config.json` parsing, object inheritance hierarchies, the `main.cpp` bootstrap flow, and systemd service integration (`nvidia-retimer.service`), see [RtManager and Retimer Objects](#4.1).

---

## 4.2. Hardware Query Utilities (`rt_util.hpp`)

Hardware metrics such as serial numbers, part numbers, model names, and firmware versions cannot always be fetched purely through static configuration. The `Util` base class provides foundational utility functions to interact with the underlying OS environment, execute helper binaries, and parse command outputs [inventory/retimer.hpp:49]().

Key capabilities provided in this utility layer include file loading helpers (`loadJSONFile`), shell command execution wrappers (`executeCmd` via `popen`), string sanitization (`stripUnicode`), and execution routines targeting hardware query tools like `aries-info`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        U["Util Class [inventory/retimer.hpp:49]"] -->|loads config| L["loadJSONFile()"]
        U -->|executes commands| E["executeCmd() / popen()"]
        U -->|cleans strings| S["stripUnicode()"]
        E -->|invokes binary| AI["aries-info"]
    end
```

Sources: `inventory/retimer.hpp:49`, `inventory/rt_util.hpp`

For comprehensive details on utility functions, command wrapping, and hardware property extraction logic, see [Hardware Query Utilities (rt_util.hpp)](#4.2).

---

