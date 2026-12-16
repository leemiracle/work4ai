<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 10 Mod System · fetched 2026-11-12 -->

# Mod System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/source/development/data_source.rst](docs/source/development/data_source.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/intro/detail_install.rst](docs/source/intro/detail_install.rst)
- [docs/source/intro/install.rst](docs/source/intro/install.rst)
- [docs/source/intro/overview.rst](docs/source/intro/overview.rst)
- [docs/source/intro/tutorial.rst](docs/source/intro/tutorial.rst)
- [rqalpha/__init__.py](rqalpha/__init__.py)
- [rqalpha/__main__.py](rqalpha/__main__.py)
- [rqalpha/config.yml](rqalpha/config.yml)
- [rqalpha/core/strategy_loader.py](rqalpha/core/strategy_loader.py)
- [rqalpha/data/data_proxy.py](rqalpha/data/data_proxy.py)
- [rqalpha/data/trading_dates_mixin.py](rqalpha/data/trading_dates_mixin.py)
- [rqalpha/environment.py](rqalpha/environment.py)
- [rqalpha/interface.py](rqalpha/interface.py)
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)
- [rqalpha/utils/datetime_func.py](rqalpha/utils/datetime_func.py)
- [tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py](tests/unittest/test_data/test_auto_update_bundle/test_auto_update_bundle_mixin.py)

</details>



The Mod System is a key component of RQAlpha's architecture that provides a modular and extensible framework for customizing the trading engine's behavior. It allows users to easily enable, disable, or configure various modules (mods) to tailor the system to their specific requirements. This page explains how the mod system works, its architecture, and how to create custom mods.

## Overview

RQAlpha's Mod System provides a flexible plugin architecture that enables:

1. Separation of core functionality into modular components
2. Addition of new features without modifying core code
3. Configuration of system behavior through enabling/disabling specific mods
4. Creation of custom mods for specialized functionality

The mod system serves as an extension mechanism for aspects like simulation rules, account handling, risk management, and performance analysis.

```mermaid
graph TD
    Environment["Environment"] -->|contains| ModHandler["ModHandler"]
    Environment -->|contains| EventBus["EventBus"]
    ModHandler -->|loads and manages| ModDict["mod_dict Dictionary"]
    ModDict -->|system mods| SysMods["System Mods"]
    ModDict -->|custom mods| CustomMods["Custom Mods"]
    
    SysMods --> SysAccounts["sys_accounts"]
    SysMods --> SysAnalyser["sys_analyser"]
    SysMods --> SysProgress["sys_progress"]
    SysMods --> SysRisk["sys_risk"]
    SysMods --> SysSimulation["sys_simulation"]
    SysMods --> SysTransactionCost["sys_transaction_cost"]
    SysMods --> SysScheduler["sys_scheduler"]
    
    AbstractMod["AbstractMod Interface"] -.->|implements| ModImplementation["Mod Implementations"]
    ModImplementation -->|includes| SysMods
    ModImplementation -->|includes| CustomMods
    
    Mods["Mods"] -->|subscribe to| EventBus
    EventBus -->|publishes events to| Mods
```

Sources: [rqalpha/mod/__init__.py:1-98](), [rqalpha/environment.py:1-219]()

## ModHandler

The ModHandler is the central component of the Mod System, responsible for loading, initializing, and managing all mods throughout the RQAlpha lifecycle.

### Key Functions

1. **Loading Mods**: Reads the enabled mods from configuration and loads them
2. **Initialization**: Initializes each mod with the environment and its configuration
3. **Startup**: Calls the `start_up` method of each mod to prepare it for execution
4. **Teardown**: Calls the `tear_down` method of each mod when RQAlpha execution ends

```mermaid
sequenceDiagram
    participant Main as "RQAlpha Main"
    participant Env as "Environment"
    participant MH as "ModHandler"
    participant MM as "Mod Module"
    participant MI as "Mod Instance"
    
    Main->>Env: create environment
    Env->>MH: set_env(environment)
    
    loop For each enabled mod in config
        MH->>MH: Get mod configuration
        alt If lib specified in config
            MH->>MM: import_mod(lib)
        else If mod in SYSTEM_MOD_LIST
            MH->>MM: import_mod("rqalpha.mod.rqalpha_mod_" + mod_name)
        else
            MH->>MM: import_mod("rqalpha_mod_" + mod_name)
        end
        MM-->>MH: module
        MH->>MM: load_mod()
        MM-->>MH: mod instance
        MH->>MH: Store mod instance in _mod_dict
    end
    
    MH->>Env: Set mod_dict
    
    Main->>MH: start_up()
    loop For each mod in priority order
        MH->>MI: start_up(env, mod_config)
    end
    
    Note over Main, MI: RQAlpha running...
    
    Main->>MH: tear_down(*args)
    loop For each mod in reverse order
        MH->>MI: tear_down(*args)
        MI-->>MH: result
    end
```

