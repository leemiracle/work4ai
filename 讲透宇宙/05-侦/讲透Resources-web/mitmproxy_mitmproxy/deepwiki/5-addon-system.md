<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · page 5 Addon System · fetched 2026-11-16 -->

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addonmanager.py](mitmproxy/addonmanager.py)
- [mitmproxy/addons/errorcheck.py](mitmproxy/addons/errorcheck.py)
- [mitmproxy/addons/script.py](mitmproxy/addons/script.py)
- [mitmproxy/hooks.py](mitmproxy/hooks.py)
- [mitmproxy/master.py](mitmproxy/master.py)
- [mitmproxy/test/taddons.py](mitmproxy/test/taddons.py)
- [test/mitmproxy/addons/test_errorcheck.py](test/mitmproxy/addons/test_errorcheck.py)
- [test/mitmproxy/addons/test_script.py](test/mitmproxy/addons/test_script.py)
- [test/mitmproxy/proxy/test_server.py](test/mitmproxy/proxy/test_server.py)
- [test/mitmproxy/test_addonmanager.py](test/mitmproxy/test_addonmanager.py)

</details>



The mitmproxy addon system provides an extensible framework for adding and customizing functionality. It allows both built-in and user-defined components to hook into the proxy's event lifecycle, define commands, and manipulate traffic flows. This page explains how the addon system works internally, how addons are managed, and how they interact with the rest of mitmproxy.

