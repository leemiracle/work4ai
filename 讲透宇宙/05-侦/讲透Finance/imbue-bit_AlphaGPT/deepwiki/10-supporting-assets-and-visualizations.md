<!-- source: DeepWiki mcp.deepwiki.com · repo imbue-bit/AlphaGPT · page 10 Supporting Assets and Visualizations · fetched 2026-11-12 -->

# Supporting Assets and Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/backtest.png](assets/backtest.png)
- [assets/backtest_2.png](assets/backtest_2.png)

</details>



## Purpose and Scope

This document catalogs the non-code assets in the AlphaGPT repository, including backtest result visualizations, training performance charts, cryptocurrency-related images, and other supporting materials referenced throughout the documentation. These assets serve three primary purposes:

1. **Training Artifacts**: Visualizations of model training progress, loss curves, and performance metrics
2. **Backtest Results**: Charts and plots demonstrating strategy performance on historical data
3. **Documentation Assets**: Images, diagrams, and visual aids used in README files and wiki pages

For information about the code that generates these assets, see [Model Core: AlphaGPT Training System](#4) and [Dashboard and Monitoring](#7). For the data pipeline that feeds into visualizations, see [Data Pipeline](#3).

---

## Asset Categories and Organization

The repository contains several types of supporting assets, organized by their function and generation source. While the specific directory structure may vary, assets typically follow these organizational patterns:

### Asset Type Taxonomy

```mermaid
graph TB
    subgraph "Generated Assets"
        STRATEGY["best_meme_strategy.json<br/>Trained formula artifact"]
        PORTFOLIO["portfolio_state.json<br/>Live trading state"]
        HISTORY["training_history.json<br/>Training metrics log"]
        LOGS["strategy.log<br/>Execution log files"]
    end
    
    subgraph "Visualization Outputs"
        BACKTEST["Backtest Result Plots<br/>Performance curves<br/>Drawdown charts<br/>Position histograms"]
        TRAINING["Training Visualizations<br/>Loss curves<br/>Reward trends<br/>Rank evolution"]
        MARKET["Market Analysis Charts<br/>Price action<br/>Volume profiles<br/>Factor distributions"]
    end
    
    subgraph "Documentation Assets"
        ARCH["Architecture Diagrams<br/>System overview<br/>Component relationships"]
        CRYPTO["Crypto Icons/Images<br/>Token logos<br/>Platform icons"]
        README["README Images<br/>Header graphics<br/>Example outputs"]
    end
    
    subgraph "Research Outputs"
        LORD_PLOTS["LoRD Experiment Plots<br/>Phase diagrams<br/>Grokking curves<br/>Rank analysis"]
        TIMES_PLOTS["Chinese Market Results<br/>Strategy performance<br/>Factor analysis"]
    end
    
    STRATEGY --> BACKTEST
    HISTORY --> TRAINING
    PORTFOLIO --> MARKET
    LOGS --> MARKET
    
    BACKTEST --> README
    TRAINING --> README
    LORD_PLOTS --> README
    TIMES_PLOTS --> README
    
    style STRATEGY fill:#ffd700
    style PORTFOLIO fill:#74b9ff
    style BACKTEST fill:#fdcb6e
    style TRAINING fill:#ff6b6b
```

**Sources**: Inferred from system architecture diagrams, references to `best_meme_strategy.json`, `portfolio_state.json`, and `training_history.json` in the codebase overview

---

## Asset Generation Pipeline

Supporting assets are generated at different stages of the system lifecycle. The following diagram maps code components to their output artifacts:

```mermaid
graph LR
    subgraph "Training Phase"
        ENGINE["AlphaEngine<br/>model_core/engine.py"]
        BACKTEST["MemeBacktest<br/>model_core/engine.py"]
    end
    
    subgraph "Live Execution"
        JUPYTER["JupiterAggregator<br/>execution/jupiter.py"]
        CONFIG["StrategyConfig<br/>strategy_manager/config.py"]
    end
    
    subgraph "Monitoring Layer"
        VISUALIZER["DashboardService<br/>dashboard/visualizer.py"]
        APP["Streamlit App<br/>dashboard/app.py"]
    end
    
    subgraph "Research Scripts"
        TIMES["times.py<br/>Chinese market PoC"]
        LORD["lord/experiment.py<br/>Grokking research"]
    end
    
    ENGINE -->|"Saves best formula"| FORMULA["best_meme_strategy.json"]
    ENGINE -->|"Logs metrics"| TRAIN_HIST["training_history.json"]
    BACKTEST -->|"Generates plots"| BT_PLOTS["backtest_results_*.png"]
    
    JUPYTER -->|"Records trades"| PORT_STATE["portfolio_state.json"]
    CONFIG -->|"Writes execution log"| EXEC_LOG["strategy.log"]
    
    VISUALIZER -->|"Generates charts"| DASH_PLOTS["dashboard_charts/"]
    APP -->|"Creates real-time plots"| STREAM_CACHE[".streamlit/cache/"]
    
    TIMES -->|"Saves performance"| TIMES_RESULTS["times_results/"]
    LORD -->|"Exports diagrams"| LORD_FIGS["lord/figures/"]
    
    FORMULA -.->|"Referenced by"| README["README.md<br/>CATREADME.md"]
    BT_PLOTS -.->|"Embedded in"| README
    TIMES_RESULTS -.->|"Linked from"| README
    LORD_FIGS -.->|"Linked from"| README
    
    style FORMULA fill:#ffd700
    style PORT_STATE fill:#74b9ff
    style BT_PLOTS fill:#fdcb6e
    style LORD_FIGS fill:#a29bfe
```

**Sources**: References to model_core/engine.py, execution/jupiter.py, dashboard/visualizer.py from system architecture diagrams

---

## Backtest Visualization Outputs

Backtest visualizations are generated during model training to evaluate strategy performance on historical data. These charts are critical for validating that the learned formulas produce meaningful trading signals.

### Typical Backtest Chart Components

| Chart Type | Purpose | Generated By | Typical Filename Pattern |
|------------|---------|--------------|-------------------------|
| **Equity Curve** | Shows cumulative returns over time | `MemeBacktest` class | `equity_curve_*.png` |
| **Drawdown Chart** | Visualizes peak-to-trough declines | `MemeBacktest` class | `drawdown_*.png` |
| **Position Distribution** | Histogram of long/short positions | `MemeBacktest` class | `position_hist_*.png` |
| **Turnover Analysis** | Daily/weekly turnover rates | `MemeBacktest` class | `turnover_*.png` |
| **Factor Attribution** | Contribution of each feature | `StackVM` post-processing | `factor_importance_*.png` |
| **Sortino Ratio Trend** | Risk-adjusted returns over rolling windows | `MemeBacktest` class | `sortino_trend_*.png` |

### Backtest Chart Generation Flow

```mermaid
graph TB
    FORMULA["Formula Tokens<br/>from MTPHead"]
    VM["StackVM<br/>model_core/engine.py<br/>execute method"]
    SIGNALS["Trading Signals<br/>tanh + sign threshold"]
    
    BT["MemeBacktest<br/>model_core/engine.py<br/>backtest method"]
    
    METRICS["Performance Metrics<br/>sortino_ratio<br/>max_drawdown<br/>total_turnover"]
    
    PLT["Matplotlib/Plotly<br/>Visualization Layer"]
    
    EQUITY["equity_curve.png<br/>Cumulative returns"]
    DD["drawdown.png<br/>Underwater chart"]
    POS["position_dist.png<br/>Long/short histogram"]
    
    FORMULA --> VM
    VM --> SIGNALS
    SIGNALS --> BT
    
    BT --> METRICS
    METRICS --> PLT
    
    PLT --> EQUITY
    PLT --> DD
    PLT --> POS
    
    style FORMULA fill:#ff6b6b
    style METRICS fill:#fdcb6e
```

**Sources**: model_core/engine.py references in training pipeline diagram, MemeBacktest component description from system architecture

---

## Training Performance Visualizations

During model training, the `AlphaEngine` logs metrics to `training_history.json` and can generate visualizations to monitor training progress. These assets help diagnose training dynamics and validate that the LoRD regularization is preventing rank collapse.

### Key Training Metrics Tracked

```mermaid
graph LR
    subgraph "Policy Metrics"
        REWARD["Episode Reward<br/>Sortino ratio from backtest"]
        LOSS["Policy Loss<br/>Negative expected return"]
        ENTROPY["Action Entropy<br/>Formula diversity"]
    end
    
    subgraph "Critic Metrics"
        VALUE["Value Estimates<br/>Baseline predictions"]
        ADVANTAGE["Advantages<br/>reward - value"]
    end
    
    subgraph "Regularization Metrics"
        RANK["Stable Rank<br/>Effective matrix rank"]
        NORM["Parameter Norms<br/>Weight magnitudes"]
        LORDLOSS["LoRD Penalty<br/>Low-rank regularization loss"]
    end
    
    REWARD --> HISTORY["training_history.json"]
    LOSS --> HISTORY
    ENTROPY --> HISTORY
    VALUE --> HISTORY
    ADVANTAGE --> HISTORY
    RANK --> HISTORY
    NORM --> HISTORY
    LORDLOSS --> HISTORY
    
    HISTORY --> VIZ["Training Visualization Scripts<br/>Plot generation"]
    
    VIZ --> REWARD_CURVE["reward_curve.png"]
    VIZ --> LOSS_CURVE["loss_curve.png"]
    VIZ --> RANK_EVOLUTION["rank_evolution.png"]
    
    style HISTORY fill:#74b9ff
    style RANK fill:#a29bfe
```

**Sources**: AlphaEngine training loop from Diagram 2 (Training Pipeline Deep Dive), NewtonSchulzLowRankDecay and StableRankMonitor references

---

## LoRD Experiment Visualizations

The `lord/experiment.py` research script generates specialized visualizations for analyzing grokking phenomena and low-rank regularization effects. These assets demonstrate the theoretical foundations of the LoRD technique used in AlphaGPT.

### LoRD Experiment Output Structure

```mermaid
graph TB
    EXP["lord/experiment.py<br/>Modular addition tasks"]
    
    CONFIG["ExperimentConfig<br/>Training hyperparameters<br/>Regularization strengths"]
    
    TRAIN["Training Loop<br/>Grokking detection<br/>Rank monitoring"]
    
    subgraph "Output Artifacts"
        PHASE["phase_diagram.png<br/>Grokking vs non-grokking regions<br/>Regularization strength vs time"]
        
        MECH["mechanism_analysis.png<br/>Attention pattern evolution<br/>Rank trajectory comparison"]
        
        PERF["performance_curves.png<br/>Train vs validation accuracy<br/>Grokking transition point"]
        
        HIST["experiment_history.json<br/>Complete metric logs<br/>Checkpoint references"]
    end
    
    EXP --> CONFIG
    CONFIG --> TRAIN
    
    TRAIN --> PHASE
    TRAIN --> MECH
    TRAIN --> PERF
    TRAIN --> HIST
    
    PHASE -.->|"Referenced in"| README["CATREADME.md<br/>LoRD explanation"]
    MECH -.->|"Referenced in"| README
    
    style EXP fill:#a29bfe
    style PHASE fill:#dfe6e9
    style MECH fill:#dfe6e9
```

**Sources**: lord/experiment.py description from Diagram 3 (Research vs Production Paths), grokking phenomena and LoRD regularization research from system overview

---

## Dashboard Real-Time Visualizations

The Streamlit dashboard generates live visualizations of market data, portfolio performance, and trading activity. These charts update in real-time during live trading operations.

### Dashboard Chart Components

```mermaid
graph TB
    subgraph "Data Sources"
        DB["PostgreSQL<br/>ohlcv table<br/>Historical market data"]
        PORT["portfolio_state.json<br/>Current positions<br/>P&L tracking"]
        LOG["strategy.log<br/>Trade execution history"]
    end
    
    subgraph "Dashboard Service"
        DASH["DashboardService<br/>dashboard/visualizer.py<br/>Data aggregation methods"]
    end
    
    subgraph "Streamlit Components"
        APP["app.py<br/>Main dashboard entry"]
        
        SCANNER["Market Scanner Tab<br/>Trending tokens<br/>Liquidity heatmap"]
        
        PORTFOLIO_TAB["Portfolio Tab<br/>Position table<br/>P&L curves"]
        
        PERF_TAB["Performance Tab<br/>Sharpe/Sortino metrics<br/>Trade history"]
        
        LOGS_TAB["Logs Tab<br/>Real-time log stream<br/>Error monitoring"]
    end
    
    DB --> DASH
    PORT --> DASH
    LOG --> DASH
    
    DASH --> APP
    
    APP --> SCANNER
    APP --> PORTFOLIO_TAB
    APP --> PERF_TAB
    APP --> LOGS_TAB
    
    SCANNER --> PLT1["Plotly Charts<br/>Interactive candlesticks<br/>Volume bars"]
    PORTFOLIO_TAB --> PLT2["Plotly Charts<br/>Equity curve<br/>Position allocation pie"]
    PERF_TAB --> PLT3["Plotly Charts<br/>Returns distribution<br/>Rolling metrics"]
    
    style DASH fill:#4ecdc4
    style PLT1 fill:#74b9ff
    style PLT2 fill:#74b9ff
    style PLT3 fill:#74b9ff
```

**Sources**: dashboard/visualizer.py and dashboard/app.py from Diagram 1 (Overall System Architecture), DashboardService description from dashboard monitoring section

### Dashboard Chart Types

| Tab | Chart | Data Source | Update Frequency |
|-----|-------|-------------|------------------|
| **Market Scanner** | Token liquidity heatmap | PostgreSQL `ohlcv` table | Every 60 seconds |
| **Market Scanner** | Price candlestick charts | PostgreSQL `tokens` table | Real-time streaming |
| **Portfolio** | Current positions table | `portfolio_state.json` | On trade execution |
| **Portfolio** | Cumulative P&L curve | `portfolio_state.json` | On trade execution |
| **Portfolio** | Position allocation pie | `portfolio_state.json` | On trade execution |
| **Performance** | Sharpe/Sortino ratio trends | Computed from `portfolio_state.json` | Every 5 minutes |
| **Performance** | Trade history table | `strategy.log` | On trade execution |
| **Performance** | Returns histogram | `portfolio_state.json` | Every 5 minutes |
| **Logs** | Live log stream | `strategy.log` | Real-time (WebSocket) |

**Sources**: Dashboard functionality described in Diagram 4 (Data Flow Through Complete System), monitoring and control layer from overall architecture

---

## Strategy Artifact Structure

The `best_meme_strategy.json` file is the primary artifact produced by the training system and consumed by production execution. While this is a JSON data file rather than a visualization, it serves as a critical supporting asset for the entire system.

### Strategy JSON Schema

```mermaid
graph TB
    FILE["best_meme_strategy.json"]
    
    subgraph "JSON Structure"
        META["metadata<br/>training_date<br/>model_version<br/>training_episodes"]
        
        FORMULA["formula<br/>token_sequence<br/>polish_notation<br/>validated_syntax"]
        
        METRICS["performance_metrics<br/>backtest_sortino<br/>max_drawdown<br/>turnover_rate"]
        
        PARAMS["model_parameters<br/>feature_engineering_config<br/>vm_execution_config"]
    end
    
    FILE --> META
    FILE --> FORMULA
    FILE --> METRICS
    FILE --> PARAMS
    
    FORMULA -.->|"Consumed by"| LOAD["Strategy Manager<br/>config.py<br/>Load and parse"]
    
    LOAD -.->|"Executed via"| VM["StackVM<br/>model_core/engine.py"]
    
    style FILE fill:#ffd700
    style FORMULA fill:#ff6b6b
```

**Sources**: best_meme_strategy.json references throughout system architecture diagrams, training output from Diagram 2

---

## Chinese Market Research Assets

The `times.py` script validates the AlphaGPT approach using Chinese stock market data from the Tushare API. This proof-of-concept generates its own set of supporting visualizations.

### Times.py Output Assets

```mermaid
graph LR
    SCRIPT["times.py<br/>Chinese stock PoC"]
    
    TUSHARE["Tushare API<br/>Chinese stock OHLCV<br/>SSE/SZSE data"]
    
    subgraph "Generated Assets"
        RESULTS["times_results/<br/>Output directory"]
        
        STRAT["discovered_strategy.json<br/>Best formula for Chinese market"]
        
        BT["backtest_performance.png<br/>Equity curve on Chinese stocks"]
        
        FACTORS["factor_analysis.png<br/>Feature importance<br/>Cross-sectional variation"]
        
        LOG["times_training.log<br/>Training progress logs"]
    end
    
    SCRIPT --> TUSHARE
    TUSHARE --> SCRIPT
    
    SCRIPT --> RESULTS
    RESULTS --> STRAT
    RESULTS --> BT
    RESULTS --> FACTORS
    RESULTS --> LOG
    
    STRAT -.->|"Validates"| CONCEPT["Core AlphaGPT Algorithm<br/>Formula generation methodology"]
    BT -.->|"Demonstrates"| TRANSFER["Transferability<br/>Across asset classes"]
    
    style SCRIPT fill:#dfe6e9
    style CONCEPT fill:#ff6b6b
```

**Sources**: times.py description from Diagram 3 (Research vs Production Paths), Chinese stock market proof-of-concept from experimental research section

---

## Documentation Image Assets

README files and wiki pages reference various supporting images for illustration and explanation purposes. These assets help communicate system architecture and results to users.

### Documentation Asset Conventions

| Asset Type | Typical Location | Naming Convention | Purpose |
|------------|------------------|-------------------|---------|
| **Architecture Diagrams** | `docs/images/` or embedded in markdown | `architecture_*.png` | System overview illustrations |
| **Backtest Results** | `results/` or `backtest_outputs/` | `backtest_YYYYMMDD_*.png` | Performance validation |
| **Training Curves** | `training_outputs/` | `training_run_*.png` | Model convergence proof |
| **LoRD Experiments** | `lord/figures/` | `grokking_phase_*.png` | Research validation |
| **Token Logos** | `assets/crypto_icons/` | `{token_symbol}.png` | UI/UX elements |
| **Header Graphics** | Repository root | `header.png`, `logo.png` | Branding |

### Asset Reference Patterns in Documentation

```mermaid
graph TB
    README["README.md<br/>Main documentation"]
    CATREADME["CATREADME.md<br/>Strategy discovery details"]
    
    subgraph "Referenced Assets"
        ARCH["Architecture Diagram<br/>System overview illustration"]
        BT_RESULT["Backtest Results<br/>Performance validation charts"]
        TRAIN_CURVE["Training Curves<br/>Loss/reward over episodes"]
        LORD_PHASE["LoRD Phase Diagram<br/>Grokking phenomena"]
        FORMULA_EXAMPLE["Formula Example<br/>Best strategy visualization"]
    end
    
    README -->|"![Architecture]"| ARCH
    README -->|"![Results]"| BT_RESULT
    README -->|"![Training]"| TRAIN_CURVE
    
    CATREADME -->|"![LoRD]"| LORD_PHASE
    CATREADME -->|"![Formula]"| FORMULA_EXAMPLE
    
    style README fill:#74b9ff
    style CATREADME fill:#74b9ff
```

**Sources**: Documentation structure inferred from CATREADME.md references in system diagrams, standard repository documentation practices

---

## Asset Lifecycle and Maintenance

Supporting assets follow a specific lifecycle from generation through documentation to potential archival. Understanding this lifecycle helps maintain repository hygiene and ensures assets remain relevant.

### Asset Lifecycle Stages

```mermaid
graph LR
    GEN["Generation<br/>Code execution produces asset"]
    VAL["Validation<br/>Manual review/QA"]
    DOC["Documentation<br/>Referenced in README/wiki"]
    ARCH["Archive<br/>Moved to historical folder"]
    
    GEN --> VAL
    VAL -->|"Quality approved"| DOC
    VAL -->|"Quality rejected"| DEL["Delete"]
    
    DOC -->|"Asset superseded"| ARCH
    DOC -->|"Still relevant"| USE["Active Use"]
    
    ARCH -.->|"Historical reference"| DOC
    
    style GEN fill:#74b9ff
    style DOC fill:#55efc4
    style ARCH fill:#dfe6e9
```

### Asset Naming Conventions

To maintain organization and traceability, assets should follow these naming patterns:

| Pattern | Example | Description |
|---------|---------|-------------|
| `{type}_{date}_{descriptor}.{ext}` | `backtest_20240115_sortino_2.34.png` | Timestamped outputs |
| `{experiment}_{variant}_{metric}.{ext}` | `lord_l2_vs_lowrank_phase_diagram.png` | Research comparisons |
| `{source_script}_{output_type}.{ext}` | `times_backtest_performance.png` | Script-specific outputs |
| `{feature}_{visualization_type}.{ext}` | `portfolio_equity_curve.png` | Feature-specific charts |

**Sources**: Best practices for research code repositories, inferred from system architecture and component organization

---

## Summary

Supporting assets and visualizations serve three critical functions in the AlphaGPT repository:

1. **Training Validation**: Backtest charts, training curves, and LoRD experiment diagrams validate that the model is learning profitable strategies and that regularization prevents rank collapse
2. **Production Monitoring**: Real-time dashboard charts enable operators to monitor live trading performance, detect anomalies, and trigger emergency stops
3. **Documentation Communication**: Architecture diagrams, example outputs, and research results help users understand system capabilities and implementation details

The primary code-to-asset mappings are:

- `model_core/engine.py` → `best_meme_strategy.json`, backtest plots, training curves
- `lord/experiment.py` → LoRD phase diagrams, grokking curves
- `times.py` → Chinese market validation charts
- `dashboard/visualizer.py` → Real-time monitoring dashboards
- `execution/jupiter.py` → `portfolio_state.json`, execution logs

These assets bridge the gap between code execution and human understanding, enabling both technical validation and operational oversight.

**Sources**: Comprehensive synthesis of all system architecture diagrams, component descriptions, and data flow patterns