Sources: [rqalpha/mod/__init__.py:29-88]()

## System Mods

RQAlpha comes with a set of built-in mods that provide essential functionality. These are known as "system mods" and are defined in the `SYSTEM_MOD_LIST` in the mod package.

| Mod Name | Purpose |
|----------|---------|
| `sys_accounts` | Manages different account types (stock, future) and their positions |
| `sys_analyser` | Analyzes strategy performance and generates reports |
| `sys_progress` | Displays progress information during execution |
| `sys_risk` | Implements risk management rules |
| `sys_simulation` | Simulates orders execution in backtest |
| `sys_transaction_cost` | Calculates transaction costs (commissions, slippage, etc.) |
| `sys_scheduler` | Schedules functions to run at specific times |

For instance, the `sys_simulation` mod provides simulation capabilities for backtesting, including features like:
- Order matching logic
- Price limits
- Volume limits
- Slippage modeling

Sources: [rqalpha/mod/__init__.py:90-98](), [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:1-111](), [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:1-121]()

## Mod Configuration

Mods are configured through the RQAlpha configuration system. Each mod has its own section in the config, with parameters that control its behavior.

### Configuration Structure

Mod configurations are stored under the `mod` section in the RQAlpha config. Each mod has its own subsection with an `enabled` flag and mod-specific parameters.

```mermaid
graph TD
    Config["RQAlpha Config"] -->|contains| ModConfig["mod Configuration"]
    ModConfig -->|contains| ModEntries["Mod Entries"]
    ModEntries -->|example| SysSimulation["sys_simulation"]
    ModEntries -->|example| SysAccounts["sys_accounts"]
    ModEntries -->|example| CustomMod["custom_mod"]
    
    SysSimulation -->|has attributes| SimAttrs["Attributes"]
    SimAttrs -->|enabled| SimEnabled["enabled: True/False"]
    SimAttrs -->|matching_type| SimMatching["matching_type: 'current_bar'"]
    SimAttrs -->|other| SimOther["Other attributes"]
    
    SysAccounts -->|has attributes| AccAttrs["Attributes"]
    AccAttrs -->|enabled| AccEnabled["enabled: True/False"]
    AccAttrs -->|other| AccOther["Other attributes"]
    
    CustomMod -->|has attributes| CustomAttrs["Attributes"]
    CustomAttrs -->|enabled| CustomEnabled["enabled: True/False"]
    CustomAttrs -->|lib| CustomLib["lib: 'custom_module_path'"]
    CustomAttrs -->|other| CustomOther["Other attributes"]
```

For example, the `sys_simulation` mod has configuration options like:

```python
__config__ = {
    "signal": False,                   # Enable signal mode
    "matching_type": None,             # How orders are matched
    "price_limit": True,               # Enable price limits
    "liquidity_limit": False,          # Limit for low liquidity
    "volume_limit": True,              # Limit order volume
    "volume_percent": 0.25,            # Max volume percent
    "slippage_model": "PriceRatioSlippage",  # Slippage model
    "slippage": 0,                     # Slippage value
    # ... other settings
}
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:19-48](), [rqalpha/mod/__init__.py:29-68]()

### Command Line Integration

Mods can expose parameters to the command line interface for easier configuration. For example, the `sys_simulation` mod adds options like:

- `--signal`: Enable signal mode
- `--slippage`: Set slippage value
- `--slippage-model`: Set slippage model
- `--matching-type`: Set matching type

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/__init__.py:60-111]()

## Creating Custom Mods

Users can create their own mods to extend RQAlpha's functionality. 

### Structure of a Custom Mod

A custom mod consists of at least three components:

1. **Configuration Dictionary**: Defines the mod's parameters and default values
2. **Mod Class**: Implements the `AbstractMod` interface
3. **`load_mod()` Function**: Returns an instance of the mod class

```mermaid
graph TD
    AbstractMod["AbstractMod Interface"] -.->|implements| CustomMod["Custom Mod Class"]
    
    subgraph "Interface Methods"
        StartUp["start_up(env, config)"]
        TearDown["tear_down(*args)"]
    end
    
    CustomMod -->|implements| InterfaceMethods["Interface Methods"]
    
    Config["__config__ Dictionary"] -->|defines| ModConfig["Mod Configuration"]
    CustomMod -->|accesses| ModConfig
    
    LoadMod["load_mod() Function"] -->|returns| CustomMod
    
    EventBus["env.event_bus"] -.->|provides| Events["Events"]
    CustomMod -->|subscribes to| Events
    Events -->|EVENT.BAR| BarEvent["Bar Event"]
    Events -->|EVENT.TICK| TickEvent["Tick Event"]
    Events -->|EVENT.BEFORE_TRADING| BTEvent["Before Trading Event"]
    Events -->|EVENT.AFTER_TRADING| ATEvent["After Trading Event"]
    Events -->|other| OtherEvents["Other Events"]