For detailed information on specific sub-topics, see the child pages:
- Addon Architecture and Lifecycle: [Addon Architecture and Lifecycle](#5.1)
- Core Built-in Addons: [Core Built-in Addons](#5.2)
- Script System: [Script System](#5.3)
- Flow Filtering and Manipulation: [Flow Filtering and Manipulation](#5.4)

## Core Components of the Addon System

The addon system consists of several key classes and modules that work together to provide extensibility:

### Addon System Architecture
The following diagram bridges the high-level concepts to the specific classes in the codebase.

```mermaid
graph TD
    subgraph "Addon System Core (mitmproxy/)"
        Master["Master [mitmproxy/master.py:19]"] -- "owns" --> AddonManager["AddonManager [mitmproxy/addonmanager.py:131]"]
        Master -- "owns" --> CommandManager["CommandManager [mitmproxy/command.py]"]
        
        AddonManager -- "manages" --> Addon["Addon (Any Class)"]
        AddonManager -- "manages" --> ScriptLoader["ScriptLoader [mitmproxy/addons/script.py:153]"]
        
        ScriptLoader -- "spawns" --> Script["Script [mitmproxy/addons/script.py:78]"]
        Script -- "loads" --> UserModule["User Module (Python Script)"]
        
        Addon -- "defines" --> Hook["Hook Methods (e.g. request(), response())"]
        Addon -- "registers" --> Command["@command.command [mitmproxy/command.py]"]
        
        CommandManager -- "dispatches" --> Command
    end
```
Sources: 
- [mitmproxy/master.py:33-35]()
- [mitmproxy/addonmanager.py:131-136]()
- [mitmproxy/addons/script.py:153-160]()
- [mitmproxy/addons/script.py:78-80]()

### AddonManager
The `AddonManager` class defined in `mitmproxy/addonmanager.py` is the central orchestrator [mitmproxy/addonmanager.py:131-136](). It maintains the active addon `chain` and a `lookup` table for quick access by name. It handles:
1. **Registration**: Validating and adding new addons via `register()` and `add()` [mitmproxy/addonmanager.py:158-205]().
2. **Event Propagation**: Dispatching lifecycle hooks (`load`, `running`, `done`) and flow-specific hooks (`request`, `response`) [mitmproxy/addonmanager.py:232-262]().
3. **Hierarchy Management**: Recursively traversing nested sub-addons using `traverse()` [mitmproxy/addonmanager.py:110-117]().

Sources:
- [mitmproxy/addonmanager.py:110-117]()
- [mitmproxy/addonmanager.py:131-136]()
- [mitmproxy/addonmanager.py:158-205]()
- [mitmproxy/addonmanager.py:232-262]()

### Command System Integration
Commands are decorated functions exposed to the user interface and other addons. The `CommandManager` instance owned by `Master` collects these commands from registered addons during the loading phase [mitmproxy/master.py:34](), [mitmproxy/addonmanager.py:194]().

Sources:
- [mitmproxy/master.py:34]()
- [mitmproxy/addonmanager.py:194]()

## Addon Lifecycle

Each addon follows a strict lifecycle managed by `Master` and `AddonManager`.

### Lifecycle Sequence
The following diagram maps the logical lifecycle to the internal hook classes and method calls.

```mermaid
sequenceDiagram
    participant M as Master [mitmproxy/master.py:19]
    participant AM as AddonManager [mitmproxy/addonmanager.py:131]
    participant A as Addon (User Code)

    M->>AM: "add(addon)" [mitmproxy/addonmanager.py:203]
    AM->>A: "invoke load(Loader)" [LoadHook] [mitmproxy/addonmanager.py:189]
    Note over A: loader.add_option(), loader.add_command()
    
    M->>AM: "_configure_all(updated)" [mitmproxy/addonmanager.py:138]
    AM->>A: "invoke configure(updated)" [ConfigureHook] [mitmproxy/addonmanager.py:232]
    
    M->>AM: "trigger_event(RunningHook)" [mitmproxy/master.py:104]
    AM->>A: "invoke running()" [mitmproxy/addonmanager.py:246]
    
    rect loop ["Traffic Loop"]
        M->>AM: "handle_lifecycle(FlowHook)" [mitmproxy/master.py:145]
        AM->>A: "invoke request(flow) / response(flow)" [mitmproxy/addonmanager.py:246]
    end
    
    M->>AM: "done()" [mitmproxy/master.py:106]
    AM->>A: "invoke done()" [DoneHook] [mitmproxy/addonmanager.py:246]
```
Sources:
- [mitmproxy/master.py:19-22]()
- [mitmproxy/addonmanager.py:131-136]()
- [mitmproxy/addonmanager.py:203-205]()
- [mitmproxy/addonmanager.py:189]()
- [mitmproxy/addonmanager.py:138-140]()
- [mitmproxy/addonmanager.py:232-235]()
- [mitmproxy/master.py:104-105]()
- [mitmproxy/addonmanager.py:246-249]()
- [mitmproxy/master.py:145]()
- [mitmproxy/master.py:106-108]()

### Hook Execution and Safety
Hooks can be triggered synchronously via `trigger()` or asynchronously via `trigger_event()` [mitmproxy/addonmanager.py:232-246](). The `safecall()` context manager catches exceptions and ensures that errors in individual addons are logged without crashing the entire proxy process [mitmproxy/addonmanager.py:44-60]().

For detailed documentation, see [Addon Architecture and Lifecycle](#5.1).

Sources:
- [mitmproxy/addonmanager.py:44-60]()
- [mitmproxy/addonmanager.py:232-246]()

## The Script System

The `ScriptLoader` class in `mitmproxy/addons/script.py` manages loading user Python scripts as active addons [mitmproxy/addons/script.py:153-156](). 

- **Loading**: `load_script()` utilizes `importlib.machinery.SourceFileLoader` to load modules dynamically [mitmproxy/addons/script.py:23-38]().
- **Reloading**: The `Script` class runs an asynchronous `watcher()` task that polls file modification times (`mtime`) and reloads modules automatically [mitmproxy/addons/script.py:78-150]().
- **Command Execution**: The `script_run` command executes a script against a sequence of flows [mitmproxy/addons/script.py:168-189]().

For details, see [Script System](#5.3).

Sources:
- [mitmproxy/addons/script.py:23-38]()
- [mitmproxy/addons/script.py:78-150]()
- [mitmproxy/addons/script.py:153-156]()
- [mitmproxy/addons/script.py:168-189]()

## Core Built-in Addons and Flow Manipulation

Mitmproxy ships with standard built-in addons that handle foundational features, such as `Core` (`mitmproxy/addons/core.py`), which implements core commands like `set`, `flow.resume`, `flow.mark`, and `flow.kill`. 

For comprehensive documentation on built-in addons, see [Core Built-in Addons](#5.2). For details on filtering and data manipulation APIs, see [Flow Filtering and Manipulation](#5.4).

Sources:
- [mitmproxy/master.py:33-40]()

## Summary of Child Pages

- Addon Architecture and Lifecycle: [Addon Architecture and Lifecycle](#5.1)
- Core Built-in Addons: [Core Built-in Addons](#5.2)
- Script System: [Script System](#5.3)
- Flow Filtering and Manipulation: [Flow Filtering and Manipulation](#5.4)

---

