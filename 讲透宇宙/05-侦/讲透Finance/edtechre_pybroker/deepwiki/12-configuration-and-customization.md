<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 12 Configuration and Customization · fetched 2026-11-12 -->

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/pybroker.common.rst](docs/source/reference/pybroker.common.rst)
- [docs/source/reference/pybroker.config.rst](docs/source/reference/pybroker.config.rst)
- [docs/source/reference/pybroker.context.rst](docs/source/reference/pybroker.context.rst)
- [docs/source/reference/pybroker.eval.rst](docs/source/reference/pybroker.eval.rst)
- [docs/source/reference/pybroker.portfolio.rst](docs/source/reference/pybroker.portfolio.rst)
- [docs/source/reference/pybroker.scope.rst](docs/source/reference/pybroker.scope.rst)
- [docs/source/reference/pybroker.strategy.rst](docs/source/reference/pybroker.strategy.rst)
- [src/pybroker/config.py](src/pybroker/config.py)
- [src/pybroker/eval.py](src/pybroker/eval.py)
- [tests/test_eval.py](tests/test_eval.py)

</details>



PyBroker provides multiple configuration and customization mechanisms that control strategy execution behavior, global system settings, and execution flow. This page provides a high-level overview of configuration options across strategy settings, global parameters, and execution hooks. 

For detailed documentation, refer to the following child pages:
- [Strategy Configuration](#12.1) — Document StrategyConfig options including initial cash, fee modes, delays, position limits, margin, and bootstrap settings
- [Global Parameters and Scope](#12.2) — Explain StaticScope, param/clear_params, custom column registration, and logging/progress bar control
- [Execution Hooks](#12.3) — Detail before_exec, after_exec, and pos_size_handler hooks for customizing strategy execution flow

## Configuration Architecture

PyBroker's configuration system is organized into three primary layers that interact with core execution components.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserCode["User Application Code"]
    end
    
    subgraph "CodeEntitySpace"
        StrategyConfig["StrategyConfig<br/>[src/pybroker/config.py:15-124]()"]
        StaticScope["StaticScope<br/>[src/pybroker/scope.py:44-190]()"]
        Strategy["Strategy<br/>[src/pybroker/strategy.py:840-1092]()"]
        ExecContext["ExecContext<br/>[src/pybroker/context.py:4-150]()"]
        PosSizeContext["PosSizeContext<br/>[src/pybroker/context.py:151-200]()"]
    end
    
    UserCode --> StrategyConfig
    UserCode --> StaticScope
    StrategyConfig --> Strategy
    StaticScope --> Strategy
    Strategy --> ExecContext
    Strategy --> PosSizeContext
```

**Sources:** [src/pybroker/config.py:15-124](), [src/pybroker/scope.py:44-190](), [src/pybroker/strategy.py:840-1092]()

## 1. Strategy Configuration

Strategy behavior is governed by the `StrategyConfig` dataclass (`[src/pybroker/config.py:15-124]()`), which controls execution parameters such as initial capital, fee schedules, position limits, leverage, and order delays. These parameters are verified during strategy initialization (`[src/pybroker/strategy.py:871-899]()`) before backtesting or walkforward analysis commences.

For complete details on configuration properties, see [Strategy Configuration](#12.1).

**Sources:** [src/pybroker/config.py:15-124](), [src/pybroker/strategy.py:871-899]()

## 2. Global Parameters and Scope

Global system-wide configurations, registries, caching layers, and user-defined parameters are managed via the `StaticScope` singleton (`[src/pybroker/scope.py:44-190]()`). It handles custom column registrations, logging levels, progress bar visibility, and parameter states.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        StaticScope["StaticScope<br/>[src/pybroker/scope.py:44-190]()"]
        ParamAPI["param() / clear_params()<br/>[src/pybroker/scope.py:192-229]()"]
        Registries["_indicators / _model_sources<br/>[src/pybroker/scope.py:60-90]()"]
    end
    
    StaticScope --> ParamAPI
    StaticScope --> Registries
```

For complete details on global scope management, see [Global Parameters and Scope](#12.2).

**Sources:** [src/pybroker/scope.py:44-229]()

## 3. Execution Hooks

Custom callbacks allow users to inject custom logic into the per-bar execution lifecycle. Hooks such as `before_exec_fn`, `after_exec_fn`, and `pos_size_handler` interact directly with execution contexts (`[src/pybroker/context.py]`) to inspect portfolio state and alter trade execution flow.

For detailed documentation on hooks, see [Execution Hooks](#12.3).

**Sources:** [src/pybroker/strategy.py:275-461](), [src/pybroker/context.py:4-200]()

---