```

### Implementing a Custom Mod

Here's how to implement a basic custom mod:

1. Create a `__config__` dictionary with your mod's parameters
2. Implement a class that inherits from `AbstractMod`
3. Implement the `start_up` and `tear_down` methods
4. Create a `load_mod` function that returns an instance of your mod class

### Event Integration

Mods can integrate with RQAlpha's event system to respond to various events:

```python
# Example of event subscription in a mod
def start_up(self, env, mod_config):
    self._env = env
    # Subscribe to events
    self._env.event_bus.add_listener(EVENT.BAR, self.on_bar)
    self._env.event_bus.add_listener(EVENT.TICK, self.on_tick)
    self._env.event_bus.add_listener(EVENT.BEFORE_TRADING, self.before_trading)
    self._env.event_bus.add_listener(EVENT.AFTER_TRADING, self.after_trading)
```

The most commonly used events include:
- `EVENT.BAR`: Triggered for each new bar
- `EVENT.TICK`: Triggered for each new tick
- `EVENT.BEFORE_TRADING`: Triggered before trading starts
- `EVENT.AFTER_TRADING`: Triggered after trading ends
- `EVENT.ORDER`: Triggered when an order is created
- `EVENT.TRADE`: Triggered when a trade occurs

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:30-122](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:59-69]()

## Integration Examples

Examining system mods provides good examples of how mods integrate with RQAlpha:

### Broker Registration Example

The `sys_simulation` mod registers custom brokers based on configuration:

```python
def start_up(self, env, mod_config):
    # ... initialization code ...
    
    if mod_config.signal:
        env.set_broker(SignalBroker(env, mod_config))
    else:
        env.set_broker(SimulationBroker(env, mod_config))
        
    event_source = SimulationEventSource(env)
    env.set_event_source(event_source)
    
    # ... additional setup ...
```

### Event Handler Example

The `SimulationBroker` in the `sys_simulation` mod subscribes to events to implement backtesting logic:

```python
def __init__(self, env, mod_config):
    # ... initialization ...
    
    # Subscribe to events
    self._env.event_bus.add_listener(EVENT.BEFORE_TRADING, self.before_trading)
    self._env.event_bus.add_listener(EVENT.BAR, self.on_bar)
    self._env.event_bus.add_listener(EVENT.TICK, self.on_tick)
    self._env.event_bus.add_listener(EVENT.AFTER_TRADING, self.after_trading)
```

Sources: [rqalpha/mod/rqalpha_mod_sys_simulation/mod.py:65-68](), [rqalpha/mod/rqalpha_mod_sys_simulation/simulation_broker.py:56-63]()

## Mod Priority

Mods are loaded in order of their priority, which is specified in the mod configuration:

```python
self._mod_list.sort(key=lambda item: getattr(item[1], "priority", 100))
```

This allows mods to have dependencies on other mods, ensuring they are initialized in the correct order.

Sources: [rqalpha/mod/__init__.py:66]()

## Conclusion

The Mod System is a powerful feature of RQAlpha that provides extensibility and customization. By understanding how mods work, users can:

1. Configure existing system mods to adjust behavior
2. Create custom mods to add new functionality
3. Integrate with RQAlpha's event system to respond to trading events

This modular architecture allows RQAlpha to be tailored to a wide range of trading strategies and requirements.

For information on specific system mods and their capabilities, see the dedicated pages in this wiki for each mod.

---

