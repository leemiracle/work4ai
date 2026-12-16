<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a technical introduction to **Gym-Trading-Env**, a Gymnasium-compliant reinforcement learning environment for cryptocurrency trading simulation. This page covers the system's purpose, core components, and high-level architecture. For detailed information on specific subsystems, see: [Key Features](#1.1), [Architecture Overview](#1.2), [Getting Started](#2), and [Trading Environments](#3).

**Sources:** [docs/source/index.rst:1-106](), [README.md:1-64]()

---

## What is Gym-Trading-Env?

Gym-Trading-Env is a Python library that implements a Gymnasium (formerly OpenAI Gym) environment for simulating stock and cryptocurrency trading scenarios. It enables researchers and developers to train reinforcement learning agents on historical market data with support for complex trading operations including short selling, margin trading, and position management.

The library is distributed via PyPI as `gym-trading-env` and supports Python 3.7+ across Windows, macOS, and Linux platforms.

**Sources:** [docs/source/index.rst:42-43](), [pyproject.toml:6-7,14]()

---

## Core Purpose and Design Goals

The system was designed around three primary objectives:

| Design Goal | Implementation |
|-------------|----------------|
| **Ease of Use** | Simple API following Gymnasium standards; straightforward installation via `pip install gym-trading-env` |
| **Performance** | Fast simulation suitable for training deep RL agents; asynchronous data downloading; efficient state management |
| **Customizability** | Pluggable reward functions, custom metrics, feature engineering support, multi-dataset training |

The environment enables researchers to rapidly prototype and test trading strategies using any Gymnasium-compatible RL framework (Stable-Baselines3, Ray RLlib, custom algorithms).

**Sources:** [docs/source/index.rst:52-57](), [README.md:34-42]()

---

## System Components

The following diagram maps the high-level system components to their concrete implementations in the codebase:

```mermaid
graph TB
    subgraph "Core Environment Layer"
        TradingEnv["TradingEnv<br/>(src/gym_trading_env/envs/trading_env.py)"]
        MultiEnv["MultiDatasetTradingEnv<br/>(src/gym_trading_env/envs/multi_dataset_env.py)"]
        History["History<br/>(src/gym_trading_env/envs/history.py)"]
        Portfolio["Portfolio<br/>(src/gym_trading_env/envs/portfolio.py)"]
    end
    
    subgraph "Data Acquisition Layer"
        Downloader["download()<br/>(src/gym_trading_env/downloader/download.py)"]
        CCXT["ccxt library"]
        AsyncIO["asyncio + nest_asyncio"]
    end
    
    subgraph "Visualization Layer"
        Renderer["Renderer<br/>(src/gym_trading_env/renderer/renderer.py)"]
        Flask["Flask web server"]
        PyEcharts["pyecharts charting"]
    end
    
    subgraph "External Interface"
        Gymnasium["gymnasium.Env API"]
        RLAgent["RL Agent<br/>(user-provided)"]
        DataFrames["pandas.DataFrame<br/>(market data)"]
    end
    
    Gymnasium -.->|"implements"| TradingEnv
    Gymnasium -.->|"implements"| MultiEnv
    TradingEnv -->|"composes"| History
    TradingEnv -->|"composes"| Portfolio
    MultiEnv -->|"inherits from"| TradingEnv
    
    RLAgent <-->|"reset()/step()"| TradingEnv
    RLAgent <-->|"reset()/step()"| MultiEnv
    
    Downloader -->|"uses"| CCXT
    Downloader -->|"uses"| AsyncIO
    Downloader -->|"produces"| DataFrames
    DataFrames -->|"feeds"| TradingEnv
    DataFrames -->|"feeds"| MultiEnv
    
    TradingEnv -->|"save_for_render()"| Renderer
    MultiEnv -->|"save_for_render()"| Renderer
    Renderer -->|"uses"| Flask
    Renderer -->|"uses"| PyEcharts
```

**Component Descriptions:**

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `TradingEnv` | `src/gym_trading_env/envs/trading_env.py` | Core single-dataset Gymnasium environment; manages episode lifecycle, action/observation spaces |
| `MultiDatasetTradingEnv` | `src/gym_trading_env/envs/multi_dataset_env.py` | Extends `TradingEnv` to rotate through multiple datasets; prevents overfitting |
| `History` | `src/gym_trading_env/envs/history.py` | Tracks episode state history; provides access to past observations, actions, rewards |
| `Portfolio` | `src/gym_trading_env/envs/portfolio.py` | Manages asset positions, calculates portfolio valuation, handles margin and borrowing |
| `download()` | `src/gym_trading_env/downloader/download.py` | Asynchronously fetches OHLCV data from cryptocurrency exchanges via `ccxt` |
| `Renderer` | `src/gym_trading_env/renderer/renderer.py` | Flask-based web server for visualizing trading episodes with interactive charts |

**Sources:** [docs/source/index.rst:42-57](), [pyproject.toml:20]()

---

## Data Flow Architecture

The following diagram illustrates the end-to-end data flow through the system, mapping natural language concepts to concrete code entities:

```mermaid
flowchart LR
    subgraph "1. Data Acquisition"
        Exchange["Exchange API<br/>(Binance, Coinbase, etc.)"]
        Download["download()<br/>ccxt.fetch_ohlcv()"]
        RawData["OHLCV DataFrame<br/>pd.DataFrame"]
    end
    
    subgraph "2. Environment Initialization"
        DataFrame["Preprocessed DataFrame<br/>(features added)"]
        EnvInit["TradingEnv.__init__()<br/>or MultiDatasetTradingEnv"]
        ObsSpace["observation_space<br/>gym.spaces.Box"]
        ActSpace["action_space<br/>gym.spaces.Box"]
    end
    
    subgraph "3. Training Loop"
        Reset["env.reset()<br/>returns obs"]
        Step["env.step(action)<br/>returns obs,reward,done,info"]
        HistoryUpdate["History.add()<br/>state tracking"]
        PortfolioUpdate["Portfolio.update()<br/>position management"]
    end
    
    subgraph "4. Visualization"
        SaveLogs["env.save_for_render()<br/>pickle.dump()"]
        RenderInit["Renderer(logs_dir)<br/>Flask app"]
        WebUI["http://localhost:5000<br/>pyecharts charts"]
    end
    
    Exchange -->|"async fetch"| Download
    Download -->|"saves .pkl"| RawData
    RawData -->|"with features"| DataFrame
    
    DataFrame --> EnvInit
    EnvInit --> ObsSpace
    EnvInit --> ActSpace
    
    EnvInit --> Reset
    Reset --> Step
    Step --> HistoryUpdate
    Step --> PortfolioUpdate
    HistoryUpdate --> Step
    PortfolioUpdate --> Step
    
    Step -->|"episode end"| SaveLogs
    SaveLogs -->|".pkl files"| RenderInit
    RenderInit -->|"serves"| WebUI
```

**Sources:** [docs/source/index.rst:42-57]()

---

## Technology Stack

Gym-Trading-Env is built on the following core dependencies:

```mermaid
graph TB
    subgraph "Core Dependencies"
        Gymnasium["gymnasium >= 0.28.1<br/>(RL environment interface)"]
        Pandas["pandas >= 1.5.3<br/>(data structures)"]
        NumPy["numpy >= 1.21.1<br/>(numerical operations)"]
    end
    
    subgraph "Data Acquisition"
        CCXT["ccxt == 3.0.59<br/>(exchange API wrapper)"]
        NestAsyncio["nest_asyncio<br/>(Jupyter async support)"]
    end
    
    subgraph "Visualization"
        Flask["flask >= 2.2.3<br/>(web server)"]
        PyEcharts["pyecharts >= 2.0.2<br/>(interactive charts)"]
    end
    
    GymTradingEnv["gym-trading-env<br/>(this package)"]
    
    GymTradingEnv --> Gymnasium
    GymTradingEnv --> Pandas
    GymTradingEnv --> NumPy
    GymTradingEnv --> CCXT
    GymTradingEnv --> NestAsyncio
    GymTradingEnv --> Flask
    GymTradingEnv --> PyEcharts
```

| Dependency | Version | Purpose |
|------------|---------|---------|
| `gymnasium` | ≥ 0.28.1 | Provides standard RL environment API (`Env`, `spaces`) |
| `pandas` | ≥ 1.5.3 | DataFrame-based market data storage and manipulation |
| `numpy` | ≥ 1.21.1 | Efficient numerical array operations for observations |
| `ccxt` | 3.0.59 | Unified API for 130+ cryptocurrency exchanges |
| `nest_asyncio` | (latest) | Enables async data download in Jupyter notebooks |
| `flask` | ≥ 2.2.3 | Web server for rendering engine |
| `pyecharts` | ≥ 2.0.2 | Creates interactive candlestick charts |

**Sources:** [pyproject.toml:20]()

---

## Installation and Requirements

Install the package via pip:

```bash
pip install gym-trading-env
```

Or clone from source:

```bash
git clone https://github.com/ClementPerroud/Gym-Trading-Env
```

**System Requirements:**
- Python 3.7 or higher
- Operating Systems: Windows, macOS, Linux
- No GPU required (CPU-only operation)

For detailed installation instructions and troubleshooting, see [Installation](#2.1).

**Sources:** [docs/source/index.rst:61-75](), [pyproject.toml:14](), [README.md:46-59]()

---

## Quick Example

The following minimal example demonstrates the core API:

```python
import gymnasium as gym
import gym_trading_env

# Register environment (happens automatically on import)
env = gym.make("TradingEnv", df=market_data_df)

# Standard Gymnasium interface
obs, info = env.reset()
for _ in range(100):
    action = env.action_space.sample()  # Random agent
    obs, reward, done, truncated, info = env.step(action)
    if done or truncated:
        break

env.close()
```

This demonstrates the Gymnasium-compliant interface where `TradingEnv` implements the standard `reset()` and `step()` methods. For a complete walkthrough, see [Quick Start Tutorial](#2.2).

**Sources:** [docs/source/index.rst:42-43]()

---

## Related Documentation

- **[Key Features](#1.1)**: Detailed explanation of fast simulation, complex operations, rendering, and multi-dataset support
- **[Architecture Overview](#1.2)**: In-depth architecture diagrams and component interactions
- **[Getting Started](#2)**: Installation guide and first steps
- **[Trading Environments](#3)**: Complete documentation of `TradingEnv` and `MultiDatasetTradingEnv` classes
- **[Data Management](#4)**: Guide to downloading and preprocessing market data
- **[Training RL Agents](#5)**: Comprehensive RL training guide with reward functions and metrics

**Sources:** [docs/source/index.rst:77-106]()

---

