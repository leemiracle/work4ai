<!-- source: DeepWiki mcp.deepwiki.com · repo ricequant/rqalpha · page 4 Configuration System · fetched 2026-11-12 -->

# Configuration System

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
- [rqalpha/main.py](rqalpha/main.py)
- [rqalpha/utils/config.py](rqalpha/utils/config.py)

</details>



## Purpose and Scope

The Configuration System provides a flexible, hierarchical mechanism for controlling RQAlpha's behavior through multiple configuration sources. It handles the loading, merging, parsing, and validation of configuration parameters that control all aspects of strategy execution, from data paths and trading periods to mod settings and logging levels.

This document covers configuration file structure, precedence rules, and the loading process. For information about running strategies with different configurations, see [Getting Started](#3). For mod-specific configuration, see [Mod System](#10).

---

## Configuration Architecture Overview

The Configuration System implements a multi-tier merge strategy where configuration parameters can be specified at multiple levels, with each level overriding the previous one.

**Configuration Flow Through RQAlpha**

```mermaid
graph TB
    DefaultConfig["default_config()<br/>rqalpha/config.yml"]
    UserConfig["user_config()<br/>~/.rqalpha/config.yml"]
    ProjectConfig["project_config()<br/>./config.yml"]
    StrategyConfig["code_config()<br/>__config__ in strategy"]
    CLIArgs["CLI Arguments<br/>--start-date, --account, etc"]
    
    ParseConfig["parse_config()<br/>utils/config.py:118"]
    RqAttrDict["RqAttrDict<br/>Configuration Object"]
    MainRun["main.run()<br/>Uses config throughout"]
    
    DefaultConfig --> ParseConfig
    UserConfig --> ParseConfig
    ProjectConfig --> ParseConfig
    StrategyConfig --> ParseConfig
    CLIArgs --> ParseConfig
    
    ParseConfig --> RqAttrDict
    RqAttrDict --> MainRun
    
    MainRun --> Environment["Environment(config)"]
    MainRun --> DataProxy["DataProxy uses config.base"]
    MainRun --> ModHandler["ModHandler uses config.mod"]
    MainRun --> Portfolio["Portfolio uses config.base.accounts"]
    
    style ParseConfig fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RqAttrDict fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/utils/config.py:118-186](), [rqalpha/main.py:133-174]()

---

## Configuration Sources and Precedence

Configuration parameters are merged from five sources in strict precedence order, where later sources override earlier ones:

| Priority | Source | Location | Description |
|----------|--------|----------|-------------|
| 1 (Lowest) | **Default Config** | `rqalpha/config.yml` | Built-in defaults shipped with RQAlpha |
| 2 | **User Config** | `~/.rqalpha/config.yml` | User-wide settings |
| 3 | **Project Config** | `./config.yml` | Project-specific settings in current directory |
| 4 | **Strategy Config** | `__config__` variable in strategy file | Strategy-embedded configuration |
| 5 (Highest) | **CLI Arguments** | Command-line flags | Runtime parameters |

**Configuration Merge Process Diagram**

```mermaid
graph LR
    A["1. default_config()"] --> B["2. deep_update(user_config())"]
    B --> C["3. deep_update(project_config())"]
    C --> D["4. deep_update(code_config())"]
    D --> E["5. deep_update(CLI args)"]
    E --> F["RqAttrDict(final_config)"]
    
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Implementation Details

The merge is performed by `parse_config()` which uses `deep_update()` to recursively merge dictionaries:

```
parse_config() flow:
1. Load default_config() from rqalpha/config.yml
2. deep_update() with user_config() from ~/.rqalpha/config.yml
3. deep_update() with project_config() from ./config.yml
4. deep_update() with code_config() from strategy's __config__
5. deep_update() with CLI arguments (transformed from click options)
6. Parse and validate types (dates, enums, nested objects)
7. Return RqAttrDict instance
```

**Sources:** [rqalpha/utils/config.py:118-186](), [rqalpha/utils/dict_func.py]()

---

## Configuration File Structure

Configuration files use YAML format and are organized into namespaced sections. The primary sections are `base`, `extra`, and `mod`.

### Base Section

The `base` section contains core execution parameters:

```yaml
base:
  # Data and Strategy
  data_bundle_path: ~/.rqalpha/bundle
  strategy_file: strategy.py
  source_code: ~
  
  # Trading Period
  start_date: 2015-06-01
  end_date: 2050-01-01
  frequency: 1d  # '1d' or '1m'
  
  # Execution Mode
  run_type: b  # 'b'=backtest, 'p'=paper, 'r'=live
  
  # Accounts (key = account type, value = starting cash)
  accounts:
    stock: 100000
    future: ~
  
  # Initial Positions
  init_positions: {}  # {order_book_id: quantity}
  
  # Risk Management
  margin_multiplier: 1
  forced_liquidation: true
  
  # Persistence
  persist: false
  persist_mode: real_time  # 'real_time', 'on_crash', 'on_normal_exit'
  
  # Trading Behavior
  round_price: false
  
  # Custom Parameters
  future_info: {}  # Custom commission rates per underlying symbol
  custom_trading_days_a_year: ~
  
  # Advanced
  futures_time_series_trading_parameters: false
  auto_update_bundle: false
  auto_update_bundle_path: ~
```

### Extra Section

The `extra` section configures logging and runtime behavior:

```yaml
extra:
  log_level: info  # 'verbose', 'info', 'warning', 'error'
  log_file: ~
  logger: []  # [[logger_name, level], ...]
  
  context_vars: ~  # JSON or dict to inject into context
  enable_profiler: false
  is_hold: false
  locale: ~
```

### Mod Section

The `mod` section enables/disables mods and sets mod-specific configuration. Each mod has its own namespace:

```yaml
mod:
  sys_accounts:
    enabled: true
    # ... mod-specific config
  
  sys_simulation:
    enabled: true
    matching_type: current_bar
    slippage: 0
    
  sys_analyser:
    enabled: true
    plot: false
    output_file: ~
```

**Sources:** [rqalpha/config.yml:1-65](), [rqalpha/utils/config.py:74-79]()

---

## Strategy-Level Configuration

Strategies can embed configuration directly in the strategy file using the `__config__` variable. This is useful for strategy-specific parameters or for creating self-contained strategies.

### Whitelist Mechanism

Only configuration sections listed in the `whitelist` can be overridden by strategy `__config__`:

```yaml
# In config.yml
whitelist: [base, extra, validator, mod]
```

This prevents strategies from accidentally modifying system-critical settings.

### Example Strategy with __config__

```python
# strategy.py
def init(context):
    context.stock = "000001.XSHE"

def handle_bar(context, bar_dict):
    order_shares(context.stock, 100)

# Strategy-level configuration
__config__ = {
    "base": {
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
        "accounts": {
            "stock": 100000
        }
    },
    "extra": {
        "log_level": "verbose"
    },
    "mod": {
        "sys_analyser": {
            "enabled": True,
            "plot": True
        }
    }
}
```

### code_config() Implementation

The `code_config()` function extracts `__config__` from strategy source code:

```
code_config() process:
1. Read strategy file or use provided source_code
2. Compile source code with exec() in isolated scope
3. Extract __config__ variable from scope
4. Validate against whitelist
5. Return configuration dict for merging
```

**Sources:** [rqalpha/utils/config.py:90-108](), [rqalpha/utils/config.py:133-135]()

---

## CLI Configuration

Command-line arguments provide the highest-precedence configuration mechanism. They use a double-underscore notation to specify nested configuration keys.

### CLI to Config Mapping

CLI arguments use the pattern `--section__key` which maps to `config['section']['key']`:

```bash
# Examples of CLI argument mapping
--base__start_date 2020-01-01        → config.base.start_date
--base__accounts stock 100000        → config.base.accounts.stock
--extra__log_level verbose           → config.extra.log_level
--mod__sys_analyser__plot            → config.mod.sys_analyser.plot
```

### Common CLI Arguments

```bash
# Core execution parameters
rqalpha run \
  -f strategy.py \                    # --base__strategy_file
  -s 2020-01-01 \                     # --base__start_date
  -e 2020-12-31 \                     # --base__end_date
  --account stock 100000 \            # --base__accounts
  -bm 000300.XSHG \                   # Benchmark (stored in config)
  --frequency 1d \                    # --base__frequency
  -d ~/.rqalpha/bundle \              # --base__data_bundle_path
  
  # Output and analysis
  -o result.pkl \                     # Output file
  --plot \                            # --mod__sys_analyser__plot
  --progress \                        # --mod__sys_progress__enabled
  
  # Logging
  --log-level verbose \               # --extra__log_level
  
  # Configuration override
  -c custom_config.yml \              # Load custom config file
  --mod-config sys_analyser.plot true # Dynamic mod config
```

### CLI Argument Processing

```mermaid
graph TB
    Click["Click Commands<br/>@click.option decorators"]
    ArgDict["config_args dict<br/>flat key__key format"]
    Transform["Transform Process"]
    NestedDict["Nested config dict"]
    
    Click --> ArgDict
    ArgDict --> Transform
    
    Transform --> KeySplit["Split keys on '__'"]
    KeySplit --> CreateNested["Create nested structure"]
    CreateNested --> NestedDict
    
    NestedDict --> ParseConfig["parse_config()"]
    
    style Transform fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The transformation happens in `parse_config()` with click_type=True:

```python
# CLI argument: --base__start_date 2020-01-01
# Becomes: config_args['base__start_date'] = '2020-01-01'

# Transform to nested structure:
key_path = 'base__start_date'.split('__')  # ['base', 'start_date']
sub_dict = conf
for p in key_path[:-1]:
    if p not in sub_dict:
        sub_dict[p] = {}
    sub_dict = sub_dict[p]
sub_dict[key_path[-1]] = value
```

**Sources:** [rqalpha/utils/config.py:142-158](), [rqalpha/cmds/run.py]()

---

## Configuration Loading Process

The complete configuration loading and initialization process follows a specific sequence in `main.run()`.

**Configuration Loading Sequence Diagram**

```mermaid
sequenceDiagram
    participant CLI as CLI Entry Point
    participant ParseConfig as parse_config()
    participant MainRun as main.run()
    participant Env as Environment
    participant ModHandler as ModHandler
    
    CLI->>ParseConfig: Call with CLI args
    ParseConfig->>ParseConfig: Load default_config()
    ParseConfig->>ParseConfig: Merge user_config()
    ParseConfig->>ParseConfig: Merge project_config()
    ParseConfig->>ParseConfig: Merge code_config()
    ParseConfig->>ParseConfig: Merge CLI args
    ParseConfig->>ParseConfig: Parse types & validate
    ParseConfig-->>CLI: Return RqAttrDict
    
    CLI->>MainRun: run(config)
    MainRun->>MainRun: set_loggers(config)
    MainRun->>Env: Environment(config)
    MainRun->>ModHandler: ModHandler()
    ModHandler->>ModHandler: Read config.mod.*
    ModHandler->>Env: Register mod components
    MainRun->>MainRun: Initialize data_source
    MainRun->>MainRun: Initialize portfolio
    MainRun->>MainRun: Execute strategy
```

**Sources:** [rqalpha/main.py:133-252](), [rqalpha/utils/config.py:118-186]()

### Step-by-Step Loading Process

1. **parse_config() Entry** [rqalpha/utils/config.py:118]()
   - Receives config_args dict from CLI or programmatic call
   - Initializes with default_config()

2. **Multi-Tier Merge** [rqalpha/utils/config.py:119-123]()
   ```python
   conf = default_config()
   deep_update(user_config(), conf)
   deep_update(project_config(), conf)
   if config_path is not None:
       deep_update(load_yaml(config_path), conf)
   ```

3. **Strategy Config Extraction** [rqalpha/utils/config.py:132-135]()
   ```python
   for k, v in code_config(conf, source_code).items():
       if k in conf['whitelist']:
           deep_update(v, conf[k])
   ```

4. **CLI Argument Application** [rqalpha/utils/config.py:142-158]()
   - Transform flat keys to nested structure
   - Override all previous values

5. **Type Parsing** [rqalpha/utils/config.py:164-177]()
   ```python
   config.base.start_date = pd.Timestamp(config.base.start_date).date()
   config.base.run_type = parse_run_type(config.base.run_type)
   config.base.accounts = parse_accounts(config.base.accounts)
   config.base.persist_mode = parse_persist_mode(config.base.persist_mode)
   ```

6. **RqAttrDict Conversion** [rqalpha/utils/config.py:160]()
   - Convert dict to RqAttrDict for dot-notation access
   - `config.base.start_date` instead of `config['base']['start_date']`

**Sources:** [rqalpha/utils/config.py:118-186]()

---

## Configuration Type Parsing and Validation

After merging all configuration sources, `parse_config()` performs type conversion and validation to ensure configuration values are in the correct format for internal use.

### Type Parsers

**Date Parsing**
```python
# Input: string or datetime
# Output: date object
config.base.start_date = pd.Timestamp(config.base.start_date).date()
config.base.end_date = pd.Timestamp(config.base.end_date).date()
```

**Run Type Parsing** [rqalpha/utils/config.py:255-265]()
```python
# Input: 'b', 'p', or 'r'
# Output: RUN_TYPE enum
parse_run_type(rt_str):
    mapping = {
        "b": RUN_TYPE.BACKTEST,
        "p": RUN_TYPE.PAPER_TRADING,
        "r": RUN_TYPE.LIVE_TRADING,
    }
    return mapping[rt_str]
```

**Accounts Parsing** [rqalpha/utils/config.py:219-233]()
```python
# Input: {account_type: starting_cash} or [(account_type, starting_cash), ...]
# Output: {ACCOUNT_TYPE: float}
parse_accounts(accounts):
    # Convert tuple format to dict
    # Uppercase account types
    # Convert cash to float
    # Return {STOCK: 100000.0, FUTURE: 50000.0}
```

**Init Positions Parsing** [rqalpha/utils/config.py:236-252]()
```python
# Input: "000001.XSHE:1000,IF1701:-1" or [(order_book_id, quantity), ...]
# Output: [(order_book_id, float_quantity), ...]
parse_init_positions(positions):
    # Parse comma-separated format
    # Convert quantities to float
    # Validate format
```

**Persist Mode Parsing** [rqalpha/utils/config.py:268-278]()
```python
# Input: 'real_time', 'on_crash', 'on_normal_exit'
# Output: PERSIST_MODE enum
parse_persist_mode(persist_mode):
    mapping = {
        "real_time": PERSIST_MODE.REAL_TIME,
        "on_crash": PERSIST_MODE.ON_CRASH,
        "on_normal_exit": PERSIST_MODE.ON_NORMAL_EXIT,
    }
    return mapping[persist_mode]
```

**Future Info Parsing** [rqalpha/utils/config.py:189-216]()
```python
# Input: {underlying_symbol: {field: value}}
# Output: Validated and typed future info dict
# Handles: commission_type, open_commission_ratio, close_commission_ratio
```

**Sources:** [rqalpha/utils/config.py:164-178](), [rqalpha/utils/config.py:189-278]()

---

## Mod Configuration

Mods have their own configuration namespace under `config.mod.<mod_name>`. Mod configuration can be specified through any of the standard configuration sources.

### Mod Config Structure

```yaml
mod:
  # System mods
  sys_accounts:
    enabled: true
    financing_rate: 0.0
    
  sys_simulation:
    enabled: true
    matching_type: current_bar
    slippage: 0
    commission_multiplier: 1
    
  sys_analyser:
    enabled: true
    plot: false
    output_file: ~
    report_save_path: ~
    
  sys_risk:
    enabled: true
    # Risk validators configuration
    
  # Custom mods
  custom_mod:
    enabled: true
    lib: path.to.custom_mod  # Only needed if not installed via pip
    custom_param: value
```

### Mod Config Access

Mods receive their configuration in the `start_up()` method:

```python
class CustomMod(AbstractMod):
    def start_up(self, env, mod_config):
        # mod_config contains config.mod.custom_mod
        custom_param = mod_config.custom_param
        if mod_config.enabled:
            # Initialize mod
```

### Dynamic Mod Configuration via CLI

The `--mod-config` CLI option allows dynamic mod configuration:

```bash
# Set mod config at runtime
rqalpha run -f strategy.py \
  --mod-config sys_analyser.plot true \
  --mod-config sys_simulation.slippage 0.01
```

This is processed in `parse_config()`:

```python
mod_configs = config_args.pop('mod_configs', [])
for k, v in mod_configs:
    key = 'mod__{}'.format(k.replace('.', '__'))
    config_args[key] = mod_config_value_parse(v)
```

**Sources:** [rqalpha/utils/config.py:137-140](), [rqalpha/mod_config.yml](), [rqalpha/mod/utils.py]()

---

## Accessing Configuration in Code

Once configuration is loaded and passed to `main.run()`, it becomes available throughout the system in multiple ways.

### Environment Access

The `Environment` singleton holds the configuration and makes it accessible globally:

```python
from rqalpha.environment import Environment

env = Environment.get_instance()
config = env.config

# Access nested config
start_date = config.base.start_date
log_level = config.extra.log_level
accounts = config.base.accounts
```

### Strategy Context Access

Strategies can access configuration through `context.config`:

```python
def init(context):
    # Access strategy file path
    strategy_file = context.config.base.strategy_file
    
    # Access custom parameters
    if hasattr(context.config.base, 'custom_param'):
        param = context.config.base.custom_param
    
    # Check run type
    if context.config.base.run_type == RUN_TYPE.BACKTEST:
        # Backtest-specific logic
```

### RqAttrDict Features

Configuration is stored in `RqAttrDict` which provides both dict-like and attribute-like access:

```python
# Both work:
value1 = config['base']['start_date']
value2 = config.base.start_date

# Conversion
config_dict = config.convert_to_dict()  # Convert back to plain dict

# Update
config.base.start_date = new_date
```

**Configuration Access Patterns**

```mermaid
graph TB
    Config["RqAttrDict config"]
    
    Config --> Env["Environment.config<br/>Global singleton access"]
    Config --> Context["context.config<br/>Strategy access"]
    Config --> Mods["mod_config<br/>Passed to start_up()"]
    Config --> Components["Direct config parameter<br/>DataSource, Portfolio, etc."]
    
    Env --> EnvUsage["env.config.base.data_bundle_path"]
    Context --> ContextUsage["context.config.base.strategy_file"]
    Mods --> ModUsage["mod_config.custom_param"]
    Components --> CompUsage["Portfolio(config.base.accounts)"]
    
    style Config fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [rqalpha/environment.py](), [rqalpha/utils/__init__.py](), [rqalpha/main.py:134-173]()

---

## Configuration Validation and Error Handling

The configuration system includes validation at multiple stages to catch errors early.

### Validation Points

1. **Type Parsing** - Converts and validates string inputs to appropriate types
2. **Account Validation** - Ensures account types are valid and have positive starting cash
3. **Date Validation** - Ensures start_date < end_date and dates are valid
4. **Enum Validation** - Validates enum-type fields (run_type, persist_mode)
5. **Whitelist Check** - Ensures strategy __config__ only modifies whitelisted sections
6. **Path Validation** - Validates file paths exist when necessary

### Error Examples

```python
# Invalid run type
config.base.run_type = "x"
# RuntimeError: unknown run type: x

# Invalid date range
config.base.start_date = "2020-12-31"
config.base.end_date = "2020-01-01"
# Later caught when trading_calendar is empty

# Invalid account format
config.base.init_positions = "invalid_format"
# RuntimeError: invalid init position invalid_format, should be in format 'order_book_id:quantity'
```

### Configuration Debugging

The configuration is logged at debug level during initialization:

```python
# main.py
system_log.debug("\n" + pformat(config.convert_to_dict()))
```

This outputs the complete merged configuration for debugging purposes.

**Sources:** [rqalpha/utils/config.py:189-278](), [rqalpha/main.py:143]()

---

## Programmatic Configuration

RQAlpha can be invoked programmatically with configuration provided as Python dicts, bypassing the CLI entirely.

### Using run_file()

```python
from rqalpha import run_file

config = {
    "base": {
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
        "accounts": {
            "stock": 100000
        }
    },
    "extra": {
        "log_level": "info"
    }
}

result = run_file("strategy.py", config=config)
```

### Using run_code()

```python
from rqalpha import run_code

strategy_code = """
def init(context):
    context.stock = "000001.XSHE"

def handle_bar(context, bar_dict):
    order_shares(context.stock, 100)
"""

config = {
    "base": {
        "start_date": "2020-01-01",
        "end_date": "2020-12-31",
        "accounts": {"stock": 100000}
    }
}

result = run_code(strategy_code, config=config)
```

### Using run_func()

```python
from rqalpha import run_func

def init(context):
    context.stock = "000001.XSHE"

def handle_bar(context, bar_dict):
    order_shares(context.stock, 100)

result = run_func(
    init=init,
    handle_bar=handle_bar,
    config={
        "base": {
            "start_date": "2020-01-01",
            "end_date": "2020-12-31",
            "accounts": {"stock": 100000}
        }
    }
)
```

All three methods internally call `parse_config()` and `main.run()` with the appropriate parameters.

**Sources:** [rqalpha/__init__.py:66-210]()

---

## Summary

The RQAlpha Configuration System provides a flexible, hierarchical approach to configuration management:

- **Five-tier merge hierarchy** ensures proper precedence: defaults < user < project < strategy < CLI
- **YAML-based configuration files** organized into `base`, `extra`, and `mod` namespaces
- **Strategy-level __config__** allows self-contained strategies with embedded configuration
- **CLI arguments** provide the highest precedence for runtime overrides
- **Type parsing and validation** ensures configuration correctness before execution
- **RqAttrDict** provides convenient dot-notation access throughout the codebase
- **Programmatic access** supports both CLI and Python API usage patterns

The configuration flows from `parse_config()` into `Environment` where it becomes globally accessible to all system components including mods, data sources, brokers, and strategies.

**Key Configuration Files:**
- [rqalpha/config.yml:1-65]() - Default configuration template
- [rqalpha/utils/config.py:118-186]() - parse_config() implementation
- [rqalpha/main.py:133-144]() - Configuration usage in main execution

---

