<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 7 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced/llm.md](docs/en/advanced/llm.md)
- [docs/zh/advanced/llm.md](docs/zh/advanced/llm.md)

</details>



This page covers advanced features of AKQuant for experienced users implementing sophisticated trading strategies. The topics include machine learning integration with walk-forward validation, systematic parameter optimization, LLM-assisted strategy development with the MCP server, multi-asset portfolio backtesting, warm start capabilities, the high-performance factor expression engine, signal ingestion, and analyzer plugins.

## 7.1 Machine Learning Integration

AKQuant provides a comprehensive machine learning framework designed specifically for quantitative trading, addressing common pitfalls like look-ahead bias and overfitting through structured validation and framework adapters. For details, see [Machine Learning Integration](#7.1).

### Architecture Overview

```mermaid
graph TB
    subgraph "User Strategy Layer"
        Strategy["Strategy"]
        prepare_features["prepare_features()"]
        on_train_signal["on_train_signal()"]
    end
    
    subgraph "Adapter Layer"
        QuantModel["QuantModel"]
        SklearnAdapter["SklearnAdapter"]
        PyTorchAdapter["PyTorchAdapter"]
        
        QuantModel --> SklearnAdapter
        QuantModel --> PyTorchAdapter
    end
    
    subgraph "Validation Layer"
        ValidationConfig["ValidationConfig"]
        set_validation["set_validation()"]
    end
    
    Strategy --> QuantModel
    Strategy --> prepare_features
    Strategy --> on_train_signal
    QuantModel --> ValidationConfig
    ValidationConfig --> set_validation
```

**Diagram: ML Framework Architecture**

Sources: [docs/en/advanced/llm.md:14-80]()

The ML subsystem utilizes a unified `QuantModel` interface to wrap scikit-learn and PyTorch estimators, supporting rolling training thresholds, walk-forward validation, and feature preparation helpers.

Sources: [docs/en/advanced/llm.md:14-80]()

---

## 7.2 Parameter Optimization

AKQuant provides systematic optimization methods: grid search for exhaustive parameter exploration and walk-forward optimization for robust out-of-sample validation. For details, see [Parameter Optimization](#7.2).

### Optimization Pipeline

```mermaid
graph TB
    subgraph "Input Phase"
        param_grid["param_grid"]
        constraint["constraint()"]
        
        param_grid --> combinations["itertools.product"]
        combinations --> constraint
        constraint --> filtered["Filtered Combinations"]
    end
    
    subgraph "Execution Phase (Parallel)"
        filtered --> tasks["run_grid_search"]
        tasks --> pool["multiprocessing.Pool"]
        pool --> worker1["Worker run_backtest"]
    end
    
    subgraph "Post-Processing"
        results["OptimizationData"]
        sort["Sort by metric"]
        output["DataFrame"]
        
        worker1 --> results
        results --> sort
        sort --> output
    end
```

**Diagram: Parameter Optimization Workflow**

Sources: [docs/en/advanced/llm.md:1-50]()

Strategies integrate with optimization routines via Pydantic-based `ParamModel` definitions, enabling parallel execution of backtests across multidimensional parameter spaces.

Sources: [docs/en/advanced/llm.md:1-50]()

---

## 7.3 LLM-Assisted Development and MCP Server

AKQuant supports AI-assisted strategy development via curated prompt templates and the `akquant-mcp` Model Context Protocol server. For details, see [LLM-Assisted Development and MCP Server](#7.3).

The MCP server exposes specialized tools including `search_api`, `check_strategy`, `prepare_data`, `run_backtest`, and `get_run_details`, enabling AI coding assistants to interact directly with the framework runtime, inspect structured errors, and validate strategy code.

Sources: [docs/en/advanced/llm.md:5-12]()

---

## 7.4 Multi-Asset Strategies

AKQuant supports complex portfolios spanning stocks, funds, futures, options, and convertible bonds within a single backtest environment. For details, see [Multi-Asset Strategies](#7.4).

Using `InstrumentConfig` and product-specific presets, strategies can trade across heterogeneous asset classes while respecting unique margin requirements, lot sizes, and contract multipliers.

Sources: [docs/en/advanced/llm.md:50-80]()

---

## 7.5 Warm Start and Checkpointing

Warm start allows resuming a backtest or live session from a saved state without replaying historical data from scratch. For details, see [Warm Start and Checkpointing](#7.5).

The engine state is serialized using MessagePack via `save_checkpoint` and restored via `run_from_checkpoint`. Strategies handle resumption events using the `on_resume` hook and the `is_restored` flag.

Sources: [docs/en/advanced/llm.md:103-106]()

---

## 7.6 Factor Expression Engine

The high-performance factor expression engine leverages Polars and an operator library to process Alpha101-style formulas and data catalogs. For details, see [Factor Expression Engine](#7.6).

`ExpressionParser` translates string-based mathematical expressions into optimized execution graphs supporting time-series and cross-sectional operators.

Sources: [docs/en/advanced/llm.md:85-102]()

---

## 7.7 Signal Ingestion

The `akquant.signal` module enables external signal-driven strategies by ingesting signals from diverse sources like HTTP webhooks, Redis streams, and internal queues. For details, see [Signal Ingestion](#7.7).

External signals are routed through port injection to strategy handlers, allowing decoupled execution systems to trigger trading decisions in real time.

Sources: [docs/en/advanced/llm.md:1-30]()

---

## 7.8 Analyzer Plugins and Extension Points

AKQuant provides extension mechanisms including analyzer plugins, custom `DataFeedAdapter` specs, custom strategy loaders, and logging/audit configuration. For details, see [Analyzer Plugins and Extension Points](#7.8).

These extension points allow developers to inject custom performance metrics, integrate proprietary data feeds, and customize auditing behavior across backtest and live execution pipelines.

Sources: [docs/en/advanced/llm.md:1-50]()

---

**Page Summary**: This page outlined the advanced capabilities of AKQuant, including machine learning integration, parameter optimization, LLM-assisted development via MCP, multi-asset portfolio handling, warm start checkpointing, factor expressions, signal ingestion, and analyzer extension points. For full technical details, follow the links to the respective child pages.

Sources: [docs/en/advanced/llm.md:1-106]()

---

