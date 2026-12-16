# Page: Overview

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

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)

</details>



## Purpose and Scope

This document details the core capabilities that distinguish Gym-Trading-Env as a reinforcement learning trading framework. Each feature is explained in terms of its implementation, performance characteristics, and the code components that enable it.

For installation instructions and system requirements, see [Installation](#2.1). For practical usage of these features, see [Quick Start Tutorial](#2.2). For detailed configuration of individual features, refer to the specific sections: [Downloading Market Data](#4.1), [Complex Trading Operations](#6.3), [Renderer System](#7.1), and [Multi-Dataset Training](#6.1).

---

## Overview of Key Capabilities

Gym-Trading-Env provides four primary capabilities designed to streamline reinforcement learning research in trading domains:

| Feature | Implementation | Performance Benefit |
|---------|---------------|---------------------|
| **Fast Data Acquisition** | `ccxt` library + `asyncio` concurrent downloads | Parallel fetching from 130+ exchanges |
| **Complex Trading Operations** | Position-based action space with margin/short support | Realistic trading simulation in single environment |
| **High-Performance Rendering** | `Flask` + `pyecharts` with decoupled visualization | Renders hundreds of thousands of candles without impacting training |
| **Multi-Dataset Training** | `MultiDatasetTradingEnv` with automatic rotation | Prevents overfitting across multiple time periods/assets |

Sources: [docs/source/index.rst:49-57](), [README.md:34-42]()

---

## Feature 1: Fast Data Acquisition

### Description

The downloader module provides asynchronous data fetching from cryptocurrency exchanges using the `ccxt` library. This enables parallel downloads from multiple exchanges with automatic rate limiting.

### Implementation Architecture

```mermaid
graph TB
    User["User Code"]
    DownloadFunc["download() function<br/>gym_trading_env.downloader"]
    AsyncExecutor["asyncio.run()<br/>_get_data_from_exchange_async()"]
    
    subgraph "Exchange Layer"
        CCXT["ccxt library<br/>Exchange abstraction"]
        Binance["Binance API"]
        Coinbase["Coinbase API"]
        Bitfinex["Bitfinex API"]
    end
    
    subgraph "Rate Limiting"
        LimitRates["EXCHANGE_LIMIT_RATES<br/>Dict[exchange, rate]"]
        Semaphore["asyncio.Semaphore<br/>Concurrent control"]
    end
    
    subgraph "Output"
        PKLFile["OHLCV DataFrame<br/>Saved as .pkl file"]
    end
    
    User -->|"download(exchange_names=[])"| DownloadFunc
    DownloadFunc --> AsyncExecutor
    AsyncExecutor --> LimitRates
    LimitRates --> Semaphore
    Semaphore --> CCXT
    CCXT --> Binance
    CCXT --> Coinbase
    CCXT --> Bitfinex
    AsyncExecutor --> PKLFile
```

### Key Components

- **Function**: `download()` in `gym_trading_env/downloader.py`
- **Async Coordinator**: `_get_data_from_exchange_async()` handles concurrent requests
- **Rate Limiting**: `EXCHANGE_LIMIT_RATES` dictionary defines request limits per exchange
- **Output Format**: Pandas DataFrame with OHLCV columns (Open, High, Low, Close, Volume)

### Supported Exchanges

The system provides access to 130+ exchanges through the `ccxt` library. Rate limits are pre-configured for major exchanges to ensure compliance with API restrictions.

Sources: [docs/source/index.rst:54](), [README.md:39]()

---

## Feature 2: Complex Trading Operations

### Description

The environment supports sophisticated trading operations including short selling, margin trading, and partial position sizing within a unified position-based action space. This eliminates the need for multiple specialized environments.

### Position System Architecture

```mermaid
graph LR
    subgraph "TradingEnv"
        ActionSpace["action_space<br/>Box(0, 1)"]
        StepMethod["step(action)<br/>Process position target"]
        PortfolioObj["Portfolio object<br/>Asset valuation"]
        TargetPortfolio["TargetPortfolio object<br/>Position calculator"]
    end
    
    subgraph "Trading Operations"
        Long["Long Position<br/>action > 0.5"]
        Short["Short Position<br/>action < 0.5<br/>Requires margin"]
        Neutral["Neutral Position<br/>action = 0.5"]
    end
    
    subgraph "Position Execution"
        BorrowCalc["Calculate borrowed funds<br/>For shorts/margin"]
        FeeCalc["Apply trading fees<br/>maker_fee/taker_fee"]
        InterestCalc["Apply borrow interest<br/>interest_rate"]
    end
    
    ActionSpace --> StepMethod
    StepMethod --> TargetPortfolio
    TargetPortfolio --> Long
    TargetPortfolio --> Short
    TargetPortfolio --> Neutral
    
    Long --> FeeCalc
    Short --> BorrowCalc
    BorrowCalc --> FeeCalc
    FeeCalc --> InterestCalc
    InterestCalc --> PortfolioObj
```

### Trading Operations Support

| Operation | Action Range | Requirements | Fees Applied |
|-----------|-------------|--------------|--------------|
| Long (Buy) | 0.5 < action ≤ 1.0 | Initial capital | Trading fees |
| Short (Sell) | 0.0 ≤ action < 0.5 | Margin available | Trading fees + Interest |
| Neutral (Hold) | action = 0.5 | None | Interest on borrowed |
| Partial Position | Any value in range | None | Proportional fees |

### Core Components

- **Environment Class**: `TradingEnv` in `src/gym_trading_env/environments/trading_env.py`
- **Portfolio Management**: `Portfolio` class tracks asset holdings and valuations
- **Position Calculator**: `TargetPortfolio` class computes required trades
- **Fee Configuration**: Parameters `trading_fees`, `borrow_interest_rate` in environment initialization

Sources: [docs/source/index.rst:55](), [README.md:40]()

---

## Feature 3: High-Performance Rendering

### Description

The rendering system provides interactive web-based visualization of trading episodes without impacting training performance. It achieves this through decoupled architecture where episode logs are saved during training and rendered separately via a Flask web server.

### Rendering Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Training Phase"
        Env["TradingEnv.step()"]
        History["History object<br/>State tracking"]
        SaveMethod["save_for_render(path)<br/>Serialize to .pkl"]
    end
    
    subgraph "Rendering Phase"
        RendererClass["Renderer class<br/>gym_trading_env.renderer"]
        FlaskServer["Flask web server<br/>Port 5000"]
        PyEcharts["pyecharts library<br/>Interactive charts"]
    end
    
    subgraph "Output"
        Browser["Web Browser<br/>http://localhost:5000"]
        Candlesticks["Candlestick chart<br/>OHLCV data"]
        Metrics["Performance metrics<br/>Portfolio value, positions"]
        Actions["Agent actions<br/>Position changes"]
    end
    
    Env --> History
    History --> SaveMethod
    SaveMethod -->|"episode_*.pkl"| RendererClass
    RendererClass --> FlaskServer
    FlaskServer --> PyEcharts
    PyEcharts --> Browser
    Browser --> Candlesticks
    Browser --> Metrics
    Browser --> Actions
```

### Performance Characteristics

- **Rendering Capacity**: Displays several hundred thousand candles simultaneously
- **Decoupled Design**: Training and rendering occur in separate processes
- **Zero Training Overhead**: Episode logs saved with minimal performance impact
- **Customizable Visualization**: Support for custom metrics and indicators via `add_metric()` and `add_line()` methods

### Core Components

- **Renderer Class**: `Renderer` in `src/gym_trading_env/renderer/renderer.py`
- **Save Method**: `TradingEnv.save_for_render()` serializes episode data
- **Web Framework**: Flask provides HTTP server for interactive charts
- **Charting Library**: `pyecharts` generates interactive JavaScript visualizations
- **Log Format**: Python pickle files containing `History` object snapshots

Sources: [docs/source/index.rst:56](), [README.md:41]()

---

## Feature 4: Multi-Dataset Training

### Description

`MultiDatasetTradingEnv` extends the base environment to train agents across multiple datasets, preventing overfitting to specific market conditions. The environment automatically rotates through datasets on each episode reset.

### Multi-Dataset System

```mermaid
graph TB
    subgraph "Environment Configuration"
        MultiEnv["MultiDatasetTradingEnv"]
        DatasetList["List of DataFrames<br/>Multiple time periods/assets"]
        Preprocessor["Preprocessing function<br/>Applied to each dataset"]
    end
    
    subgraph "Episode Management"
        Reset["reset() called"]
        Selector["Random dataset selection<br/>Or sequential rotation"]
        Preprocess["Apply preprocessing<br/>Feature engineering"]
        InitState["Initialize episode state<br/>On selected dataset"]
    end
    
    subgraph "Training Loop"
        Agent["RL Agent"]
        Step["step(action)"]
        NextDataset["Episode terminates<br/>Select new dataset"]
    end
    
    DatasetList --> MultiEnv
    Preprocessor --> MultiEnv
    MultiEnv --> Reset
    Reset --> Selector
    Selector --> Preprocess
    Preprocess --> InitState
    InitState --> Agent
    Agent --> Step
    Step --> NextDataset
    NextDataset --> Reset
```

### Dataset Rotation Behavior

| Episode | Dataset Selected | Preprocessing Applied | Starting Point |
|---------|-----------------|------------------------|----------------|
| 1 | Random/Sequential from list | Yes, on-demand | Random position in dataset |
| 2 | Different dataset | Yes, on-demand | Random position in dataset |
| n | Continues rotation | Yes, on-demand | Random position in dataset |

### Implementation Details

- **Base Class**: Inherits from `TradingEnv`
- **Location**: `MultiDatasetTradingEnv` in `src/gym_trading_env/environments/trading_env.py`
- **Dataset Storage**: Accepts list of DataFrames or list of file paths
- **Preprocessing**: Optional function applied to each dataset before episode starts
- **Rotation Strategy**: Configurable between random selection and sequential iteration

### Benefits

- **Generalization**: Exposure to diverse market conditions across training
- **Overfitting Prevention**: Agent cannot memorize specific dataset patterns
- **Efficient Memory**: Datasets loaded on-demand rather than all simultaneously
- **Flexible Configuration**: Supports mixing different assets, timeframes, and market regimes

Sources: [docs/source/index.rst:92](), Diagram 2 from high-level architecture

---

## Feature 5: Gymnasium API Compliance

### Description

Gym-Trading-Env implements the standard Gymnasium interface, ensuring compatibility with any reinforcement learning framework that supports the Gymnasium API (Stable-Baselines3, Ray RLlib, custom implementations).

### Gymnasium Interface Implementation

```mermaid
graph TB
    subgraph "Gymnasium Standard API"
        GymEnv["gym.Env<br/>Base class"]
        Reset["reset() -> observation, info"]
        Step["step(action) -> obs, reward, terminated, truncated, info"]
        ActionSpace["action_space: gym.Space"]
        ObsSpace["observation_space: gym.Space"]
    end
    
    subgraph "TradingEnv Implementation"
        TradingEnv["TradingEnv(gym.Env)"]
        TradingReset["reset()<br/>Initialize episode"]
        TradingStep["step(action)<br/>Execute trade"]
        BoxAction["action_space = Box(0, 1)<br/>Position target"]
        BoxObs["observation_space = Box()<br/>Features from DataFrame"]
    end
    
    subgraph "RL Framework Compatibility"
        SB3["Stable-Baselines3<br/>PPO, A2C, DQN, etc."]
        RLlib["Ray RLlib<br/>Distributed training"]
        CustomRL["Custom RL Algorithms<br/>Any gym-compatible"]
    end
    
    GymEnv --> TradingEnv
    Reset --> TradingReset
    Step --> TradingStep
    ActionSpace --> BoxAction
    ObsSpace --> BoxObs
    
    TradingEnv --> SB3
    TradingEnv --> RLlib
    TradingEnv --> CustomRL
```

### Standard Interface Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `reset()` | `tuple[np.ndarray, dict]` | Initialize new episode, return first observation |
| `step(action)` | `tuple[np.ndarray, float, bool, bool, dict]` | Execute action, return transition tuple |
| `render()` | `None` | Placeholder for live rendering (use `save_for_render()` instead) |
| `close()` | `None` | Cleanup environment resources |

### Space Definitions

- **Action Space**: `gym.spaces.Box(low=0.0, high=1.0, shape=(1,))` - Continuous position target
- **Observation Space**: `gym.spaces.Box(low=-np.inf, high=np.inf, shape=(n_features,))` - Feature vector from DataFrame

### Framework Integration

The environment can be instantiated using standard Gymnasium registration:

```python
import gymnasium as gym
env = gym.make('TradingEnv', ...)
```

Or directly:

```python
from gym_trading_env import TradingEnv
env = TradingEnv(df=data, ...)
```

Sources: Diagram 5 from high-level architecture, [docs/source/index.rst:42-43]()

---

## Summary Table

The following table maps each key feature to its primary implementation components:

| Feature | Primary Classes/Functions | Key Files | Related Pages |
|---------|--------------------------|-----------|---------------|
| Fast Data Acquisition | `download()`, `EXCHANGE_LIMIT_RATES` | `gym_trading_env/downloader.py` | [Downloading Market Data](#4.1) |
| Complex Trading Operations | `TradingEnv`, `Portfolio`, `TargetPortfolio` | `environments/trading_env.py` | [Position System](#5.2), [Complex Trading Operations](#6.3) |
| High-Performance Rendering | `Renderer`, `save_for_render()` | `renderer/renderer.py` | [Renderer System](#7.1) |
| Multi-Dataset Training | `MultiDatasetTradingEnv` | `environments/trading_env.py` | [Multi-Dataset Training](#6.1) |
| Gymnasium API Compliance | `TradingEnv(gym.Env)` | `environments/trading_env.py` | [TradingEnv](#3.1), [RL Frameworks](#12) |

Sources: [docs/source/index.rst:49-57](), [README.md:34-42]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Gym-Trading-Env's architecture, explaining how major components are organized and how they interact. It covers the system's modular structure, data flow patterns, and design principles that enable fast, customizable reinforcement learning trading simulations.

For installation and setup details, see [Installation](#2.1). For detailed API documentation, see [API Reference](#9). For information on specific components like the History object or Portfolio management, see [Utility Classes](#9.5).

## System Architecture Layers

Gym-Trading-Env is organized into five distinct architectural layers:

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        USER_API["Gymnasium API\n(gym.make, reset, step)"]
        CLI["Command Line\n(Data Download)"]
    end
    
    subgraph "Layer 2: Environment Core"
        TradingEnv["TradingEnv\nenvironments.py:26-308"]
        MultiDatasetTradingEnv["MultiDatasetTradingEnv\nenvironments.py:309-402"]
    end
    
    subgraph "Layer 3: State Management"
        History["History\nutils/history.py"]
        Portfolio["Portfolio\nutils/portfolio.py"]
        TargetPortfolio["TargetPortfolio\nutils/portfolio.py"]
    end
    
    subgraph "Layer 4: Data Processing"
        Downloader["download function\ndownloader/download.py"]
        Preprocessor["preprocess functions\nuser-defined"]
    end
    
    subgraph "Layer 5: Visualization"
        Renderer["Renderer\nrenderer/renderer.py"]
        Flask["Flask Server"]
        PyEcharts["pyecharts Charts"]
    end
    
    USER_API --> TradingEnv
    USER_API --> MultiDatasetTradingEnv
    CLI --> Downloader
    
    TradingEnv --> History
    TradingEnv --> Portfolio
    TradingEnv --> TargetPortfolio
    MultiDatasetTradingEnv -.->|"inherits"| TradingEnv
    
    Downloader --> Preprocessor
    Preprocessor --> TradingEnv
    Preprocessor --> MultiDatasetTradingEnv
    
    TradingEnv --> Renderer
    MultiDatasetTradingEnv --> Renderer
    Renderer --> Flask
    Flask --> PyEcharts
```

**Sources:** [src/gym_trading_env/environments.py:1-402](), [pyproject.toml:20]()

## Core Components

### Environment Classes

The system provides two Gymnasium-compliant environment classes that implement the standard RL interface:

| Class | File Location | Primary Role | Key Feature |
|-------|---------------|--------------|-------------|
| `TradingEnv` | [environments.py:26-308]() | Single-dataset simulation | Fast, customizable base environment |
| `MultiDatasetTradingEnv` | [environments.py:309-402]() | Multi-dataset training | Dataset rotation to prevent overfitting |

```mermaid
classDiagram
    class gym_Env {
        <<interface>>
        +reset()
        +step()
        +render()
    }
    
    class TradingEnv {
        -df: DataFrame
        -positions: list
        -_idx: int
        -_portfolio: TargetPortfolio
        -historical_info: History
        +__init__(df, positions, ...)
        +reset() obs, info
        +step(position_index) obs, reward, done, truncated, info
        +_trade(position, price)
        +add_limit_order(position, limit)
        +save_for_render(dir)
    }
    
    class MultiDatasetTradingEnv {
        -dataset_dir: str
        -dataset_pathes: list
        -dataset_nb_uses: ndarray
        +__init__(dataset_dir, preprocess, ...)
        +next_dataset() DataFrame
        +reset() obs, info
    }
    
    gym_Env <|-- TradingEnv
    TradingEnv <|-- MultiDatasetTradingEnv
```

**Sources:** [src/gym_trading_env/environments.py:26-308](), [src/gym_trading_env/environments.py:309-402]()

### State Management Components

Three core classes manage environment state, portfolio positions, and historical data:

```mermaid
graph LR
    TradingEnv["TradingEnv"]
    History["History Object\nhistory.py"]
    TargetPortfolio["TargetPortfolio\nportfolio.py"]
    Portfolio["Portfolio\nportfolio.py"]
    
    TradingEnv -->|"creates & updates"| History
    TradingEnv -->|"initializes as"| TargetPortfolio
    TargetPortfolio -.->|"inherits from"| Portfolio
    
    History -->|"stores: portfolio_valuation,\nposition, reward,\nportfolio_distribution"| TradingEnv
    TargetPortfolio -->|"provides: trade_to_position(),\nvalorisations(),\nreal_position()"| TradingEnv
```

**Sources:** [src/gym_trading_env/environments.py:10-11](), [src/gym_trading_env/environments.py:179-183](), [src/gym_trading_env/environments.py:185-197]()

### Data Pipeline Architecture

The data pipeline consists of two stages: acquisition and preprocessing.

```mermaid
flowchart LR
    subgraph "External Data"
        CCXT["ccxt Library\n130+ exchanges"]
        Exchanges["Exchange APIs\nBinance, Coinbase, etc."]
    end
    
    subgraph "Acquisition"
        download["download function\ndownloader/download.py"]
        pkl_files["Raw OHLCV Data\n.pkl files"]
    end
    
    subgraph "Preprocessing"
        preprocess_fn["preprocess function\nuser-defined"]
        features["DataFrame with features"]
    end
    
    subgraph "Environment"
        _set_df["_set_df method\nenvironments.py:128-144"]
        _features_columns["_features_columns\n_obs_array\n_info_array"]
    end
    
    CCXT --> download
    Exchanges --> download
    download --> pkl_files
    pkl_files --> preprocess_fn
    preprocess_fn --> features
    features --> _set_df
    _set_df --> _features_columns
```

**Sources:** [pyproject.toml:20](), [src/gym_trading_env/environments.py:128-144]()

## Data Flow Through the System

### Episode Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant TradingEnv
    participant History
    participant TargetPortfolio
    
    User->>TradingEnv: reset(seed, options)
    activate TradingEnv
    
    TradingEnv->>TradingEnv: _step = 0
    TradingEnv->>TradingEnv: Select initial _position
    TradingEnv->>TradingEnv: Set _idx (consider windows, max_episode_duration)
    
    TradingEnv->>TargetPortfolio: Create portfolio
    Note over TargetPortfolio: position, value, price
    
    TradingEnv->>History: Initialize historical_info
    TradingEnv->>History: set(idx, step, date, position, ...)
    
    TradingEnv->>TradingEnv: _get_obs()
    TradingEnv-->>User: observation, info
    deactivate TradingEnv
```

**Sources:** [src/gym_trading_env/environments.py:163-199]()

### Step Execution Flow

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant Portfolio
    participant History
    
    Agent->>TradingEnv: step(position_index)
    activate TradingEnv
    
    TradingEnv->>TradingEnv: _take_action(positions[position_index])
    alt position changed
        TradingEnv->>TradingEnv: _trade(position)
        TradingEnv->>Portfolio: trade_to_position(position, price, fees)
    end
    
    TradingEnv->>TradingEnv: _idx += 1, _step += 1
    TradingEnv->>TradingEnv: _take_action_order_limit()
    
    TradingEnv->>Portfolio: update_interest(borrow_interest_rate)
    TradingEnv->>Portfolio: valorisation(price)
    Portfolio-->>TradingEnv: portfolio_value
    
    TradingEnv->>TradingEnv: Check termination conditions
    
    TradingEnv->>History: add(idx, step, position, portfolio_valuation, ...)
    
    alt not done
        TradingEnv->>TradingEnv: reward_function(history)
        TradingEnv->>History: Update reward
    end
    
    alt done or truncated
        TradingEnv->>TradingEnv: calculate_metrics()
        TradingEnv->>TradingEnv: log()
    end
    
    TradingEnv->>TradingEnv: _get_obs()
    TradingEnv-->>Agent: obs, reward, done, truncated, info
    deactivate TradingEnv
```

**Sources:** [src/gym_trading_env/environments.py:233-272]()

## Module Organization

### Package Structure

The codebase is organized into distinct modules with clear responsibilities:

```mermaid
graph TB
    root["gym-trading-env/"]
    
    src["src/gym_trading_env/"]
    docs["docs/"]
    examples["examples/"]
    
    root --> src
    root --> docs
    root --> examples
    root --> pyproject["pyproject.toml"]
    root --> README["README.md"]
    
    src --> environments["environments.py\nTradingEnv\nMultiDatasetTradingEnv"]
    src --> utils_dir["utils/"]
    src --> downloader_dir["downloader/"]
    src --> renderer_dir["renderer/"]
    src --> init["__init__.py"]
    
    utils_dir --> history["history.py\nHistory class"]
    utils_dir --> portfolio["portfolio.py\nPortfolio, TargetPortfolio"]
    
    downloader_dir --> download["download.py\ndownload function"]
    
    renderer_dir --> renderer["renderer.py\nRenderer class"]
    
    docs --> conf["conf.py\nSphinx config"]
    docs --> source["source/*.rst\nDocumentation pages"]
    
    examples --> example_scripts["*.py\nUsage examples"]
```

**Sources:** [README.md:1-64](), [pyproject.toml:1-24]()

### Dependency Graph

```mermaid
graph TD
    subgraph "Core Dependencies"
        gymnasium["gymnasium>=0.28.1"]
        pandas["pandas>=1.5.3"]
        numpy["numpy>=1.21.1"]
    end
    
    subgraph "Data Acquisition"
        ccxt["ccxt==3.0.59"]
        nest_asyncio["nest_asyncio"]
    end
    
    subgraph "Visualization"
        flask["flask>=2.2.3"]
        pyecharts["pyecharts>=2.0.2"]
    end
    
    TradingEnv["TradingEnv\nenvironments.py"]
    History["History\nutils/history.py"]
    Portfolio["Portfolio\nutils/portfolio.py"]
    Downloader["download\ndownloader/download.py"]
    Renderer["Renderer\nrenderer/renderer.py"]
    
    gymnasium --> TradingEnv
    pandas --> TradingEnv
    numpy --> TradingEnv
    pandas --> History
    numpy --> History
    pandas --> Portfolio
    numpy --> Portfolio
    
    ccxt --> Downloader
    nest_asyncio --> Downloader
    pandas --> Downloader
    
    flask --> Renderer
    pyecharts --> Renderer
    pandas --> Renderer
```

**Sources:** [pyproject.toml:20]()

## Key Design Patterns

### Strategy Pattern: Customizable Functions

The environment uses the Strategy pattern to allow users to inject custom behavior without subclassing:

```mermaid
graph LR
    TradingEnv["TradingEnv"]
    
    subgraph "Customizable Strategies"
        reward_function["reward_function\nenvironments.py:17-18\n(default: basic_reward_function)"]
        dynamic_features["dynamic_feature_functions\nenvironments.py:20-24\n(default: last_position, real_position)"]
        preprocess["preprocess function\nenvironments.py:369\n(default: identity)"]
    end
    
    TradingEnv -->|"__init__ parameter"| reward_function
    TradingEnv -->|"__init__ parameter"| dynamic_features
    TradingEnv -->|"__init__ parameter"| preprocess
    
    reward_function -->|"called in step()"| TradingEnv
    dynamic_features -->|"called in _get_obs()"| TradingEnv
```

**Sources:** [src/gym_trading_env/environments.py:17-24](), [src/gym_trading_env/environments.py:82-100](), [src/gym_trading_env/environments.py:369]()

### Template Method Pattern: Episode Lifecycle

The `TradingEnv` class defines the episode lifecycle template, with hooks for customization:

| Method | Type | Line Reference | Purpose |
|--------|------|----------------|---------|
| `reset()` | Template | [environments.py:163-199]() | Initialize episode state |
| `step()` | Template | [environments.py:233-272]() | Execute one timestep |
| `_take_action()` | Hook | [environments.py:213-215]() | Handle position changes |
| `_trade()` | Hook | [environments.py:204-211]() | Execute trades |
| `reward_function` | Strategy | [environments.py:100]() | User-provided reward calculation |
| `calculate_metrics()` | Hook | [environments.py:279-286]() | Compute episode metrics |

**Sources:** [src/gym_trading_env/environments.py:163-272]()

### Inheritance Pattern: Environment Specialization

`MultiDatasetTradingEnv` extends `TradingEnv` by overriding specific methods:

```mermaid
classDiagram
    class TradingEnv {
        +__init__(df, ...)
        +reset() obs, info
        +step(position_index) tuple
        #_set_df(df)
    }
    
    class MultiDatasetTradingEnv {
        -dataset_dir: str
        -dataset_pathes: list
        -_episodes_on_this_dataset: int
        +__init__(dataset_dir, preprocess, ...)
        +reset() obs, info
        +next_dataset() DataFrame
    }
    
    TradingEnv <|-- MultiDatasetTradingEnv
    
    note for MultiDatasetTradingEnv "Overrides reset() to call\nnext_dataset() and _set_df()\nwhen switching datasets"
```

**Sources:** [src/gym_trading_env/environments.py:309-402]()

### Observer Pattern: State Tracking

The `History` object acts as an observer, recording all state transitions during an episode:

```mermaid
sequenceDiagram
    participant TradingEnv
    participant History
    
    Note over TradingEnv,History: Initialization
    TradingEnv->>History: set(idx, step, date, position, ...)
    
    loop Each Step
        TradingEnv->>TradingEnv: Execute actions
        TradingEnv->>History: add(idx, step, position, portfolio_valuation, ...)
        
        alt Reward calculation
            TradingEnv->>History: Read historical data
            History-->>TradingEnv: history["portfolio_valuation", -1]
            TradingEnv->>TradingEnv: Compute reward
            TradingEnv->>History: Update history["reward", -1]
        end
    end
    
    Note over TradingEnv,History: Episode End
    TradingEnv->>History: Read all history for metrics
    TradingEnv->>TradingEnv: save_for_render() serializes History
```

**Sources:** [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-267](), [src/gym_trading_env/environments.py:296-307]()

## Visualization Architecture

The visualization system is decoupled from the training loop for performance:

```mermaid
flowchart TB
    subgraph "Training Phase"
        TradingEnv["TradingEnv"]
        History["History Object"]
        pkl["Episode Log Files\n.pkl format"]
    end
    
    subgraph "Visualization Phase (Separate)"
        Renderer["Renderer Class\nrenderer/renderer.py"]
        Flask["Flask Server"]
        Browser["Web Browser"]
    end
    
    TradingEnv -->|"maintains"| History
    TradingEnv -->|"save_for_render(dir)\nenvironments.py:296-307"| pkl
    
    pkl -->|"load logs"| Renderer
    Renderer -->|"serves on\nlocalhost:5000"| Flask
    Flask -->|"pyecharts\ninteractive charts"| Browser
    
    note1["Training and visualization\nare temporally separated"]
    pkl -.-> note1
```

The `save_for_render()` method [environments.py:296-307]() serializes episode data:

1. Extracts relevant columns from `History` object
2. Creates a DataFrame indexed by date
3. Joins with original market data (OHLC)
4. Saves to pickle file with timestamp

**Sources:** [src/gym_trading_env/environments.py:296-307](), [README.md:40-44]()

## Configuration and Extension Points

The architecture provides multiple extension points:

| Extension Point | Location | Type | Purpose |
|----------------|----------|------|---------|
| `reward_function` | [environments.py:100]() | Function parameter | Custom reward calculation |
| `dynamic_feature_functions` | [environments.py:99]() | List parameter | Custom observation features |
| `preprocess` | [environments.py:369]() | Function parameter | Data preprocessing pipeline |
| `add_metric()` | [environments.py:274-278]() | Method | Add custom logging metrics |
| `add_limit_order()` | [environments.py:227-231]() | Method | Advanced order types |
| `positions` | [environments.py:98]() | List parameter | Define allowed positions |

**Sources:** [src/gym_trading_env/environments.py:79-106](), [src/gym_trading_env/environments.py:227-231](), [src/gym_trading_env/environments.py:274-278]()

## Summary

Gym-Trading-Env's architecture follows these principles:

1. **Modularity**: Clear separation between environments, state management, data pipeline, and visualization
2. **Extensibility**: Strategy pattern enables customization without inheritance
3. **Performance**: Decoupled rendering, vectorization support, efficient numpy operations
4. **Standards Compliance**: Full Gymnasium API compatibility for framework interoperability
5. **Simplicity**: Single base class (`TradingEnv`) handles most use cases, with `MultiDatasetTradingEnv` for advanced scenarios

The system is designed to balance ease of use (simple pip install, sensible defaults) with flexibility (extensive customization options) while maintaining high performance for RL training workflows.

**Sources:** [README.md:27-44](), [src/gym_trading_env/environments.py:1-402](), [pyproject.toml:1-24]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/getting_started.rst](docs/source/getting_started.rst)

</details>



## Purpose and Scope

This page provides an overview of how to begin using Gym-Trading-Env for reinforcement learning trading research. It covers the essential workflow from installation through creating your first trading environment and understanding the core system components. This page serves as an entry point to guide users through their first interactions with the library.

For detailed installation instructions, see [Installation](#2.1). For a complete walkthrough of creating your first agent, see [Quick Start Tutorial](#2.2). For deeper explanation of fundamental concepts, see [Core Concepts](#2.3).

**Sources:** [README.md:1-64](), [docs/source/getting_started.rst:1-29]()

## Prerequisites

Gym-Trading-Env requires:
- Python 3.9 or higher
- Windows, macOS, or Linux operating system
- Familiarity with the Gymnasium (OpenAI Gym) API
- Basic understanding of reinforcement learning concepts

The library is designed to be framework-agnostic and works with any RL library that supports the Gymnasium interface, including Stable-Baselines3, Ray RLlib, and custom implementations. For RL framework integration details, see [Integration with RL Frameworks](#12).

**Sources:** [README.md:49]()

## Getting Started Workflow

The typical workflow for using Gym-Trading-Env follows these stages:

```mermaid
flowchart TD
    A["Install Package<br/>(pip install gym-trading-env)"] --> B["Import Module<br/>(import gym_trading_env)"]
    B --> C["Acquire Market Data<br/>(gym_trading_env.downloader.download)"]
    C --> D["Prepare DataFrame<br/>(OHLCV + features)"]
    D --> E{"Choose Environment Type"}
    E -->|"Single Dataset"| F["Create TradingEnv<br/>(gym.make('TradingEnv'))"]
    E -->|"Multiple Datasets"| G["Create MultiDatasetTradingEnv<br/>(gym.make('MultiDatasetTradingEnv'))"]
    F --> H["Train RL Agent<br/>(env.reset / env.step)"]
    G --> H
    H --> I["Save Episode Logs<br/>(env.save_for_render)"]
    I --> J["Visualize Results<br/>(Renderer class)"]
    J --> K{"Iterate?"}
    K -->|"Yes"| L["Customize<br/>(rewards, metrics, features)"]
    L --> H
    K -->|"No"| M["Deploy Strategy"]
```

**Diagram: Complete User Workflow with Code Entities**

Each stage in this workflow is explained in detail in subsequent pages. The workflow emphasizes the modular nature of the system: data acquisition, environment configuration, training, and visualization are separated into distinct phases.

**Sources:** [README.md:27-64](), [docs/source/getting_started.rst:4-28]()

## Core System Components

Understanding the relationship between key classes is essential for effective use of the library:

```mermaid
graph TB
    subgraph "External Interface"
        USER["RL Agent<br/>(your code)"]
        GYM_API["Gymnasium API<br/>(reset, step, render)"]
    end
    
    subgraph "gym_trading_env Package"
        TRADING_ENV["TradingEnv<br/>(src/gym_trading_env/envs/trading_env.py)"]
        MULTI_ENV["MultiDatasetTradingEnv<br/>(src/gym_trading_env/envs/multi_dataset_trading_env.py)"]
        
        subgraph "State Management"
            HISTORY["History<br/>(src/gym_trading_env/history.py)"]
            PORTFOLIO["Portfolio<br/>(src/gym_trading_env/portfolio.py)"]
        end
        
        subgraph "Data Pipeline"
            DOWNLOADER["downloader.download()<br/>(src/gym_trading_env/downloader.py)"]
            DATAFRAME["pd.DataFrame<br/>(OHLCV + features)"]
        end
        
        subgraph "Visualization"
            RENDERER["Renderer<br/>(src/gym_trading_env/renderer/renderer.py)"]
            PKL_LOGS["Episode Logs<br/>(.pkl files)"]
        end
    end
    
    USER -->|"actions"| GYM_API
    GYM_API -->|"observations/rewards"| USER
    GYM_API <-->|"implements"| TRADING_ENV
    GYM_API <-->|"implements"| MULTI_ENV
    
    MULTI_ENV -->|"inherits from"| TRADING_ENV
    TRADING_ENV -->|"manages"| HISTORY
    TRADING_ENV -->|"manages"| PORTFOLIO
    
    DOWNLOADER -->|"creates"| DATAFRAME
    DATAFRAME -->|"input to"| TRADING_ENV
    DATAFRAME -->|"input to"| MULTI_ENV
    
    TRADING_ENV -->|"saves"| PKL_LOGS
    MULTI_ENV -->|"saves"| PKL_LOGS
    PKL_LOGS -->|"loads into"| RENDERER
    
    HISTORY -->|"tracks state"| PORTFOLIO
    PORTFOLIO -->|"valuation data"| HISTORY
```

**Diagram: Core Class Architecture and Relationships**

### Component Descriptions

| Component | Module Path | Purpose |
|-----------|-------------|---------|
| `TradingEnv` | `src/gym_trading_env/envs/trading_env.py` | Main environment class for single-dataset trading simulation |
| `MultiDatasetTradingEnv` | `src/gym_trading_env/envs/multi_dataset_trading_env.py` | Extended environment that rotates through multiple datasets to prevent overfitting |
| `History` | `src/gym_trading_env/history.py` | Tracks historical state information throughout an episode |
| `Portfolio` | `src/gym_trading_env/portfolio.py` | Manages asset valuation, positions, and portfolio calculations |
| `download()` | `src/gym_trading_env/downloader.py` | Asynchronous function to download market data from exchanges |
| `Renderer` | `src/gym_trading_env/renderer/renderer.py` | Flask-based web application for visualizing trading episodes |

**Sources:** Architecture diagrams, [README.md:34-44]()

## Basic Usage Pattern

The minimal code pattern for using Gym-Trading-Env follows the standard Gymnasium API:

```python
import gym_trading_env
import gymnasium as gym

# Create environment
env = gym.make('TradingEnv', 
               name='example',
               df=your_dataframe)  # DataFrame with OHLCV + features

# Training loop
obs, info = env.reset()
done = False

while not done:
    action = agent.predict(obs)  # Your RL agent
    obs, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated

# Save for visualization
env.save_for_render(dir="render_logs")
```

The `TradingEnv` class is registered with Gymnasium upon import via `gym_trading_env.__init__.py`, making it accessible through `gym.make()`. The environment follows the standard reset/step loop pattern familiar to all Gymnasium users.

**Sources:** [docs/source/getting_started.rst:20-28](), [README.md:27-28]()

## Installation Methods

Two installation methods are supported:

### Method 1: PyPI Installation
```bash
pip install gym-trading-env
```

This installs the latest stable release from PyPI. The package name is `gym-trading-env` but imports as `gym_trading_env`.

### Method 2: Source Installation
```bash
git clone https://github.com/ClementPerroud/Gym-Trading-Env
cd Gym-Trading-Env
pip install -e .
```

Source installation is useful for development or accessing unreleased features. The `-e` flag installs in editable mode.

For detailed dependency information and troubleshooting, see [Installation](#2.1).

**Sources:** [README.md:46-59](), [docs/source/getting_started.rst:4-17]()

## Environment Registration

Upon importing `gym_trading_env`, two environments are automatically registered with Gymnasium:

```python
import gym_trading_env  # Registers 'TradingEnv' and 'MultiDatasetTradingEnv'
import gymnasium as gym

# Now available via gym.make()
env = gym.make('TradingEnv', name='btc', df=dataframe)
# or
env = gym.make('MultiDatasetTradingEnv', name='multi', df_list=dataframe_list)
```

The registration happens automatically in the package's `__init__.py` module, which calls `gymnasium.register()` for both environment classes. This follows Gymnasium's standard environment registration pattern.

**Sources:** [docs/source/getting_started.rst:20-28]()

## Key Design Principles

Understanding the design philosophy helps users leverage the library effectively:

### Separation of Concerns
- **Data Acquisition**: The `downloader` module operates independently and outputs `.pkl` files
- **Training**: Environments focus solely on simulation without rendering overhead
- **Visualization**: The `Renderer` class decouples visualization from training for performance

### Position-Based Actions
Actions represent target portfolio positions (continuous values from -1 to 1) rather than discrete buy/sell signals. This enables:
- Partial positions
- Short selling
- Margin trading
- Complex strategies with single actions

For details on the position system, see [Position System](#5.2).

### Customization Through Callbacks
The library provides hooks for custom behavior without modifying core classes:
- `reward_function`: Custom reward calculation
- `add_metric()`: Track custom performance indicators
- Dynamic/static features: Extend observations

For customization details, see [Customization Guide](#8).

**Sources:** [README.md:34-44](), Architecture diagrams

## Next Steps

After completing installation, proceed through these topics in order:

1. **[Installation](#2.1)**: Detailed setup instructions, dependencies, and troubleshooting
2. **[Quick Start Tutorial](#2.2)**: Complete walkthrough of creating and training your first agent
3. **[Core Concepts](#2.3)**: Fundamental concepts including positions, observations, rewards, and episodes

For users already familiar with the basics:
- **[Trading Environments](#3)**: Comprehensive environment configuration options
- **[Data Management](#4)**: Acquiring and preparing market data
- **[Training RL Agents](#5)**: Detailed training guide with reward functions and metrics
- **[Examples and Tutorials](#10)**: Working code examples demonstrating various use cases

**Sources:** Table of contents, [README.md:31](), [README.md:62]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/getting_started.rst](docs/source/getting_started.rst)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the installation procedures for Gym-Trading-Env, including system requirements, dependency specifications, and verification methods. For information about using the environment after installation, see [Quick Start Tutorial](#2.2).

---

## System Requirements

Gym-Trading-Env is a pure Python package with specific runtime requirements defined in the package metadata.

### Python Version

The package requires Python 3.7 or higher as specified in [pyproject.toml:14](). However, the documentation in [docs/source/getting_started.rst:7]() indicates that Python 3.9+ is recommended for full compatibility.

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Python | 3.7 | 3.9+ |
| pip | Any version supporting PEP 517 | Latest |

### Platform Support

The package is platform-agnostic and supports:
- Windows
- macOS
- Linux

No platform-specific code or compilation is required.

**Sources:** [pyproject.toml:14](), [docs/source/getting_started.rst:7]()

---

## Dependencies

Gym-Trading-Env declares seven mandatory dependencies in its package configuration. These dependencies are automatically installed when using pip.

```mermaid
graph TB
    GTE["gym-trading-env<br/>v0.3.2"]
    
    subgraph "Core Scientific Stack"
        PANDAS["pandas<br/>>=1.5.3"]
        NUMPY["numpy<br/>>=1.21.1"]
    end
    
    subgraph "Reinforcement Learning"
        GYM["gymnasium<br/>>=0.28.1"]
    end
    
    subgraph "Visualization"
        FLASK["flask<br/>>=2.2.3"]
        PYECHARTS["pyecharts<br/>>=2.0.2"]
    end
    
    subgraph "Data Acquisition"
        CCXT["ccxt<br/>==3.0.59"]
        NEST["nest_asyncio<br/>(any version)"]
    end
    
    GTE --> PANDAS
    GTE --> NUMPY
    GTE --> GYM
    GTE --> FLASK
    GTE --> PYECHARTS
    GTE --> CCXT
    GTE --> NEST
```

### Dependency Specifications

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `pandas` | >=1.5.3 | DataFrame operations for market data |
| `numpy` | >=1.21.1 | Numerical array operations |
| `gymnasium` | >=0.28.1 | Standard RL environment API |
| `flask` | >=2.2.3 | Web server for visualization renderer |
| `pyecharts` | >=2.0.2 | Interactive chart generation |
| `ccxt` | ==3.0.59 | Cryptocurrency exchange API access |
| `nest_asyncio` | (any) | Nested event loop support for Jupyter |

Note that `ccxt` uses an exact version pin (`==3.0.59`) rather than a minimum version constraint, indicating API stability requirements for exchange integrations.

**Sources:** [pyproject.toml:20]()

---

## Installation Methods

Two primary installation methods are supported: package installation from PyPI and source installation from the GitHub repository.

```mermaid
flowchart LR
    USER["User"]
    
    subgraph "Method 1: PyPI"
        PYPI["PyPI Registry<br/>pypi.org"]
        PIP1["pip install<br/>gym-trading-env"]
        WHEEL["Wheel Package<br/>.whl"]
    end
    
    subgraph "Method 2: Source"
        GITHUB["GitHub Repository<br/>ClementPerroud/Gym-Trading-Env"]
        CLONE["git clone"]
        SOURCE["Source Code<br/>pyproject.toml"]
        PIP2["pip install -e ."]
    end
    
    subgraph "Installation Result"
        SITE["site-packages/<br/>gym_trading_env/"]
        DEPS["Dependencies<br/>Auto-installed"]
    end
    
    USER --> PIP1
    PIP1 --> PYPI
    PYPI --> WHEEL
    WHEEL --> SITE
    
    USER --> CLONE
    CLONE --> GITHUB
    GITHUB --> SOURCE
    SOURCE --> PIP2
    PIP2 --> SITE
    
    WHEEL --> DEPS
    PIP2 --> DEPS
```

### Method 1: PyPI Installation (Recommended)

The standard installation method uses pip to download the package from the Python Package Index.

```bash
pip install gym-trading-env
```

This command:
1. Downloads the wheel package from PyPI
2. Installs the package to `site-packages/gym_trading_env/`
3. Automatically resolves and installs all dependencies listed in [pyproject.toml:20]()
4. Makes the package importable via `import gym_trading_env`

The PyPI distribution includes only the runtime package, not development files or documentation source.

**Sources:** [docs/source/getting_started.rst:11](), [pyproject.toml:6]()

### Method 2: Source Installation

Source installation provides access to the full repository including examples, documentation source, and development files.

**Step 1: Clone the repository**

```bash
git clone https://github.com/ClementPerroud/Gym-Trading-Env
cd Gym-Trading-Env
```

**Step 2: Install in development mode**

```bash
pip install -e .
```

The `-e` flag installs the package in "editable" mode, creating a link from `site-packages` to the cloned repository. This allows code modifications to take effect without reinstallation.

The repository URL is defined in [pyproject.toml:23]() as `https://github.com/ClementPerroud/Gym-Trading-Env`.

**Sources:** [docs/source/getting_started.rst:17](), [pyproject.toml:23]()

---

## Package Metadata Structure

The package configuration uses the modern `pyproject.toml` format following PEP 517 and PEP 621 specifications.

```mermaid
graph TB
    subgraph "pyproject.toml Structure"
        ROOT["pyproject.toml"]
        
        BUILD["[build-system]<br/>setuptools>=61.0"]
        
        PROJECT["[project]"]
        META["name: gym-trading-env<br/>version: 0.3.2<br/>requires-python: >=3.7"]
        AUTHORS["authors<br/>Clement Perroud"]
        DEPS["dependencies<br/>7 packages"]
        CLASSIFIERS["classifiers<br/>Python 3, MIT, OS Independent"]
        
        URLS["[project.urls]"]
        HOMEPAGE["Homepage: GitHub"]
        BUGTRACK["Bug Tracker: GitHub Issues"]
    end
    
    ROOT --> BUILD
    ROOT --> PROJECT
    ROOT --> URLS
    
    PROJECT --> META
    PROJECT --> AUTHORS
    PROJECT --> DEPS
    PROJECT --> CLASSIFIERS
    
    URLS --> HOMEPAGE
    URLS --> BUGTRACK
```

### Key Configuration Sections

**Build System** [pyproject.toml:1-3]()
- Build backend: `setuptools.build_meta`
- Minimum setuptools version: 61.0

**Project Metadata** [pyproject.toml:5-19]()
- Package name on PyPI: `gym-trading-env`
- Import name: `gym_trading_env` (underscore, not hyphen)
- Current version: 0.3.2
- License: MIT (file: LICENSE.txt)

**Project URLs** [pyproject.toml:22-24]()
- Homepage: `https://github.com/ClementPerroud/Gym-Trading-Env`
- Bug tracker: `https://github.com/ClementPerroud/Gym-Trading-Env/issues`

**Sources:** [pyproject.toml:1-24]()

---

## Verifying Installation

After installation, verify that the package is correctly installed and importable.

### Import Test

```python
import gym_trading_env
```

Note that the import name uses underscores (`gym_trading_env`) while the pip package name uses hyphens (`gym-trading-env`), as is standard in Python packaging.

### Version Check

Check the installed version matches the expected version from [pyproject.toml:7]():

```python
import gym_trading_env
# Package version can be checked via package metadata tools
import importlib.metadata
version = importlib.metadata.version('gym-trading-env')
print(f"Installed version: {version}")  # Should print: 0.3.2
```

### Dependency Verification

All dependencies should be automatically installed. Verify critical dependencies:

```python
import pandas  # Data processing
import numpy  # Numerical operations
import gymnasium  # RL environment API
import flask  # Visualization server
import ccxt  # Exchange data access
```

If any import fails, the dependency installation did not complete successfully.

**Sources:** [docs/source/getting_started.rst:27](), [pyproject.toml:6-7]()

---

## Troubleshooting

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `ModuleNotFoundError: No module named 'gym_trading_env'` | Package not installed or wrong environment | Verify installation with `pip list \| grep gym-trading-env` |
| `ImportError` related to ccxt | ccxt version mismatch | Ensure ccxt==3.0.59 is installed (exact version) |
| `gymnasium` not found | Old gym package present | Uninstall `gym` and use `gymnasium>=0.28.1` |
| Permission errors during pip install | Insufficient permissions | Use `pip install --user gym-trading-env` or virtual environment |

### Virtual Environment Recommendation

Using a virtual environment is recommended to isolate dependencies:

```bash
python -m venv trading_env
source trading_env/bin/activate  # On Windows: trading_env\Scripts\activate
pip install gym-trading-env
```

**Sources:** [pyproject.toml:14](), [pyproject.toml:20]()

---

## Next Steps

After successful installation, proceed to:
- [Quick Start Tutorial](#2.2) - Create your first trading environment
- [Core Concepts](#2.3) - Understand fundamental trading environment concepts
- [Downloading Market Data](#4.1) - Acquire data for training

**Sources:** [docs/source/getting_started.rst:1-28]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [examples/example_environnement.py](examples/example_environnement.py)

</details>



This page provides a hands-on walkthrough for creating your first trading environment and running a simple agent. You will learn how to load market data, prepare features, instantiate a `TradingEnv`, and execute the standard Gymnasium `reset()`/`step()` loop.

For installation instructions, see [Installation](#2.1). For detailed explanations of positions, observations, and rewards, see [Core Concepts](#2.3). For comprehensive environment configuration options, see [Environment Configuration](#5.1).

---

## Overview of the Quick Start Workflow

The basic workflow consists of four stages: data acquisition, feature engineering, environment creation, and agent execution. The following diagram maps each stage to the specific code entities you'll interact with:

```mermaid
flowchart LR
    subgraph "Stage 1: Data Acquisition"
        CSV["CSV File<br/>(pandas.read_csv)"]
        DOWNLOADER["gym_trading_env.downloader.download()"]
        PKL["Pickle File<br/>(pandas.read_pickle)"]
    end
    
    subgraph "Stage 2: Feature Engineering"
        DF["pandas.DataFrame<br/>with OHLCV columns"]
        FEATURES["DataFrame columns<br/>containing 'feature'"]
    end
    
    subgraph "Stage 3: Environment Creation"
        GYM_MAKE["gymnasium.make('TradingEnv')"]
        TRADING_ENV["TradingEnv instance"]
    end
    
    subgraph "Stage 4: Agent Execution"
        RESET["env.reset()"]
        STEP_LOOP["env.step(action)"]
        DONE["Episode termination"]
    end
    
    CSV --> DF
    DOWNLOADER --> PKL
    PKL --> DF
    DF --> FEATURES
    FEATURES --> GYM_MAKE
    GYM_MAKE --> TRADING_ENV
    TRADING_ENV --> RESET
    RESET --> STEP_LOOP
    STEP_LOOP --> STEP_LOOP
    STEP_LOOP --> DONE
```

**Sources:** [docs/source/rl_tutorial.rst:1-169](), [examples/example_environnement.py:1-56]()

---

## Data Preparation

### Loading Market Data

The environment requires a `pandas.DataFrame` with a `DatetimeIndex` sorted in ascending order. The DataFrame must contain a `close` column for portfolio valuation. Additional columns (`open`, `high`, `low`, `volume`) are required for visualization but optional for training.

**Option 1: Load from CSV**

The repository includes example data at [examples/data/BTC_USD-Hourly.csv](). The following code pattern demonstrates loading and cleaning:

```python
import pandas as pd

df = pd.read_csv("examples/data/BTC_USD-Hourly.csv", 
                 parse_dates=["date"], 
                 index_col="date")
df.sort_index(inplace=True)
df.dropna(inplace=True)
df.drop_duplicates(inplace=True)
```

**Option 2: Download from Exchange**

The `gym_trading_env.downloader` module provides async downloads from 130+ exchanges via ccxt:

```python
from gym_trading_env.downloader import download
import datetime

download(exchange_names=["binance"],
         symbols=["BTC/USDT"],
         timeframe="1h",
         dir="data",
         since=datetime.datetime(year=2020, month=1, day=1))

df = pd.read_pickle("./data/binance-BTCUSDT-1h.pkl")
```

For detailed download configuration, see [Downloading Market Data](#4.1).

**Sources:** [docs/source/rl_tutorial.rst:49-86](), [examples/example_environnement.py:10-14]()

### Feature Engineering

The environment identifies observation features by searching for column names containing the keyword `"feature"`. All matching columns become inputs to the agent at each timestep.

**Required Pattern:** Column names must contain `"feature"` (case-sensitive).

**Common Features:**

| Feature Name | Calculation | Purpose |
|--------------|-------------|---------|
| `feature_close` | `df["close"].pct_change()` | Price momentum |
| `feature_open` | `df["open"] / df["close"]` | Intrabar behavior |
| `feature_high` | `df["high"] / df["close"]` | Upper wick |
| `feature_low` | `df["low"] / df["close"]` | Lower wick |
| `feature_volume` | Normalized volume | Liquidity indicator |

**Example Implementation:**

The pattern shown in [examples/example_environnement.py:16-23]() demonstrates feature creation:

```python
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"] / df["close"]
df["feature_high"] = df["high"] / df["close"]
df["feature_low"] = df["low"] / df["close"]
df["feature_volume"] = df["Volume USD"] / df["Volume USD"].rolling(7*24).max()
df.dropna(inplace=True)
```

After feature creation, the DataFrame contains both raw OHLCV data and computed features. The environment will extract only the `feature_*` columns for the observation space.

For dynamic features computed at runtime, see [Dynamic and Static Features](#8.3).

**Sources:** [docs/source/rl_tutorial.rst:88-119](), [examples/example_environnement.py:16-23]()

---

## Environment Creation

### Instantiating TradingEnv

Environments are created using the standard Gymnasium factory pattern `gymnasium.make()`. The `TradingEnv` class accepts the prepared DataFrame and configuration parameters:

```python
import gymnasium as gym
import gym_trading_env

env = gym.make("TradingEnv",
               name="BTCUSD",
               df=df,
               positions=[-1, 0, 1],
               trading_fees=0.01/100,
               borrow_interest_rate=0.0003/100)
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Environment identifier for logging |
| `df` | `DataFrame` | Market data with features |
| `positions` | `List[float]` | Discrete action space defining allowed positions |
| `trading_fees` | `float` | Percentage fee per trade (0.01/100 = 0.01%) |
| `borrow_interest_rate` | `float` | Percentage interest per timestep for leverage |

The `positions` parameter defines the action space. Each position represents a target portfolio allocation:
- `1`: 100% long (all capital in asset)
- `0`: 0% long (all capital in cash)
- `-1`: 100% short (borrowed asset, sold to cash)

The agent outputs an index into this list at each timestep. For example, with `positions=[-1, 0, 1]`, the action space has three discrete actions (indices 0, 1, 2).

For comprehensive parameter documentation, see [Environment Configuration](#5.1). For position mechanics, see [Position System](#5.2).

**Sources:** [docs/source/rl_tutorial.rst:127-144](), [examples/example_environnement.py:30-43]()

### Environment Registration

The `TradingEnv` class is registered with Gymnasium in [src/gym_trading_env/environments/__init__.py](). The registration makes it accessible via `gym.make("TradingEnv", ...)`.

```mermaid
graph TB
    subgraph "Gymnasium Registry"
        GYM_REGISTER["register(id='TradingEnv')"]
    end
    
    subgraph "User Code"
        USER_MAKE["gym.make('TradingEnv', ...)"]
    end
    
    subgraph "Library Code"
        INIT["__init__.py registration"]
        TRADING_ENV_CLASS["TradingEnv class"]
        MULTI_ENV_CLASS["MultiDatasetTradingEnv class"]
    end
    
    INIT --> GYM_REGISTER
    GYM_REGISTER --> USER_MAKE
    USER_MAKE --> TRADING_ENV_CLASS
    TRADING_ENV_CLASS -.->|"inherits from"| MULTI_ENV_CLASS
```

**Sources:** [examples/example_environnement.py:30]()

---

## Running Your First Episode

### The Reset-Step Loop

Trading episodes follow the standard Gymnasium interface. The environment implements the protocol defined by `gymnasium.Env`:

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant History
    participant Portfolio
    
    Agent->>TradingEnv: env.reset()
    TradingEnv->>History: Initialize history
    TradingEnv->>Portfolio: Set initial portfolio
    TradingEnv-->>Agent: observation, info
    
    loop Until done or truncated
        Agent->>TradingEnv: env.step(action_index)
        TradingEnv->>Portfolio: Update position
        TradingEnv->>History: Record state
        TradingEnv->>TradingEnv: Calculate reward
        TradingEnv-->>Agent: observation, reward, done, truncated, info
    end
```

### Basic Episode Execution

The pattern shown in [examples/example_environnement.py:48-54]() demonstrates a complete episode:

```python
done, truncated = False, False
observation, info = env.reset()

while not done and not truncated:
    action = env.action_space.sample()  # Random action for demonstration
    observation, reward, done, truncated, info = env.step(action)
```

**Return Values from `env.step()`:**

| Return Value | Type | Description |
|--------------|------|-------------|
| `observation` | `np.ndarray` | Feature values for current timestep |
| `reward` | `float` | Reward signal for the action taken |
| `done` | `bool` | Episode terminated (max duration reached) |
| `truncated` | `bool` | Episode truncated (end of data) |
| `info` | `dict` | Metadata and metrics |

The `observation` array contains values from all DataFrame columns matching the pattern `feature_*`, plus two dynamic features: `position` (current portfolio allocation) and `real_position` (actual position after execution).

For details on the episode lifecycle, see [Episode Lifecycle](#3.4). For custom reward functions, see [Reward Functions](#5.3).

**Sources:** [docs/source/rl_tutorial.rst:146-165](), [examples/example_environnement.py:48-54]()

---

## Understanding the Output

### Episode Metrics

After episode completion, the environment prints basic performance metrics to stdout:

```
Market Return : 423.10%   |   Portfolio Return : -98.28%
```

- **Market Return**: Buy-and-hold return if agent stayed 100% long
- **Portfolio Return**: Actual agent return based on actions taken

### Custom Metrics

Additional metrics can be added using the `add_metric()` method before running episodes. The method accepts a name and a callable that receives the `History` object:

```python
env.add_metric('Position Changes', 
               lambda history: np.sum(np.diff(history['position']) != 0))
env.add_metric('Episode Length', 
               lambda history: len(history['position']))
```

The `History` object provides array access to all tracked state variables. Access patterns include:
- `history["variable_name", -1]` - Last value
- `history["variable_name", -2]` - Second-to-last value
- `history["variable_name"]` - All values as array

For the complete `History` API, see [History Object](#8.4). For comprehensive metrics customization, see [Performance Metrics](#5.4).

**Sources:** [docs/source/rl_tutorial.rst:165-167](), [examples/example_environnement.py:45-46]()

---

## Next Steps

### Visualization

Episodes can be saved for visualization using the renderer system:

```python
env.save_for_render(dir="render_logs")
```

This creates a pickle file containing the complete episode history. The file can be loaded by the `Renderer` class to generate interactive web-based charts.

For visualization setup, see [Renderer System](#7.1). For saving configuration, see [Saving Episode Logs](#7.2).

### Training with RL Frameworks

The `TradingEnv` is compatible with all Gymnasium-based RL frameworks:

**Stable-Baselines3 Example:**
```python
from stable_baselines3 import PPO

model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=10000)
```

**RLlib Example:**
```python
from ray.rllib.algorithms import PPO

config = PPO.get_default_config()
config.environment("TradingEnv", env_config={...})
```

For framework-specific integration guides, see [Integration with RL Frameworks](#12).

### Advanced Configuration

The quick start example uses minimal configuration. Additional customization options include:

| Feature | Configuration | See |
|---------|---------------|-----|
| Custom rewards | `reward_function` parameter | [Reward Functions](#5.3) |
| Limit orders | `max_episode_duration`, order tracking | [Limit Orders](#6.4) |
| Multi-dataset | `MultiDatasetTradingEnv` | [Multi-Dataset Training](#6.1) |
| Vectorization | `gym.vector.SyncVectorEnv` | [Vectorized Environments](#6.2) |
| Complex positions | Extended `positions` list | [Complex Trading Operations](#6.3) |

**Sources:** [docs/source/rl_tutorial.rst:165-168](), [examples/example_environnement.py:1-56]()

---

## Code Entity Reference

The following table maps the natural language concepts from this tutorial to the specific code entities you'll interact with:

| Concept | Code Entity | File Path |
|---------|-------------|-----------|
| Environment creation | `gymnasium.make("TradingEnv")` | User code |
| Environment class | `TradingEnv` | [src/gym_trading_env/environments/trading_env.py]() |
| Data download | `gym_trading_env.downloader.download()` | [src/gym_trading_env/downloader.py]() |
| Episode reset | `env.reset()` | `TradingEnv.reset()` method |
| Agent step | `env.step(action)` | `TradingEnv.step()` method |
| Metric registration | `env.add_metric(name, func)` | `TradingEnv.add_metric()` method |
| Episode saving | `env.save_for_render()` | `TradingEnv.save_for_render()` method |
| State history | `History` object | [src/gym_trading_env/utils/history.py]() |
| Portfolio management | `Portfolio` object | [src/gym_trading_env/utils/portfolio.py]() |

**Sources:** [examples/example_environnement.py:1-56](), [docs/source/rl_tutorial.rst:1-169]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)

</details>



This page introduces the fundamental concepts required to understand and use Gym-Trading-Env: the position-based action system, observation construction, reward calculation, and episode lifecycle. These concepts form the foundation for all trading environment interactions.

For detailed parameter configuration, see [Environment Configuration](#5.1). For advanced trading mechanics, see [Complex Trading Operations](#6.3).

---

## Position-Based Trading System

Gym-Trading-Env uses a **position-based** action system rather than discrete buy/sell actions. Each action represents a target **position** - a numerical value indicating the percentage of portfolio valuation allocated to the trading asset.

### Position Values and Their Meaning

```mermaid
graph LR
    subgraph "Position Range: -∞ to +∞"
        SHORT["position < 0<br/>SHORT Positions<br/>Example: -1"]
        NEUTRAL["position = 0<br/>Neutral Position<br/>100% in quote currency"]
        PARTIAL["0 < position < 1<br/>Partial Positions<br/>Example: 0.5"]
        LONG["position = 1<br/>Long Position<br/>100% in base currency"]
        MARGIN["position > 1<br/>MARGIN Positions<br/>Example: 2"]
    end
    
    SHORT -->|"Borrow base<br/>Sell for quote"| NEUTRAL
    NEUTRAL -->|"Gradual exposure"| PARTIAL
    PARTIAL -->|"Full exposure"| LONG
    LONG -->|"Borrow quote<br/>Buy base"| MARGIN
```

**Position Value Interpretation for BTC/USDT Pair**

| Position | BTC Holdings<br/>(% of portfolio) | USDT Holdings<br/>(% of portfolio) | Borrowed BTC<br/>(% of portfolio) | Borrowed USDT<br/>(% of portfolio) | Description |
|----------|-----------------------------------|-------------------------------------|-----------------------------------|------------------------------------|-------------|
| **-1** | 0% | 200% | 100% | 0% | Short: Borrowed 100% as BTC, sold for USDT |
| **0** | 0% | 100% | 0% | 0% | Neutral: All in quote currency |
| **0.5** | 50% | 50% | 0% | 0% | Partial: Half exposed to base |
| **1** | 100% | 0% | 0% | 0% | Long: Fully exposed to base |
| **2** | 200% | 0% | 0% | 100% | Margin: Borrowed 100% as USDT to buy more BTC |

The environment translates these position values into asset allocations automatically, handling borrowing mechanics and portfolio rebalancing internally. Position transitions incur `trading_fees` and borrowed assets accrue `borrow_interest_rate` charges.

**Sources:** [docs/source/environment_desc.rst:30-75](), [docs/source/rl_tutorial.rst:12-44]()

### Action Space Structure

```mermaid
graph TD
    ActionSpace["gym.spaces.Discrete(n)"]
    PositionsList["positions parameter<br/>List[float]"]
    ActionIndex["Agent outputs action index<br/>int in range [0, n-1]"]
    TargetPosition["Environment maps to position value<br/>positions[action_index]"]
    PortfolioRebalance["TradingEnv._take_action()<br/>Rebalances portfolio"]
    
    PositionsList -->|"Defines n positions"| ActionSpace
    ActionSpace -->|"Agent samples from"| ActionIndex
    ActionIndex -->|"Index into list"| TargetPosition
    TargetPosition -->|"Triggers"| PortfolioRebalance
```

The `positions` parameter in `TradingEnv.__init__()` defines the discrete set of available positions. The action space size equals `len(positions)`.

**Sources:** [docs/source/environment_desc.rst:15-16, 26](), [docs/source/rl_tutorial.rst:17-30]()

---

## Observation Space

Observations combine **static features** (from the DataFrame) and **dynamic features** (computed at each step) into a single numpy array. This design allows agents to receive both market data and portfolio state information.

### Feature Types

```mermaid
graph TB
    subgraph "Feature Construction Pipeline"
        DataFrame["Input DataFrame<br/>with columns"]
        StaticCols["Columns containing 'feature'<br/>in name"]
        DynamicFeatures["Dynamic features:<br/>- last_position<br/>- real_position"]
        
        StaticCols -->|"Extracted at each step"| ObservationArray
        DynamicFeatures -->|"Computed each step"| ObservationArray
        
        DataFrame -->|"Filter"| StaticCols
        
        ObservationArray["np.array observation<br/>shape=(n_features,)"]
        
        Windows["windows parameter > 1"]
        StackedObs["Stacked observations<br/>shape=(windows, n_features)"]
        
        ObservationArray -->|"If windows > 1"| Windows
        Windows -->|"Stack last W observations"| StackedObs
    end
    
    subgraph "Dynamic Feature Computation"
        HistoryObj["History object<br/>self._history"]
        Position["self._position"]
        RealPosition["self._real_position"]
        
        HistoryObj -->|"get_dynamic_feature_functions()"| DynamicFeatures
        Position -->|"Last action taken"| DynamicFeatures
        RealPosition -->|"Actual portfolio position"| DynamicFeatures
    end
```

**Static Features** are DataFrame columns whose names contain the substring `"feature"`. These are extracted directly from the current DataFrame row.

**Dynamic Features** are computed at each step using the `History` object's feature functions. By default, two dynamic features are included:
- `last_position`: The most recent position taken by the agent
- `real_position`: The actual current portfolio position (may differ from `last_position` during transitions)

**Sources:** [docs/source/environment_desc.rst:76-106](), [docs/source/rl_tutorial.rst:88-124]()

### Observation Construction Example

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant DataFrame
    participant History
    
    Agent->>TradingEnv: step(action)
    TradingEnv->>DataFrame: Get row at self._idx
    DataFrame-->>TradingEnv: {feature_close: -0.00023, feature_high: 1.003, feature_low: 0.998}
    TradingEnv->>History: get_dynamic_features()
    History-->>TradingEnv: {last_position: 1.0, real_position: 1.0}
    TradingEnv->>TradingEnv: Concatenate features
    TradingEnv-->>Agent: observation = array([-0.00023, 1.003, 0.998, 1.0, 1.0])
```

When `windows > 1`, observations from the last W steps are stacked into a 2D array of shape `(windows, n_features)`, enabling agents to learn temporal patterns.

**Sources:** [docs/source/environment_desc.rst:84-106]()

---

## Reward Function

The default reward at each timestep represents the **logarithmic return** of the portfolio valuation:

**Formula:** `r_t = ln(portfolio_value_t / portfolio_value_{t-1})`

Where `portfolio_value_t` is the total valuation of all assets (owned and borrowed) at timestep `t`.

```mermaid
graph LR
    PrevValue["Portfolio value<br/>at t-1"]
    CurrentValue["Portfolio value<br/>at t"]
    
    Ratio["Value ratio<br/>pv_t / pv_{t-1}"]
    LogReturn["Log return<br/>ln(ratio)"]
    Reward["Reward r_t"]
    
    PrevValue --> Ratio
    CurrentValue --> Ratio
    Ratio --> LogReturn
    LogReturn --> Reward
    
    subgraph "Portfolio Valuation Calculation"
        OwnedAssets["Owned assets value"]
        BorrowedAssets["Borrowed assets value"]
        Fees["Trading fees"]
        Interest["Borrow interest"]
        
        OwnedAssets -->|"Sum"| TotalOwned
        BorrowedAssets -->|"Sum"| TotalBorrowed
        TotalOwned["Total owned"]
        TotalBorrowed["Total borrowed"]
        TotalOwned -->|"Subtract"| NetValue
        TotalBorrowed -->|"Subtract"| NetValue
        Fees -->|"Subtract"| NetValue
        Interest -->|"Subtract"| NetValue
        NetValue["Net portfolio value"] --> CurrentValue
    end
```

### Reward Calculation Rationale

Logarithmic returns have several properties beneficial for RL training:
- **Symmetric**: A +10% gain and -10% loss have similar absolute magnitudes
- **Additive**: Total return over multiple steps is the sum of individual log returns
- **Scale-invariant**: Returns are independent of absolute portfolio size

The reward function can be customized by providing a `reward_function` parameter. See [Custom Reward Functions](#8.1) for implementation details.

**Sources:** [docs/source/environment_desc.rst:107-110]()

---

## Episode Lifecycle

An episode represents a complete traversal through the trading data, from initialization to termination.

```mermaid
stateDiagram-v2
    [*] --> Initialization: env.reset()
    
    Initialization --> WaitingForAction: Returns (observation, info)
    
    state Initialization {
        [*] --> SelectDataset: If MultiDatasetTradingEnv
        SelectDataset --> SetIndex: self._idx set to start
        [*] --> SetIndex: If TradingEnv
        SetIndex --> InitializePortfolio
        InitializePortfolio --> InitializeHistory
        InitializeHistory --> ComputeObservation
        ComputeObservation --> [*]
    }
    
    WaitingForAction --> ActionExecution: env.step(action)
    
    state ActionExecution {
        [*] --> RebalancePortfolio: self._take_action()
        RebalancePortfolio --> ApplyFees
        ApplyFees --> ApplyInterest
        ApplyInterest --> UpdateHistory
        UpdateHistory --> IncrementIndex
        IncrementIndex --> ComputeReward
        ComputeReward --> CheckTermination
        CheckTermination --> [*]
    }
    
    ActionExecution --> Terminated: portfolio_value <= 0<br/>(done=True)
    ActionExecution --> Truncated: Reached end of DataFrame<br/>(truncated=True)
    ActionExecution --> WaitingForAction: Continue episode
    
    Terminated --> [*]
    Truncated --> [*]
```

### Key Methods in Episode Flow

| Method | File Location | Purpose |
|--------|---------------|---------|
| `reset()` | [src/gym_trading_env/environments.py]() | Initializes episode, returns first observation |
| `step(action)` | [src/gym_trading_env/environments.py]() | Executes one timestep, returns (obs, reward, done, truncated, info) |
| `_take_action(position)` | [src/gym_trading_env/environments.py]() | Rebalances portfolio to target position |
| `_get_observation()` | [src/gym_trading_env/environments.py]() | Constructs observation array from features |
| `_get_reward()` | [src/gym_trading_env/environments.py]() | Computes reward from portfolio valuation change |

**Sources:** [docs/source/environment_desc.rst:112-124](), [docs/source/rl_tutorial.rst:146-164]()

### Termination Conditions

An episode ends when one of two conditions is met:

1. **Done** (`done=True`): Portfolio valuation reaches zero or below. This occurs when leveraged positions move against the agent severely enough to eliminate all capital. The agent receives a final observation and reward before termination.

2. **Truncated** (`truncated=True`): The environment reaches the end of the DataFrame. The episode completes naturally after processing all available data.

**Sources:** [docs/source/environment_desc.rst:117-124]()

---

## Portfolio Valuation

Portfolio valuation is the total net worth considering owned assets, borrowed assets, and accumulated fees/interest.

```mermaid
graph TD
    subgraph "Portfolio State at Timestep t"
        BaseOwned["Base currency owned<br/>e.g., BTC"]
        QuoteOwned["Quote currency owned<br/>e.g., USDT"]
        BaseBorrowed["Base currency borrowed"]
        QuoteBorrowed["Quote currency borrowed"]
        
        BaseOwned -->|"× current_price"| BaseValue["Base value in quote"]
        QuoteOwned --> QuoteValue["Quote value"]
        BaseBorrowed -->|"× current_price"| BaseDebt["Base debt in quote"]
        QuoteBorrowed --> QuoteDebt["Quote debt"]
        
        BaseValue --> TotalOwned["Total owned value"]
        QuoteValue --> TotalOwned
        BaseDebt --> TotalBorrowed["Total borrowed value"]
        QuoteDebt --> TotalBorrowed
        
        TotalOwned -->|"Subtract"| NetValue["Portfolio valuation"]
        TotalBorrowed -->|"Subtract"| NetValue
        AccumulatedFees["Accumulated trading fees"] -->|"Subtract"| NetValue
        AccumulatedInterest["Accumulated borrow interest"] -->|"Subtract"| NetValue
    end
    
    NetValue --> RewardCalc["Used in reward calculation"]
    NetValue --> TerminationCheck["Checked for termination"]
```

### Portfolio Components

The `Portfolio` class (referenced in `TradingEnv`) tracks:

- **Owned assets**: Base and quote currency amounts held
- **Borrowed assets**: Base and quote currency amounts owed
- **Current price**: Exchange rate between base and quote
- **Accumulated costs**: Sum of all trading fees and borrow interest charges

Portfolio valuation is computed at each step and stored in the `History` object, accessible for custom reward functions and metrics.

**Sources:** [docs/source/environment_desc.rst:36-75](), [docs/source/rl_tutorial.rst:37-43]()

---

## Episode Starting State

When `reset()` is called:

1. The internal DataFrame index (`self._idx`) is set to the beginning of the data
2. Portfolio is initialized with `initial_portfolio_value` (default: 1000) in quote currency
3. Initial position is set to `initial_position` parameter (default: 0)
4. History object is cleared and prepared to track the new episode

For `MultiDatasetTradingEnv`, a random dataset is selected from the provided list before setting the index.

**Sources:** [docs/source/environment_desc.rst:112-115]()

---

## Summary

The core concepts of Gym-Trading-Env work together to create a flexible trading simulation:

- **Positions** define target portfolio allocations as continuous values
- **Observations** combine market data (static features) with portfolio state (dynamic features)  
- **Rewards** measure portfolio performance using logarithmic returns
- **Episodes** traverse market data from start to termination
- **Portfolio valuation** tracks net worth including borrowing and fees

These concepts are implemented in `TradingEnv` and provide a Gymnasium-compliant interface for reinforcement learning research.

For implementation details, see [TradingEnv API](#9.1) and [MultiDatasetTradingEnv API](#9.2).

**Sources:** [docs/source/environment_desc.rst](), [docs/source/rl_tutorial.rst]()

---

# Page: Trading Environments

# Trading Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the core trading environment classes in Gym-Trading-Env. It covers the architecture, relationships, and responsibilities of `TradingEnv` and `MultiDatasetTradingEnv`, which implement the Gymnasium interface for reinforcement learning-based trading simulation.

For detailed parameter documentation and usage examples, see [TradingEnv](#3.1) and [MultiDatasetTradingEnv](#3.2). For information about configuring environments during training, see [Environment Configuration](#5.1). For specific details about action and observation spaces, see [Action and Observation Spaces](#3.3).

**Sources:** [src/gym_trading_env/environments.py:1-402](), [docs/source/environment_desc.rst:1-129]()

---

## Core Environment Classes

The codebase provides two main environment classes, both located in [src/gym_trading_env/environments.py]():

### TradingEnv

`TradingEnv` is the base environment class that implements a single-dataset trading simulation. It inherits from `gym.Env` and provides a complete Gymnasium-compliant interface for training RL agents on financial market data.

**Class Definition:** [src/gym_trading_env/environments.py:26-308]()

**Key Responsibilities:**
- Managing episode lifecycle (reset, step, termination)
- Processing agent actions and updating portfolio state
- Calculating rewards based on portfolio performance
- Tracking historical state through the `History` object
- Managing portfolio valuation through the `Portfolio` and `TargetPortfolio` objects
- Supporting complex trading operations (margin, short selling, limit orders)
- Providing observations from static and dynamic features

### MultiDatasetTradingEnv

`MultiDatasetTradingEnv` extends `TradingEnv` to support training on multiple datasets with automatic rotation. This design helps prevent overfitting by exposing the agent to diverse market conditions across different datasets.

**Class Definition:** [src/gym_trading_env/environments.py:309-401]()

**Key Responsibilities:**
- Loading and managing multiple datasets from a directory
- Rotating between datasets across episodes
- Applying preprocessing functions to each dataset
- Balancing dataset usage to ensure even exploration
- Delegating all trading logic to the parent `TradingEnv` class

**Sources:** [src/gym_trading_env/environments.py:26-401](), [docs/source/environment_desc.rst:9-28]()

---

## Class Hierarchy and Architecture

The following diagram illustrates the inheritance relationship and key components:

```mermaid
classDiagram
    class gym_Env {
        <<interface>>
        +reset()
        +step()
        +render()
        +action_space
        +observation_space
    }
    
    class TradingEnv {
        -df: DataFrame
        -positions: list
        -_idx: int
        -_step: int
        -_position: float
        -_portfolio: TargetPortfolio
        -historical_info: History
        -_limit_orders: dict
        +__init__(df, positions, ...)
        +reset(seed, options)
        +step(position_index)
        +render()
        +_trade(position, price)
        +_take_action(position)
        +_get_obs()
        +add_limit_order(position, limit, persistent)
        +add_metric(name, function)
        +save_for_render(dir)
    }
    
    class MultiDatasetTradingEnv {
        -dataset_dir: str
        -preprocess: function
        -dataset_pathes: list
        -dataset_nb_uses: ndarray
        -_episodes_on_this_dataset: int
        +__init__(dataset_dir, preprocess, ...)
        +next_dataset()
        +reset(seed, options)
    }
    
    class History {
        +set(...)
        +add(...)
        +__getitem__(key)
    }
    
    class TargetPortfolio {
        +trade_to_position(position, price, fees)
        +valorisation(price)
        +update_interest(rate)
        +get_portfolio_distribution()
        +real_position(price)
    }
    
    gym_Env <|-- TradingEnv
    TradingEnv <|-- MultiDatasetTradingEnv
    TradingEnv --> History: uses
    TradingEnv --> TargetPortfolio: uses
```

**Sources:** [src/gym_trading_env/environments.py:1-11, 26-401]()

---

## Gymnasium Interface Implementation

Both environment classes implement the standard Gymnasium interface. The following diagram shows the data flow during the typical RL training loop:

```mermaid
flowchart TB
    subgraph "External RL Agent"
        AGENT["RL Agent<br/>(SB3, RLlib, etc)"]
    end
    
    subgraph "TradingEnv / MultiDatasetTradingEnv"
        RESET["reset()<br/>[environments.py:163-199]"]
        STEP["step(position_index)<br/>[environments.py:233-272]"]
        GETOBS["_get_obs()<br/>[environments.py:152-160]"]
        ACTION["_take_action(position)<br/>[environments.py:213-215]"]
        TRADE["_trade(position, price)<br/>[environments.py:204-211]"]
        LIMITORDER["_take_action_order_limit()<br/>[environments.py:217-223]"]
    end
    
    subgraph "State Management"
        HISTORY["History Object<br/>historical_info"]
        PORTFOLIO["TargetPortfolio Object<br/>_portfolio"]
        DATAFRAME["DataFrame<br/>df with features"]
    end
    
    subgraph "Spaces"
        ACTION_SPACE["action_space<br/>Discrete(len(positions))"]
        OBS_SPACE["observation_space<br/>Box(-inf, +inf)"]
    end
    
    AGENT -->|"gym.make() / reset()"| RESET
    RESET -->|"obs, info"| AGENT
    AGENT -->|"step(action)"| STEP
    STEP -->|"obs, reward, done, truncated, info"| AGENT
    
    RESET --> HISTORY
    RESET --> PORTFOLIO
    RESET --> GETOBS
    
    STEP --> ACTION
    STEP --> LIMITORDER
    STEP --> GETOBS
    ACTION --> TRADE
    TRADE --> PORTFOLIO
    STEP --> HISTORY
    
    GETOBS --> DATAFRAME
    DATAFRAME -->|"static features"| GETOBS
    HISTORY -->|"dynamic features"| GETOBS
    
    ACTION_SPACE -.->|"defines"| AGENT
    OBS_SPACE -.->|"defines"| GETOBS
```

**Key Interface Methods:**

| Method | Description | Returns |
|--------|-------------|---------|
| `reset(seed, options)` | Initialize new episode, reset state | `(observation, info)` |
| `step(position_index)` | Execute action, advance environment | `(obs, reward, done, truncated, info)` |
| `render()` | Visualization (pass-through, actual rendering via Renderer) | `None` |

**Spaces Definition:** [src/gym_trading_env/environments.py:112-123]()

**Sources:** [src/gym_trading_env/environments.py:112-123, 163-272](), [docs/source/environment_desc.rst:12-21]()

---

## Core Component Integration

The trading environments rely on several utility classes to manage state and portfolio operations:

```mermaid
graph TB
    subgraph "TradingEnv Core State"
        ENV["TradingEnv Instance"]
        DF["self.df<br/>pandas DataFrame<br/>[environments.py:140]"]
        IDX["self._idx<br/>Current timestep<br/>[environments.py:171-177]"]
        POS["self._position<br/>Target position<br/>[environments.py:167]"]
        LIMIT["self._limit_orders<br/>Limit order dict<br/>[environments.py:168]"]
    end
    
    subgraph "History Tracking"
        HIST["self.historical_info<br/>History Object<br/>[environments.py:185]"]
        HIST_DATA["Stored Data:<br/>- idx, step, date<br/>- position, real_position<br/>- portfolio_valuation<br/>- portfolio_distribution<br/>- reward, data_*"]
    end
    
    subgraph "Portfolio Management"
        PORT["self._portfolio<br/>TargetPortfolio Object<br/>[environments.py:179-183]"]
        PORT_OPS["Operations:<br/>- trade_to_position()<br/>- valorisation()<br/>- update_interest()<br/>- get_portfolio_distribution()"]
    end
    
    subgraph "Feature Arrays"
        OBS_ARR["self._obs_array<br/>numpy array<br/>[environments.py:141]"]
        INFO_ARR["self._info_array<br/>numpy array<br/>[environments.py:142]"]
        PRICE_ARR["self._price_array<br/>numpy array<br/>[environments.py:143]"]
    end
    
    ENV --> DF
    ENV --> IDX
    ENV --> POS
    ENV --> LIMIT
    ENV --> HIST
    ENV --> PORT
    
    DF --> OBS_ARR
    DF --> INFO_ARR
    DF --> PRICE_ARR
    
    HIST --> HIST_DATA
    PORT --> PORT_OPS
    
    PORT_OPS -.->|"updates valuation"| HIST_DATA
    IDX -.->|"indexes into"| OBS_ARR
    IDX -.->|"indexes into"| PRICE_ARR
```

**Component Initialization:**

The environment initializes these components during `reset()`:

1. **History Object** [environments.py:185]() - Created with `max_size=len(df)` to store complete episode trajectory
2. **TargetPortfolio Object** [environments.py:179-183]() - Initialized with starting position, value, and price
3. **Feature Arrays** [environments.py:141-143]() - Pre-computed numpy arrays for efficient indexing

**Sources:** [src/gym_trading_env/environments.py:128-143, 163-199]()

---

## Dataset Management in MultiDatasetTradingEnv

`MultiDatasetTradingEnv` implements a dataset rotation strategy to ensure balanced exploration:

```mermaid
flowchart LR
    subgraph "Initialization"
        GLOB["glob.glob(dataset_dir)<br/>[environments.py:375]"]
        PATHS["self.dataset_pathes<br/>List of file paths"]
        USES["self.dataset_nb_uses<br/>Usage counter array<br/>[environments.py:377]"]
    end
    
    subgraph "Dataset Selection Logic"
        RESET["reset() called"]
        CHECK{"Episode count %<br/>episodes_between_<br/>dataset_switch == 0?"}
        NEXT["next_dataset()<br/>[environments.py:380-391]"]
        MIN["Find min(dataset_nb_uses)"]
        RANDOM["Random selection from<br/>least-used datasets"]
        LOAD["pd.read_pickle(path)"]
        PREPROC["self.preprocess(df)<br/>[environments.py:391]"]
        SETDF["self._set_df(df)<br/>[environments.py:396-397]"]
    end
    
    subgraph "Episode Counter"
        COUNTER["self._episodes_on_this_dataset<br/>[environments.py:394]"]
    end
    
    GLOB --> PATHS
    PATHS --> USES
    
    RESET --> COUNTER
    COUNTER --> CHECK
    CHECK -->|"Yes"| NEXT
    CHECK -->|"No"| SETDF
    NEXT --> MIN
    MIN --> RANDOM
    RANDOM --> LOAD
    LOAD --> PREPROC
    PREPROC --> SETDF
    NEXT -.->|"Increment"| USES
```

**Dataset Selection Algorithm:**

1. Track number of times each dataset has been used in `dataset_nb_uses` array
2. On reset, check if `_episodes_on_this_dataset % episodes_between_dataset_switch == 0`
3. If switching, find all datasets with minimum usage count
4. Randomly select one of the least-used datasets
5. Load dataset, apply preprocessing function, and update environment

**Key Parameters:**

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `dataset_dir` | str | Glob pattern for dataset files | Required |
| `preprocess` | function | Transform function applied to each dataset | `lambda df: df` |
| `episodes_between_dataset_switch` | int | Episodes before switching datasets | `1` |

**Sources:** [src/gym_trading_env/environments.py:365-401]()

---

## Reward Function System

The environment uses a pluggable reward function system to allow customization:

```mermaid
flowchart TB
    subgraph "Default Reward"
        BASIC["basic_reward_function(history)<br/>[environments.py:17-18]"]
        FORMULA["ln(portfolio_valuation[-1] /<br/>portfolio_valuation[-2])"]
    end
    
    subgraph "Environment Step"
        STEP["step(position_index)"]
        DONE_CHECK{"Portfolio value <= 0<br/>or episode ended?"}
        CALC_REWARD["reward = self.reward_function(<br/>self.historical_info)<br/>[environments.py:266]"]
        STORE["self.historical_info['reward', -1] = reward<br/>[environments.py:267]"]
    end
    
    subgraph "Custom Reward"
        CUSTOM["User-defined reward_function"]
        HISTORY_ACCESS["Access to History object:<br/>- All past states<br/>- Portfolio valuations<br/>- Positions<br/>- Custom metrics"]
    end
    
    BASIC -->|"Default"| CALC_REWARD
    CUSTOM -->|"Optional"| CALC_REWARD
    
    STEP --> DONE_CHECK
    DONE_CHECK -->|"Not done"| CALC_REWARD
    DONE_CHECK -->|"Done"| STORE
    CALC_REWARD --> STORE
    
    CALC_REWARD --> HISTORY_ACCESS
```

**Reward Calculation:** [src/gym_trading_env/environments.py:17-18, 265-267]()

The default reward function computes the log return of portfolio valuation between consecutive steps. This provides a normalized measure of portfolio growth that is suitable for RL training.

**Sources:** [src/gym_trading_env/environments.py:17-18, 233-272](), [docs/source/environment_desc.rst:107-110]()

---

## Dynamic Feature System

The environment supports dynamic features that are computed at each step based on the current state:

```mermaid
flowchart LR
    subgraph "Feature Types"
        STATIC["Static Features<br/>From DataFrame columns<br/>with 'feature' in name<br/>[environments.py:130]"]
        DYNAMIC["Dynamic Features<br/>Computed from History<br/>[environments.py:135-138]"]
    end
    
    subgraph "Default Dynamic Features"
        LAST_POS["dynamic_feature_last_position_taken<br/>history['position', -1]<br/>[environments.py:20-21]"]
        REAL_POS["dynamic_feature_real_position<br/>history['real_position', -1]<br/>[environments.py:23-24]"]
    end
    
    subgraph "Observation Construction"
        GETOBS["_get_obs()<br/>[environments.py:152-160]"]
        COMPUTE["Compute dynamic features:<br/>for i, func in enumerate(<br/>dynamic_feature_functions)<br/>[environments.py:153-154]"]
        ARRAY["obs_array[_idx,<br/>_nb_static_features + i]"]
        RETURN["Return observation array<br/>(optionally windowed)"]
    end
    
    STATIC --> GETOBS
    DYNAMIC --> GETOBS
    LAST_POS --> DYNAMIC
    REAL_POS --> DYNAMIC
    
    GETOBS --> COMPUTE
    COMPUTE --> ARRAY
    ARRAY --> RETURN
```

**Feature Column Identification:** [src/gym_trading_env/environments.py:130-138]()

The environment automatically identifies static features by searching for columns containing the substring `"feature"` in their names. Dynamic features are appended as columns with names like `"dynamic_feature__0"`, `"dynamic_feature__1"`, etc.

**Sources:** [src/gym_trading_env/environments.py:20-24, 82-99, 130-160](), [docs/source/environment_desc.rst:76-106]()

---

## Environment Registration

Both environment classes are registered with Gymnasium for easy instantiation:

```mermaid
flowchart TB
    subgraph "User Code"
        IMPORT["import gymnasium as gym<br/>import gym_trading_env"]
        MAKE["gym.make('TradingEnv', df=df, ...)<br/>OR<br/>gym.make('MultiDatasetTradingEnv',<br/>dataset_dir='data/*.pkl', ...)"]
    end
    
    subgraph "Gymnasium Registry"
        REGISTRY["Gymnasium Environment Registry"]
        LOOKUP["Look up 'TradingEnv' or<br/>'MultiDatasetTradingEnv'"]
    end
    
    subgraph "Environment Instantiation"
        INIT_SINGLE["TradingEnv.__init__(...)<br/>[environments.py:79-125]"]
        INIT_MULTI["MultiDatasetTradingEnv.__init__(...)<br/>[environments.py:365-378]"]
        INSTANCE["Environment Instance"]
    end
    
    IMPORT --> MAKE
    MAKE --> REGISTRY
    REGISTRY --> LOOKUP
    LOOKUP -->|"'TradingEnv'"| INIT_SINGLE
    LOOKUP -->|"'MultiDatasetTradingEnv'"| INIT_MULTI
    INIT_SINGLE --> INSTANCE
    INIT_MULTI --> INSTANCE
```

**Registration Location:** Environment registration occurs when the `gym_trading_env` package is imported, making the environments available through `gym.make()`.

**Usage Pattern:**

```python
# Single dataset
env = gym.make('TradingEnv', 
               df=dataframe,
               positions=[0, 0.5, 1],
               trading_fees=0.001)

# Multiple datasets
env = gym.make('MultiDatasetTradingEnv',
               dataset_dir='data/*.pkl',
               preprocess=preprocess_func,
               positions=[0, 1])
```

**Sources:** [src/gym_trading_env/environments.py:26-93, 309-378](), [docs/source/environment_desc.rst:20, 320-326]()

---

## Episode Termination Conditions

The environment implements two types of episode termination:

| Condition | Type | Trigger | Return Value |
|-----------|------|---------|--------------|
| Portfolio bankruptcy | `done=True` | `portfolio_value <= 0` | [environments.py:246-247]() |
| End of data | `truncated=True` | `_idx >= len(df) - 1` | [environments.py:248-249]() |
| Max duration reached | `truncated=True` | `_step >= max_episode_duration - 1` | [environments.py:250-251]() |

**Termination Logic:** [src/gym_trading_env/environments.py:244-251]()

When termination occurs, the environment calculates performance metrics [environments.py:270]() and logs results if `verbose > 0` [environments.py:271]().

**Sources:** [src/gym_trading_env/environments.py:233-272](), [docs/source/environment_desc.rst:117-124]()

---

## Summary

The trading environment system provides a flexible, Gymnasium-compliant framework for RL-based trading research:

- **TradingEnv** implements core trading simulation logic with position management, portfolio tracking, and reward calculation
- **MultiDatasetTradingEnv** extends this with multi-dataset support to improve generalization
- Both classes integrate with standard RL frameworks through the Gymnasium interface
- The architecture separates concerns: `History` for state tracking, `TargetPortfolio` for portfolio operations, and the environment for coordination
- Customization is supported through pluggable reward functions, dynamic features, and preprocessing pipelines

For implementation details of specific features, refer to the child pages: [TradingEnv](#3.1), [MultiDatasetTradingEnv](#3.2), [Action and Observation Spaces](#3.3), and [Episode Lifecycle](#3.4).

**Sources:** [src/gym_trading_env/environments.py:1-402](), [docs/source/environment_desc.rst:1-129]()

---

# Page: TradingEnv

# TradingEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/documentation.rst](docs/source/documentation.rst)
- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page documents the `TradingEnv` class, the core single-dataset trading environment that implements the Gymnasium API for reinforcement learning applications in algorithmic trading. `TradingEnv` provides a complete simulation environment for training RL agents on a single market dataset with support for complex trading operations including margin trading, short selling, and customizable features.

For multi-dataset training to improve generalization, see [MultiDatasetTradingEnv](#3.2). For detailed information about action and observation spaces, see [Action and Observation Spaces](#3.3). For episode lifecycle details, see [Episode Lifecycle](#3.4). For comprehensive parameter documentation, see [Environment Configuration](#5.1).

**Sources:** [src/gym_trading_env/environments.py:26-308]()

## Overview

`TradingEnv` is a Gymnasium-compliant environment class that simulates trading on a single asset pair using historical market data. It serves as the foundation for RL-based trading strategy development by managing portfolio state, executing trades, calculating rewards, and tracking episode history.

### Core Responsibilities

- **State Management**: Maintains portfolio valuation, positions, and historical information via the `History` object
- **Trade Execution**: Handles position changes, trading fees, and margin/short operations via the `Portfolio` object
- **Observation Generation**: Creates feature vectors from static DataFrame columns and dynamic features
- **Reward Calculation**: Computes step rewards using configurable reward functions
- **Episode Control**: Manages episode initialization, termination, and truncation conditions

**Sources:** [src/gym_trading_env/environments.py:26-308]()

## System Architecture

### TradingEnv in the Overall System

```mermaid
graph TB
    subgraph "External Interface"
        GYM_API["Gymnasium API<br/>(gym.Env)"]
        RL_AGENT["RL Agent<br/>(External)"]
    end
    
    subgraph "TradingEnv Core"
        TRADING_ENV["TradingEnv Class<br/>src/gym_trading_env/environments.py:26"]
        RESET["reset() method<br/>line 163"]
        STEP["step() method<br/>line 233"]
        GET_OBS["_get_obs() method<br/>line 152"]
    end
    
    subgraph "State Management"
        HISTORY["History Object<br/>gym_trading_env.utils.history"]
        PORTFOLIO["TargetPortfolio Object<br/>gym_trading_env.utils.portfolio"]
    end
    
    subgraph "Data Layer"
        DF["pandas.DataFrame<br/>(Market Data)"]
        FEATURES["Feature Columns<br/>(static + dynamic)"]
        PRICE_ARRAY["_price_array<br/>(close prices)"]
    end
    
    subgraph "Configuration"
        REWARD_FN["reward_function<br/>(basic_reward_function)"]
        DYNAMIC_FN["dynamic_feature_functions<br/>(position tracking)"]
        PARAMS["Parameters<br/>(fees, positions, etc)"]
    end
    
    GYM_API -->|"inherits"| TRADING_ENV
    RL_AGENT -->|"reset(), step()"| TRADING_ENV
    
    TRADING_ENV --> RESET
    TRADING_ENV --> STEP
    TRADING_ENV --> GET_OBS
    
    RESET -->|"initializes"| HISTORY
    RESET -->|"creates"| PORTFOLIO
    STEP -->|"updates"| HISTORY
    STEP -->|"manages"| PORTFOLIO
    GET_OBS -->|"reads"| FEATURES
    
    TRADING_ENV -->|"loads"| DF
    DF -->|"extracts"| FEATURES
    DF -->|"extracts"| PRICE_ARRAY
    
    REWARD_FN -->|"used by"| STEP
    DYNAMIC_FN -->|"used by"| GET_OBS
    PARAMS -->|"configure"| TRADING_ENV
    
    STEP -->|"obs, reward, done, truncated, info"| RL_AGENT
```

**Sources:** [src/gym_trading_env/environments.py:1-308]()

### Internal Structure of TradingEnv

```mermaid
graph LR
    subgraph "TradingEnv Instance"
        subgraph "Configuration Attributes"
            POSITIONS["positions: list<br/>[0, 1] default"]
            TRADING_FEES["trading_fees: float<br/>0.0 default"]
            BORROW_RATE["borrow_interest_rate: float<br/>0.0 default"]
            INIT_VALUE["portfolio_initial_value: float<br/>1000 default"]
            MAX_DUR["max_episode_duration: int|'max'<br/>'max' default"]
        end
        
        subgraph "Data Structures"
            DF_OBJ["df: pd.DataFrame<br/>(original data)"]
            OBS_ARRAY["_obs_array: np.ndarray<br/>(feature matrix)"]
            INFO_ARRAY["_info_array: np.ndarray<br/>(info columns)"]
            PRICE_ARR["_price_array: np.ndarray<br/>(close prices)"]
        end
        
        subgraph "Episode State"
            IDX["_idx: int<br/>(current position)"]
            STEP_COUNT["_step: int<br/>(step counter)"]
            POSITION["_position: float<br/>(current position)"]
            LIMIT_ORDERS["_limit_orders: dict<br/>(pending orders)"]
        end
        
        subgraph "Objects"
            HIST["historical_info: History<br/>(episode history)"]
            PORT["_portfolio: TargetPortfolio<br/>(portfolio state)"]
        end
        
        subgraph "Functions"
            REW_FN["reward_function: callable<br/>(History -> float)"]
            DYN_FN["dynamic_feature_functions: list<br/>(History -> float)"]
        end
        
        subgraph "Spaces"
            ACT_SPACE["action_space: Discrete<br/>(len(positions))"]
            OBS_SPACE["observation_space: Box<br/>(shape=[_nb_features])"]
        end
    end
```

**Sources:** [src/gym_trading_env/environments.py:79-125]()

## Class Definition and Location

The `TradingEnv` class is defined in [src/gym_trading_env/environments.py:26-308](). It inherits from `gym.Env` (imported as `gymnasium.Env` at [line 1]()) to ensure Gymnasium API compliance.

```python
class TradingEnv(gym.Env):
    metadata = {'render_modes': ['logs']}
```

The class is designed to be instantiated via `gymnasium.make()`:

```python
import gymnasium as gym
import gym_trading_env
env = gym.make('TradingEnv', df=df, ...)
```

**Sources:** [src/gym_trading_env/environments.py:26-34](), [docs/source/environment_desc.rst:9-20]()

## Initialization Parameters

The `TradingEnv.__init__()` method at [src/gym_trading_env/environments.py:79-125]() accepts the following parameters:

### Parameter Overview Table

| Parameter | Type | Default | Required | Description |
|-----------|------|---------|----------|-------------|
| `df` | `pd.DataFrame` | - | **Yes** | Market data with DatetimeIndex and feature columns |
| `positions` | `list[int\|float]` | `[0, 1]` | No | List of allowable positions |
| `dynamic_feature_functions` | `list[callable]` | `[dynamic_feature_last_position_taken, dynamic_feature_real_position]` | No | Functions computing dynamic features |
| `reward_function` | `callable` | `basic_reward_function` | No | Function computing step rewards |
| `windows` | `None\|int` | `None` | No | If int N, observation returns last N states |
| `trading_fees` | `float` | `0` | No | Transaction fees as decimal (e.g., 0.01 = 1%) |
| `borrow_interest_rate` | `float` | `0` | No | Borrow interest per step as decimal |
| `portfolio_initial_value` | `float\|int` | `1000` | No | Initial portfolio valuation |
| `initial_position` | `float\|int\|'random'` | `'random'` | No | Starting position or 'random' |
| `max_episode_duration` | `int\|'max'` | `'max'` | No | Maximum steps per episode |
| `verbose` | `int` | `1` | No | Logging verbosity (0=silent, 1=episode logs) |
| `name` | `str` | `"Stock"` | No | Environment name for identification |
| `render_mode` | `str\|None` | `"logs"` | No | Render mode (must be in metadata) |

### DataFrame Requirements

The required `df` parameter must be a `pandas.DataFrame` with:
- **Index**: `DatetimeIndex` for temporal ordering
- **Required columns**: `close` for price data
- **Optional columns**: `open`, `high`, `low` (required for rendering)
- **Feature columns**: Any column with `"feature"` in its name becomes part of the observation space

**Sources:** [src/gym_trading_env/environments.py:37-92](), [docs/source/environment_desc.rst:25-26]()

### Position System Parameter

The `positions` parameter defines the action space. Each position value represents the ratio of portfolio valuation engaged:
- `0`: 100% in quote currency (e.g., USDT)
- `1`: 100% in base currency (e.g., BTC)
- `0.5`: 50% base, 50% quote
- `2`: 200% base (100% borrowed quote for margin)
- `-1`: 200% quote (100% borrowed base for short)

**Sources:** [src/gym_trading_env/environments.py:40-41](), [docs/source/environment_desc.rst:30-75]()

## Core Methods

### Initialization Flow

```mermaid
flowchart TD
    INIT["__init__()<br/>line 79"] --> SET_DF["_set_df(df)<br/>line 128"]
    SET_DF --> EXTRACT_FEAT["Extract _features_columns<br/>line 130"]
    EXTRACT_FEAT --> ADD_DYN["Add dynamic_feature__N columns<br/>line 135-138"]
    ADD_DYN --> CREATE_ARRAYS["Create _obs_array, _info_array, _price_array<br/>line 141-143"]
    
    INIT --> CREATE_SPACES["Create action_space and observation_space<br/>line 112-123"]
    CREATE_SPACES --> DISCRETE["action_space = Discrete(len(positions))<br/>line 112"]
    CREATE_SPACES --> BOX["observation_space = Box(-inf, inf, shape)<br/>line 113-117"]
    
    INIT --> INIT_METRICS["Initialize log_metrics = []<br/>line 125"]
```

**Sources:** [src/gym_trading_env/environments.py:79-125](), [src/gym_trading_env/environments.py:128-143]()

### The reset() Method

The `reset()` method at [src/gym_trading_env/environments.py:163-199]() initializes a new episode:

**Key Operations:**
1. **Reset episode state**: Sets `_step = 0` and `_limit_orders = {}`
2. **Initialize position**: Randomly selects from `positions` or uses `initial_position`
3. **Set starting index**: Handles `windows` parameter and `max_episode_duration` randomization
4. **Create portfolio**: Instantiates `TargetPortfolio` with initial position and value
5. **Initialize history**: Creates `History` object and records initial state
6. **Return**: `(observation, info)` tuple

**Return Signature:**
```python
def reset(self, seed=None, options=None, **kwargs) -> tuple[np.ndarray, dict]
```

**Sources:** [src/gym_trading_env/environments.py:163-199]()

### The step() Method

The `step()` method at [src/gym_trading_env/environments.py:233-272]() executes one environment step:

```mermaid
flowchart TD
    START["step(position_index)<br/>line 233"] --> ACTION["Take action if position changed<br/>_take_action() line 234"]
    ACTION --> INCREMENT["Increment _idx and _step<br/>line 235-236"]
    INCREMENT --> LIMIT["Process limit orders<br/>_take_action_order_limit() line 238"]
    LIMIT --> UPDATE_INT["Update borrow interest<br/>line 240"]
    UPDATE_INT --> VALUATION["Calculate portfolio_value and distribution<br/>line 241-242"]
    VALUATION --> CHECK_TERM{"Check termination<br/>line 244-251"}
    
    CHECK_TERM -->|"portfolio_value <= 0"| DONE["done = True<br/>line 246-247"]
    CHECK_TERM -->|"_idx >= len(df)-1"| TRUNCATED["truncated = True<br/>line 248-249"]
    CHECK_TERM -->|"_step >= max_episode_duration"| TRUNCATED
    CHECK_TERM -->|"continue"| CONTINUE["done, truncated = False, False<br/>line 244"]
    
    DONE --> ADD_HIST["Add to historical_info<br/>line 253-264"]
    TRUNCATED --> ADD_HIST
    CONTINUE --> ADD_HIST
    
    ADD_HIST --> CALC_REWARD{"done?<br/>line 265"}
    CALC_REWARD -->|"No"| COMPUTE["Compute reward = reward_function(history)<br/>line 266-267"]
    CALC_REWARD -->|"Yes"| SKIP["Skip reward computation"]
    
    COMPUTE --> CHECK_DONE{"done or truncated?<br/>line 269"}
    SKIP --> CHECK_DONE
    
    CHECK_DONE -->|"Yes"| METRICS["calculate_metrics() and log()<br/>line 270-271"]
    CHECK_DONE -->|"No"| RETURN
    METRICS --> RETURN["Return (obs, reward, done, truncated, info)<br/>line 272"]
```

**Return Signature:**
```python
def step(self, position_index=None) -> tuple[np.ndarray, float, bool, bool, dict]
```

**Sources:** [src/gym_trading_env/environments.py:233-272]()

### Observation Generation

The `_get_obs()` method at [src/gym_trading_env/environments.py:152-160]() constructs observations:

1. **Update dynamic features**: Calls each function in `dynamic_feature_functions` and updates `_obs_array`
2. **Window handling**: If `windows` is `None`, returns current step; otherwise returns last `windows` steps
3. **Return**: Feature array with shape `[_nb_features]` or `[windows, _nb_features]`

**Sources:** [src/gym_trading_env/environments.py:152-160]()

### Trading Execution

The `_trade()` and `_take_action()` methods handle position changes:

- **`_trade(position, price=None)`** at [line 204-211](): Executes trade via `Portfolio.trade_to_position()` with fees
- **`_take_action(position)`** at [line 213-215](): Checks if position differs and calls `_trade()`
- **`_take_action_order_limit()`** at [line 217-223](): Processes pending limit orders

**Sources:** [src/gym_trading_env/environments.py:204-223]()

## Internal State Objects

### History Object

The `historical_info` attribute is an instance of `History` from [src/gym_trading_env/utils/history.py](). It stores all episode data including:

- `idx`: DataFrame index position
- `step`: Episode step counter
- `date`: Timestamp from DataFrame index
- `position_index`: Action taken
- `position`: Current position value
- `real_position`: Actual position after price changes
- `data`: Dictionary of info columns (e.g., `data_close`, `data_volume`)
- `portfolio_valuation`: Portfolio value at step
- `portfolio_distribution`: Asset distribution dictionary
- `reward`: Step reward

The History object supports indexing: `history["column_name", -1]` retrieves the last value of a column.

**Sources:** [src/gym_trading_env/environments.py:10](), [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-264]()

### Portfolio Object

The `_portfolio` attribute is an instance of `TargetPortfolio` from [src/gym_trading_env/utils/portfolio.py](). It manages:

- Asset holdings (base and quote currencies)
- Borrowed asset tracking for margin/short positions
- Portfolio valuation calculation
- Trade execution with fees
- Interest rate application on borrowed assets

Created during `reset()` at [line 179-183]() with initial position, value, and price.

**Sources:** [src/gym_trading_env/environments.py:11](), [src/gym_trading_env/environments.py:179-183](), [src/gym_trading_env/environments.py:204-211]()

## Default Reward and Feature Functions

### basic_reward_function

Defined at [src/gym_trading_env/environments.py:17-18]():

```python
def basic_reward_function(history : History):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

Computes log return of portfolio valuation between consecutive steps. This reward structure:
- Is **scale-invariant**: Percentage gains are equivalent regardless of portfolio size
- **Penalizes losses more than equivalent gains**: Log function is concave
- Is **additive over time**: Sum of log returns equals log of total return

**Sources:** [src/gym_trading_env/environments.py:17-18](), [docs/source/environment_desc.rst:108-110]()

### Default Dynamic Features

Two dynamic feature functions are provided by default at [lines 20-24]():

1. **`dynamic_feature_last_position_taken`**: Returns `history['position', -1]` - the last position taken
2. **`dynamic_feature_real_position`**: Returns `history['real_position', -1]` - the actual position accounting for price changes

These allow the agent to observe its own actions and portfolio drift.

**Sources:** [src/gym_trading_env/environments.py:20-24](), [src/gym_trading_env/environments.py:82]()

## Gymnasium API Compliance

### Action and Observation Spaces

The environment defines Gymnasium spaces during initialization:

**Action Space** ([line 112]()):
```python
self.action_space = spaces.Discrete(len(positions))
```
Discrete space with cardinality equal to number of allowed positions.

**Observation Space** ([lines 113-123]()):
```python
self.observation_space = spaces.Box(-np.inf, np.inf, shape=[self._nb_features])
# Or with windows:
self.observation_space = spaces.Box(-np.inf, np.inf, shape=[self.windows, self._nb_features])
```

**Sources:** [src/gym_trading_env/environments.py:112-123](), [docs/source/environment_desc.rst:15-20]()

### Episode Lifecycle Compliance

`TradingEnv` follows the standard Gymnasium lifecycle:

1. **Initialization**: `env = gym.make('TradingEnv', ...)`
2. **Reset**: `obs, info = env.reset(seed=...)`
3. **Step Loop**: `obs, reward, done, truncated, info = env.step(action)`
4. **Termination**: Episode ends when `done=True` or `truncated=True`

**Termination Conditions:**
- `done=True`: Portfolio valuation ≤ 0 ([line 246-247]())
- `truncated=True`: End of DataFrame reached ([line 248-249]()) or `max_episode_duration` exceeded ([line 250-251]())

**Sources:** [src/gym_trading_env/environments.py:163-272](), [docs/source/environment_desc.rst:117-123]()

## Metrics and Logging

### Metric System

The environment provides a metric system via `add_metric()` at [line 274-278]():

```python
def add_metric(self, name, function):
    self.log_metrics.append({'name': name, 'function': function})
```

Metrics are computed at episode end by `calculate_metrics()` at [line 279-286](), which:
1. Computes built-in metrics: "Market Return" and "Portfolio Return"
2. Calls all registered custom metric functions with `historical_info` as argument
3. Stores results in `self.results_metrics` dictionary

**Sources:** [src/gym_trading_env/environments.py:274-286]()

### Logging and Rendering

**`log()` method** ([line 289-294]()): Prints metrics if `verbose > 0`

**`save_for_render()` method** ([line 296-307]()): Saves episode data for visualization:
1. Creates DataFrame from `historical_info` columns
2. Joins with original `df` on date index
3. Saves as pickle file to specified directory with timestamp

**Sources:** [src/gym_trading_env/environments.py:289-307]()

## Limit Orders

The environment supports limit orders via `add_limit_order()` at [line 227-231]():

```python
def add_limit_order(self, position, limit, persistent=False):
    self._limit_orders[position] = {
        'limit': limit,
        'persistent': persistent
    }
```

Limit orders are processed each step by `_take_action_order_limit()` ([line 217-223]()), which executes orders when the price crosses the limit within the step's high-low range.

**Sources:** [src/gym_trading_env/environments.py:217-231]()

## Relationship to MultiDatasetTradingEnv

`MultiDatasetTradingEnv` (defined at [src/gym_trading_env/environments.py:309-401]()) inherits from `TradingEnv` and extends it with:

- **Dataset rotation**: Automatically switches between multiple pickle files
- **Preprocessing**: Applies a preprocessing function to each dataset
- **Load balancing**: Tracks dataset usage to ensure uniform exploration

The inheritance relationship is: `MultiDatasetTradingEnv` → `TradingEnv` → `gym.Env`

For detailed documentation, see [MultiDatasetTradingEnv](#3.2).

**Sources:** [src/gym_trading_env/environments.py:309-401]()

## Usage Pattern

```python
import gymnasium as gym
import gym_trading_env
import pandas as pd

# Load and prepare data
df = pd.read_pickle("data/BTC_USDT.pkl")
df["feature_close"] = df["close"].pct_change()
df["feature_volume"] = df["volume"] / df["volume"].rolling(24).max()
df.dropna(inplace=True)

# Create environment
env = gym.make(
    "TradingEnv",
    df=df,
    positions=[0, 0.5, 1],  # Allow partial positions
    trading_fees=0.001,      # 0.1% fees
    portfolio_initial_value=10000,
    max_episode_duration=500
)

# Training loop
obs, info = env.reset()
for _ in range(1000):
    action = env.action_space.sample()  # Replace with RL agent
    obs, reward, done, truncated, info = env.step(action)
    if done or truncated:
        obs, info = env.reset()
```

**Sources:** [docs/source/environment_desc.rst:9-20]()

---

**Page Sources:**
- [src/gym_trading_env/environments.py:1-308]()
- [docs/source/environment_desc.rst:1-129]()
- [docs/source/documentation.rst:1-7]()

---

# Page: MultiDatasetTradingEnv

# MultiDatasetTradingEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/multi_datasets.rst](docs/source/multi_datasets.rst)
- [examples/example_multi_environnement.py](examples/example_multi_environnement.py)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This document describes the `MultiDatasetTradingEnv` class, which extends `TradingEnv` to support training reinforcement learning agents across multiple market datasets. The primary purpose is to prevent overfitting by introducing dataset diversity during training, enabling agents to generalize better to unseen market conditions.

For information about the base single-dataset environment, see [TradingEnv](#3.1). For a detailed guide on using multiple datasets in practice, see [Multi-Dataset Training](#6.1). For the complete API reference, see [MultiDatasetTradingEnv API](#9.2).

**Sources:** [src/gym_trading_env/environments.py:309-401](), [docs/source/multi_datasets.rst:1-85]()

---

## Architecture Overview

### Class Hierarchy

`MultiDatasetTradingEnv` inherits from `TradingEnv` and overrides specific methods to implement dataset rotation while maintaining full compatibility with the Gymnasium API.

```mermaid
classDiagram
    class TradingEnv {
        +df: DataFrame
        +_set_df(df)
        +reset()
        +step(position_index)
        +_idx: int
        +_step: int
    }
    
    class MultiDatasetTradingEnv {
        +dataset_dir: str
        +preprocess: function
        +episodes_between_dataset_switch: int
        +dataset_pathes: list
        +dataset_nb_uses: ndarray
        +_episodes_on_this_dataset: int
        +next_dataset()
        +reset()
    }
    
    TradingEnv <|-- MultiDatasetTradingEnv
```

**Sources:** [src/gym_trading_env/environments.py:309-401]()

### Component Relationships

The following diagram illustrates how `MultiDatasetTradingEnv` manages multiple datasets and interacts with other system components:

```mermaid
graph TB
    subgraph "Dataset Files"
        DS1["Dataset 1<br/>data/BTC-*.pkl"]
        DS2["Dataset 2<br/>data/ETH-*.pkl"]
        DS3["Dataset 3<br/>data/BNB-*.pkl"]
    end
    
    subgraph "MultiDatasetTradingEnv"
        GLOB["glob.glob()<br/>dataset_pathes"]
        USAGE["dataset_nb_uses<br/>numpy array"]
        NEXT["next_dataset()<br/>selection logic"]
        PREPROCESS["preprocess()<br/>feature engineering"]
        SET_DF["_set_df()<br/>from TradingEnv"]
    end
    
    subgraph "Episode Execution"
        RESET["reset()"]
        COUNTER["_episodes_on_this_dataset"]
        EPISODE["Episode Loop"]
    end
    
    AGENT["RL Agent"]
    
    DS1 --> GLOB
    DS2 --> GLOB
    DS3 --> GLOB
    
    GLOB --> NEXT
    USAGE --> NEXT
    
    NEXT --> PREPROCESS
    PREPROCESS --> SET_DF
    
    RESET --> COUNTER
    COUNTER --> NEXT
    NEXT --> SET_DF
    
    AGENT --> RESET
    AGENT --> EPISODE
    EPISODE --> RESET
    
    SET_DF --> EPISODE
```

**Sources:** [src/gym_trading_env/environments.py:365-401]()

---

## Dataset Selection Strategy

### Least-Used Selection Algorithm

`MultiDatasetTradingEnv` implements a fairness-based dataset selection strategy to ensure balanced exploration across all available datasets. The algorithm prioritizes datasets that have been used the least.

```mermaid
flowchart TD
    START["reset() called"]
    CHECK_COUNTER{"_episodes_on_this_dataset<br/>% episodes_between_dataset_switch<br/>== 0?"}
    
    FIND_MIN["Find minimum value<br/>in dataset_nb_uses"]
    GET_CANDIDATES["Get indices where<br/>dataset_nb_uses == min"]
    RANDOM_SELECT["Randomly select one<br/>from candidates"]
    LOAD_DATASET["Load dataset from<br/>dataset_pathes[idx]"]
    APPLY_PREPROCESS["Apply preprocess()<br/>function to DataFrame"]
    UPDATE_COUNT["Increment<br/>dataset_nb_uses[idx]"]
    CALL_SET_DF["Call _set_df()<br/>to update environment"]
    
    INCREMENT["Increment<br/>_episodes_on_this_dataset"]
    PARENT_RESET["Call TradingEnv.reset()"]
    RETURN["Return obs, info"]
    
    START --> INCREMENT
    INCREMENT --> CHECK_COUNTER
    CHECK_COUNTER -->|Yes| FIND_MIN
    CHECK_COUNTER -->|No| PARENT_RESET
    
    FIND_MIN --> GET_CANDIDATES
    GET_CANDIDATES --> RANDOM_SELECT
    RANDOM_SELECT --> LOAD_DATASET
    LOAD_DATASET --> APPLY_PREPROCESS
    APPLY_PREPROCESS --> UPDATE_COUNT
    UPDATE_COUNT --> CALL_SET_DF
    CALL_SET_DF --> PARENT_RESET
    
    PARENT_RESET --> RETURN
```

**Sources:** [src/gym_trading_env/environments.py:380-400]()

### Selection Implementation

The `next_dataset()` method implements the selection logic:

1. **Find minimum usage count** - Identifies the least-used dataset(s) via `np.where(self.dataset_nb_uses == self.dataset_nb_uses.min())[0]`
2. **Random selection from candidates** - If multiple datasets have the same minimum usage, one is randomly selected
3. **Load and preprocess** - The dataset is loaded with `pd.read_pickle()` and passed through the `preprocess` function
4. **Update tracking** - The `dataset_nb_uses` counter is incremented for the selected dataset

**Sources:** [src/gym_trading_env/environments.py:380-391]()

---

## Configuration Parameters

### Constructor Parameters

The `MultiDatasetTradingEnv` constructor accepts all parameters from `TradingEnv` plus the following specific parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `dataset_dir` | str | Yes | - | Glob pattern matching dataset files (e.g., `'data/*.pkl'`) |
| `preprocess` | function | No | `lambda df: df` | Function to preprocess each dataset: `DataFrame -> DataFrame` |
| `episodes_between_dataset_switch` | int | No | 1 | Number of episodes to run on a dataset before switching |

**Additional Parameters:** All parameters from `TradingEnv` are also supported, including `positions`, `trading_fees`, `borrow_interest_rate`, `portfolio_initial_value`, `max_episode_duration`, etc. See [TradingEnv](#3.1) for details.

**Sources:** [src/gym_trading_env/environments.py:365-378]()

### Parameter Details

#### dataset_dir

Specifies a [glob pattern](https://docs.python.org/3/library/glob.html) for locating dataset files. The pattern is evaluated using `glob.glob()` at initialization.

Example patterns:
- `'data/*.pkl'` - All pickle files in the data directory
- `'datasets/BTC_*.pkl'` - All Bitcoin datasets
- `'./examples/data/*.pkl'` - Relative path pattern

**Sources:** [src/gym_trading_env/environments.py:372-376]()

#### preprocess

A callable that transforms raw DataFrames into the format required by the environment. This function is applied to each dataset immediately after loading and before use.

Function signature: `preprocess(df: pd.DataFrame) -> pd.DataFrame`

The preprocess function typically:
- Adds feature columns (must contain 'feature' in the column name)
- Normalizes or scales data
- Drops invalid rows with `dropna()`
- Ensures required columns exist (`open`, `high`, `low`, `close`)

**Sources:** [src/gym_trading_env/environments.py:369-391](), [docs/source/multi_datasets.rst:36-63]()

#### episodes_between_dataset_switch

Controls how many episodes are executed on a dataset before switching to a different one. This parameter is useful for performance optimization when `max_episode_duration` is small, as dataset switching involves loading and preprocessing overhead.

**Sources:** [src/gym_trading_env/environments.py:362-363](), [src/gym_trading_env/environments.py:394-398]()

---

## Dataset Requirements

### Required Structure

Each dataset file must be a pandas DataFrame saved as a pickle file (`.pkl`) with the following characteristics:

| Requirement | Description |
|-------------|-------------|
| **Index** | Must be `DatetimeIndex`, sorted in ascending order |
| **close** | Required column containing closing prices |
| **open, high, low** | Required for rendering functionality |
| **volume** | Required for rendering functionality |
| **feature_*** | Columns with 'feature' prefix are used as observations |

### Example DataFrame Structure

```
DatetimeIndex            | open   | high   | low    | close  | volume    | feature_close | feature_volume
2023-01-01 00:00:00     | 16500  | 16520  | 16480  | 16510  | 1000000   | 0.0012        | 0.85
2023-01-01 01:00:00     | 16510  | 16530  | 16500  | 16525  | 1100000   | 0.0009        | 0.92
```

**Sources:** [docs/source/multi_datasets.rst:32-33](), [src/gym_trading_env/environments.py:128-143]()

---

## Implementation Details

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant MDEnv as "MultiDatasetTradingEnv"
    participant Glob as "glob.glob()"
    participant NextDS as "next_dataset()"
    participant Parent as "TradingEnv.__init__"
    
    User->>MDEnv: __init__(dataset_dir, preprocess, ...)
    MDEnv->>Glob: glob(dataset_dir)
    Glob-->>MDEnv: dataset_pathes list
    
    alt No datasets found
        MDEnv-->>User: FileNotFoundError
    end
    
    MDEnv->>MDEnv: Initialize dataset_nb_uses array
    MDEnv->>NextDS: next_dataset()
    NextDS->>NextDS: Select least-used dataset
    NextDS->>NextDS: Load with pd.read_pickle()
    NextDS->>NextDS: Apply preprocess()
    NextDS-->>MDEnv: Processed DataFrame
    
    MDEnv->>Parent: __init__(df, *args, **kwargs)
    Parent-->>MDEnv: Environment ready
    MDEnv-->>User: Environment instance
```

**Sources:** [src/gym_trading_env/environments.py:365-378]()

### Episode Reset Flow

The `reset()` method is overridden to implement dataset switching logic:

```mermaid
sequenceDiagram
    participant Agent
    participant Reset as "reset()"
    participant Counter as "_episodes_on_this_dataset"
    participant NextDS as "next_dataset()"
    participant SetDF as "_set_df()"
    participant ParentReset as "TradingEnv.reset()"
    
    Agent->>Reset: reset()
    Reset->>Counter: Increment counter
    
    alt counter % episodes_between_dataset_switch == 0
        Reset->>NextDS: next_dataset()
        NextDS->>NextDS: Select least-used dataset
        NextDS->>NextDS: Load and preprocess
        NextDS-->>Reset: New DataFrame
        Reset->>SetDF: _set_df(new_df)
        SetDF->>SetDF: Update arrays and columns
    end
    
    Reset->>ParentReset: super().reset()
    ParentReset->>ParentReset: Initialize episode state
    ParentReset-->>Reset: obs, info
    Reset-->>Agent: obs, info
```

**Sources:** [src/gym_trading_env/environments.py:393-400]()

### State Management

The environment maintains the following state variables for dataset management:

| Variable | Type | Purpose |
|----------|------|---------|
| `dataset_pathes` | list[str] | File paths of all matched datasets |
| `dataset_nb_uses` | np.ndarray | Usage count for each dataset |
| `_episodes_on_this_dataset` | int | Episodes executed on current dataset |
| `name` | str | Name of currently loaded dataset (from filename) |

**Sources:** [src/gym_trading_env/environments.py:375-391]()

---

## Usage Example

### Basic Multi-Dataset Environment

```python
import gymnasium as gym
import gym_trading_env

env = gym.make(
    'MultiDatasetTradingEnv',
    dataset_dir='data/*.pkl',
    trading_fees=0.01/100,
    max_episode_duration=500
)

for episode in range(100):
    obs, info = env.reset()
    done, truncated = False, False
    
    while not done and not truncated:
        action = env.action_space.sample()
        obs, reward, done, truncated, info = env.step(action)
```

**Sources:** [docs/source/multi_datasets.rst:67-83]()

### With Preprocessing

```python
import pandas as pd
import numpy as np
import gymnasium as gym
import gym_trading_env

def preprocess(df: pd.DataFrame):
    # Add feature columns
    df["feature_close"] = df["close"].pct_change()
    df["feature_open"] = df["open"] / df["close"]
    df["feature_high"] = df["high"] / df["close"]
    df["feature_low"] = df["low"] / df["close"]
    df["feature_volume"] = df["volume"] / df["volume"].rolling(7*24).max()
    df.dropna(inplace=True)
    return df

env = gym.make(
    "MultiDatasetTradingEnv",
    dataset_dir='./examples/data/*.pkl',
    preprocess=preprocess,
    windows=5,
    positions=[-1, -0.5, 0, 0.5, 1, 1.5, 2],
    initial_position=0,
    trading_fees=0.01/100,
    borrow_interest_rate=0.0003/100,
    portfolio_initial_value=1000,
    max_episode_duration=500,
    episodes_between_dataset_switch=10
)
```

**Sources:** [examples/example_multi_environnement.py:1-52](), [docs/source/multi_datasets.rst:43-63]()

---

## Design Rationale

### Overfitting Prevention

Training on a single dataset often leads to overfitting, where agents learn dataset-specific patterns rather than generalizable trading strategies. With typical RL training requiring millions of steps but individual datasets containing only ~100k data points, the agent will see the same data many times.

`MultiDatasetTradingEnv` addresses this by:
1. **Dataset diversity** - Exposing agents to multiple market conditions
2. **Balanced exploration** - Ensuring all datasets are used equally via the least-used selection strategy
3. **Automatic rotation** - Switching datasets between episodes without manual intervention

**Sources:** [docs/source/multi_datasets.rst:4-8]()

### Performance Optimization

The `episodes_between_dataset_switch` parameter allows tuning the trade-off between diversity and performance:

- **Low values (1-5)** - Maximum diversity, more frequent dataset loading overhead
- **High values (10-100)** - Better performance, less overhead, still maintains diversity over time

This is particularly important when `max_episode_duration` is small (e.g., 100-500 steps), as the dataset switching overhead becomes more significant relative to episode duration.

**Sources:** [src/gym_trading_env/environments.py:362-363](), [examples/example_multi_environnement.py:39]()

---

## Integration with Training Workflows

### Vectorized Environments

`MultiDatasetTradingEnv` is fully compatible with Gymnasium's vectorized environment wrappers:

```python
from gymnasium.vector import SyncVectorEnv

def make_env():
    return gym.make(
        'MultiDatasetTradingEnv',
        dataset_dir='data/*.pkl',
        # ... other params
    )

vec_env = SyncVectorEnv([make_env for _ in range(4)])
```

Each parallel environment will independently manage its own dataset rotation, providing additional diversity.

**Sources:** Based on Gymnasium API compliance at [src/gym_trading_env/environments.py:309]()

### Compatibility with TradingEnv Features

Since `MultiDatasetTradingEnv` inherits from `TradingEnv`, all features are supported:

- Custom reward functions
- Custom metrics via `add_metric()`
- Limit orders
- Multiple position types (long, short, margin)
- Episode logging and rendering via `save_for_render()`

See [TradingEnv](#3.1) for detailed documentation of inherited features.

**Sources:** [src/gym_trading_env/environments.py:309-401]()

---

## Error Handling

### FileNotFoundError

Raised during initialization if the glob pattern matches no files:

```python
if len(self.dataset_pathes) == 0:
    raise FileNotFoundError(f"No dataset found with the path : {self.dataset_dir}")
```

**Resolution:** Verify the glob pattern and ensure dataset files exist at the specified location.

**Sources:** [src/gym_trading_env/environments.py:376]()

### Dataset Validation

The environment does not perform extensive validation of dataset structure at initialization. Invalid datasets (missing required columns, incorrect index type) will raise errors during the first `reset()` call when `_set_df()` is invoked.

Ensure all datasets meet the requirements documented in the [Dataset Requirements](#dataset-requirements) section.

**Sources:** [src/gym_trading_env/environments.py:128-143]()

---

# Page: Action and Observation Spaces

# Action and Observation Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)

</details>



This page provides detailed documentation of the action and observation spaces used by the trading environments in Gym-Trading-Env. Understanding these spaces is essential for training reinforcement learning agents, as they define how agents interact with the environment and what information they receive.

**Scope**: This page covers the structure, format, and behavior of both action and observation spaces for `TradingEnv` and `MultiDatasetTradingEnv`. For information about configuring positions and trading operations, see [Position System](#5.2). For details on creating custom features, see [Dynamic and Static Features](#8.3).

---

## Action Space

### Position-Based Action System

The trading environments use a **position-based action system** rather than traditional BUY/SELL actions. Each action corresponds to a target portfolio position that the agent wants to achieve. This design allows agents to express complex trading strategies (long, short, margin, neutral) through a simple discrete action space.

The action space is defined as `Discrete(n)` where `n` is the length of the `positions` parameter provided during environment initialization.

```mermaid
graph LR
    subgraph "Agent Decision"
        AGENT["Agent Policy"]
        ACTION_INDEX["Action Index<br/>(0 to n-1)"]
    end
    
    subgraph "Environment Mapping"
        POSITIONS_LIST["positions list<br/>[-1, 0, 0.5, 1, 2]"]
        POSITION_VALUE["Position Value<br/>(float)"]
    end
    
    subgraph "Portfolio State"
        PORTFOLIO["Portfolio Rebalancing"]
        BASE_ASSET["Base Asset %"]
        QUOTE_ASSET["Quote Asset %"]
        BORROWED["Borrowed Assets"]
    end
    
    AGENT --> ACTION_INDEX
    ACTION_INDEX -->|"Index into"| POSITIONS_LIST
    POSITIONS_LIST --> POSITION_VALUE
    POSITION_VALUE --> PORTFOLIO
    PORTFOLIO --> BASE_ASSET
    PORTFOLIO --> QUOTE_ASSET
    PORTFOLIO --> BORROWED
```

**Sources**: [docs/source/environment_desc.rst:30-75](), [docs/source/rl_tutorial.rst:11-44]()

### Position Values and Semantics

Each position value is a **float representing the ratio of portfolio valuation engaged in the base asset** (e.g., BTC in a BTC/USDT pair). The table below shows example positions for a BTC/USDT trading pair:

| Position Value | Base Asset (BTC) | Quote Asset (USDT) | Borrowed BTC | Borrowed USDT | Trading Type |
|----------------|------------------|---------------------|--------------|---------------|--------------|
| **-1.0** | 0% | 200% | 100% | 0% | Full Short |
| **0.0** | 0% | 100% | 0% | 0% | Neutral (All Cash) |
| **0.5** | 50% | 50% | 0% | 0% | Partial Long |
| **1.0** | 100% | 0% | 0% | 0% | Full Long |
| **2.0** | 200% | 0% | 0% | 100% | Leveraged Long (2x) |

**Position Value Ranges**:
- **position = 0**: All assets in quote currency (e.g., USDT)
- **0 < position < 1**: Partial long position (split between base and quote)
- **position = 1**: Full long position (all assets in base currency)
- **position > 1**: Leveraged long (borrows quote currency to buy more base)
- **position < 0**: Short position (borrows base currency to sell)

**Sources**: [docs/source/environment_desc.rst:33-75](), [docs/source/rl_tutorial.rst:14-44]()

### Configuring the Action Space

The action space is configured via the `positions` parameter during environment initialization:

```python
import gymnasium as gym
import gym_trading_env

# Define available positions
positions = [-1, 0, 1]  # Short, Neutral, Long

env = gym.make("TradingEnv",
    df=df,
    positions=positions  # Discrete(3) action space
)

# The action space is now Discrete(3)
# Action 0 -> position -1 (Short)
# Action 1 -> position 0 (Neutral)
# Action 2 -> position 1 (Long)
```

The environment accepts **any list of float values** as positions, enabling fine-grained control and advanced strategies:

```python
# More granular positions
positions = [-1, -0.5, 0, 0.25, 0.5, 0.75, 1, 1.5, 2]

# Extreme leverage (use with caution)
positions = [-10, -5, -1, 0, 1, 5, 10]
```

**Sources**: [docs/source/environment_desc.rst:26](), [docs/source/rl_tutorial.rst:136-143]()

### Action Space Implementation

```mermaid
flowchart TD
    STEP["env.step(action_index)"]
    VALIDATE["Validate action_index<br/>in range [0, n-1]"]
    LOOKUP["Look up position value<br/>positions[action_index]"]
    TARGET["Create TargetPortfolio<br/>with position value"]
    REBALANCE["Portfolio.rebalance()<br/>Execute trades"]
    FEES["Apply trading_fees"]
    INTEREST["Apply borrow_interest_rate"]
    NEXT_OBS["Return new observation"]
    
    STEP --> VALIDATE
    VALIDATE --> LOOKUP
    LOOKUP --> TARGET
    TARGET --> REBALANCE
    REBALANCE --> FEES
    FEES --> INTEREST
    INTEREST --> NEXT_OBS
```

The environment maps action indices to position values and executes the necessary trades to achieve the target portfolio composition. Trading fees and borrowing interest are applied during rebalancing.

**Sources**: [docs/source/environment_desc.rst:30-75](), [docs/source/rl_tutorial.rst:157-159]()

---

## Observation Space

### Observation Structure

The observation space is defined as `Box(-np.inf, +np.inf, shape=...)` where the shape depends on the configured features and window size. Each observation is a numpy array containing:

1. **Static Features**: DataFrame columns with "feature" in their name at the current timestep
2. **Dynamic Features**: Computed values that change during episode execution

```mermaid
graph TB
    subgraph "DataFrame Columns"
        COL_CLOSE["close"]
        COL_OPEN["open"]
        COL_FEAT1["feature_pct_change"]
        COL_FEAT2["feature_high"]
        COL_FEAT3["feature_low"]
    end
    
    subgraph "Static Features Extraction"
        FILTER["Filter columns with<br/>'feature' in name"]
        STATIC_ARRAY["Static Features Array<br/>[pct_change, high, low]"]
    end
    
    subgraph "Dynamic Features Computation"
        LAST_POS["_position (last action)"]
        REAL_POS["_real_position (actual)"]
        DYNAMIC_ARRAY["Dynamic Features Array<br/>[_position, _real_position]"]
    end
    
    subgraph "Observation Assembly"
        CONCAT["Concatenate Arrays"]
        OBS["Observation<br/>shape=(n_static + n_dynamic,)"]
    end
    
    COL_FEAT1 --> FILTER
    COL_FEAT2 --> FILTER
    COL_FEAT3 --> FILTER
    FILTER --> STATIC_ARRAY
    
    LAST_POS --> DYNAMIC_ARRAY
    REAL_POS --> DYNAMIC_ARRAY
    
    STATIC_ARRAY --> CONCAT
    DYNAMIC_ARRAY --> CONCAT
    CONCAT --> OBS
```

**Sources**: [docs/source/environment_desc.rst:76-106](), [docs/source/rl_tutorial.rst:89-124]()

### Static Features

Static features are extracted from DataFrame columns at initialization and remain constant throughout training (though their values change at each timestep based on the data). The environment identifies static features by searching for columns containing the substring `"feature"` in their name.

**Example**:

```python
import pandas as pd

# Create features from raw OHLC data
df["feature_pct_change"] = df["close"].pct_change()
df["feature_high"] = df["high"] / df["close"] - 1
df["feature_low"] = df["low"] / df["close"] - 1
df.dropna(inplace=True)

env = gym.make("TradingEnv", df=df, positions=[-1, 0, 1])

# Observation will contain 3 static features + 2 dynamic features (default)
observation, info = env.reset()
print(observation.shape)  # (5,)
```

From [docs/source/environment_desc.rst:84-93]():
```
The observation space is an np.array containing:
* The row of your DataFrame columns containing ``features`` in their name, 
  at a given step : the **static features**
* The **dynamic features** (by default, the last position taken by the agent, 
  and the current real position).
```

**Sources**: [docs/source/environment_desc.rst:76-93](), [docs/source/rl_tutorial.rst:89-119]()

### Dynamic Features

Dynamic features are computed at each timestep during episode execution. By default, the environment includes two dynamic features:

| Feature Name | Description | Value Range |
|--------------|-------------|-------------|
| `_position` | The last position chosen by the agent (action taken) | Same as `positions` list |
| `_real_position` | The actual current position in the portfolio | Continuous float |

The `_real_position` may differ from `_position` due to market movements or partial fills in complex trading scenarios. These features allow the agent to maintain awareness of its current state.

**Custom Dynamic Features**: You can add custom dynamic features by modifying the environment. See [Dynamic and Static Features](#8.3) for details.

**Sources**: [docs/source/environment_desc.rst:82-83](), [docs/source/rl_tutorial.rst:124]()

### Windowed Observations

When the `windows` parameter is set to an integer `W > 1`, the observation becomes a **stack of the last W timesteps** instead of a single vector. This enables agents to leverage temporal patterns in the data.

**Shape Transformation**:
- Without windows: `observation.shape = (n_features,)`
- With windows: `observation.shape = (W, n_features)`

**Example**:

```python
env = gym.make("TradingEnv", 
    df=df, 
    positions=[-1, 0, 1], 
    windows=3  # Stack last 3 timesteps
)

observation, info = env.reset()
print(observation.shape)  # (3, 5) for 5 features across 3 timesteps
```

From [docs/source/environment_desc.rst:95-105]():
```python
>>> env = gymnasium.make("TradingEnv", df = df, positions = [-1, 0, 1], 
                         initial_position= 1, windows = 3)
>>> observation, info = env.reset()
>>> observation
array([[-0.00231082,  1.0052915 ,  0.9991996 ,  1.        ],
       [ 0.01005705,  1.0078559 ,  0.98854125,  1.        ],
       [-0.00408145,  1.0069852 ,  0.99777853,  1.        ]],
       dtype=float32)
```

**Sources**: [docs/source/environment_desc.rst:95-105]()

---

## Complete Interaction Flow

The following diagram shows how actions and observations flow through a complete environment step:

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant History
    participant Portfolio
    participant DataFrame
    
    Note over Agent,DataFrame: Episode Step Cycle
    
    Agent->>TradingEnv: step(action_index)
    
    TradingEnv->>TradingEnv: Map action_index to position value<br/>using positions list
    
    TradingEnv->>Portfolio: rebalance(position_value)
    Portfolio->>Portfolio: Calculate trades needed<br/>Apply trading_fees<br/>Apply borrow_interest_rate
    Portfolio-->>TradingEnv: Updated portfolio state
    
    TradingEnv->>History: Update episode history<br/>Store position, portfolio value
    
    TradingEnv->>DataFrame: Get next row at<br/>current timestep
    DataFrame-->>TradingEnv: OHLC data + features
    
    TradingEnv->>TradingEnv: Extract static features<br/>(columns with 'feature')
    TradingEnv->>TradingEnv: Compute dynamic features<br/>(_position, _real_position)
    TradingEnv->>TradingEnv: Concatenate into observation<br/>Apply windows if configured
    
    TradingEnv->>TradingEnv: Calculate reward<br/>Check termination conditions
    
    TradingEnv-->>Agent: observation, reward, done, truncated, info
    
    Note over Agent: Agent processes observation<br/>and selects next action
```

**Sources**: [docs/source/environment_desc.rst:1-129](), [docs/source/rl_tutorial.rst:146-165]()

---

## Observation Space Summary

The table below summarizes the observation space configuration:

| Configuration | Observation Shape | Contents |
|---------------|-------------------|----------|
| Default (no windows) | `(n_features,)` | Static features + 2 dynamic features at current timestep |
| With windows=W | `(W, n_features)` | Stack of last W timesteps, each with all features |
| Custom dynamics | `(n_static + n_dynamic,)` or `(W, n_static + n_dynamic)` | User-defined dynamic features included |

**Feature Composition**:
```
total_features = n_static_features + n_dynamic_features
n_static_features = count(df.columns containing "feature")
n_dynamic_features = 2 (default: _position, _real_position)
```

**Sources**: [docs/source/environment_desc.rst:76-106]()

---

## Code Entity Mapping

The following table maps conceptual components to their implementation in the codebase:

| Concept | Code Entity | Location |
|---------|-------------|----------|
| Action Space Type | `gym.spaces.Discrete(len(positions))` | Environment initialization |
| Position List | `TradingEnv.positions` parameter | [docs/source/environment_desc.rst:26]() |
| Observation Space Type | `gym.spaces.Box(-np.inf, +np.inf, ...)` | [docs/source/environment_desc.rst:18]() |
| Static Features | DataFrame columns with `"feature"` substring | [docs/source/environment_desc.rst:81]() |
| Dynamic Features | `_position`, `_real_position` | [docs/source/environment_desc.rst:82]() |
| Window Stacking | `TradingEnv.windows` parameter | [docs/source/environment_desc.rst:95]() |
| Portfolio Rebalancing | `Portfolio.rebalance()` method | Referenced in action execution |

**Sources**: [docs/source/environment_desc.rst:1-129](), [docs/source/rl_tutorial.rst:1-170]()

---

# Page: Episode Lifecycle

# Episode Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



This document details the complete lifecycle of a trading episode in Gym-Trading-Env, from initialization through termination. It covers the `reset()` method, the `step()` loop, termination conditions, and state tracking mechanisms. For information about environment configuration parameters, see [Environment Configuration](#5.1). For details on the reward calculation process, see [Reward Functions](#5.3).

## Overview

An episode in Gym-Trading-Env represents a single trading session that begins with portfolio initialization and ends when specific termination conditions are met. The environment follows the standard Gymnasium interface with `reset()` and `step()` methods, but adds trading-specific state management through the `History` and `Portfolio` objects.

Sources: [src/gym_trading_env/environments.py:26-308]()

## Episode Initialization Flow

The `reset()` method initializes a new episode and prepares the environment for interaction. This method handles starting position selection, portfolio creation, and initial state recording.

### Reset Method Execution

```mermaid
flowchart TD
    START["reset() called"] --> SEED["Set random seed<br/>(if provided)"]
    SEED --> INIT_STEP["Initialize counters<br/>_step = 0"]
    INIT_STEP --> INIT_POS["Set initial position<br/>_position"]
    INIT_POS --> RANDOM_CHECK{"initial_position<br/>== 'random'?"}
    RANDOM_CHECK -->|Yes| RANDOM_POS["_position =<br/>np.random.choice(positions)"]
    RANDOM_CHECK -->|No| FIXED_POS["_position =<br/>initial_position"]
    RANDOM_POS --> CLEAR_ORDERS["Clear limit orders<br/>_limit_orders = {}"]
    FIXED_POS --> CLEAR_ORDERS
    
    CLEAR_ORDERS --> SET_IDX["Set data index<br/>_idx = 0"]
    SET_IDX --> WINDOWS_CHECK{"windows<br/>is not None?"}
    WINDOWS_CHECK -->|Yes| WINDOWS_OFFSET["_idx =<br/>windows - 1"]
    WINDOWS_CHECK -->|No| MAX_DUR_CHECK
    WINDOWS_OFFSET --> MAX_DUR_CHECK{"max_episode_duration<br/>!= 'max'?"}
    
    MAX_DUR_CHECK -->|Yes| RANDOM_START["_idx = random<br/>in valid range"]
    MAX_DUR_CHECK -->|No| CREATE_PORTFOLIO
    RANDOM_START --> CREATE_PORTFOLIO["Create TargetPortfolio<br/>position, value, price"]
    
    CREATE_PORTFOLIO --> CREATE_HISTORY["Create History object<br/>max_size = len(df)"]
    CREATE_HISTORY --> RECORD_STATE["Record initial state<br/>historical_info.set()"]
    RECORD_STATE --> RETURN["Return observation<br/>and info dict"]
    
    style START fill:#e1f5ff
    style CREATE_PORTFOLIO fill:#fff4e1
    style CREATE_HISTORY fill:#fff4e1
    style RETURN fill:#e8f5e9
```

Sources: [src/gym_trading_env/environments.py:163-199]()

### Initial State Recording

The `reset()` method records comprehensive initial state information in the `History` object:

| History Field | Value at Reset | Description |
|---------------|----------------|-------------|
| `idx` | Starting index in DataFrame | Current position in data |
| `step` | 0 | Episode step counter |
| `date` | `df.index.values[_idx]` | Timestamp from DataFrame index |
| `position_index` | Index in positions list | Discrete action space index |
| `position` | Initial position value | Target position (e.g., 0, 1, -1) |
| `real_position` | Same as position | Actual portfolio position |
| `data` | Dictionary of info columns | OHLC and other market data |
| `portfolio_valuation` | `portfolio_initial_value` | Initial portfolio value |
| `portfolio_distribution` | Distribution dict | Asset allocation breakdown |
| `reward` | 0 | No reward at initialization |

Sources: [src/gym_trading_env/environments.py:185-197]()

### Starting Index Selection

The environment determines the starting index based on configuration:

```mermaid
flowchart LR
    START["Determine _idx"] --> BASE["Base: _idx = 0"]
    BASE --> WINDOWS{"windows<br/>parameter set?"}
    WINDOWS -->|Yes| OFFSET["_idx = windows - 1"]
    WINDOWS -->|No| MAX_DUR{"max_episode_duration<br/>!= 'max'?"}
    OFFSET --> MAX_DUR
    MAX_DUR -->|Yes| RANDOM["_idx = random.randint()<br/>in valid range"]
    MAX_DUR -->|No| RESULT["_idx determined"]
    RANDOM --> RESULT
    
    style RANDOM fill:#fff4e1
```

The random starting point ensures episode diversity when using `max_episode_duration` to prevent overfitting to specific time periods.

Sources: [src/gym_trading_env/environments.py:171-177]()

## Episode Progression

Each step in the episode follows a structured sequence of operations that update portfolio state, check for termination, and calculate rewards.

### Step Method Execution Sequence

```mermaid
flowchart TD
    START["step(position_index)"] --> ACTION_CHECK{"position_index<br/>provided?"}
    ACTION_CHECK -->|Yes| TAKE_ACTION["_take_action()<br/>Trade to new position"]
    ACTION_CHECK -->|No| INCREMENT
    TAKE_ACTION --> INCREMENT["Increment counters<br/>_idx += 1<br/>_step += 1"]
    
    INCREMENT --> LIMIT_ORDERS["_take_action_order_limit()<br/>Check limit orders"]
    LIMIT_ORDERS --> GET_PRICE["price = _get_price()"]
    GET_PRICE --> UPDATE_INTEREST["_portfolio.update_interest()<br/>Apply borrow costs"]
    UPDATE_INTEREST --> VALORIZE["portfolio_value =<br/>_portfolio.valorisation(price)"]
    VALORIZE --> GET_DIST["portfolio_distribution =<br/>_portfolio.get_portfolio_distribution()"]
    
    GET_DIST --> INIT_FLAGS["done = False<br/>truncated = False"]
    INIT_FLAGS --> CHECK_BANKRUPT{"portfolio_value<br/><= 0?"}
    CHECK_BANKRUPT -->|Yes| SET_DONE["done = True"]
    CHECK_BANKRUPT -->|No| CHECK_END
    SET_DONE --> CHECK_END{"_idx >= len(df) - 1?"}
    
    CHECK_END -->|Yes| SET_TRUNC1["truncated = True"]
    CHECK_END -->|No| CHECK_MAX_DUR
    SET_TRUNC1 --> RECORD_HIST
    CHECK_MAX_DUR{"max_episode_duration<br/>reached?"}
    CHECK_MAX_DUR -->|Yes| SET_TRUNC2["truncated = True"]
    CHECK_MAX_DUR -->|No| RECORD_HIST
    SET_TRUNC2 --> RECORD_HIST["historical_info.add()<br/>Record step state"]
    
    RECORD_HIST --> DONE_CHECK{"done == True?"}
    DONE_CHECK -->|Yes| CALC_METRICS
    DONE_CHECK -->|No| CALC_REWARD["reward =<br/>reward_function(historical_info)"]
    CALC_REWARD --> UPDATE_REWARD["historical_info['reward', -1]<br/>= reward"]
    UPDATE_REWARD --> TERM_CHECK{"done or truncated?"}
    TERM_CHECK -->|Yes| CALC_METRICS["calculate_metrics()<br/>log()"]
    TERM_CHECK -->|No| RETURN
    CALC_METRICS --> RETURN["Return obs, reward,<br/>done, truncated, info"]
    
    style START fill:#e1f5ff
    style TAKE_ACTION fill:#fff4e1
    style CALC_REWARD fill:#ffe1e1
    style RETURN fill:#e8f5e9
```

Sources: [src/gym_trading_env/environments.py:233-272]()

### State Updates During Step

Each call to `step()` updates multiple state components:

```mermaid
graph TB
    subgraph "Input"
        INPUT["position_index<br/>(from agent)"]
    end
    
    subgraph "Trading Operations"
        TRADE["_take_action()<br/>Change position if different"]
        LIMIT["_take_action_order_limit()<br/>Execute pending limit orders"]
    end
    
    subgraph "Portfolio Updates"
        INTEREST["update_interest()<br/>Apply borrow_interest_rate"]
        VALORIZE["valorisation(price)<br/>Calculate current value"]
        DIST["get_portfolio_distribution()<br/>Asset breakdown"]
    end
    
    subgraph "State Recording"
        HISTORY["historical_info.add()<br/>idx, step, date,<br/>position, real_position,<br/>data, portfolio_valuation,<br/>portfolio_distribution,<br/>reward"]
    end
    
    subgraph "Reward Calculation"
        REWARD["reward_function()<br/>Calculate step reward"]
    end
    
    subgraph "Output"
        OBS["Observation<br/>_get_obs()"]
        INFO["Info Dict<br/>historical_info[-1]"]
    end
    
    INPUT --> TRADE
    TRADE --> LIMIT
    LIMIT --> INTEREST
    INTEREST --> VALORIZE
    VALORIZE --> DIST
    DIST --> HISTORY
    HISTORY --> REWARD
    REWARD --> HISTORY
    HISTORY --> OBS
    HISTORY --> INFO
    
    style TRADE fill:#fff4e1
    style HISTORY fill:#ffe1e1
    style REWARD fill:#ffe1e1
```

Sources: [src/gym_trading_env/environments.py:233-272]()

## Termination Conditions

Episodes terminate under three distinct conditions, each setting either `done` or `truncated` flags according to Gymnasium conventions.

### Termination Logic

```mermaid
flowchart TD
    START["Check Termination"] --> CHECK1{"portfolio_value<br/><= 0?"}
    CHECK1 -->|Yes| DONE["done = True<br/>(Episode Failure)"]
    CHECK1 -->|No| CHECK2{"_idx >=<br/>len(df) - 1?"}
    
    CHECK2 -->|Yes| TRUNC1["truncated = True<br/>(Dataset Exhausted)"]
    CHECK2 -->|No| CHECK3{"max_episode_duration<br/>is int AND<br/>_step >= max - 1?"}
    
    CHECK3 -->|Yes| TRUNC2["truncated = True<br/>(Duration Limit)"]
    CHECK3 -->|No| CONTINUE["Episode Continues"]
    
    DONE --> METRICS["calculate_metrics()<br/>log()"]
    TRUNC1 --> METRICS
    TRUNC2 --> METRICS
    
    style DONE fill:#ffcccc
    style TRUNC1 fill:#fff4cc
    style TRUNC2 fill:#fff4cc
    style CONTINUE fill:#ccffcc
```

Sources: [src/gym_trading_env/environments.py:244-251]()

### Termination Conditions Summary

| Condition | Flag | Trigger | Code Reference |
|-----------|------|---------|----------------|
| **Bankruptcy** | `done = True` | `portfolio_value <= 0` | [environments.py:246-247]() |
| **Dataset End** | `truncated = True` | `_idx >= len(df) - 1` | [environments.py:248-249]() |
| **Duration Limit** | `truncated = True` | `_step >= max_episode_duration - 1` | [environments.py:250-251]() |

**Important**: When `done = True` (bankruptcy), the reward function is **not** called for that final step. This prevents calculating logarithmic returns on zero portfolio values. When `truncated = True`, the reward is calculated normally.

Sources: [src/gym_trading_env/environments.py:244-251](), [src/gym_trading_env/environments.py:265-267]()

## State Tracking with History

The `History` object maintains a complete record of all episode states, enabling reward calculation, metric computation, and post-episode analysis.

### History Object Interactions

```mermaid
flowchart LR
    subgraph "Initialization"
        RESET["reset()"] --> CREATE["History(max_size=len(df))"]
        CREATE --> SET["historical_info.set()<br/>Initial state"]
    end
    
    subgraph "During Episode"
        STEP["step()"] --> ADD["historical_info.add()<br/>Step state"]
        ADD --> REWARD_CALC["reward_function(<br/>historical_info)"]
        REWARD_CALC --> UPDATE["historical_info['reward', -1]<br/>= calculated_reward"]
    end
    
    subgraph "Access Patterns"
        UPDATE --> CURRENT["historical_info[-1]<br/>Current state"]
        UPDATE --> PREV["historical_info[-2]<br/>Previous state"]
        UPDATE --> INDEXED["historical_info['key', index]<br/>Specific field access"]
    end
    
    subgraph "Episode End"
        INDEXED --> METRICS["calculate_metrics()<br/>Access full history"]
        METRICS --> RENDER["save_for_render()<br/>Serialize history"]
    end
    
    style CREATE fill:#fff4e1
    style ADD fill:#fff4e1
    style REWARD_CALC fill:#ffe1e1
```

Sources: [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-267]()

### History Fields Updated Each Step

The `historical_info.add()` method records:

```python
# Structure of data added each step
{
    'idx': self._idx,                          # DataFrame index position
    'step': self._step,                        # Step counter
    'date': self.df.index.values[self._idx],   # Timestamp
    'position_index': position_index,          # Discrete action taken
    'position': self._position,                # Target position value
    'real_position': portfolio.real_position(price),  # Actual position
    'data': dict(zip(self._info_columns, self._info_array[self._idx])),  # Market data
    'portfolio_valuation': portfolio_value,    # Current portfolio value
    'portfolio_distribution': portfolio_distribution,  # Asset allocation
    'reward': 0  # Placeholder, updated if not done
}
```

Sources: [src/gym_trading_env/environments.py:253-264]()

## Complete Episode Lifecycle

This diagram shows the full lifecycle from environment creation through episode termination:

```mermaid
stateDiagram-v2
    [*] --> Created: "TradingEnv.__init__(df, ...)"
    Created --> Ready: "Environment initialized<br/>Action/Observation spaces defined"
    
    Ready --> Resetting: "env.reset()"
    Resetting --> EpisodeActive: "Returns (obs, info)<br/>_step=0, _idx set,<br/>History created"
    
    EpisodeActive --> ProcessingStep: "env.step(position_index)"
    ProcessingStep --> TradingOps: "Execute trades<br/>Process limit orders"
    TradingOps --> PortfolioUpdate: "Update interest<br/>Calculate value"
    PortfolioUpdate --> CheckTermination: "Check done/truncated"
    
    CheckTermination --> Bankrupt: "portfolio_value <= 0"
    CheckTermination --> DatasetEnd: "_idx >= len(df) - 1"
    CheckTermination --> DurationEnd: "_step >= max_duration"
    CheckTermination --> RecordState: "Episode continues"
    
    RecordState --> CalcReward: "Record to History"
    CalcReward --> EpisodeActive: "Return (obs, reward,<br/>False, False, info)"
    
    Bankrupt --> EpisodeTerminated: "done=True<br/>No reward calculated"
    DatasetEnd --> EpisodeTerminated: "truncated=True<br/>Reward calculated"
    DurationEnd --> EpisodeTerminated: "truncated=True<br/>Reward calculated"
    
    EpisodeTerminated --> LogMetrics: "calculate_metrics()<br/>log() if verbose"
    LogMetrics --> Ready: "Return (obs, reward,<br/>done, truncated, info)"
    
    Ready --> [*]: "Environment can be closed<br/>or reset for new episode"
```

Sources: [src/gym_trading_env/environments.py:163-272]()

## MultiDatasetTradingEnv Lifecycle Differences

The `MultiDatasetTradingEnv` class extends the base lifecycle with dataset rotation logic:

```mermaid
flowchart TD
    START["MultiDatasetTradingEnv.reset()"] --> INCREMENT["_episodes_on_this_dataset += 1"]
    INCREMENT --> CHECK_SWITCH{"_episodes_on_this_dataset %<br/>episodes_between_dataset_switch<br/>== 0?"}
    
    CHECK_SWITCH -->|Yes| NEXT_DS["next_dataset()<br/>Select least-used dataset"]
    CHECK_SWITCH -->|No| SUPER_RESET
    NEXT_DS --> PREPROCESS["Apply preprocess function"]
    PREPROCESS --> SET_DF["_set_df(preprocessed_df)"]
    SET_DF --> SUPER_RESET["super().reset()<br/>Standard TradingEnv reset"]
    
    SUPER_RESET --> RETURN["Return (obs, info)"]
    
    style NEXT_DS fill:#fff4e1
    style PREPROCESS fill:#fff4e1
```

The `next_dataset()` method ensures balanced exploration across datasets by tracking usage counts in `dataset_nb_uses` array and preferentially selecting the least-explored datasets.

Sources: [src/gym_trading_env/environments.py:393-400](), [src/gym_trading_env/environments.py:380-391]()

## Key Implementation Details

### Index Management

The environment maintains two separate counters:
- **`_idx`**: Index into the DataFrame (data position)
- **`_step`**: Episode step counter (starts at 0 each reset)

These can differ when `max_episode_duration` is set, as episodes start at random positions in the data but step counts always start at 0.

Sources: [src/gym_trading_env/environments.py:166-177](), [src/gym_trading_env/environments.py:235-236]()

### Limit Order Processing

Limit orders are checked and potentially executed before portfolio updates in each step:

```python
# Executed in step() before interest/valuation updates
self._take_action_order_limit()
```

This ensures limit orders can trigger based on the current step's OHLC data before other portfolio operations.

Sources: [src/gym_trading_env/environments.py:217-224](), [src/gym_trading_env/environments.py:238]()

### Metrics Calculation Timing

Metrics are calculated only when an episode terminates (`done` or `truncated`), not during normal steps. This improves performance during training:

```python
if done or truncated:
    self.calculate_metrics()
    self.log()
```

Sources: [src/gym_trading_env/environments.py:269-271]()

### Observation Generation

Observations are generated dynamically by calling `_get_obs()`, which:
1. Updates dynamic features by calling each function in `dynamic_feature_functions`
2. Extracts the relevant rows from `_obs_array` (single row or window)
3. Returns the numpy array

Sources: [src/gym_trading_env/environments.py:152-160]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/download.rst](docs/source/download.rst)
- [src/gym_trading_env/downloader.py](src/gym_trading_env/downloader.py)

</details>



## Purpose and Scope

This document provides an overview of data management in Gym-Trading-Env, covering how market data is acquired, stored, and prepared for use in trading environments. This includes the data acquisition pipeline, data format requirements, and feature engineering workflows.

For detailed information on specific aspects:
- Downloading market data from exchanges: see [4.1](#4.1)
- Required DataFrame structure and data types: see [4.2](#4.2)  
- Creating technical features for observations: see [4.3](#4.3)

For information on using preprocessed data in training environments, see [3](#3).

## Overview

Data management in Gym-Trading-Env is organized around a three-stage pipeline:

1. **Acquisition**: Download OHLCV (Open, High, Low, Close, Volume) data from cryptocurrency exchanges using the async downloader
2. **Storage**: Save raw market data in pickle format for efficient loading
3. **Preprocessing**: Transform raw OHLCV data into feature-rich DataFrames for environment observations

The system is designed for performance and flexibility. The downloader leverages `asyncio` and `ccxt` to fetch data from multiple exchanges concurrently, implementing rate limiting to respect API constraints. Data is stored locally as pandas DataFrames in pickle format, which provides fast serialization and deserialization.

## Data Pipeline Architecture

The following diagram illustrates the complete data flow from exchange APIs to trading environments:

```mermaid
flowchart TB
    subgraph "External Data Sources"
        BINANCE["Binance API"]
        BITFINEX["Bitfinex2 API"]
        HUOBI["Huobi API"]
        CUSTOM["Custom Exchange API"]
    end
    
    subgraph "Acquisition Layer"
        CCXT["ccxt library<br/>async_support"]
        LIMIT_RATES["EXCHANGE_LIMIT_RATES<br/>Rate Limiting Config"]
        DOWNLOAD_FUNC["download()<br/>Entry Point"]
        ASYNC_DOWNLOAD["_download()<br/>Async Coordinator"]
        DOWNLOAD_SYMBOLS["_download_symbols()<br/>Per-Exchange Handler"]
        DOWNLOAD_SYMBOL["_download_symbol()<br/>Single Symbol Handler"]
        OHLCV_FETCH["_ohlcv()<br/>Fetch OHLCV Data"]
    end
    
    subgraph "Storage Layer"
        PKL_FILES[("Pickle Files<br/>.pkl")]
        DATAFRAME["pandas.DataFrame<br/>OHLCV + Timestamps"]
    end
    
    subgraph "Preprocessing Layer"
        LOAD["pd.read_pickle()"]
        FEATURE_ENG["Feature Engineering<br/>Technical Indicators"]
        PROCESSED_DF["Preprocessed DataFrame<br/>with Features"]
    end
    
    subgraph "Consumption Layer"
        TRADING_ENV["TradingEnv"]
        MULTI_ENV["MultiDatasetTradingEnv"]
    end
    
    BINANCE --> CCXT
    BITFINEX --> CCXT
    HUOBI --> CCXT
    CUSTOM --> CCXT
    
    DOWNLOAD_FUNC --> ASYNC_DOWNLOAD
    LIMIT_RATES --> ASYNC_DOWNLOAD
    ASYNC_DOWNLOAD --> DOWNLOAD_SYMBOLS
    DOWNLOAD_SYMBOLS --> CCXT
    DOWNLOAD_SYMBOLS --> DOWNLOAD_SYMBOL
    DOWNLOAD_SYMBOL --> OHLCV_FETCH
    OHLCV_FETCH --> DATAFRAME
    DATAFRAME --> PKL_FILES
    
    PKL_FILES --> LOAD
    LOAD --> FEATURE_ENG
    FEATURE_ENG --> PROCESSED_DF
    
    PROCESSED_DF --> TRADING_ENV
    PROCESSED_DF --> MULTI_ENV
```

**Data Pipeline Architecture**

Sources: [docs/source/download.rst:1-77](), [src/gym_trading_env/downloader.py:1-106]()

## Downloader Module Structure

The downloader module implements a hierarchical async architecture for efficient parallel data fetching:

```mermaid
graph TB
    subgraph "Public API"
        DOWNLOAD["download()<br/>sync wrapper"]
    end
    
    subgraph "Async Coordination"
        ASYNC_DOWNLOAD["_download()<br/>exchange_names, symbols, timeframe, dir, since, until"]
        DOWNLOAD_SYMBOLS["_download_symbols()<br/>exchange_name, symbols, dir, timeframe"]
    end
    
    subgraph "Data Fetching"
        DOWNLOAD_SYMBOL["_download_symbol()<br/>exchange, symbol, timeframe, since, until, limit, pause_every, pause"]
        OHLCV["_ohlcv()<br/>exchange, symbol, timeframe, limit, step_since, timedelta"]
    end
    
    subgraph "Configuration"
        EXCHANGE_CONFIG["EXCHANGE_LIMIT_RATES<br/>bitfinex2: limit=10000, pause_every=1, pause=3<br/>binance: limit=1000, pause_every=10, pause=1<br/>huobi: limit=1000, pause_every=10, pause=1"]
    end
    
    subgraph "External Dependencies"
        CCXT_LIB["ccxt.async_support"]
        PANDAS["pandas"]
        ASYNCIO["asyncio"]
        NEST_ASYNCIO["nest_asyncio"]
    end
    
    DOWNLOAD --> ASYNCIO
    ASYNCIO --> ASYNC_DOWNLOAD
    ASYNC_DOWNLOAD --> DOWNLOAD_SYMBOLS
    EXCHANGE_CONFIG --> ASYNC_DOWNLOAD
    DOWNLOAD_SYMBOLS --> DOWNLOAD_SYMBOL
    DOWNLOAD_SYMBOL --> OHLCV
    
    OHLCV --> CCXT_LIB
    DOWNLOAD_SYMBOLS --> PANDAS
    ASYNC_DOWNLOAD --> ASYNCIO
    DOWNLOAD --> NEST_ASYNCIO
    
    OHLCV -.->|"pd.DataFrame"| DOWNLOAD_SYMBOL
    DOWNLOAD_SYMBOL -.->|"pd.DataFrame"| DOWNLOAD_SYMBOLS
    DOWNLOAD_SYMBOLS -.->|"saves .pkl"| PKL["Pickle Files"]
```

**Downloader Module Component Hierarchy**

Sources: [src/gym_trading_env/downloader.py:1-106]()

### Core Components

| Component | Type | Responsibility | Location |
|-----------|------|----------------|----------|
| `download()` | Function | Public sync API wrapper, calls `asyncio.run()` | [src/gym_trading_env/downloader.py:87-91]() |
| `_download()` | Async Function | Orchestrates parallel downloads across multiple exchanges | [src/gym_trading_env/downloader.py:72-86]() |
| `_download_symbols()` | Async Function | Downloads all symbols for a single exchange | [src/gym_trading_env/downloader.py:63-70]() |
| `_download_symbol()` | Async Function | Downloads single symbol with pagination and rate limiting | [src/gym_trading_env/downloader.py:40-61]() |
| `_ohlcv()` | Async Function | Fetches single OHLCV batch from exchange API | [src/gym_trading_env/downloader.py:30-38]() |
| `EXCHANGE_LIMIT_RATES` | Dict | Rate limiting configuration for supported exchanges | [src/gym_trading_env/downloader.py:12-28]() |

Sources: [src/gym_trading_env/downloader.py:1-106]()

## Data Acquisition Process

The download process operates in multiple concurrent layers:

```mermaid
sequenceDiagram
    participant User
    participant download
    participant _download
    participant _download_symbols
    participant _download_symbol
    participant _ohlcv
    participant Exchange_API
    participant FileSystem
    
    User->>download: download(exchange_names, symbols, timeframe, dir, since, until)
    download->>_download: asyncio.run(_download(...))
    
    par For each exchange
        _download->>_download_symbols: Create task for exchange
        _download_symbols->>Exchange_API: getattr(ccxt, exchange_name)
        
        loop For each symbol
            _download_symbols->>_download_symbol: await _download_symbol(...)
            
            loop Paginate time range
                _download_symbol->>_ohlcv: Create task for time chunk
                Note over _download_symbol: Batch tasks up to pause_every
            end
            
            par Execute batch
                _ohlcv->>Exchange_API: fetch_ohlcv(symbol, timeframe, limit, since)
                Exchange_API-->>_ohlcv: OHLCV data array
                _ohlcv-->>_download_symbol: DataFrame with timestamp_open, OHLCV, date_open, date_close
            end
            
            _download_symbol->>_download_symbol: await asyncio.sleep(pause)
            _download_symbol->>_download_symbol: Concatenate, filter, deduplicate
            _download_symbol-->>_download_symbols: Final DataFrame
            
            _download_symbols->>FileSystem: df.to_pickle(save_file)
        end
    end
    
    _download-->>download: Complete
    download-->>User: Return
```

**Async Download Sequence**

This architecture enables:
- **Parallelism**: Multiple exchanges downloaded concurrently via `asyncio.gather()`
- **Rate Limiting**: Configurable pause intervals via `EXCHANGE_LIMIT_RATES`
- **Pagination**: Large time ranges split into chunks based on exchange `limit`
- **Robustness**: Automatic deduplication and missing data handling

Sources: [src/gym_trading_env/downloader.py:30-91]()

## Data Storage Format

Downloaded data is saved as pandas DataFrames in pickle format with the following naming convention:

```
{dir}/{exchange_name}-{symbol_no_slash}-{timeframe}.pkl
```

Examples:
- `data/binance-BTCUSDT-1h.pkl`
- `data/bitfinex2-ETHUSDT-30m.pkl`
- `data/huobi-BTCUSDT-5m.pkl`

The DataFrame structure after download contains:

| Column | Type | Description |
|--------|------|-------------|
| `date_open` | DatetimeIndex | Opening timestamp (index) |
| `open` | float | Opening price |
| `high` | float | Highest price in period |
| `low` | float | Lowest price in period |
| `close` | float | Closing price |
| `volume` | float | Trading volume |
| `date_close` | datetime | Closing timestamp |

The data is:
- Sorted by `date_open` (ascending)
- Deduplicated
- Filtered to the requested time range
- Free of NaN values

Sources: [src/gym_trading_env/downloader.py:54-60](), [src/gym_trading_env/downloader.py:32-37](), [docs/source/download.rst:28-39]()

## Rate Limiting Configuration

The `EXCHANGE_LIMIT_RATES` dictionary controls download behavior for each exchange:

```python
EXCHANGE_LIMIT_RATES = {
    "bitfinex2": {
        "limit": 10_000,      # Candlesticks per request
        "pause_every": 1,     # Pause after N requests
        "pause": 3            # Pause duration in seconds
    },
    "binance": {
        "limit": 1_000,
        "pause_every": 10,
        "pause": 1
    },
    "huobi": {
        "limit": 1_000,
        "pause_every": 10,
        "pause": 1
    }
}
```

These parameters must be tuned according to each exchange's API policies to avoid rate limiting or bans. New exchanges can be added by extending this dictionary with appropriate values.

Sources: [src/gym_trading_env/downloader.py:12-28](), [docs/source/download.rst:47-63]()

## Data Loading and Preprocessing

Once downloaded, data must be loaded and preprocessed before use in trading environments:

```mermaid
flowchart LR
    subgraph "Loading"
        PKL["Pickle File<br/>exchange-SYMBOL-timeframe.pkl"]
        READ["pd.read_pickle()"]
        RAW_DF["Raw DataFrame<br/>OHLCV + dates"]
    end
    
    subgraph "Feature Engineering"
        TECH_IND["Technical Indicators<br/>SMA, RSI, MACD, etc"]
        CUSTOM_FEAT["Custom Features<br/>Domain-specific"]
        PROCESSED["Processed DataFrame<br/>OHLCV + features"]
    end
    
    subgraph "Environment Input"
        ENV_DF["Environment df<br/>parameter"]
        OBSERVATION["Observation Space<br/>selected features"]
    end
    
    PKL --> READ
    READ --> RAW_DF
    RAW_DF --> TECH_IND
    RAW_DF --> CUSTOM_FEAT
    TECH_IND --> PROCESSED
    CUSTOM_FEAT --> PROCESSED
    PROCESSED --> ENV_DF
    ENV_DF --> OBSERVATION
```

**Data Transformation Pipeline**

The raw OHLCV data typically requires feature engineering to create informative observations for RL agents. This preprocessing step is performed by the user before passing data to the environment.

For detailed guidance on creating features, see [4.3](#4.3).
For DataFrame format requirements, see [4.2](#4.2).

Sources: [docs/source/download.rst:39]()

## Platform Compatibility

The downloader handles platform-specific event loop configurations:

| Platform | Configuration | Purpose |
|----------|---------------|---------|
| All | `nest_asyncio.apply()` | Enable nested event loops for Jupyter notebooks |
| Windows | `asyncio.WindowsSelectorEventLoopPolicy()` | Compatibility with Windows async implementation |

Sources: [src/gym_trading_env/downloader.py:6-10]()

## Integration with Multi-Dataset Training

The data management system integrates with the multi-dataset training feature to prevent overfitting:

```mermaid
flowchart TB
    subgraph "Downloaded Data"
        BIN_BTC["binance-BTCUSDT-1h.pkl"]
        BIT_BTC["bitfinex2-BTCUSDT-1h.pkl"]
        HUO_BTC["huobi-BTCUSDT-1h.pkl"]
        BIN_ETH["binance-ETHUSDT-1h.pkl"]
        BIT_ETH["bitfinex2-ETHUSDT-1h.pkl"]
        HUO_ETH["huobi-ETHUSDT-1h.pkl"]
    end
    
    subgraph "Preprocessing"
        PREPROCESS_BIN["Feature Engineering<br/>Binance Data"]
        PREPROCESS_BIT["Feature Engineering<br/>Bitfinex Data"]
        PREPROCESS_HUO["Feature Engineering<br/>Huobi Data"]
    end
    
    subgraph "Environment"
        MULTI_ENV["MultiDatasetTradingEnv<br/>dataset_list parameter"]
        ROTATION["Random Dataset Selection<br/>per episode"]
    end
    
    BIN_BTC --> PREPROCESS_BIN
    BIN_ETH --> PREPROCESS_BIN
    BIT_BTC --> PREPROCESS_BIT
    BIT_ETH --> PREPROCESS_BIT
    HUO_BTC --> PREPROCESS_HUO
    HUO_ETH --> PREPROCESS_HUO
    
    PREPROCESS_BIN --> MULTI_ENV
    PREPROCESS_BIT --> MULTI_ENV
    PREPROCESS_HUO --> MULTI_ENV
    
    MULTI_ENV --> ROTATION
```

**Multi-Dataset Data Flow**

By downloading data from multiple exchanges or symbols, users can create diverse training datasets. The `MultiDatasetTradingEnv` then randomly selects from these datasets each episode to improve generalization.

For details on multi-dataset training, see [3.2](#3.2) and [6.1](#6.1).

Sources: [docs/source/download.rst:12-27]()

## Key Design Decisions

The data management system reflects several architectural choices:

1. **Pickle Format**: Fast serialization/deserialization compared to CSV, preserves pandas data types
2. **Async Architecture**: Concurrent downloads drastically reduce acquisition time for multiple datasets
3. **Local Storage**: Data persisted locally rather than fetched on-demand for reproducibility and speed
4. **Decoupled Preprocessing**: Feature engineering separated from download to allow experimentation
5. **Rate Limiting**: Built-in respect for API limits prevents bans and ensures long-term usability

These decisions prioritize performance (async downloads, pickle storage), flexibility (decoupled preprocessing), and reliability (rate limiting, local caching).

Sources: [src/gym_trading_env/downloader.py:1-106](), [docs/source/download.rst:1-77]()

---

# Page: Downloading Market Data

# Downloading Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/download.rst](docs/source/download.rst)
- [src/gym_trading_env/downloader.py](src/gym_trading_env/downloader.py)

</details>



## Purpose and Scope

This page documents the market data download functionality provided by the `gym_trading_env.downloader` module. The system enables efficient acquisition of OHLCV (Open, High, Low, Close, Volume) cryptocurrency market data from multiple exchanges using the ccxt library with asynchronous I/O for high performance.

For information about data format requirements and preprocessing, see [Data Format and Requirements](#4.2). For feature engineering on downloaded data, see [Feature Engineering](#4.3).

**Sources:** [docs/source/download.rst:1-77](), [src/gym_trading_env/downloader.py:1-106]()

---

## System Overview

The downloader module provides a single public function `download()` that orchestrates asynchronous data retrieval from cryptocurrency exchanges. The implementation uses `ccxt.async_support` with asyncio to parallelize requests across multiple exchanges and symbols, dramatically reducing download time compared to sequential fetching.

### Architecture Components

```mermaid
graph TB
    User["User Code"] -->|"calls"| download["download()<br/>(public API)"]
    download -->|"calls asyncio.run()"| _download["_download()<br/>(async orchestrator)"]
    
    _download -->|"for each exchange"| _download_symbols["_download_symbols()<br/>(exchange handler)"]
    _download_symbols -->|"creates ccxt exchange"| exchange_obj["ccxt.<exchange_name><br/>(e.g., ccxt.binance)"]
    
    _download_symbols -->|"for each symbol"| _download_symbol["_download_symbol()<br/>(symbol downloader)"]
    _download_symbol -->|"creates tasks"| _ohlcv["_ohlcv()<br/>(fetch single batch)"]
    
    _ohlcv -->|"fetch_ohlcv()"| exchange_api["Exchange REST API<br/>(Binance, Bitfinex, Huobi)"]
    
    config["EXCHANGE_LIMIT_RATES<br/>(dict config)"] -->|"provides rate limits"| _download_symbols
    
    _download_symbol -->|"pd.concat()"| dataframe["pd.DataFrame<br/>(OHLCV data)"]
    dataframe -->|"df.to_pickle()"| pkl_file["*.pkl file<br/>(e.g., binance-BTCUSDT-1h.pkl)"]
    
    nest_asyncio["nest_asyncio.apply()"] -.->|"enables nested loops"| download
```

**Sources:** [src/gym_trading_env/downloader.py:1-92]()

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph "Input Parameters"
        exchange_names["exchange_names<br/>(list of str)"]
        symbols["symbols<br/>(list of str)"]
        timeframe["timeframe<br/>(e.g., '1h', '5m')"]
        since["since<br/>(datetime)"]
        until["until<br/>(datetime)"]
        dir["dir<br/>(output directory)"]
    end
    
    subgraph "Rate Limit Configuration"
        EXCHANGE_LIMIT_RATES["EXCHANGE_LIMIT_RATES<br/>{exchange: {limit, pause_every, pause}}"]
    end
    
    subgraph "Async Processing"
        tasks["asyncio.gather()<br/>(parallel tasks)"]
        batch_requests["Batched API Requests<br/>(limit * timedelta chunks)"]
        pause_logic["Pause Logic<br/>(every N requests)"]
    end
    
    subgraph "Data Processing"
        raw_results["Raw OHLCV Lists<br/>(from API)"]
        dataframes["Individual DataFrames<br/>(per request)"]
        concat["pd.concat()<br/>(merge all batches)"]
        clean["Clean & Deduplicate<br/>(dropna, drop_duplicates)"]
    end
    
    subgraph "Output"
        pkl["Pickle Files<br/>(dir/exchange-SYMBOL-timeframe.pkl)"]
    end
    
    exchange_names --> tasks
    symbols --> tasks
    timeframe --> batch_requests
    since --> batch_requests
    until --> batch_requests
    EXCHANGE_LIMIT_RATES --> pause_logic
    
    tasks --> batch_requests
    batch_requests --> pause_logic
    pause_logic --> raw_results
    raw_results --> dataframes
    dataframes --> concat
    concat --> clean
    clean --> pkl
    dir --> pkl
```

**Sources:** [src/gym_trading_env/downloader.py:30-92]()

---

## The `download()` Function

The primary interface for downloading market data is the `download()` function, which provides a synchronous wrapper around the asynchronous implementation.

### Function Signature

```python
download(
    exchange_names: list[str],
    symbols: list[str],
    timeframe: str,
    dir: str,
    since: datetime.datetime,
    until: datetime.datetime = datetime.datetime.now()
)
```

**Sources:** [src/gym_trading_env/downloader.py:87-91](), [docs/source/download.rst:19-26]()

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `exchange_names` | `list[str]` | List of exchange identifiers (e.g., `["binance", "bitfinex2", "huobi"]`) |
| `symbols` | `list[str]` | List of trading pairs in ccxt format (e.g., `["BTC/USDT", "ETH/USDT"]`) |
| `timeframe` | `str` | Candlestick timeframe (e.g., `"1h"`, `"5m"`, `"1d"`) |
| `dir` | `str` | Output directory path for pickle files |
| `since` | `datetime.datetime` | Start date for data retrieval |
| `until` | `datetime.datetime` | End date for data retrieval (defaults to current time) |

**Sources:** [src/gym_trading_env/downloader.py:72-86](), [docs/source/download.rst:19-26]()

### Example Usage

```python
from gym_trading_env.downloader import download
import datetime

download(
    exchange_names=["binance", "bitfinex2", "huobi"],
    symbols=["BTC/USDT", "ETH/USDT"],
    timeframe="1h",
    dir="data",
    since=datetime.datetime(year=2019, month=1, day=1),
    until=datetime.datetime(year=2023, month=1, day=1),
)
```

**Output:**
```
BTC/USDT downloaded from binance and stored at data/binance-BTCUSDT-1h.pkl
BTC/USDT downloaded from huobi and stored at data/huobi-BTCUSDT-1h.pkl
ETH/USDT downloaded from binance and stored at data/binance-ETHUSDT-1h.pkl
ETH/USDT downloaded from huobi and stored at data/huobi-ETHUSDT-1h.pkl
BTC/USDT downloaded from bitfinex2 and stored at data/bitfinex2-BTCUSDT-1h.pkl
ETH/USDT downloaded from bitfinex2 and stored at data/bitfinex2-ETHUSDT-1h.pkl
```

**Sources:** [docs/source/download.rst:14-38]()

---

## Exchange Rate Limiting Configuration

The `EXCHANGE_LIMIT_RATES` dictionary defines rate limiting parameters for each supported exchange to comply with API usage policies and avoid being banned.

### Default Configuration

```mermaid
graph TB
    EXCHANGE_LIMIT_RATES["EXCHANGE_LIMIT_RATES<br/>(module-level dict)"]
    
    EXCHANGE_LIMIT_RATES --> bitfinex2["bitfinex2:<br/>limit=10,000<br/>pause_every=1<br/>pause=3s"]
    EXCHANGE_LIMIT_RATES --> binance["binance:<br/>limit=1,000<br/>pause_every=10<br/>pause=1s"]
    EXCHANGE_LIMIT_RATES --> huobi["huobi:<br/>limit=1,000<br/>pause_every=10<br/>pause=1s"]
    
    bitfinex2 -->|"10,000 candles per request"| batch1["Batch Size"]
    binance -->|"1,000 candles per request"| batch2["Batch Size"]
    huobi -->|"1,000 candles per request"| batch3["Batch Size"]
    
    bitfinex2 -->|"pause after 1 request"| rate1["Rate Control"]
    binance -->|"pause after 10 requests"| rate2["Rate Control"]
    huobi -->|"pause after 10 requests"| rate3["Rate Control"]
```

**Sources:** [src/gym_trading_env/downloader.py:12-28]()

### Configuration Structure

Each exchange entry in `EXCHANGE_LIMIT_RATES` contains three parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `limit` | `int` | Number of candlesticks retrieved per API request |
| `pause_every` | `int` | Number of requests before pausing |
| `pause` | `int` | Duration of pause in seconds |

**Sources:** [src/gym_trading_env/downloader.py:12-28](), [docs/source/download.rst:59-63]()

### Default Values

```python
EXCHANGE_LIMIT_RATES = {
    "bitfinex2": {
        "limit": 10_000,
        "pause_every": 1,
        "pause": 3,  # seconds
    },
    "binance": {
        "limit": 1_000,
        "pause_every": 10,
        "pause": 1,  # seconds
    },
    "huobi": {
        "limit": 1_000,
        "pause_every": 10,
        "pause": 1,  # seconds
    }
}
```

**Sources:** [src/gym_trading_env/downloader.py:12-28]()

---

## Adding Custom Exchanges

The system supports any exchange available in the ccxt library (130+ exchanges). To add a new exchange, you must configure its rate limiting parameters in `EXCHANGE_LIMIT_RATES` before calling `download()`.

### Process for Adding Exchanges

```mermaid
flowchart TD
    Start["Need to add<br/>new exchange"] --> Step1["Find exchange ID<br/>from ccxt documentation"]
    Step1 --> Step2["Check exchange API docs<br/>for rate limits"]
    Step2 --> Step3["Update EXCHANGE_LIMIT_RATES<br/>with new entry"]
    Step3 --> Step4["Call download()<br/>with new exchange_name"]
    
    Step2 -.->|"API Policy"| Considerations["Consider:<br/>- requests per second<br/>- data points per request<br/>- burst limits<br/>- ban policies"]
    
    Step3 -->|"Example"| Config["EXCHANGE_LIMIT_RATES['bybit'] = {<br/>'limit': 200,<br/>'pause_every': 120,<br/>'pause': 2<br/>}"]
```

**Sources:** [docs/source/download.rst:41-71]()

### Example: Adding Bybit Exchange

```python
from gym_trading_env.downloader import download, EXCHANGE_LIMIT_RATES
import datetime

# Add Bybit configuration
EXCHANGE_LIMIT_RATES["bybit"] = {
    "limit": 200,       # 200 candles per request
    "pause_every": 120, # pause after 120 requests
    "pause": 2,         # pause for 2 seconds
}

# Now use Bybit in download
download(
    exchange_names=["binance", "bitfinex2", "huobi", "bybit"],
    symbols=["BTC/USDT", "ETH/USDT"],
    timeframe="1h",
    dir="data",
    since=datetime.datetime(year=2023, month=1, day=1),
)
```

**Sources:** [docs/source/download.rst:52-71]()

### Finding Exchange Information

1. **Exchange ID**: Available in the [ccxt certified exchanges list](https://github.com/ccxt/ccxt/tree/master/python#certified-cryptocurrency-exchanges)
2. **API Rate Limits**: Documented in each exchange's API documentation
3. **Rate Limit Parameters**: Configure conservatively to avoid bans

**Sources:** [docs/source/download.rst:47-50]()

---

## Technical Implementation Details

### Asynchronous Architecture

The implementation uses a four-layer async architecture for parallel data fetching:

```mermaid
flowchart TB
    subgraph "Layer 1: Synchronous Entry Point"
        download_func["download(*args, **kwargs)<br/>[downloader.py:87-91]"]
    end
    
    subgraph "Layer 2: Async Orchestrator"
        _download["_download(exchange_names, symbols, ...)<br/>[downloader.py:72-86]"]
    end
    
    subgraph "Layer 3: Exchange-Level Parallelization"
        _download_symbols_1["_download_symbols(binance, ...)<br/>[downloader.py:63-70]"]
        _download_symbols_2["_download_symbols(bitfinex2, ...)<br/>[downloader.py:63-70]"]
        _download_symbols_3["_download_symbols(huobi, ...)<br/>[downloader.py:63-70]"]
    end
    
    subgraph "Layer 4: Symbol-Level Sequential"
        _download_symbol["_download_symbol(exchange, symbol, ...)<br/>[downloader.py:40-61]"]
    end
    
    subgraph "Layer 5: Batch-Level Parallelization"
        _ohlcv_1["_ohlcv(batch_1)<br/>[downloader.py:30-38]"]
        _ohlcv_2["_ohlcv(batch_2)<br/>[downloader.py:30-38]"]
        _ohlcv_3["_ohlcv(batch_n)<br/>[downloader.py:30-38]"]
    end
    
    download_func -->|"asyncio.run()"| _download
    _download -->|"asyncio.gather()"| _download_symbols_1
    _download -->|"asyncio.gather()"| _download_symbols_2
    _download -->|"asyncio.gather()"| _download_symbols_3
    
    _download_symbols_1 -->|"for each symbol"| _download_symbol
    _download_symbol -->|"asyncio.create_task()"| _ohlcv_1
    _download_symbol -->|"asyncio.create_task()"| _ohlcv_2
    _download_symbol -->|"asyncio.create_task()"| _ohlcv_3
    
    _ohlcv_1 -->|"await"| gather["asyncio.gather(*tasks)"]
    _ohlcv_2 -->|"await"| gather
    _ohlcv_3 -->|"await"| gather
```

**Sources:** [src/gym_trading_env/downloader.py:30-92]()

### Key Implementation Functions

#### `_ohlcv()` - Single Batch Fetcher

Fetches a single batch of OHLCV data from an exchange. This is the lowest-level async function that directly calls the exchange API.

**Location:** [src/gym_trading_env/downloader.py:30-38]()

**Responsibilities:**
- Calls `exchange.fetch_ohlcv()` with specified parameters
- Converts raw list data to DataFrame
- Adds `date_open` and `date_close` columns from timestamps
- Returns processed DataFrame

**Sources:** [src/gym_trading_env/downloader.py:30-38]()

#### `_download_symbol()` - Symbol Downloader

Downloads complete historical data for a single symbol by batching requests and managing rate limits.

**Location:** [src/gym_trading_env/downloader.py:40-61]()

**Key Logic:**
- Calculates time range chunks based on `limit` and `timeframe`
- Creates async tasks for each batch
- Implements pause logic: gathers `pause_every` tasks, then sleeps for `pause` seconds
- Concatenates all batch results into single DataFrame
- Cleans data: filters date range, removes duplicates, drops NaN values

**Sources:** [src/gym_trading_env/downloader.py:40-61]()

#### `_download_symbols()` - Exchange Handler

Handles downloading multiple symbols from a single exchange sequentially.

**Location:** [src/gym_trading_env/downloader.py:63-70]()

**Process:**
- Creates ccxt exchange object with `enableRateLimit: True`
- Iterates through symbols sequentially
- Saves each symbol's data to pickle file: `{dir}/{exchange_name}-{SYMBOL}-{timeframe}.pkl`
- Closes exchange connection after completion

**Sources:** [src/gym_trading_env/downloader.py:63-70]()

#### `_download()` - Async Orchestrator

Top-level async function that parallelizes across exchanges.

**Location:** [src/gym_trading_env/downloader.py:72-86]()

**Architecture:**
- Extracts rate limit config from `EXCHANGE_LIMIT_RATES`
- Creates tasks for each exchange (parallel execution)
- Uses `asyncio.gather()` to wait for all exchanges to complete

**Sources:** [src/gym_trading_env/downloader.py:72-86]()

### Cross-Platform Compatibility

The module includes platform-specific configurations for asyncio:

```python
import nest_asyncio
nest_asyncio.apply()  # Enables nested event loops for Jupyter

import sys
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
```

**Sources:** [src/gym_trading_env/downloader.py:6-10]()

| Platform | Configuration | Purpose |
|----------|--------------|---------|
| All | `nest_asyncio.apply()` | Allows `asyncio.run()` in Jupyter notebooks which already have a running event loop |
| Windows | `WindowsSelectorEventLoopPolicy` | Uses selector event loop instead of default proactor for better compatibility |

**Sources:** [src/gym_trading_env/downloader.py:6-10]()

---

## Output Format

### File Naming Convention

Downloaded data is saved with a structured filename format:

```
{directory}/{exchange_name}-{SYMBOL}{timeframe}.pkl
```

**Examples:**
- `data/binance-BTCUSDT-1h.pkl`
- `data/bitfinex2-ETHUSDT-5m.pkl`
- `data/huobi-BTCUSDT-1d.pkl`

**Note:** The symbol separator `/` is removed in the filename (e.g., `BTC/USDT` becomes `BTCUSDT`).

**Sources:** [src/gym_trading_env/downloader.py:67](), [docs/source/download.rst:32-37]()

### DataFrame Structure

Each pickle file contains a pandas DataFrame with the following structure:

| Column | Data Type | Description |
|--------|-----------|-------------|
| `date_open` | `datetime64` (index) | Opening timestamp of the candlestick |
| `open` | `float64` | Opening price |
| `high` | `float64` | Highest price during period |
| `low` | `float64` | Lowest price during period |
| `close` | `float64` | Closing price |
| `volume` | `float64` | Trading volume |
| `date_close` | `datetime64` | Closing timestamp of the candlestick |

**Sources:** [src/gym_trading_env/downloader.py:32-36](), [src/gym_trading_env/downloader.py:54-60]()

### Data Processing

The downloaded data undergoes several cleaning operations:

```mermaid
flowchart LR
    raw["Raw API Response<br/>(list of lists)"] --> convert["Convert to DataFrame<br/>with named columns"]
    convert --> numeric["Convert price/volume<br/>to numeric types"]
    numeric --> timestamps["Add date_open<br/>and date_close"]
    timestamps --> concat["Concatenate<br/>all batches"]
    concat --> filter["Filter by date range<br/>(since < timestamp < until)"]
    filter --> clean1["dropna()<br/>(remove missing values)"]
    clean1 --> clean2["drop_duplicates()<br/>(remove duplicates)"]
    clean2 --> clean3["sort_index()<br/>(chronological order)"]
    clean3 --> final["Final DataFrame"]
```

**Sources:** [src/gym_trading_env/downloader.py:30-61]()

### Loading Downloaded Data

To use the downloaded data in your code:

```python
import pandas as pd

df = pd.read_pickle('data/binance-BTCUSDT-1h.pkl')
```

**Sources:** [docs/source/download.rst:39]()

---

## Rate Limiting Strategy

The rate limiting system implements a batch-and-pause strategy to respect exchange API limits while maximizing throughput.

### Rate Limiting Flow

```mermaid
flowchart TD
    Start["Start downloading<br/>symbol"] --> CalcBatches["Calculate total batches<br/>(time_range / (limit * timeframe))"]
    CalcBatches --> InitTasks["Initialize empty<br/>task list"]
    
    InitTasks --> Loop{"More batches<br/>to fetch?"}
    Loop -->|"Yes"| CreateTask["Create async task<br/>for next batch"]
    CreateTask --> AddTask["Add task to list"]
    AddTask --> CheckLimit{"len(tasks) >= pause_every?"}
    
    CheckLimit -->|"Yes"| Gather["await asyncio.gather(*tasks)"]
    Gather --> Sleep["await asyncio.sleep(pause)"]
    Sleep --> ClearTasks["Clear task list"]
    ClearTasks --> Loop
    
    CheckLimit -->|"No"| Loop
    
    Loop -->|"No"| FinalCheck{"Any remaining<br/>tasks?"}
    FinalCheck -->|"Yes"| FinalGather["await asyncio.gather(*tasks)"]
    FinalCheck -->|"No"| Done["Complete"]
    FinalGather --> Done
```

**Sources:** [src/gym_trading_env/downloader.py:44-53]()

### Rate Control Parameters

The interplay between `limit`, `pause_every`, and `pause` determines download efficiency:

| Exchange | Candles/Request | Requests/Pause | Pause Duration | Effective Rate |
|----------|----------------|----------------|----------------|----------------|
| Bitfinex2 | 10,000 | 1 | 3s | ~3,333 candles/sec |
| Binance | 1,000 | 10 | 1s | ~909 candles/sec |
| Huobi | 1,000 | 10 | 1s | ~909 candles/sec |

**Formula:** `Effective Rate = (limit * pause_every) / ((pause_every * request_time) + pause)`

**Sources:** [src/gym_trading_env/downloader.py:12-28](), [src/gym_trading_env/downloader.py:44-51]()

---

## Error Handling and Considerations

### API Compatibility

The downloader uses ccxt's `fetch_ohlcv()` method, which requires exchange support for this functionality. Not all ccxt exchanges support historical OHLCV data retrieval.

**Considerations:**
- Verify exchange supports `fetch_ohlcv()` in ccxt documentation
- Some exchanges may have restricted historical data availability
- API keys may be required for certain exchanges (configure via ccxt exchange object)

**Sources:** [src/gym_trading_env/downloader.py:31](), [src/gym_trading_env/downloader.py:64]()

### Data Quality

The cleaning process handles common data quality issues:

| Operation | Purpose | Location |
|-----------|---------|----------|
| `dropna()` | Remove incomplete candles | [src/gym_trading_env/downloader.py:59]() |
| `drop_duplicates()` | Remove duplicate timestamps | [src/gym_trading_env/downloader.py:60]() |
| `sort_index()` | Ensure chronological order | [src/gym_trading_env/downloader.py:58]() |
| Date filtering | Remove out-of-range data | [src/gym_trading_env/downloader.py:55]() |

**Sources:** [src/gym_trading_env/downloader.py:54-60]()

### Best Practices

1. **Conservative Rate Limits**: Start with lower request rates than API maximum to avoid temporary bans
2. **Monitor Output**: Check console output for successful downloads and file paths
3. **Verify Data**: Load and inspect pickle files to ensure data quality before training
4. **Incremental Downloads**: For large date ranges, consider downloading in chunks
5. **API Keys**: Some exchanges provide higher rate limits for authenticated requests

**Sources:** [docs/source/download.rst:47-50]()

---

# Page: Data Format and Requirements

# Data Format and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)

</details>



## Purpose and Scope

This page specifies the exact DataFrame structure required by Gym-Trading-Env environments. The trading environment expects market data in a specific pandas DataFrame format with mandatory and optional columns, proper indexing, and quality constraints. Understanding these requirements is essential before creating an environment.

For information about acquiring market data, see [Downloading Market Data](#4.1). For guidance on creating features from raw data, see [Feature Engineering](#4.3). For details on how features are used during training, see [Dynamic and Static Features](#8.3).

---

## Overview: DataFrame Requirements

The trading environment consumes a pandas DataFrame that represents time-series market data. The DataFrame must satisfy specific structural, content, and quality requirements to function correctly.

```mermaid
graph TB
    subgraph "DataFrame Requirements"
        INDEX["DatetimeIndex<br/>(ascending order)"]
        REQUIRED["Required Columns"]
        OPTIONAL["Optional Columns"]
        FEATURES["Feature Columns"]
        QUALITY["Data Quality"]
    end
    
    subgraph "TradingEnv"
        VALIDATION["DataFrame Validation"]
        PRICE_CALC["Price Calculations<br/>Portfolio.get_portfolio_value()"]
        OBSERVATION["Observation Generation"]
        RENDERING["Render System"]
    end
    
    INDEX --> VALIDATION
    REQUIRED --> VALIDATION
    OPTIONAL --> VALIDATION
    FEATURES --> VALIDATION
    QUALITY --> VALIDATION
    
    VALIDATION -->|"valid df"| PRICE_CALC
    VALIDATION -->|"valid df"| OBSERVATION
    VALIDATION -->|"valid df"| RENDERING
    
    REQUIRED -->|"close"| PRICE_CALC
    OPTIONAL -->|"open, high, low"| RENDERING
    FEATURES -->|"feature_*"| OBSERVATION
```

**Diagram 1: DataFrame Validation Flow** - Shows how different DataFrame components are validated and consumed by the TradingEnv system.

Sources: [docs/source/environment_desc.rst:25](), [docs/source/rl_tutorial.rst:52]()

---

## Required Components

### DatetimeIndex (Mandatory)

The DataFrame **must** use a `pandas.DatetimeIndex` as its index. This index represents the timestamps of market observations.

**Requirements:**
- **Type**: `pandas.DatetimeIndex`
- **Ordering**: Must be sorted in ascending chronological order
- **Uniqueness**: No duplicate timestamps
- **No gaps**: While gaps in time are allowed, each index value must be unique

```mermaid
graph LR
    DF["DataFrame"]
    IDX["df.index"]
    CHECK1{"isinstance(index,<br/>DatetimeIndex)?"}
    CHECK2{"is_monotonic_<br/>increasing?"}
    CHECK3{"has_duplicates?"}
    VALID["Valid Index"]
    ERROR["ValidationError"]
    
    DF --> IDX
    IDX --> CHECK1
    CHECK1 -->|"No"| ERROR
    CHECK1 -->|"Yes"| CHECK2
    CHECK2 -->|"No"| ERROR
    CHECK2 -->|"Yes"| CHECK3
    CHECK3 -->|"Yes"| ERROR
    CHECK3 -->|"No"| VALID
```

**Diagram 2: DatetimeIndex Validation Logic** - The index must pass all three checks.

**Example:**

```python
import pandas as pd
import numpy as np

# CORRECT: DatetimeIndex, ascending order
dates = pd.date_range('2020-01-01', periods=100, freq='1H')
df = pd.DataFrame({'close': np.random.rand(100)}, index=dates)

# INCORRECT: String index
df_wrong = pd.DataFrame({'close': np.random.rand(100)}, 
                        index=['2020-01-01'] * 100)

# INCORRECT: Unordered DatetimeIndex
df_unordered = df.sample(frac=1.0)  # Shuffled

# Fix unordered data
df_unordered.sort_index(inplace=True)  # Now correct
```

Sources: [docs/source/rl_tutorial.rst:52](), [docs/source/rl_tutorial.rst:60]()

---

### Close Price Column (Mandatory)

The DataFrame **must** contain a column named `close` that represents the closing price at each timestamp.

**Requirements:**
- **Column name**: Exactly `"close"` (case-sensitive)
- **Data type**: Numeric (float64 recommended)
- **Values**: Must be positive, non-zero, no NaN values
- **Usage**: Used for all portfolio valuation calculations

```mermaid
graph TB
    CLOSE["close column"]
    
    subgraph "TradingEnv Usage"
        PORTFOLIO["Portfolio.get_portfolio_value()"]
        REWARD["Reward Calculation"]
        POSITION["Position Changes"]
        FEATURES["Price-based Features"]
    end
    
    CLOSE -->|"current price"| PORTFOLIO
    PORTFOLIO --> REWARD
    PORTFOLIO --> POSITION
    CLOSE -->|"pct_change()"| FEATURES
```

**Diagram 3: Close Price Column Usage** - The `close` column is central to all environment calculations.

**Example:**

```python
# CORRECT: Contains close column
df = pd.DataFrame({
    'close': [100.0, 101.5, 99.8, 102.3],
    'volume': [1000, 1200, 900, 1100]
}, index=pd.date_range('2020-01-01', periods=4, freq='1D'))

# INCORRECT: Missing close column
df_wrong = pd.DataFrame({
    'price': [100.0, 101.5, 99.8, 102.3]  # Wrong column name
}, index=pd.date_range('2020-01-01', periods=4, freq='1D'))

# INCORRECT: Contains NaN values
df_nan = pd.DataFrame({
    'close': [100.0, np.nan, 99.8, 102.3]  # NaN not allowed
}, index=pd.date_range('2020-01-01', periods=4, freq='1D'))
```

Sources: [docs/source/environment_desc.rst:25](), [docs/source/rl_tutorial.rst:52]()

---

## Optional Columns for Rendering

### OHLCV Columns (Optional)

To enable visual rendering of trading episodes, the DataFrame should include standard OHLCV (Open, High, Low, Close, Volume) columns.

| Column Name | Required For | Data Type | Constraints |
|-------------|--------------|-----------|-------------|
| `open` | Rendering | float64 | Positive, no NaN |
| `high` | Rendering | float64 | ≥ max(open, close, low) |
| `low` | Rendering | float64 | ≤ min(open, close, high) |
| `close` | Environment + Rendering | float64 | Positive, no NaN |
| `volume` or `Volume USD` | Rendering (optional) | float64 | Non-negative |

**Rendering Behavior:**
- Without OHLCV columns: Rendering will fail or produce incomplete visualizations
- With OHLCV columns: Renderer generates candlestick charts with full market context

```mermaid
graph TB
    subgraph "DataFrame Columns"
        OPEN["open"]
        HIGH["high"]
        LOW["low"]
        CLOSE["close"]
        VOLUME["volume"]
    end
    
    subgraph "Renderer System"
        CHECK{"All OHLCV<br/>present?"}
        CANDLESTICK["Candlestick Chart"]
        LIMITED["Limited Rendering"]
    end
    
    OPEN --> CHECK
    HIGH --> CHECK
    LOW --> CHECK
    CLOSE --> CHECK
    VOLUME --> CHECK
    
    CHECK -->|"Yes"| CANDLESTICK
    CHECK -->|"No"| LIMITED
```

**Diagram 4: Rendering Column Requirements** - Full rendering requires OHLCV columns.

**Example:**

```python
# CORRECT: Full OHLCV for rendering
df_render = pd.DataFrame({
    'open': [100.0, 101.0, 99.5, 102.0],
    'high': [102.0, 103.0, 101.0, 104.0],
    'low': [99.0, 100.0, 98.0, 101.0],
    'close': [101.0, 99.5, 102.0, 103.0],
    'volume': [1000, 1200, 900, 1100]
}, index=pd.date_range('2020-01-01', periods=4, freq='1D'))

# PARTIAL: Only close (environment works, rendering limited)
df_minimal = pd.DataFrame({
    'close': [100.0, 101.5, 99.8, 102.3]
}, index=pd.date_range('2020-01-01', periods=4, freq='1D'))
```

Sources: [docs/source/environment_desc.rst:25](), [docs/source/rl_tutorial.rst:52]()

---

## Feature Columns

### Feature Naming Convention

The environment identifies observation features using a **keyword-based naming convention**. Any column containing the substring `"feature"` in its name is automatically included in the observation space.

**Requirements:**
- **Naming**: Column name must contain `"feature"` (case-sensitive)
- **Data type**: Numeric (float32 recommended for observation arrays)
- **Values**: No NaN values; must be finite numbers
- **Count**: Any number of feature columns (determines observation space shape)

```mermaid
graph TB
    DF["DataFrame with columns"]
    
    subgraph "Column Classification"
        SCAN["Scan column names"]
        CHECK{"Contains<br/>'feature'?"}
        FEATURE_COL["Feature Column"]
        OTHER_COL["Non-Feature Column"]
    end
    
    subgraph "Environment Processing"
        OBS_SPACE["Observation Space<br/>Box(-inf, +inf, shape=(n,))"]
        IGNORED["Ignored by Environment"]
    end
    
    DF --> SCAN
    SCAN --> CHECK
    CHECK -->|"Yes"| FEATURE_COL
    CHECK -->|"No"| OTHER_COL
    
    FEATURE_COL --> OBS_SPACE
    OTHER_COL --> IGNORED
```

**Diagram 5: Feature Column Detection** - Columns are classified based on the `"feature"` substring.

**Example:**

```python
# These columns WILL be included in observations:
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"] / df["close"]
df["feature_high"] = df["high"] / df["close"]
df["feature_low"] = df["low"] / df["close"]
df["my_custom_feature_volume"] = df["volume"] / df["volume"].rolling(24).max()

# These columns will NOT be included in observations:
df["price"] = df["close"]  # No 'feature' keyword
df["momentum"] = df["close"].pct_change(5)  # No 'feature' keyword
df["open"] = df["open"]  # OHLCV column, not a feature
```

Sources: [docs/source/rl_tutorial.rst:95](), [docs/source/environment_desc.rst:81-82]()

---

## Data Type Requirements

### Column Data Types

The DataFrame must use appropriate numeric types for all columns used by the environment.

| Column Category | Recommended Type | Acceptable Types | Notes |
|----------------|------------------|------------------|-------|
| Price columns (OHLCV) | `float64` | `float32`, `float64`, `int64` | Will be converted internally |
| Feature columns | `float32` | `float32`, `float64` | Converted to float32 for observations |
| Volume | `float64` or `int64` | Any numeric | Non-negative values |
| Index | `DatetimeIndex` | Only `DatetimeIndex` | No other types accepted |

**Type Conversion:**

The environment performs automatic type conversions during observation generation:

```mermaid
graph LR
    INPUT["DataFrame dtypes"]
    
    subgraph "Type Processing"
        FEATURE["Feature columns"]
        CONVERT["Convert to float32"]
        ARRAY["np.array(dtype=float32)"]
    end
    
    subgraph "Observation Space"
        OBS["observation"]
        SPACE["Box(dtype=np.float32)"]
    end
    
    INPUT --> FEATURE
    FEATURE --> CONVERT
    CONVERT --> ARRAY
    ARRAY --> OBS
    OBS --> SPACE
```

**Diagram 6: Type Conversion Pipeline** - Features are converted to float32 for observations.

**Example:**

```python
# Check and convert data types
df = pd.read_csv("data.csv", parse_dates=["date"], index_col="date")

# Verify types
print(df.dtypes)
# date            datetime64[ns] (index)
# open            float64
# high            float64
# low             float64
# close           float64
# volume          int64

# Features will be converted to float32 automatically
df["feature_pct"] = df["close"].pct_change()  # float64
# Converted to float32 in observation array
```

Sources: [docs/source/environment_desc.rst:93](), [docs/source/environment_desc.rst:102-105]()

---

## Data Quality Requirements

### Data Cleaning Checklist

Before passing a DataFrame to the environment, ensure it meets these quality standards:

```mermaid
graph TB
    RAW["Raw DataFrame"]
    
    subgraph "Quality Checks"
        SORT["Sort by date<br/>df.sort_index()"]
        DROPNA["Remove NaN<br/>df.dropna()"]
        DEDUP["Remove duplicates<br/>df.drop_duplicates()"]
        VALIDATE["Validate constraints"]
    end
    
    CLEAN["Clean DataFrame"]
    
    RAW --> SORT
    SORT --> DROPNA
    DROPNA --> DEDUP
    DEDUP --> VALIDATE
    VALIDATE --> CLEAN
```

**Diagram 7: Data Cleaning Pipeline** - Standard preprocessing steps.

### Required Data Cleaning Steps

**1. Sort by Date (Mandatory)**

```python
df.sort_index(inplace=True)
```

The environment expects chronological order. Unsorted data will cause incorrect episode progression.

**2. Remove NaN Values (Mandatory)**

```python
df.dropna(inplace=True)
```

NaN values in any column will cause runtime errors during calculations.

**3. Remove Duplicates (Recommended)**

```python
df.drop_duplicates(inplace=True)
```

Duplicate timestamps can cause unexpected behavior in episode stepping.

**4. Validate Data Ranges (Recommended)**

```python
# Ensure positive prices
assert (df["close"] > 0).all(), "Close prices must be positive"

# Ensure high/low relationships
if "high" in df.columns and "low" in df.columns:
    assert (df["high"] >= df["low"]).all(), "High must be >= Low"
    assert (df["high"] >= df["close"]).all(), "High must be >= Close"
    assert (df["low"] <= df["close"]).all(), "Low must be <= Close"
```

### Complete Cleaning Example

```python
import pandas as pd

# Load raw data
url = "https://example.com/data.csv"
df = pd.read_csv(url, parse_dates=["date"], index_col="date")

# Apply all cleaning steps
df.sort_index(inplace=True)           # 1. Sort by date
df.dropna(inplace=True)               # 2. Remove NaN
df.drop_duplicates(inplace=True)      # 3. Remove duplicates

# Validate
assert isinstance(df.index, pd.DatetimeIndex), "Index must be DatetimeIndex"
assert df.index.is_monotonic_increasing, "Index must be sorted ascending"
assert "close" in df.columns, "DataFrame must contain 'close' column"
assert (df["close"] > 0).all(), "Close prices must be positive"

# Now ready for environment
import gymnasium as gym
import gym_trading_env

env = gym.make("TradingEnv", df=df, positions=[-1, 0, 1])
```

Sources: [docs/source/rl_tutorial.rst:60-62](), [docs/source/rl_tutorial.rst:117]()

---

## DataFrame Structure Summary

### Minimal Valid DataFrame

The absolute minimum DataFrame structure required:

```python
import pandas as pd
import numpy as np

# Minimal valid DataFrame
df_minimal = pd.DataFrame(
    data={
        'close': [100.0, 101.5, 99.8, 102.3, 103.1]
    },
    index=pd.DatetimeIndex([
        '2020-01-01 00:00:00',
        '2020-01-01 01:00:00',
        '2020-01-01 02:00:00',
        '2020-01-01 03:00:00',
        '2020-01-01 04:00:00'
    ])
)

# Add at least one feature
df_minimal["feature_pct"] = df_minimal["close"].pct_change()
df_minimal.dropna(inplace=True)

# This DataFrame can now be used with TradingEnv
# (but rendering will be limited without OHLCV)
```

### Recommended Complete DataFrame

A complete DataFrame structure for full functionality:

```python
import pandas as pd
import numpy as np

# Complete DataFrame with all recommended columns
df_complete = pd.DataFrame(
    data={
        'open': [100.0, 101.0, 99.5, 102.0, 103.0],
        'high': [102.0, 103.0, 101.0, 104.0, 105.0],
        'low': [99.0, 100.0, 98.0, 101.0, 102.0],
        'close': [101.0, 99.5, 102.0, 103.0, 104.0],
        'volume': [1000, 1200, 900, 1100, 1050]
    },
    index=pd.date_range('2020-01-01', periods=5, freq='1H')
)

# Add features for agent observation
df_complete["feature_close"] = df_complete["close"].pct_change()
df_complete["feature_open"] = df_complete["open"] / df_complete["close"]
df_complete["feature_high"] = df_complete["high"] / df_complete["close"]
df_complete["feature_low"] = df_complete["low"] / df_complete["close"]
df_complete["feature_volume"] = df_complete["volume"] / df_complete["volume"].rolling(3).max()

# Clean
df_complete.dropna(inplace=True)

# This DataFrame supports:
# - Full environment functionality
# - Complete rendering with candlestick charts
# - Rich feature observations for RL agents
```

---

## Column Name to Component Mapping

Understanding which columns are consumed by which environment components helps debug data issues:

```mermaid
graph TB
    subgraph "DataFrame Columns"
        CLOSE["close"]
        OHLC["open, high, low"]
        VOL["volume"]
        FEAT["feature_*"]
        OTHER["other columns"]
    end
    
    subgraph "TradingEnv Components"
        PORTFOLIO["Portfolio<br/>portfolio.py"]
        HISTORY["History<br/>history.py"]
        OBS_GEN["Observation Generator"]
        RENDERER["Renderer<br/>renderer.py"]
    end
    
    CLOSE -->|"price calculations"| PORTFOLIO
    CLOSE -->|"log close price"| HISTORY
    
    OHLC -->|"candlestick data"| RENDERER
    VOL -->|"volume display"| RENDERER
    CLOSE -->|"price line"| RENDERER
    
    FEAT -->|"agent input"| OBS_GEN
    
    OTHER -->|"ignored"| HISTORY
```

**Diagram 8: Column Usage by Component** - Maps DataFrame columns to environment components.

Sources: [docs/source/environment_desc.rst:25](), [docs/source/rl_tutorial.rst:52](), [docs/source/environment_desc.rst:81-82]()

---

## Common Issues and Solutions

### Issue 1: "DataFrame must have a DatetimeIndex"

**Problem:** Index is not a DatetimeIndex

```python
# Wrong
df = pd.DataFrame({'close': [100, 101, 102]}, index=[0, 1, 2])

# Fix
df.index = pd.to_datetime(df.index, unit='D', origin='2020-01-01')
# or
df = pd.read_csv("data.csv", parse_dates=["date"], index_col="date")
```

### Issue 2: "No feature columns found"

**Problem:** No columns contain the substring `"feature"`

```python
# Wrong
df["pct_change"] = df["close"].pct_change()

# Fix
df["feature_pct_change"] = df["close"].pct_change()
```

### Issue 3: "NaN values in observation"

**Problem:** Feature columns contain NaN values

```python
# Check for NaN
print(df.isna().sum())

# Fix
df.dropna(inplace=True)
```

### Issue 4: "Index is not monotonic increasing"

**Problem:** DataFrame is not sorted by date

```python
# Check
print(df.index.is_monotonic_increasing)  # False

# Fix
df.sort_index(inplace=True)
```

### Issue 5: "Cannot render without OHLCV data"

**Problem:** Missing open/high/low columns for rendering

```python
# Partial fix: Use close as fallback
df["open"] = df["close"]
df["high"] = df["close"]
df["low"] = df["close"]

# Better: Download proper OHLCV data
from gym_trading_env.downloader import download
# See page 4.1 for download details
```

Sources: [docs/source/rl_tutorial.rst:60-62](), [docs/source/rl_tutorial.rst:117]()

---

## Validation Checklist

Before creating a TradingEnv, verify your DataFrame meets all requirements:

**Index Requirements:**
- [ ] Index is `pd.DatetimeIndex`
- [ ] Index is sorted in ascending order (`df.index.is_monotonic_increasing`)
- [ ] No duplicate timestamps (`not df.index.has_duplicates`)

**Column Requirements:**
- [ ] Contains `close` column
- [ ] (Optional) Contains `open`, `high`, `low` for rendering
- [ ] At least one column contains `"feature"` in its name

**Data Quality:**
- [ ] No NaN values (`df.isna().sum().sum() == 0`)
- [ ] All price columns are positive and non-zero
- [ ] If present: `high >= max(open, close, low)` and `low <= min(open, close, high)`

**Example validation script:**

```python
def validate_dataframe(df):
    """Validate DataFrame meets TradingEnv requirements."""
    
    # Index checks
    assert isinstance(df.index, pd.DatetimeIndex), "Index must be DatetimeIndex"
    assert df.index.is_monotonic_increasing, "Index must be sorted ascending"
    assert not df.index.has_duplicates, "Index must not have duplicates"
    
    # Column checks
    assert "close" in df.columns, "Must contain 'close' column"
    feature_cols = [col for col in df.columns if 'feature' in col]
    assert len(feature_cols) > 0, "Must have at least one feature column"
    
    # Data quality checks
    assert not df.isna().any().any(), "DataFrame must not contain NaN values"
    assert (df["close"] > 0).all(), "Close prices must be positive"
    
    # OHLC consistency checks (if present)
    if all(col in df.columns for col in ["open", "high", "low"]):
        assert (df["high"] >= df["low"]).all(), "High must be >= Low"
        assert (df["high"] >= df["close"]).all(), "High must be >= Close"
        assert (df["low"] <= df["close"]).all(), "Low must be <= Close"
    
    print(f"✓ DataFrame validation passed")
    print(f"  - Shape: {df.shape}")
    print(f"  - Date range: {df.index.min()} to {df.index.max()}")
    print(f"  - Feature columns: {len(feature_cols)}")
    
    return True

# Usage
validate_dataframe(df)
```

Sources: [docs/source/rl_tutorial.rst:52](), [docs/source/rl_tutorial.rst:60-62]()

---

## Related Pages

- [Downloading Market Data](#4.1) - Acquire properly formatted data using the downloader
- [Feature Engineering](#4.3) - Create feature columns from raw OHLCV data  
- [TradingEnv](#3.1) - How the environment processes the DataFrame
- [Dynamic and Static Features](#8.3) - Understanding feature types in observations
- [Renderer System](#7.1) - How OHLCV columns are used for visualization

---

# Page: Feature Engineering

# Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [examples/example_environnement.py](examples/example_environnement.py)

</details>



## Purpose and Scope

This document explains how to create and manage features for training reinforcement learning agents in Gym-Trading-Env. Features are the inputs (observations) that your RL agent receives at each timestep to make trading decisions. This page covers the feature recognition system, static vs. dynamic features, common patterns, and integration with the environment.

For information about the observation space structure, see [Action and Observation Spaces](#3.3). For custom dynamic features, see [Dynamic and Static Features](#8.3).

## Feature Recognition System

The environment identifies features through a simple naming convention: **any DataFrame column containing the keyword `'feature'` in its name is automatically recognized as a feature**.

```mermaid
flowchart LR
    subgraph "Input DataFrame"
        COL_OPEN["Column: 'open'"]
        COL_CLOSE["Column: 'close'"]
        COL_FEAT_CLOSE["Column: 'feature_close'"]
        COL_FEAT_VOLUME["Column: 'feature_volume'"]
    end
    
    subgraph "TradingEnv Feature Detection"
        SCAN["Scan column names<br/>for 'feature' keyword"]
        FILTER["Extract feature columns"]
    end
    
    subgraph "Observation Space"
        OBS_ARRAY["NumPy array<br/>of features"]
        SPACE["gym.spaces.Box"]
    end
    
    COL_OPEN --> SCAN
    COL_CLOSE --> SCAN
    COL_FEAT_CLOSE --> SCAN
    COL_FEAT_VOLUME --> SCAN
    
    SCAN --> FILTER
    
    COL_FEAT_CLOSE -.->|"Recognized"| FILTER
    COL_FEAT_VOLUME -.->|"Recognized"| FILTER
    COL_OPEN -.->|"Ignored"| FILTER
    COL_CLOSE -.->|"Ignored"| FILTER
    
    FILTER --> OBS_ARRAY
    OBS_ARRAY --> SPACE
```

**Feature Naming Rules**

| Requirement | Example | Status |
|------------|---------|--------|
| Contains 'feature' keyword | `feature_close` | ✅ Valid |
| Position in name doesn't matter | `close_feature_pct` | ✅ Valid |
| Case-sensitive | `FEATURE_close` | ✅ Valid |
| Missing 'feature' keyword | `close_pct_change` | ❌ Ignored |
| Raw market data columns | `open`, `high`, `low`, `close`, `volume` | ❌ Ignored (unless renamed) |

Sources: [docs/source/rl_tutorial.rst:88-119](), [examples/example_environnement.py:16-23]()

## Static Features

Static features are computed **once** before the environment is created, and their values are stored in the DataFrame. These features are calculated during data preprocessing and remain fixed throughout all episodes.

### Characteristics

- Calculated during the data preparation phase
- Stored as columns in the input DataFrame
- No computational overhead during environment execution
- Suitable for time-series transformations and technical indicators

### Common Static Feature Patterns

```mermaid
graph TB
    subgraph "Price-Based Features"
        PRICE_DATA["Raw OHLC Data"]
        PCT_CHANGE["pct_change()"]
        NORMALIZE["Ratio Normalization"]
        
        PRICE_DATA --> PCT_CHANGE
        PRICE_DATA --> NORMALIZE
        
        PCT_CHANGE --> FEAT_CLOSE["feature_close<br/>close.pct_change()"]
        NORMALIZE --> FEAT_OPEN["feature_open<br/>open/close"]
        NORMALIZE --> FEAT_HIGH["feature_high<br/>high/close"]
        NORMALIZE --> FEAT_LOW["feature_low<br/>low/close"]
    end
    
    subgraph "Volume-Based Features"
        VOL_DATA["Raw Volume Data"]
        ROLLING_MAX["rolling().max()"]
        
        VOL_DATA --> ROLLING_MAX
        ROLLING_MAX --> FEAT_VOL["feature_volume<br/>volume/rolling_max"]
    end
    
    subgraph "Technical Indicators"
        TECH_CALC["Technical Analysis<br/>Libraries"]
        TECH_CALC --> FEAT_RSI["feature_rsi"]
        TECH_CALC --> FEAT_MACD["feature_macd"]
        TECH_CALC --> FEAT_BB["feature_bollinger"]
    end
```

### Implementation Example

The following pattern from the examples demonstrates creating static features:

| Feature Name | Calculation | Purpose |
|-------------|-------------|---------|
| `feature_close` | `df["close"].pct_change()` | Price momentum |
| `feature_open` | `df["open"]/df["close"]` | Open-close ratio |
| `feature_high` | `df["high"]/df["close"]` | High-close ratio |
| `feature_low` | `df["low"]/df["close"]` | Low-close ratio |
| `feature_volume` | `df["Volume USD"] / df["Volume USD"].rolling(7*24).max()` | Normalized volume |

**Code Reference**: [examples/example_environnement.py:16-23]()

```python
# Static features are created once on the DataFrame
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"]/df["close"]
df["feature_high"] = df["high"]/df["close"]
df["feature_low"] = df["low"]/df["close"]
df["feature_volume"] = df["Volume USD"] / df["Volume USD"].rolling(7*24).max()
df.dropna(inplace=True)  # Clean NaN values from rolling/pct_change operations
```

### When to Use Static Features

✅ **Use static features for:**
- Price transformations (percentage changes, ratios)
- Technical indicators (RSI, MACD, Bollinger Bands)
- Rolling statistics (moving averages, volatility measures)
- Time-based features that don't depend on portfolio state

❌ **Don't use static features for:**
- Features that depend on current portfolio state (position, valuation)
- Features that change based on agent actions
- Real-time calculations that vary per episode

Sources: [docs/source/rl_tutorial.rst:88-119](), [examples/example_environnement.py:16-23]()

## Dynamic Features

Dynamic features are computed **at each timestep** during environment execution. Unlike static features, they can incorporate real-time state information such as current position, portfolio valuation, and historical actions.

### Default Dynamic Features

The environment automatically adds two dynamic features to every observation:

| Feature Name | Description | Value Range |
|-------------|-------------|-------------|
| `feature_position` | Current portfolio position | [-∞, +∞] |
| `feature_real_position` | Actual position accounting for limit orders | [-∞, +∞] |

These features enable the agent to be aware of its current trading state.

### Characteristics

- Computed at each call to `env.step()`
- Can access the `History` object for portfolio state
- Can incorporate agent actions and portfolio dynamics
- Higher computational overhead than static features

### Dynamic Feature Architecture

```mermaid
flowchart TB
    subgraph "Environment Step Execution"
        STEP["env.step(action)"]
        HISTORY["History Object<br/>portfolio_valuation<br/>position<br/>real_position"]
    end
    
    subgraph "Feature Computation"
        STATIC["Load static features<br/>from DataFrame"]
        DYNAMIC["Compute dynamic features<br/>_get_dynamic_features()"]
        
        DEFAULT_POS["feature_position"]
        DEFAULT_REAL["feature_real_position"]
        CUSTOM["Custom dynamic features<br/>(if defined)"]
    end
    
    subgraph "Observation Array"
        CONCAT["Concatenate all features"]
        OBS["Return observation"]
    end
    
    STEP --> HISTORY
    STEP --> STATIC
    STEP --> DYNAMIC
    
    HISTORY --> DYNAMIC
    
    DYNAMIC --> DEFAULT_POS
    DYNAMIC --> DEFAULT_REAL
    DYNAMIC --> CUSTOM
    
    STATIC --> CONCAT
    DEFAULT_POS --> CONCAT
    DEFAULT_REAL --> CONCAT
    CUSTOM --> CONCAT
    
    CONCAT --> OBS
```

### Creating Custom Dynamic Features

Custom dynamic features require environment customization. See [Dynamic and Static Features](#8.3) for implementation details.

**Note**: The tutorial mentions dynamic features but directs users to customization documentation: [docs/source/rl_tutorial.rst:122-124]()

Sources: [docs/source/rl_tutorial.rst:122-124]()

## Feature Creation Workflow

```mermaid
flowchart TD
    START["Start: Raw Market Data"] --> LOAD["Load DataFrame<br/>pd.read_csv() or<br/>pd.read_pickle()"]
    
    LOAD --> VALIDATE["Validate Data Format<br/>• DatetimeIndex<br/>• Ascending order<br/>• Required columns"]
    
    VALIDATE --> CLEAN1["Initial Cleaning<br/>• sort_index()<br/>• dropna()<br/>• drop_duplicates()"]
    
    CLEAN1 --> ENGINEER["Create Static Features<br/>• Price transformations<br/>• Technical indicators<br/>• Volume features"]
    
    ENGINEER --> CLEAN2["Feature Cleaning<br/>• dropna() again<br/>• Handle NaN from rolling<br/>• Handle inf values"]
    
    CLEAN2 --> VERIFY["Verify Features<br/>• Check column names<br/>• Validate value ranges<br/>• Ensure no NaN/inf"]
    
    VERIFY --> ENV["Create TradingEnv<br/>gym.make('TradingEnv', df=df)"]
    
    ENV --> DYNAMIC["Environment adds<br/>Dynamic Features<br/>automatically"]
    
    DYNAMIC --> READY["Ready for Training"]
```

### Step-by-Step Process

**1. Load and Validate Data**

Required DataFrame structure:
- Index: `DatetimeIndex` (ascending order)
- Minimum column: `close` (required for environment operation)
- Recommended columns: `open`, `high`, `low`, `volume` (required for rendering)

Reference: [docs/source/rl_tutorial.rst:52-62]()

**2. Initial Data Cleaning**

```python
df.sort_index(inplace=True)      # Ensure chronological order
df.dropna(inplace=True)           # Remove missing values
df.drop_duplicates(inplace=True)  # Remove duplicate timestamps
```

**3. Feature Engineering**

Create features following the naming convention:
- Use descriptive names: `feature_close_pct`, `feature_volume_normalized`
- Apply transformations that make sense for RL (normalized, bounded ranges often work better)
- Consider stationarity for price data (use percentage changes or ratios)

**4. Post-Feature Cleaning**

```python
df.dropna(inplace=True)  # Critical: remove NaN from rolling operations
```

This is essential because:
- `pct_change()` creates NaN in the first row
- `rolling()` operations create NaN in the first N rows
- NaN values will cause errors during training

Sources: [docs/source/rl_tutorial.rst:49-119](), [examples/example_environnement.py:10-23]()

## Common Feature Engineering Patterns

### Price-Based Features

| Pattern | Formula | Use Case |
|---------|---------|----------|
| Percentage Change | `close.pct_change()` | Price momentum |
| Log Returns | `np.log(close / close.shift(1))` | Statistical properties |
| Price Ratios | `open / close`, `high / close`, `low / close` | Intrabar patterns |
| Spread | `(high - low) / close` | Volatility proxy |

### Volume Features

| Pattern | Formula | Use Case |
|---------|---------|----------|
| Normalized Volume | `volume / volume.rolling(N).max()` | Relative volume |
| Volume Change | `volume.pct_change()` | Volume momentum |
| Volume MA Ratio | `volume / volume.rolling(N).mean()` | Volume deviation |

### Technical Indicators

Common indicators to implement as static features:
- **Moving Averages**: SMA, EMA (calculate ratios to current price)
- **Momentum**: RSI, MACD, Stochastic
- **Volatility**: Bollinger Bands, ATR
- **Trend**: ADX, Parabolic SAR

**Implementation Tip**: Most technical indicators can be computed using pandas operations or libraries like `ta-lib` or `pandas-ta`. Store results in columns with the `feature_` prefix.

### Time-Based Features

While not explicitly shown in examples, these patterns are common:
- Hour of day: `df.index.hour / 24` (normalized)
- Day of week: `df.index.dayofweek / 7` (normalized)
- Month of year: `df.index.month / 12` (normalized)

Sources: [examples/example_environnement.py:16-22](), [docs/source/rl_tutorial.rst:98-119]()

## Integration with TradingEnv

### Feature to Observation Pipeline

```mermaid
flowchart LR
    subgraph "DataFrame Columns"
        RAW["Raw Data<br/>open, high, low,<br/>close, volume"]
        FEAT_COLS["Feature Columns<br/>feature_close<br/>feature_open<br/>feature_volume<br/>..."]
    end
    
    subgraph "TradingEnv Initialization"
        SCAN["Column Name Scan"]
        EXTRACT["Extract feature columns"]
        SHAPE["Calculate obs shape"]
    end
    
    subgraph "Observation Space"
        BOX["gym.spaces.Box<br/>shape=(n_features * windows<br/>+ n_dynamic_features,)"]
    end
    
    subgraph "Step Execution"
        GET_STATIC["Get static features<br/>from DataFrame"]
        GET_DYNAMIC["Get dynamic features<br/>from History"]
        CONCAT["Concatenate"]
        RETURN_OBS["Return observation"]
    end
    
    FEAT_COLS --> SCAN
    SCAN --> EXTRACT
    EXTRACT --> SHAPE
    SHAPE --> BOX
    
    BOX --> GET_STATIC
    GET_STATIC --> CONCAT
    GET_DYNAMIC --> CONCAT
    CONCAT --> RETURN_OBS
```

### Observation Shape Calculation

The total observation size depends on:

```
observation_shape = (n_static_features × windows) + n_dynamic_features
```

Where:
- `n_static_features`: Number of columns containing 'feature' in the DataFrame
- `windows`: Lookback window parameter in `TradingEnv` (default: 1)
- `n_dynamic_features`: Default 2 (`feature_position`, `feature_real_position`) + custom dynamic features

**Example**:
- Static features: 5 (close, open, high, low, volume)
- Windows: 5
- Dynamic features: 2 (default)
- Total observation size: `5 × 5 + 2 = 27`

Reference: [examples/example_environnement.py:34]()

### Windows Parameter

The `windows` parameter controls the lookback period:

```python
env = gym.make("TradingEnv",
    df=df,
    windows=5,  # Agent receives last 5 timesteps of features
    ...
)
```

With `windows=5`, the observation includes:
- Features from timesteps [t-4, t-3, t-2, t-1, t]
- Flattened into a single 1D array
- Dynamic features only from timestep t

This enables the agent to learn temporal patterns without requiring recurrent architectures.

Sources: [examples/example_environnement.py:30-43]()

## Best Practices

### Feature Design Guidelines

| Practice | Rationale |
|----------|-----------|
| **Normalize features** | Keeps values in bounded ranges (e.g., [0, 1] or [-1, 1]) for better neural network training |
| **Use ratios instead of absolute prices** | Makes features scale-invariant across different price regimes |
| **Apply stationarity transformations** | Percentage changes and ratios are stationary; raw prices are not |
| **Remove NaN values after feature creation** | Critical: NaN values cause training failures |
| **Test features individually** | Validate that each feature provides meaningful signal |
| **Avoid look-ahead bias** | Only use information available at timestep t to predict t+1 |

### Performance Considerations

**Static vs. Dynamic Trade-offs**:

| Aspect | Static Features | Dynamic Features |
|--------|----------------|------------------|
| Computation time | Once (preprocessing) | Every step |
| Memory usage | Higher (stored in DataFrame) | Lower (calculated on-demand) |
| Flexibility | Fixed per dataset | Can adapt to episode state |
| Best for | Technical indicators, price transforms | Portfolio-aware features |

**Recommendation**: Use static features for the majority of observations, reserving dynamic features for state-dependent calculations.

### Common Pitfalls

❌ **Forgetting `dropna()` after feature creation**
```python
df["feature_close"] = df["close"].pct_change()
# Missing: df.dropna(inplace=True)  # First row is NaN!
```

❌ **Not including 'feature' in column name**
```python
df["close_pct"] = df["close"].pct_change()  # Won't be recognized!
df["feature_close_pct"] = df["close"].pct_change()  # Correct
```

❌ **Using non-stationary raw prices**
```python
df["feature_price"] = df["close"]  # Bad: unbounded, non-stationary
df["feature_price"] = df["close"].pct_change()  # Better: stationary
```

❌ **Creating inf values without handling them**
```python
df["feature_ratio"] = df["a"] / df["b"]  # If b=0, creates inf
df["feature_ratio"] = df["a"] / df["b"].replace(0, 1e-10)  # Better
```

Sources: [docs/source/rl_tutorial.rst:88-119](), [examples/example_environnement.py:16-23]()

## Summary

Feature engineering in Gym-Trading-Env follows a straightforward naming convention and preprocessing workflow:

1. **Add features to DataFrame** with 'feature' keyword in column names
2. **Clean data** after feature creation to remove NaN/inf values
3. **Pass DataFrame to environment** which automatically detects features
4. **Environment adds dynamic features** for portfolio state awareness
5. **Agent receives combined observations** at each timestep

This design separates data preprocessing (static features) from environment logic (dynamic features), enabling efficient training while maintaining flexibility for complex trading strategies.

For multi-dataset training with feature engineering, see [Multi-Dataset Training](#6.1). For adding custom dynamic features, see [Dynamic and Static Features](#8.3).

Sources: [docs/source/rl_tutorial.rst:88-125](), [examples/example_environnement.py:16-23]()

---

# Page: Training RL Agents

# Training RL Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide to training reinforcement learning agents using Gym-Trading-Env. It covers the complete training workflow from environment creation through the training loop to performance evaluation. This page serves as the main entry point for understanding how to use the trading environments for RL applications.

For specific configuration parameters, see [Environment Configuration](#5.1). For details on the position-based trading system, see [Position System](#5.2). For custom reward design, see [Reward Functions](#5.3). For tracking and logging performance, see [Performance Metrics](#5.4).

## Overview

Gym-Trading-Env implements the Gymnasium API standard, making it compatible with any RL framework. The environment follows a position-based action paradigm where agents select target portfolio positions rather than discrete buy/sell actions. This design enables complex trading strategies including long positions, short selling, and leveraged trading through a simple discrete action space.

The training process involves:
1. Creating an environment with market data and configuration parameters
2. Resetting the environment to start an episode
3. Iteratively stepping through the environment with agent actions
4. Receiving observations, rewards, and termination signals
5. Tracking performance metrics and logging results

Sources: [src/gym_trading_env/environments.py:26-78](), [docs/source/rl_tutorial.rst:1-11]()

## Training Workflow

```mermaid
flowchart TD
    START([Start Training]) --> LOAD_DATA["Load Market Data<br/>(pd.DataFrame)"]
    LOAD_DATA --> FEATURES["Create Features<br/>(columns with 'feature' keyword)"]
    FEATURES --> CREATE_ENV["Create Environment<br/>gym.make('TradingEnv', df=df, ...)"]
    
    CREATE_ENV --> RESET["env.reset()<br/>Returns: observation, info"]
    RESET --> INIT_STATE["Initialize Episode State<br/>- random/fixed initial position<br/>- portfolio value<br/>- history tracking"]
    
    INIT_STATE --> AGENT_ACTION["Agent Selects Action<br/>position_index = policy(observation)"]
    AGENT_ACTION --> STEP["env.step(position_index)<br/>Returns: obs, reward, done, truncated, info"]
    
    STEP --> EXECUTE["Execute Trading Logic<br/>- Trade to target position<br/>- Apply fees & interest<br/>- Update portfolio value"]
    EXECUTE --> LIMIT_ORDERS["Process Limit Orders<br/>_take_action_order_limit()"]
    LIMIT_ORDERS --> CALC_REWARD["Calculate Reward<br/>reward_function(history)"]
    
    CALC_REWARD --> UPDATE_HISTORY["Update History<br/>- portfolio valuation<br/>- position<br/>- reward"]
    
    UPDATE_HISTORY --> CHECK_DONE{Episode Done?}
    CHECK_DONE -->|"portfolio_value <= 0"| TERM_DONE["done = True"]
    CHECK_DONE -->|"idx >= len(df) - 1"| TERM_TRUNC["truncated = True"]
    CHECK_DONE -->|"step >= max_duration"| TERM_TRUNC
    CHECK_DONE -->|Continue| AGENT_ACTION
    
    TERM_DONE --> METRICS["Calculate Metrics<br/>calculate_metrics()"]
    TERM_TRUNC --> METRICS
    
    METRICS --> LOG["Log Results<br/>log()"]
    LOG --> NEXT{Continue Training?}
    NEXT -->|Yes| RESET
    NEXT -->|No| END([End Training])
```

Sources: [src/gym_trading_env/environments.py:163-272](), [docs/source/rl_tutorial.rst:146-165]()

## Environment Creation

Environments are created using the standard Gymnasium `gym.make()` API. The `TradingEnv` class requires a DataFrame with market data and accepts numerous configuration parameters.

### Basic Environment Setup

```python
import gymnasium as gym
import gym_trading_env

env = gym.make("TradingEnv",
    name="BTCUSD",
    df=df,  # DataFrame with market data and features
    positions=[-1, 0, 1],  # Available positions
    trading_fees=0.01/100,  # 0.01% per trade
    borrow_interest_rate=0.0003/100,  # Interest for margin positions
    portfolio_initial_value=1000,  # Starting portfolio value
    max_episode_duration='max'  # Episode length
)
```

### Environment Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `df` | pd.DataFrame | Required | Market data with features |
| `positions` | list | `[0, 1]` | Allowed portfolio positions |
| `reward_function` | function | `basic_reward_function` | Reward calculation function |
| `trading_fees` | float | `0` | Transaction fees (0.01 = 1%) |
| `borrow_interest_rate` | float | `0` | Interest rate per step for margin |
| `portfolio_initial_value` | float | `1000` | Initial portfolio value |
| `initial_position` | float or 'random' | `'random'` | Starting position |
| `max_episode_duration` | int or 'max' | `'max'` | Maximum steps per episode |
| `windows` | int or None | `None` | Observation window size |
| `verbose` | int | `1` | Logging verbosity |

For detailed parameter documentation, see [Environment Configuration](#5.1).

Sources: [src/gym_trading_env/environments.py:79-127](), [docs/source/rl_tutorial.rst:127-144]()

## The Training Loop

The training loop follows the standard Gymnasium pattern: reset the environment, then repeatedly step until termination.

### Episode Initialization (reset)

The `reset()` method initializes a new episode:

```python
observation, info = env.reset()
```

**Reset Process:**

```mermaid
flowchart LR
    RESET["reset(seed, options)"] --> SELECT_POS["Select Initial Position<br/>random or fixed"]
    SELECT_POS --> SELECT_IDX["Select Starting Index<br/>- 0 if max_episode_duration='max'<br/>- random if max_episode_duration is int"]
    SELECT_IDX --> INIT_PORT["Initialize Portfolio<br/>TargetPortfolio(position, value, price)"]
    INIT_PORT --> INIT_HIST["Initialize History<br/>History(max_size=len(df))"]
    INIT_HIST --> RECORD["Record Initial State<br/>- date, position, valuation<br/>- portfolio distribution"]
    RECORD --> RETURN["Return observation, info"]
```

**Key Classes Initialized:**
- `TargetPortfolio`: Manages portfolio assets and valuations [src/gym_trading_env/environments.py:179-183]()
- `History`: Tracks all episode state over time [src/gym_trading_env/environments.py:185-197]()

Sources: [src/gym_trading_env/environments.py:163-199]()

### Episode Step

The `step()` method executes one timestep:

```python
observation, reward, done, truncated, info = env.step(position_index)
```

**Step Execution Flow:**

```mermaid
flowchart TD
    STEP["step(position_index)"] --> ACTION{"position_index<br/>provided?"}
    ACTION -->|Yes| TRADE["_take_action()<br/>Trade to positions[position_index]"]
    ACTION -->|No| SKIP_TRADE["Skip trading"]
    
    TRADE --> INCREMENT
    SKIP_TRADE --> INCREMENT["Increment _idx and _step"]
    
    INCREMENT --> LIMIT["_take_action_order_limit()<br/>Process pending limit orders"]
    LIMIT --> INTEREST["Update Interest<br/>portfolio.update_interest()"]
    INTEREST --> VALUATION["Calculate Portfolio Value<br/>portfolio.valorisation(price)"]
    
    VALUATION --> CHECK_TERM{"Check Termination"}
    CHECK_TERM -->|"value <= 0"| SET_DONE["done = True"]
    CHECK_TERM -->|"idx >= len(df)-1"| SET_TRUNC["truncated = True"]
    CHECK_TERM -->|"step >= max_duration"| SET_TRUNC
    CHECK_TERM -->|Continue| SET_CONT["done, truncated = False"]
    
    SET_DONE --> UPDATE_HIST
    SET_TRUNC --> UPDATE_HIST
    SET_CONT --> UPDATE_HIST["Update History<br/>Add current state"]
    
    UPDATE_HIST --> CALC_REW["Calculate Reward<br/>reward_function(history)"]
    CALC_REW --> FINAL{"Episode<br/>Ended?"}
    FINAL -->|Yes| METRICS["calculate_metrics()<br/>log()"]
    FINAL -->|No| RETURN
    METRICS --> RETURN["Return obs, reward,<br/>done, truncated, info"]
```

Sources: [src/gym_trading_env/environments.py:233-272]()

## Action Space

The environment uses a `Discrete` action space where each action corresponds to a target portfolio position by index.

```python
# From environments.py
self.action_space = spaces.Discrete(len(positions))
```

### Position-Based Actions

Unlike traditional buy/sell actions, agents select target portfolio positions. The environment automatically executes the necessary trades to reach the target position.

| Position Value | Meaning | Trading Operation |
|----------------|---------|-------------------|
| `0` | 0% in asset, 100% in cash | Full exit / sell all |
| `1` | 100% in asset, 0% in cash | Full long position |
| `0.5` | 50% in asset, 50% in cash | Partial long position |
| `-1` | Short position (100% borrowed) | Short selling |
| `2` | Leveraged long (100% borrowed) | Margin long |

**Example:**
```python
env = gym.make("TradingEnv", 
    df=df,
    positions=[-1, 0, 0.5, 1]  # 4 discrete actions
)
# action_space = Discrete(4)
# action 0 -> position -1 (short)
# action 1 -> position 0 (exit)
# action 2 -> position 0.5 (half long)
# action 3 -> position 1 (full long)
```

For detailed explanation of position mechanics, margin trading, and short selling, see [Position System](#5.2).

Sources: [src/gym_trading_env/environments.py:98-112](), [docs/source/rl_tutorial.rst:11-44]()

## Observation Space

The observation space is a `Box` space containing feature values at the current timestep.

```python
# From environments.py
self.observation_space = spaces.Box(-np.inf, np.inf, shape=[self._nb_features])
```

### Feature Types

**Static Features:** Columns in the DataFrame containing the keyword `"feature"` in their names. These are pre-computed before training.

```python
# Example feature engineering
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"] / df["close"]
df["feature_high"] = df["high"] / df["close"]
df["feature_volume"] = df["volume"] / df["volume"].rolling(24).max()
```

**Dynamic Features:** Computed at each step using functions that access the `History` object. Two default dynamic features are included:

1. `dynamic_feature_last_position_taken`: The agent's most recent position [src/gym_trading_env/environments.py:20-21]()
2. `dynamic_feature_real_position`: The actual portfolio position after price changes [src/gym_trading_env/environments.py:23-24]()

### Windowed Observations

When `windows` parameter is set, observations return the past N timesteps:

```python
env = gym.make("TradingEnv", df=df, windows=10)
# observation.shape = (10, num_features)
```

For more details on feature engineering, see [Feature Engineering](#4.3).

Sources: [src/gym_trading_env/environments.py:113-161](), [docs/source/rl_tutorial.rst:88-124]()

## Reward Mechanism

The default reward function calculates the log return of portfolio valuation between consecutive steps:

```python
def basic_reward_function(history: History):
    return np.log(history["portfolio_valuation", -1] / 
                  history["portfolio_valuation", -2])
```

### Reward Calculation Timing

```mermaid
flowchart LR
    STEP["env.step()"] --> TRADE["Execute Trade"]
    TRADE --> UPDATE["Update Portfolio<br/>Apply fees & interest"]
    UPDATE --> RECORD["Record State<br/>in History"]
    RECORD --> CHECK{"done?"}
    CHECK -->|No| CALC["reward = reward_function(history)"]
    CHECK -->|Yes| ZERO["reward = 0<br/>(terminal state)"]
    CALC --> STORE["Store reward in history"]
    ZERO --> METRICS["calculate_metrics()"]
    STORE --> RETURN["Return reward"]
    METRICS --> RETURN
```

The reward is calculated after all portfolio updates but before returning from `step()`. When the episode terminates (`done=True`), the reward is set to 0 at the terminal state.

For creating custom reward functions, see [Reward Functions](#5.3).

Sources: [src/gym_trading_env/environments.py:17-18](), [src/gym_trading_env/environments.py:265-268]()

## Episode Termination

Episodes terminate under three conditions:

### Termination Conditions

| Condition | Variable | Trigger | Description |
|-----------|----------|---------|-------------|
| **Bankruptcy** | `done = True` | `portfolio_value <= 0` | Agent loses all capital |
| **Data Exhausted** | `truncated = True` | `self._idx >= len(df) - 1` | Reached end of dataset |
| **Duration Limit** | `truncated = True` | `self._step >= max_episode_duration - 1` | Exceeded maximum steps |

```python
# From step() method
if portfolio_value <= 0:
    done = True
if self._idx >= len(self.df) - 1:
    truncated = True
if isinstance(self.max_episode_duration, int) and \
   self._step >= self.max_episode_duration - 1:
    truncated = True
```

### Post-Termination Processing

When an episode ends (either `done` or `truncated`), the environment:
1. Calculates performance metrics via `calculate_metrics()` [src/gym_trading_env/environments.py:279-286]()
2. Logs results via `log()` [src/gym_trading_env/environments.py:289-294]()

Sources: [src/gym_trading_env/environments.py:244-272]()

## Performance Tracking

The environment automatically tracks and logs performance metrics at the end of each episode.

### Built-in Metrics

| Metric | Calculation | Description |
|--------|-------------|-------------|
| Market Return | `(close[-1] / close[0] - 1) * 100` | Passive buy-and-hold return |
| Portfolio Return | `(portfolio_value[-1] / portfolio_value[0] - 1) * 100` | Agent's portfolio return |

### Adding Custom Metrics

Use `add_metric()` to track additional performance indicators:

```python
# Example: Track maximum drawdown
def max_drawdown(history):
    portfolio_values = history["portfolio_valuation"]
    peak = np.maximum.accumulate(portfolio_values)
    drawdown = (portfolio_values - peak) / peak
    return f"{drawdown.min() * 100:.2f}%"

env.add_metric("Max Drawdown", max_drawdown)
```

For detailed information on metrics and logging, see [Performance Metrics](#5.4).

Sources: [src/gym_trading_env/environments.py:274-294]()

## State Tracking with History Object

The `History` object provides access to all historical state information during an episode.

### History Access Patterns

```python
# Access current state
current_value = history["portfolio_valuation", -1]

# Access previous state
previous_value = history["portfolio_valuation", -2]

# Access by step offset
value_5_steps_ago = history["portfolio_valuation", -5]

# Get all values for a metric
all_values = history["portfolio_valuation"]
```

### Available State Variables

| Variable | Type | Description |
|----------|------|-------------|
| `idx` | int | Current index in DataFrame |
| `step` | int | Step number in episode |
| `date` | datetime | Current timestamp |
| `position` | float | Target position |
| `real_position` | float | Actual position after price changes |
| `portfolio_valuation` | float | Total portfolio value |
| `portfolio_distribution` | dict | Asset distribution |
| `reward` | float | Reward received |
| `data_*` | various | All DataFrame info columns |

The `History` object is essential for:
- Calculating custom rewards
- Computing dynamic features
- Implementing custom metrics
- Analyzing episode performance

For detailed information on the History API, see [History Object](#8.4).

Sources: [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-264]()

## Integration with RL Frameworks

Gym-Trading-Env is compatible with any RL framework that supports the Gymnasium API.

### Framework Compatibility

```mermaid
graph TD
    ENV["TradingEnv /<br/>MultiDatasetTradingEnv<br/>(Gymnasium API)"]
    
    SB3["Stable-Baselines3<br/>PPO, A2C, DQN, SAC"]
    RLLIB["Ray RLlib<br/>Distributed Training"]
    CUSTOM["Custom Algorithms<br/>Direct gym API usage"]
    TORCH["PyTorch-based<br/>Implementations"]
    TF["TensorFlow-based<br/>Implementations"]
    
    SB3 --> ENV
    RLLIB --> ENV
    CUSTOM --> ENV
    TORCH --> ENV
    TF --> ENV
    
    ENV --> VECTOR["Vectorized Envs<br/>gym.vector.SyncVectorEnv"]
```

### Basic Training Examples

**Random Agent:**
```python
done, truncated = False, False
observation, info = env.reset()
while not done and not truncated:
    position_index = env.action_space.sample()  # Random action
    observation, reward, done, truncated, info = env.step(position_index)
```

**With Stable-Baselines3:**
```python
from stable_baselines3 import PPO

env = gym.make("TradingEnv", df=df, positions=[-1, 0, 1])
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=10000)
```

**Vectorized Environments:**
```python
from gymnasium.vector import SyncVectorEnv

def make_env():
    return gym.make("TradingEnv", df=df)

vec_env = SyncVectorEnv([make_env for _ in range(4)])
# Train 4 environments in parallel
```

For framework-specific integration guides, see:
- [Stable-Baselines3](#12.1)
- [Ray RLlib](#12.2)
- [Custom RL Algorithms](#12.3)

For parallel training with vectorized environments, see [Vectorized Environments](#6.2).

Sources: [docs/source/rl_tutorial.rst:146-165]()

## Multi-Dataset Training

The `MultiDatasetTradingEnv` class extends `TradingEnv` to train across multiple datasets, improving generalization and preventing overfitting.

```mermaid
flowchart LR
    RESET["reset()"] --> CHECK["Episode Counter<br/>% switch_interval == 0?"]
    CHECK -->|Yes| SELECT["Select Least-Used<br/>Dataset"]
    CHECK -->|No| KEEP["Keep Current<br/>Dataset"]
    SELECT --> LOAD["Load & Preprocess<br/>DataFrame"]
    LOAD --> PARENT["Call TradingEnv.reset()"]
    KEEP --> PARENT
    PARENT --> RETURN["Return obs, info"]
```

**Key Features:**
- Automatically rotates between datasets
- Balances dataset usage to ensure uniform exploration
- Supports dataset-specific preprocessing functions
- Configurable switch intervals for performance

```python
env = gym.make("MultiDatasetTradingEnv",
    dataset_dir="data/*.pkl",  # Glob pattern for datasets
    preprocess=preprocess_function,  # Applied to each dataset
    episodes_between_dataset_switch=1  # Switch every N episodes
)
```

For comprehensive multi-dataset training guidance, see [Multi-Dataset Training](#6.1).

Sources: [src/gym_trading_env/environments.py:309-401]()

## Complete Training Example

```python
import gymnasium as gym
import gym_trading_env
import pandas as pd
import numpy as np

# 1. Load and prepare data
df = pd.read_pickle("data/BTC_USD.pkl")

# 2. Engineer features
df["feature_close"] = df["close"].pct_change()
df["feature_volume"] = df["volume"] / df["volume"].rolling(24).max()
df.dropna(inplace=True)

# 3. Create environment
env = gym.make("TradingEnv",
    name="BTCUSD",
    df=df,
    positions=[-1, 0, 1],
    trading_fees=0.01/100,
    borrow_interest_rate=0.0003/100,
    portfolio_initial_value=1000,
    max_episode_duration=252  # One year of trading days
)

# 4. Add custom metric
def sharpe_ratio(history):
    returns = np.diff(history["portfolio_valuation"]) / history["portfolio_valuation"][:-1]
    return f"{returns.mean() / returns.std() * np.sqrt(252):.2f}"

env.add_metric("Sharpe Ratio", sharpe_ratio)

# 5. Train agent (example with random policy)
num_episodes = 100
for episode in range(num_episodes):
    observation, info = env.reset()
    done, truncated = False, False
    
    while not done and not truncated:
        action = env.action_space.sample()
        observation, reward, done, truncated, info = env.step(action)
    
    # Results automatically logged at episode end
    # Output: Market Return: X% | Portfolio Return: Y% | Sharpe Ratio: Z

# 6. Save episode for visualization
env.save_for_render(dir="render_logs")
```

Sources: [docs/source/rl_tutorial.rst:1-170](), [src/gym_trading_env/environments.py:26-308]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_environnement.py](examples/example_environnement.py)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



This page details all configuration parameters available when creating a `TradingEnv` or `MultiDatasetTradingEnv` instance. These parameters control the trading simulation's financial constraints, observation structure, episode behavior, and customization options.

For information about how these environments work at runtime, see [Episode Lifecycle](#3.4). For details on the position system configured by these parameters, see [Position System](#5.2). For customizing reward functions, see [Reward Functions](#5.3).

---

## Configuration Overview

The `TradingEnv` class accepts 13 configuration parameters during initialization. These parameters fall into five categories:

| Category | Parameters | Purpose |
|----------|-----------|---------|
| **Data & Identification** | `df`, `name`, `verbose`, `render_mode` | Dataset and logging configuration |
| **Position System** | `positions`, `initial_position` | Trading position constraints |
| **Observation Structure** | `dynamic_feature_functions`, `windows` | Agent observation composition |
| **Financial Constraints** | `trading_fees`, `borrow_interest_rate`, `portfolio_initial_value` | Trading costs and capital |
| **Episode Control** | `max_episode_duration` | Episode length management |
| **Customization** | `reward_function` | Custom reward calculation |

Sources: [src/gym_trading_env/environments.py:79-93]()

---

## Parameter Initialization Flow

```mermaid
flowchart TB
    INIT["TradingEnv.__init__()"]
    
    PARAMS_INPUT["Configuration Parameters<br/>df, positions, fees, etc."]
    
    STORE["Store Parameters<br/>as Instance Variables"]
    
    SET_DF["_set_df(df)<br/>Process DataFrame"]
    
    EXTRACT_FEATURES["Extract Feature Columns<br/>_features_columns"]
    
    CREATE_DYNAMIC["Create Dynamic Feature<br/>Placeholder Columns"]
    
    CREATE_ARRAYS["Create NumPy Arrays<br/>_obs_array, _info_array, _price_array"]
    
    ACTION_SPACE["Define action_space<br/>spaces.Discrete(len(positions))"]
    
    OBS_SPACE["Define observation_space<br/>spaces.Box shape based on features"]
    
    CHECK_WINDOWS{"windows is not None?"}
    
    RESHAPE_OBS["Reshape observation_space<br/>[windows, nb_features]"]
    
    INIT_METRICS["Initialize log_metrics List"]
    
    READY["Environment Ready"]
    
    PARAMS_INPUT --> INIT
    INIT --> STORE
    STORE --> SET_DF
    SET_DF --> EXTRACT_FEATURES
    EXTRACT_FEATURES --> CREATE_DYNAMIC
    CREATE_DYNAMIC --> CREATE_ARRAYS
    CREATE_ARRAYS --> ACTION_SPACE
    ACTION_SPACE --> OBS_SPACE
    OBS_SPACE --> CHECK_WINDOWS
    CHECK_WINDOWS -->|Yes| RESHAPE_OBS
    CHECK_WINDOWS -->|No| INIT_METRICS
    RESHAPE_OBS --> INIT_METRICS
    INIT_METRICS --> READY
```

**Diagram: Environment Initialization Process** - Shows how configuration parameters are processed during `TradingEnv` initialization.

Sources: [src/gym_trading_env/environments.py:79-125]()

---

## Data and Identification Parameters

### `df` (pandas.DataFrame)

**Required parameter.** The market data DataFrame containing price and feature information.

**Requirements:**
- Must contain columns: `'open'`, `'high'`, `'low'`, `'close'`
- Index must be `DatetimeIndex`
- Feature columns must contain `'feature'` in their name (e.g., `'feature_close'`, `'feature_volume'`)
- Only columns with `'feature'` in the name are included in observations

**Processing:**
The DataFrame is processed by `_set_df()` [src/gym_trading_env/environments.py:128-144]():
1. Feature columns are identified: `_features_columns = [col for col in df.columns if "feature" in col]`
2. Info columns (non-features) are identified: `_info_columns`
3. NumPy arrays are created for efficient access: `_obs_array`, `_info_array`, `_price_array`

Sources: [src/gym_trading_env/environments.py:37-38](), [src/gym_trading_env/environments.py:128-144](), [examples/example_environnement.py:16-23]()

### `name` (str)

**Default:** `"Stock"`

The environment's identifier, used in logging and when saving render files.

**Usage in code:**
- Stored as `self.name` [src/gym_trading_env/environments.py:95]()
- Used in filename when calling `save_for_render()`: `f"{dir}/{self.name}_{datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.pkl"` [src/gym_trading_env/environments.py:307]()

Sources: [src/gym_trading_env/environments.py:74-75](), [src/gym_trading_env/environments.py:95](), [examples/example_environnement.py:32]()

### `verbose` (int)

**Default:** `1`

Controls logging output verbosity.

| Value | Behavior |
|-------|----------|
| `0` | No logs outputted |
| `1` | Episode result logs printed |
| `> 1` | Additional dataset selection logs (for `MultiDatasetTradingEnv`) |

The `log()` method [src/gym_trading_env/environments.py:289-294]() checks `if self.verbose > 0` before printing metrics.

Sources: [src/gym_trading_env/environments.py:71-72](), [src/gym_trading_env/environments.py:96](), [src/gym_trading_env/environments.py:289-294]()

### `render_mode` (str)

**Default:** `"logs"`

Gymnasium-compliant render mode specification.

**Valid values:** `None` or `"logs"`

Validated against `metadata['render_modes']` [src/gym_trading_env/environments.py:78]() during initialization.

Sources: [src/gym_trading_env/environments.py:78](), [src/gym_trading_env/environments.py:92](), [src/gym_trading_env/environments.py:107-109]()

---

## Position System Parameters

### `positions` (list)

**Default:** `[0, 1]`

List of valid positions the agent can take. Positions represent portfolio allocation:
- `0`: Fully out of the market (100% cash)
- `1`: Fully invested (100% in asset)
- `-1`: Fully short
- `2`: 2x leveraged long

**Key behaviors:**
- Defines the action space size: `action_space = spaces.Discrete(len(positions))` [src/gym_trading_env/environments.py:112]()
- Agent actions are indices into this list
- Positions outside [0, 1] require borrowing, incurring `borrow_interest_rate`

**Example:**
```python
positions = [-1, -0.5, 0, 0.5, 1, 1.5, 2]  # 7 possible positions
# Creates action_space with 7 discrete actions (indices 0-6)
```

Sources: [src/gym_trading_env/environments.py:40-41](), [src/gym_trading_env/environments.py:81](), [src/gym_trading_env/environments.py:98](), [src/gym_trading_env/environments.py:112](), [examples/example_environnement.py:35]()

### `initial_position` (float, int, or str)

**Default:** `'random'`

Starting position at episode reset.

| Value | Behavior |
|-------|----------|
| `'random'` | Randomly selected from `positions` list |
| Any value in `positions` | Fixed starting position |

**Validation:**
The assertion [src/gym_trading_env/environments.py:106]() ensures: `assert self.initial_position in self.positions or self.initial_position == 'random'`

**Implementation:**
During `reset()` [src/gym_trading_env/environments.py:167]():
```python
self._position = np.random.choice(self.positions) if self.initial_position == 'random' else self.initial_position
```

Sources: [src/gym_trading_env/environments.py:65-66](), [src/gym_trading_env/environments.py:88](), [src/gym_trading_env/environments.py:105-106](), [src/gym_trading_env/environments.py:167](), [examples/example_environnement.py:36]()

---

## Observation Structure Parameters

### `dynamic_feature_functions` (list)

**Default:** `[dynamic_feature_last_position_taken, dynamic_feature_real_position]`

List of functions that generate dynamic features computed at each step from the `History` object.

**Function signature:** `function(history: History) -> float`

**Default functions:**
1. `dynamic_feature_last_position_taken` [src/gym_trading_env/environments.py:20-21](): Returns `history['position', -1]`
2. `dynamic_feature_real_position` [src/gym_trading_env/environments.py:23-24](): Returns `history['real_position', -1]`

**Processing:**
During `_set_df()` [src/gym_trading_env/environments.py:135-138]():
- Placeholder columns are created: `df[f"dynamic_feature__{i}"] = 0`
- Feature columns list is extended
- Total feature count is updated: `self._nb_features += 1`

During `_get_obs()` [src/gym_trading_env/environments.py:153-154]():
- Functions are called to populate values: `self._obs_array[self._idx, self._nb_static_features + i] = dynamic_feature_function(self.historical_info)`

Sources: [src/gym_trading_env/environments.py:43-47](), [src/gym_trading_env/environments.py:20-24](), [src/gym_trading_env/environments.py:82](), [src/gym_trading_env/environments.py:135-138](), [src/gym_trading_env/environments.py:152-154]()

### `windows` (None or int)

**Default:** `None`

If set to an integer N, observations return the past N timesteps instead of a single timestep.

**Impact on observation space:**

| `windows` Value | Observation Shape | Use Case |
|----------------|-------------------|----------|
| `None` | `[nb_features]` | Standard RL agents |
| `N` (integer) | `[N, nb_features]` | Recurrent Neural Networks (RNNs, LSTMs) |

**Implementation:**
- Initial index adjustment [src/gym_trading_env/environments.py:172](): `if self.windows is not None: self._idx = self.windows - 1`
- Observation slicing [src/gym_trading_env/environments.py:156-160]():
```python
if self.windows is None:
    _step_index = self._idx
else: 
    _step_index = np.arange(self._idx + 1 - self.windows, self._idx + 1)
return self._obs_array[_step_index]
```

Sources: [src/gym_trading_env/environments.py:53-54](), [src/gym_trading_env/environments.py:84](), [src/gym_trading_env/environments.py:101](), [src/gym_trading_env/environments.py:118-123](), [src/gym_trading_env/environments.py:156-160](), [examples/example_environnement.py:34]()

---

## Financial Constraint Parameters

```mermaid
flowchart LR
    START["Episode Start"]
    INITIAL["portfolio_initial_value<br/>Initial Capital"]
    
    TRADE["Agent Takes Position"]
    FEES["Apply trading_fees<br/>on Transaction"]
    
    STEP["Time Step Passes"]
    BORROW{"Position requires<br/>borrowing?"}
    INTEREST["Apply borrow_interest_rate"]
    
    VALUE["Calculate Portfolio<br/>Valuation"]
    
    BANKRUPT{"valuation <= 0?"}
    DONE["Episode Done"]
    CONTINUE["Continue Episode"]
    
    START --> INITIAL
    INITIAL --> TRADE
    TRADE --> FEES
    FEES --> STEP
    STEP --> BORROW
    BORROW -->|"position < 0 OR<br/>position > 1"| INTEREST
    BORROW -->|"0 <= position <= 1"| VALUE
    INTEREST --> VALUE
    VALUE --> BANKRUPT
    BANKRUPT -->|Yes| DONE
    BANKRUPT -->|No| CONTINUE
    CONTINUE --> TRADE
```

**Diagram: Financial Parameter Impact on Portfolio** - Shows how financial parameters affect portfolio valuation throughout an episode.

Sources: [src/gym_trading_env/environments.py:204-211](), [src/gym_trading_env/environments.py:240-241](), [src/gym_trading_env/environments.py:246-247]()

### `trading_fees` (float)

**Default:** `0`

Transaction fee percentage applied to both buy and sell operations.

**Format:** Decimal fraction (e.g., `0.01/100` = 0.01%)

**Application:**
Applied in `_trade()` method [src/gym_trading_env/environments.py:204-211]():
```python
self._portfolio.trade_to_position(
    position, 
    price = self._get_price() if price is None else price, 
    trading_fees = self.trading_fees
)
```

The `Portfolio.trade_to_position()` method calculates fees on the transaction value.

Sources: [src/gym_trading_env/environments.py:56-57](), [src/gym_trading_env/environments.py:85](), [src/gym_trading_env/environments.py:102](), [src/gym_trading_env/environments.py:204-209](), [examples/example_environnement.py:37]()

### `borrow_interest_rate` (float)

**Default:** `0`

Interest rate per step charged when the portfolio requires borrowing (positions < 0 or > 1).

**Format:** Decimal fraction per timestep

**Important:** If your borrow rate is specified per day but your timestep is 1 hour, divide by 24:
```python
borrow_interest_rate = 0.0005 / 24  # 0.05% per day -> per hour
```

**Application:**
Applied in `step()` method [src/gym_trading_env/environments.py:240]():
```python
self._portfolio.update_interest(borrow_interest_rate=self.borrow_interest_rate)
```

Sources: [src/gym_trading_env/environments.py:59-60](), [src/gym_trading_env/environments.py:86](), [src/gym_trading_env/environments.py:103](), [src/gym_trading_env/environments.py:240](), [examples/example_environnement.py:38]()

### `portfolio_initial_value` (float or int)

**Default:** `1000`

Starting portfolio value in the quote currency (e.g., USD for BTC/USD pair).

**Conversion:** Internally converted to float [src/gym_trading_env/environments.py:104](): `self.portfolio_initial_value = float(portfolio_initial_value)`

**Usage:**
- Initializes `TargetPortfolio` during `reset()` [src/gym_trading_env/environments.py:179-183]()
- Used in portfolio valuation calculations
- Episode terminates if `portfolio_value <= 0` [src/gym_trading_env/environments.py:246-247]()

Sources: [src/gym_trading_env/environments.py:62-63](), [src/gym_trading_env/environments.py:87](), [src/gym_trading_env/environments.py:104](), [src/gym_trading_env/environments.py:179-183](), [examples/example_environnement.py:40]()

---

## Episode Control Parameters

### `max_episode_duration` (int or 'max')

**Default:** `'max'`

Controls episode length and starting point behavior.

| Value | Behavior | Starting Point |
|-------|----------|----------------|
| `'max'` | Episode runs through entire DataFrame | Beginning of DataFrame |
| `N` (integer) | Episode truncated after N steps | Random position in DataFrame |

**Random starting point calculation** [src/gym_trading_env/environments.py:173-177]():
```python
if self.max_episode_duration != 'max':
    self._idx = np.random.randint(
        low = self._idx, 
        high = len(self.df) - self.max_episode_duration - self._idx
    )
```

**Truncation check** [src/gym_trading_env/environments.py:250-251]():
```python
if isinstance(self.max_episode_duration, int) and self._step >= self.max_episode_duration - 1:
    truncated = True
```

**Use cases:**
- `'max'`: Full backtesting on historical data
- Integer: Training with diverse starting conditions, shorter episodes for faster iterations

Sources: [src/gym_trading_env/environments.py:68-69](), [src/gym_trading_env/environments.py:89](), [src/gym_trading_env/environments.py:94](), [src/gym_trading_env/environments.py:173-177](), [src/gym_trading_env/environments.py:250-251](), [examples/example_environnement.py:41]()

---

## Customization Parameters

### `reward_function` (function)

**Default:** `basic_reward_function`

Function that calculates the reward at each step.

**Function signature:** `function(history: History) -> float`

**Default implementation** [src/gym_trading_env/environments.py:17-18]():
```python
def basic_reward_function(history: History):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

This computes the log return: `log(V_t / V_{t-1})`

**Custom reward example** [examples/example_environnement.py:27-28]():
```python
def reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

**Execution:**
Called during `step()` [src/gym_trading_env/environments.py:266-267]() if episode is not done:
```python
if not done:
    reward = self.reward_function(self.historical_info)
    self.historical_info["reward", -1] = reward
```

For detailed information on creating custom reward functions, see [Reward Functions](#5.3).

Sources: [src/gym_trading_env/environments.py:17-18](), [src/gym_trading_env/environments.py:50-51](), [src/gym_trading_env/environments.py:83](), [src/gym_trading_env/environments.py:100](), [src/gym_trading_env/environments.py:266-267](), [examples/example_environnement.py:27-28]()

---

## Configuration Parameter Dependencies

```mermaid
flowchart TB
    subgraph "Input Parameters"
        DF["df<br/>DataFrame"]
        POSITIONS["positions<br/>list"]
        WINDOWS["windows<br/>int or None"]
        DYN_FUNCS["dynamic_feature_functions<br/>list"]
        MAX_DUR["max_episode_duration<br/>'max' or int"]
    end
    
    subgraph "Derived Attributes"
        FEATURES["_features_columns<br/>Columns with 'feature'"]
        NB_FEATURES["_nb_features<br/>Total feature count"]
        OBS_ARRAY["_obs_array<br/>NumPy array"]
        ACTION_SPACE["action_space<br/>Discrete(len(positions))"]
        OBS_SPACE["observation_space<br/>Box shape"]
        START_IDX["Starting _idx<br/>in reset()"]
    end
    
    subgraph "Runtime Behavior"
        RESET["reset() Logic"]
        STEP["step() Logic"]
        GET_OBS["_get_obs() Output"]
    end
    
    DF --> FEATURES
    FEATURES --> NB_FEATURES
    DYN_FUNCS --> NB_FEATURES
    NB_FEATURES --> OBS_ARRAY
    NB_FEATURES --> OBS_SPACE
    
    POSITIONS --> ACTION_SPACE
    
    WINDOWS --> OBS_SPACE
    WINDOWS --> START_IDX
    WINDOWS --> GET_OBS
    
    MAX_DUR --> START_IDX
    MAX_DUR --> STEP
    
    OBS_ARRAY --> GET_OBS
    DYN_FUNCS --> GET_OBS
    
    START_IDX --> RESET
    ACTION_SPACE --> STEP
    OBS_SPACE --> RESET
```

**Diagram: Parameter Dependencies** - Shows how configuration parameters affect derived attributes and runtime behavior.

Sources: [src/gym_trading_env/environments.py:79-125]()

---

## Practical Configuration Examples

### Basic Configuration

Minimal setup for simple long-only trading:

```python
import gymnasium as gym
import pandas as pd

env = gym.make(
    "TradingEnv",
    df=df,  # DataFrame with 'open', 'high', 'low', 'close', 'feature_*' columns
    positions=[0, 1],  # Only cash or fully invested
    trading_fees=0,
    borrow_interest_rate=0,
    portfolio_initial_value=1000,
)
```

Sources: [examples/example_environnement.py:30-43]()

### Advanced Configuration

Full configuration with short selling, leverage, and custom parameters:

```python
import gymnasium as gym
import numpy as np

def custom_reward(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])

env = gym.make(
    "TradingEnv",
    name="BTCUSD",
    df=df,
    windows=5,  # Return past 5 timesteps
    positions=[-1, -0.5, 0, 0.5, 1, 1.5, 2],  # Short to 2x leveraged
    initial_position='random',
    trading_fees=0.01/100,  # 0.01% per trade
    borrow_interest_rate=0.0003/100,  # Per timestep
    reward_function=custom_reward,
    portfolio_initial_value=1000,
    max_episode_duration=500,  # 500 step episodes
    verbose=1,
    disable_env_checker=True
)
```

Sources: [examples/example_environnement.py:30-43]()

### Multi-Dataset Configuration

Using `MultiDatasetTradingEnv` inherits all `TradingEnv` parameters plus adds dataset management:

```python
import gymnasium as gym

def preprocess(df):
    df["feature_close"] = df["close"].pct_change()
    df["feature_open"] = df["open"]/df["close"]
    df.dropna(inplace=True)
    return df

env = gym.make(
    "MultiDatasetTradingEnv",
    dataset_dir='data/*.pkl',  # Glob pattern
    preprocess=preprocess,
    episodes_between_dataset_switch=1,
    # All TradingEnv parameters also valid here
    positions=[-1, 0, 1],
    trading_fees=0.01/100,
    max_episode_duration=500,
)
```

For more details on multi-dataset training, see [Multi-Dataset Training](#6.1).

Sources: [src/gym_trading_env/environments.py:365-378]()

---

## Configuration Validation

The `TradingEnv.__init__()` method performs several validation checks:

| Validation | Code Reference | Error Condition |
|------------|----------------|-----------------|
| `initial_position` validity | [src/gym_trading_env/environments.py:106]() | `initial_position` not in `positions` and not `'random'` |
| `render_mode` validity | [src/gym_trading_env/environments.py:107]() | `render_mode` not `None` or in `metadata["render_modes"]` |
| DataFrame requirements | [src/gym_trading_env/environments.py:297]() | Missing `'open'`, `'high'`, `'low'`, `'close'` when calling `save_for_render()` |

**MultiDatasetTradingEnv validation:**

| Validation | Code Reference | Error Condition |
|------------|----------------|-----------------|
| Dataset files exist | [src/gym_trading_env/environments.py:376]() | No files match `dataset_dir` glob pattern |

Sources: [src/gym_trading_env/environments.py:106-107](), [src/gym_trading_env/environments.py:297](), [src/gym_trading_env/environments.py:376]()

---

## Configuration Best Practices

### Financial Parameter Selection

1. **Match timestep granularity**: If your data is hourly and borrow rates are daily, divide by 24
2. **Realistic fees**: Use actual exchange fees for realistic simulations (typically 0.01% - 0.1%)
3. **Initial value**: Choose a value representative of your target deployment capital

### Position System Design

1. **Start simple**: Begin with `positions=[0, 1]` before adding shorts and leverage
2. **Granularity**: More positions provide finer control but increase action space complexity
3. **Symmetry**: Consider symmetric positions (e.g., `[-1, -0.5, 0, 0.5, 1]`) for balanced strategies

### Episode Duration

1. **Training**: Use `max_episode_duration` (integer) for faster, diverse training episodes
2. **Evaluation**: Use `'max'` to evaluate on full historical sequences
3. **Balance**: Longer episodes provide more learning signal but slower iteration

### Observation Windows

1. **Feedforward networks**: Use `windows=None`
2. **Recurrent networks**: Set `windows` to sequence length (e.g., 5-20 timesteps)
3. **Trade-off**: Larger windows increase memory usage and observation space size

Sources: [src/gym_trading_env/environments.py:79-93](), [examples/example_environnement.py:30-43]()

---

# Page: Position System

# Position System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)

</details>



## Purpose and Scope

This document explains the position-based trading system used in Gym-Trading-Env. It covers the core position concept, how positions map to portfolio allocations, and the mechanics of basic positions, short selling, and margin trading. 

For information about configuring trading environments, see [Environment Configuration](#5.1). For details on how rewards are calculated based on position performance, see [Reward Functions](#5.3). For information about complex trading operations and their implementation, see [Complex Trading Operations](#6.3).

---

## Core Position Philosophy

Gym-Trading-Env uses a **position-based** action system rather than traditional BUY/SELL actions. Each action directly specifies the target portfolio allocation, not an incremental trade.

```mermaid
graph LR
    subgraph "Traditional Trading Systems"
        A1["Agent"] -->|"BUY"| E1["Environment"]
        A1 -->|"SELL"| E1
        A1 -->|"HOLD"| E1
        E1 -->|"State depends on<br/>previous actions"| P1["Implicit Position"]
    end
    
    subgraph "Gym-Trading-Env Position System"
        A2["Agent"] -->|"Target Position:<br/>-1, 0, 0.5, 1, 2, etc."| E2["Environment"]
        E2 -->|"Rebalances portfolio<br/>to match position"| P2["Explicit Position"]
    end
```

**Key Advantages:**

| Aspect | Traditional BUY/SELL | Position-Based |
|--------|---------------------|----------------|
| **Clarity** | Agent must track current state | Position is explicit in every action |
| **Flexibility** | Limited to discrete steps | Supports partial positions (0.5, 0.25, etc.) |
| **Complexity** | Requires multi-step logic for complex operations | Single action for any target allocation |
| **Consistency** | State depends on action history | Position is absolute, not relative |

Sources: [docs/source/rl_tutorial.rst:11-30](), [docs/source/environment_desc.rst:30-34]()

---

## Position Value Mapping

Each position is represented by a **floating-point number** that indicates the portfolio allocation:

```mermaid
graph TD
    subgraph "Position Value Ranges"
        NEG["Position < 0<br/>(SHORT)"] 
        ZERO["Position = 0<br/>(All Quote Asset)"]
        PARTIAL["0 < Position < 1<br/>(Partial Long)"]
        FULL["Position = 1<br/>(All Base Asset)"]
        MARGIN["Position > 1<br/>(MARGIN)"]
    end
    
    subgraph "Portfolio Composition"
        NEG --> S1["Quote Asset: > 100%<br/>Base Asset: 0%<br/>Borrowed Base: Positive"]
        ZERO --> S2["Quote Asset: 100%<br/>Base Asset: 0%"]
        PARTIAL --> S3["Quote Asset: < 100%<br/>Base Asset: < 100%"]
        FULL --> S4["Quote Asset: 0%<br/>Base Asset: 100%"]
        MARGIN --> S5["Quote Asset: 0%<br/>Base Asset: > 100%<br/>Borrowed Quote: Positive"]
    end
```

**Position Formula:**
- Position value = (Base Asset % of Portfolio Valuation)
- Range: `-∞` to `+∞`
- Positive: Long exposure to base asset
- Negative: Short exposure to base asset
- Values outside [0, 1]: Leverage through borrowing

Sources: [docs/source/environment_desc.rst:32-34](), [docs/source/rl_tutorial.rst:14-27]()

---

## Basic Positions (0 ≤ Position ≤ 1)

Basic positions represent unleveraged allocations between the quote asset (e.g., USDT) and base asset (e.g., BTC).

### Position Examples for BTC/USDT Pair

| Position | BTC (% of PV) | USDT (% of PV) | Borrowed BTC | Borrowed USDT | Description |
|----------|---------------|----------------|--------------|---------------|-------------|
| **0** | 0% | 100% | - | - | All capital in quote asset |
| **0.1** | 10% | 90% | - | - | 10% long exposure |
| **0.25** | 25% | 75% | - | - | 25% long exposure |
| **0.5** | 50% | 50% | - | - | Balanced allocation |
| **0.75** | 75% | 25% | - | - | 75% long exposure |
| **1** | 100% | 0% | - | - | All capital in base asset |

*PV = Portfolio Valuation*

### Mechanics

When transitioning between basic positions, the environment:

1. **Calculates target allocation** based on current portfolio valuation
2. **Executes necessary trades** to reach the target
3. **Applies trading fees** (configurable via `trading_fees` parameter)
4. **Updates portfolio state** with new asset balances

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant Portfolio
    
    Agent->>TradingEnv: step(action=1)
    Note over TradingEnv: action=1 maps to<br/>position=0.5
    
    TradingEnv->>Portfolio: get_valuation()
    Portfolio-->>TradingEnv: $10,000
    
    Note over TradingEnv: Target: $5,000 BTC<br/>$5,000 USDT
    
    TradingEnv->>Portfolio: rebalance_to(position=0.5)
    
    Note over Portfolio: Current: $10,000 USDT<br/>Sell $5,000 USDT<br/>Buy $5,000 BTC<br/>Apply fees
    
    Portfolio-->>TradingEnv: Updated balances
    TradingEnv-->>Agent: observation, reward, done, info
```

Sources: [docs/source/environment_desc.rst:36-60](), [docs/source/rl_tutorial.rst:18-27]()

---

## Short Positions (Position < 0)

Short positions bet on the **decline** of the base asset by borrowing it and selling immediately.

### Short Position Mechanics

For a position of `-1` on BTC/USDT:

```mermaid
graph TB
    subgraph "Opening Short Position"
        START["Portfolio:<br/>$10,000 USDT"] 
        BORROW["Borrow $10,000<br/>worth of BTC"]
        SELL["Sell borrowed BTC<br/>for USDT"]
        END1["Portfolio:<br/>$20,000 USDT<br/>Debt: $10,000 BTC"]
    end
    
    subgraph "Closing Short Position (Price Down)"
        CLOSE_START["Price dropped 20%<br/>Portfolio: $20,000 USDT<br/>Debt: $10,000 BTC"]
        BUY["Buy $8,000 worth<br/>of BTC"]
        REPAY["Repay $10,000 BTC debt"]
        CLOSE_END["Portfolio:<br/>$12,000 USDT<br/>Profit: $2,000"]
    end
    
    subgraph "Closing Short Position (Price Up)"
        CLOSE_START2["Price rose 20%<br/>Portfolio: $20,000 USDT<br/>Debt: $10,000 BTC"]
        BUY2["Buy $12,000 worth<br/>of BTC"]
        REPAY2["Repay $10,000 BTC debt"]
        CLOSE_END2["Portfolio:<br/>$8,000 USDT<br/>Loss: $2,000"]
    end
    
    START --> BORROW --> SELL --> END1
    CLOSE_START --> BUY --> REPAY --> CLOSE_END
    CLOSE_START2 --> BUY2 --> REPAY2 --> CLOSE_END2
```

### Short Position Examples

| Position | BTC (% of PV) | USDT (% of PV) | Borrowed BTC (% of PV) | Description |
|----------|---------------|----------------|------------------------|-------------|
| **-0.5** | 0% | 150% | 50% | Moderate short |
| **-1** | 0% | 200% | 100% | Full portfolio short |
| **-2** | 0% | 300% | 200% | 2x leveraged short |
| **-5** | 0% | 600% | 500% | 5x leveraged short (very risky) |

### Borrowing Costs

Short positions incur borrowing interest:
- Configured via `borrow_interest_rate` parameter
- Applied at each timestep
- Reduces portfolio valuation over time
- Formula: `borrowed_value * (1 + borrow_interest_rate) ** time_steps`

### Liquidation Risk

Short positions can lead to **liquidation** if the base asset price increases significantly:

**Example:** Position = `-1` (100% short)
- If BTC price increases by 100%, the debt doubles in value
- Buying back the borrowed BTC requires 200% of original portfolio
- Portfolio valuation reaches zero → **Episode terminates**

Sources: [docs/source/environment_desc.rst:72-73](), [docs/source/rl_tutorial.rst:37-38]()

---

## Margin Positions (Position > 1)

Margin positions provide **leveraged long exposure** by borrowing the quote asset to purchase additional base asset.

### Margin Position Mechanics

For a position of `2` on BTC/USDT:

```mermaid
graph TB
    subgraph "Opening Margin Position"
        M_START["Portfolio:<br/>$10,000 USDT"]
        M_BORROW["Borrow $10,000 USDT"]
        M_BUY["Buy $20,000 worth<br/>of BTC"]
        M_END1["Portfolio:<br/>$20,000 BTC<br/>Debt: $10,000 USDT"]
    end
    
    subgraph "Closing Margin (Price Up)"
        M_CLOSE_START["Price rose 20%<br/>BTC value: $24,000<br/>Debt: $10,000 USDT"]
        M_SELL["Sell portion of BTC<br/>for $10,000 USDT"]
        M_REPAY["Repay $10,000 USDT debt"]
        M_CLOSE_END["Portfolio:<br/>$14,000 BTC value<br/>Profit: $4,000 (40%)"]
    end
    
    subgraph "Closing Margin (Price Down)"
        M_CLOSE_START2["Price dropped 20%<br/>BTC value: $16,000<br/>Debt: $10,000 USDT"]
        M_SELL2["Sell portion of BTC<br/>for $10,000 USDT"]
        M_REPAY2["Repay $10,000 USDT debt"]
        M_CLOSE_END2["Portfolio:<br/>$6,000 BTC value<br/>Loss: $4,000 (40%)"]
    end
    
    M_START --> M_BORROW --> M_BUY --> M_END1
    M_CLOSE_START --> M_SELL --> M_REPAY --> M_CLOSE_END
    M_CLOSE_START2 --> M_SELL2 --> M_REPAY2 --> M_CLOSE_END2
```

### Margin Position Examples

| Position | BTC (% of PV) | USDT (% of PV) | Borrowed USDT (% of PV) | Leverage | Description |
|----------|---------------|----------------|-------------------------|----------|-------------|
| **1.5** | 150% | 0% | 50% | 1.5x | Moderate leverage |
| **2** | 200% | 0% | 100% | 2x | Double leverage |
| **3** | 300% | 0% | 200% | 3x | Triple leverage |
| **5** | 500% | 0% | 400% | 5x | High leverage (very risky) |

### Leverage and Risk

**Amplified Returns:** Both gains and losses are multiplied by leverage factor.

**Liquidation Example:** Position = `2` (2x leverage)
- If BTC price drops by 50%, portfolio loses 100%
- Portfolio valuation reaches zero → **Episode terminates**

**General Rule:** Position `N` liquidates when price drops by `1/N * 100%`

```mermaid
graph LR
    P2["Position = 2<br/>(2x leverage)"] -->|"50% price drop"| L2["LIQUIDATED"]
    P3["Position = 3<br/>(3x leverage)"] -->|"33% price drop"| L3["LIQUIDATED"]
    P5["Position = 5<br/>(5x leverage)"] -->|"20% price drop"| L5["LIQUIDATED"]
    P10["Position = 10<br/>(10x leverage)"] -->|"10% price drop"| L10["LIQUIDATED"]
```

Sources: [docs/source/environment_desc.rst:74-75](), [docs/source/rl_tutorial.rst:38-44]()

---

## Position Transitions and Rebalancing

When the agent selects a new position, the environment automatically rebalances the portfolio.

### Transition Process

```mermaid
flowchart TD
    START["Agent selects<br/>position action"] --> MAP["Map action index<br/>to position value"]
    MAP --> CHECK{"Same as<br/>current position?"}
    CHECK -->|"Yes"| SKIP["Skip rebalancing"]
    CHECK -->|"No"| CALC["Calculate required<br/>trades"]
    
    CALC --> CLOSE{"Need to close<br/>borrowed positions?"}
    CLOSE -->|"Yes"| REPAY["Repay borrowed<br/>assets + interest"]
    CLOSE -->|"No"| TRADE
    
    REPAY --> TRADE["Execute trades<br/>to reach target"]
    TRADE --> FEES["Apply trading fees"]
    FEES --> BORROW{"Need to<br/>borrow?"}
    
    BORROW -->|"Yes"| LOAN["Borrow required<br/>assets"]
    BORROW -->|"No"| UPDATE
    
    LOAN --> UPDATE["Update portfolio<br/>state"]
    SKIP --> UPDATE
    UPDATE --> REWARD["Calculate reward<br/>based on PV change"]
    REWARD --> END["Return observation,<br/>reward, done, info"]
```

### Trading Fees

Trading fees are applied on each rebalancing operation:
- Configured via `trading_fees` parameter (e.g., 0.0001 = 0.01%)
- Applied to the traded volume
- Reduces portfolio valuation
- Example: Trading $1,000 with 0.01% fees costs $0.10

### Borrowing Interest

Borrowing interest accumulates while holding leveraged positions:
- Configured via `borrow_interest_rate` parameter
- Applied at each timestep
- Calculated on borrowed asset value
- Example: Borrowing $1,000 at 0.0003% per hour = $0.003 per hour

Sources: [docs/source/environment_desc.rst:30-75](), [docs/source/rl_tutorial.rst:140-142]()

---

## Configuration

### Defining Available Positions

Positions are configured via the `positions` parameter in `TradingEnv`:

```python
# Basic positions only (no leverage)
positions = [0, 0.5, 1]

# Include short selling
positions = [-1, 0, 1]

# Include margin trading
positions = [0, 1, 2]

# Full range with partial positions
positions = [-1, -0.5, 0, 0.25, 0.5, 0.75, 1, 1.5, 2]

# High leverage (risky)
positions = [-5, -2, -1, 0, 1, 2, 5]
```

**Default:** `positions = [-1, 0, 1]`

### Action Space Mapping

The action space is `Discrete(n)` where `n = len(positions)`:

| Action Index | Position Value | Portfolio Allocation |
|--------------|---------------|---------------------|
| 0 | positions[0] | First position in list |
| 1 | positions[1] | Second position in list |
| ... | ... | ... |
| n-1 | positions[n-1] | Last position in list |

**Example:**
```python
positions = [-1, 0, 0.5, 1, 2]
# Action 0 → Position -1 (100% short)
# Action 1 → Position 0 (all quote asset)
# Action 2 → Position 0.5 (50% each)
# Action 3 → Position 1 (all base asset)
# Action 4 → Position 2 (2x margin)
```

### Initial Position

The initial portfolio position at episode start:
- Configured via `initial_position` parameter
- Default: `1` (all base asset)
- Must be one of the values in `positions` list

```python
env = gym.make("TradingEnv",
    df=df,
    positions=[-1, 0, 1],
    initial_position=0,  # Start with all quote asset
    trading_fees=0.0001,
    borrow_interest_rate=0.0003/100
)
```

Sources: [docs/source/environment_desc.rst:25-27](), [docs/source/rl_tutorial.rst:136-142]()

---

## Episode Termination Due to Position Risk

Episodes can terminate prematurely when leveraged positions cause portfolio liquidation.

### Termination Conditions

```mermaid
flowchart TD
    STEP["Environment step"] --> CHECK_END{"Reached end<br/>of data?"}
    CHECK_END -->|"Yes"| TRUNCATE["truncated = True<br/>done = False"]
    CHECK_END -->|"No"| CHECK_PV{"Portfolio<br/>valuation <= 0?"}
    
    CHECK_PV -->|"Yes"| LIQUIDATE["done = True<br/>truncated = False<br/>LIQUIDATED"]
    CHECK_PV -->|"No"| CONTINUE["Continue episode"]
    
    TRUNCATE --> RETURN["Return to agent"]
    LIQUIDATE --> RETURN
    CONTINUE --> RETURN
```

### Liquidation Scenarios

**Scenario 1: Short Position with Price Increase**
- Position: `-1` (100% short)
- Price increases by 100%
- Portfolio valuation drops to zero
- Episode terminates with `done=True`

**Scenario 2: Margin Position with Price Decrease**
- Position: `2` (2x margin)
- Price decreases by 50%
- Portfolio valuation drops to zero
- Episode terminates with `done=True`

**Scenario 3: High Leverage**
- Position: `10` (10x margin)
- Price decreases by 10%
- Portfolio valuation drops to zero
- Episode terminates with `done=True`

### Return Values on Termination

| Condition | `done` | `truncated` | Meaning |
|-----------|--------|-------------|---------|
| Portfolio ≤ 0 | `True` | `False` | Liquidation (position risk) |
| End of data | `False` | `True` | Normal episode completion |
| Otherwise | `False` | `False` | Episode continues |

Sources: [docs/source/environment_desc.rst:117-124](), [docs/source/rl_tutorial.rst:42-44]()

---

## Position System Architecture

### Code Structure

```mermaid
graph TB
    subgraph "User Interaction"
        AGENT["RL Agent"]
        CONFIG["positions parameter"]
    end
    
    subgraph "TradingEnv"
        ENV["TradingEnv class"]
        ACTION_SPACE["action_space<br/>(Discrete)"]
        STEP["step() method"]
    end
    
    subgraph "Position Management"
        PORTFOLIO["Portfolio class"]
        TARGET["TargetPortfolio class"]
        REBALANCE["rebalance logic"]
    end
    
    subgraph "State Tracking"
        HISTORY["History object"]
        POSITION_LOG["position history"]
    end
    
    CONFIG -->|"defines available<br/>positions"| ENV
    AGENT -->|"action index"| STEP
    
    STEP -->|"maps to position"| ACTION_SPACE
    ACTION_SPACE -->|"position value"| TARGET
    TARGET -->|"calculates trades"| REBALANCE
    REBALANCE -->|"updates balances"| PORTFOLIO
    
    PORTFOLIO -->|"current state"| HISTORY
    STEP -->|"logs position"| POSITION_LOG
    POSITION_LOG --> HISTORY
    
    HISTORY -->|"used in<br/>observations"| STEP
    PORTFOLIO -->|"calculates<br/>valuation"| STEP
```

### Key Implementation Components

| Component | Location Pattern | Responsibility |
|-----------|-----------------|----------------|
| **TradingEnv** | `src/gym_trading_env/environments.py` | Main environment, action mapping |
| **Portfolio** | `src/gym_trading_env/` | Asset management, valuation |
| **TargetPortfolio** | `src/gym_trading_env/` | Position target calculations |
| **History** | `src/gym_trading_env/` | State tracking, position logging |

### Position in Observation Space

The current position is included in the observation as a dynamic feature:

- **Last target position:** The position the agent selected in the previous step
- **Current real position:** The actual portfolio allocation (may differ due to price changes)

These are appended to the static features from the DataFrame to form the complete observation vector.

Sources: [docs/source/environment_desc.rst:76-106](), [docs/source/rl_tutorial.rst:122-125]()

---

## Summary

The position system in Gym-Trading-Env provides:

✓ **Direct position specification** rather than incremental BUY/SELL actions  
✓ **Flexible allocations** from unleveraged (0-1) to leveraged (>1 or <0)  
✓ **Automatic rebalancing** with configurable fees and interest rates  
✓ **Realistic risk mechanics** with liquidation when portfolio reaches zero  
✓ **Configurable position sets** tailored to specific trading strategies  

This design simplifies RL agent development by providing explicit, absolute portfolio targets while supporting complex trading operations like short selling and margin trading through a unified interface.

---

# Page: Reward Functions

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.rst](docs/source/customization.rst)
- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)

</details>



## Purpose and Scope

This page explains the reward function system in Gym-Trading-Env, including the default implementation and how to define custom reward functions. Rewards are the signal that drives reinforcement learning agents to learn profitable trading strategies.

For detailed guidance on implementing advanced custom reward functions, see [Custom Reward Functions](#8.1). For information on tracking additional performance indicators beyond rewards, see [Performance Metrics](#5.4). For details on accessing historical state data used in reward calculations, see [History Object](#8.4).

---

## Role in Reinforcement Learning

The reward function is the objective that RL agents optimize during training. At each timestep, the environment calculates a scalar reward value based on the agent's actions and the resulting portfolio state. The agent's goal is to maximize cumulative rewards over the episode.

In trading environments, reward design is critical because it directly shapes trading behavior. Different reward functions can encourage different strategies:
- Risk-averse vs. risk-seeking behavior
- Short-term gains vs. long-term growth
- Transaction cost awareness
- Drawdown minimization

**Sources:** [docs/source/environment_desc.rst:107-110]()

---

## Default Reward Function

The default reward function implements **logarithmic portfolio returns**, calculated as the log ratio of portfolio valuations between consecutive timesteps:

```
r_t = ln(p_t / p_{t-1})
```

Where:
- `r_t` is the reward at timestep t
- `p_t` is the portfolio valuation at timestep t
- `p_{t-1}` is the portfolio valuation at timestep t-1

### Advantages of Logarithmic Returns

| Property | Benefit |
|----------|---------|
| **Time-additive** | Cumulative log returns equal the log of total return |
| **Symmetry** | Equivalent magnitude for gains and losses (e.g., +10% and -10% have equal absolute log returns) |
| **Normalized scale** | Keeps reward magnitudes bounded and stable across different market conditions |
| **Compound-aware** | Naturally accounts for compounding effects |

### Implementation

The default reward is computed using the `History` object to access portfolio valuations:

```python
def default_reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

This function:
1. Retrieves the current portfolio valuation: `history["portfolio_valuation", -1]`
2. Retrieves the previous portfolio valuation: `history["portfolio_valuation", -2]`
3. Computes the logarithmic return

**Sources:** [docs/source/environment_desc.rst:107-110](), [docs/source/customization.rst:4-20]()

---

## Reward Calculation Flow

The following diagram shows how rewards are calculated during the environment step cycle:

```mermaid
graph TB
    subgraph "TradingEnv.step(action)"
        A["1. Execute Action"]
        B["2. Update Portfolio State"]
        C["3. Update History Object"]
        D["4. Call reward_function(history)"]
        E["5. Return (obs, reward, terminated, truncated, info)"]
    end
    
    subgraph "reward_function"
        F["Access History Data"]
        G["history['portfolio_valuation', -1]"]
        H["history['portfolio_valuation', -2]"]
        I["Compute Reward"]
    end
    
    subgraph "History Object"
        J["portfolio_valuation"]
        K["position"]
        L["portfolio_distribution"]
        M["Other State Variables"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> F
    F --> G
    F --> H
    G --> I
    H --> I
    I --> E
    
    G -.-> J
    H -.-> J
    F -.-> K
    F -.-> L
    F -.-> M
```

**Sources:** [docs/source/customization.rst:4-20]()

---

## Custom Reward Functions

### Function Signature

All reward functions must follow this signature:

```python
def reward_function(history: History) -> float:
    """
    Calculate reward based on historical state.
    
    Parameters
    ----------
    history : History
        History object containing episode state data
        
    Returns
    -------
    float
        Scalar reward value for the current timestep
    """
    pass
```

The function receives a `History` object and returns a single float value.

### Passing Custom Rewards to TradingEnv

Custom reward functions are passed as a parameter when creating the environment:

```python
import gymnasium as gym
import numpy as np

def my_reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])

env = gym.make("TradingEnv",
    df=df,
    reward_function=my_reward_function,
    # ... other parameters
)
```

**Sources:** [docs/source/customization.rst:4-20]()

---

## Example Reward Strategies

The following table shows common reward function strategies:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| **Logarithmic Return** | Default strategy, log of portfolio return | `np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])` |
| **Simple Return** | Raw percentage return | `history["portfolio_valuation", -1] / history["portfolio_valuation", -2] - 1` |
| **Risk-Adjusted Return** | Return scaled by volatility | Compute return divided by rolling standard deviation of returns |
| **Sharpe-based** | Penalize volatility | `(return - risk_free_rate) / volatility` |
| **Transaction-aware** | Penalize position changes | `return - fee_penalty * position_changed` |
| **Drawdown-aware** | Penalize portfolio drops | `return - drawdown_penalty * max(0, peak - current)` |

### Example: Simple Return Reward

```python
def simple_return_reward(history):
    """Raw percentage return without logarithm."""
    return history["portfolio_valuation", -1] / history["portfolio_valuation", -2] - 1.0
```

### Example: Transaction-Penalized Reward

```python
def transaction_penalized_reward(history):
    """Penalize frequent position changes to discourage overtrading."""
    base_reward = np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
    
    # Check if position changed
    position_changed = history["position", -1] != history["position", -2]
    transaction_penalty = 0.001 if position_changed else 0.0
    
    return base_reward - transaction_penalty
```

**Sources:** [docs/source/customization.rst:4-20]()

---

## Accessing Historical Data

The `History` object provides access to all tracked state variables using a dictionary-like interface:

```python
def example_reward(history):
    # Access current values (index -1)
    current_valuation = history["portfolio_valuation", -1]
    current_position = history["position", -1]
    
    # Access previous values (index -2, -3, etc.)
    previous_valuation = history["portfolio_valuation", -2]
    
    # Access multiple timesteps
    last_5_valuations = [history["portfolio_valuation", i] for i in range(-5, 0)]
    
    # Compute reward
    return compute_custom_reward(current_valuation, previous_valuation, current_position)
```

### Available History Keys

The History object tracks these default variables:

| Key | Description | Type |
|-----|-------------|------|
| `portfolio_valuation` | Total portfolio value in base currency | float |
| `position` | Current position taken by agent | float |
| `real_position` | Actual position after execution | float |
| `portfolio_distribution` | Asset allocation percentages | dict |
| `date` | Timestamp of current step | datetime |

For a complete reference of History functionality, see [History Object](#8.4).

**Sources:** [docs/source/customization.rst:4-20]()

---

## Component Mapping to Code

The following diagram maps the reward function system to actual code entities:

```mermaid
graph TB
    subgraph "gym_trading_env/environments.py"
        ENV["TradingEnv.__init__()"]
        STEP["TradingEnv.step()"]
        REWARD_PARAM["self.reward_function parameter"]
    end
    
    subgraph "User Code"
        CUSTOM_FUNC["def custom_reward_function(history)"]
        MAKE["gym.make('TradingEnv', reward_function=...)"]
    end
    
    subgraph "gym_trading_env/utils/history.py"
        HIST_CLASS["History class"]
        HIST_GETITEM["History.__getitem__(key, index)"]
    end
    
    MAKE -->|"passes"| CUSTOM_FUNC
    CUSTOM_FUNC -->|"stored in"| REWARD_PARAM
    ENV -->|"accepts"| REWARD_PARAM
    STEP -->|"calls"| REWARD_PARAM
    STEP -->|"passes"| HIST_CLASS
    REWARD_PARAM -->|"receives"| HIST_CLASS
    CUSTOM_FUNC -->|"uses"| HIST_GETITEM
```

**Sources:** [docs/source/customization.rst:4-20]()

---

## Best Practices

### 1. Keep Rewards Normalized

Ensure reward magnitudes remain relatively stable across different market conditions:

```python
def normalized_reward(history):
    """Clip extreme values to prevent gradient instability."""
    raw_return = history["portfolio_valuation", -1] / history["portfolio_valuation", -2] - 1.0
    return np.clip(raw_return, -0.1, 0.1)  # Clip to ±10%
```

### 2. Consider Transaction Costs

Account for trading fees and slippage in your reward function to encourage realistic behavior:

```python
def cost_aware_reward(history):
    """Include implicit transaction costs from position changes."""
    base_reward = np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
    
    # The environment already applies explicit fees, but you might want
    # to add additional penalties for frequent trading
    position_changed = history["position", -1] != history["position", -2]
    
    return base_reward - (0.0005 if position_changed else 0.0)
```

### 3. Avoid Look-Ahead Bias

Only use historical data available up to the current timestep. Do not access future information:

```python
def valid_reward(history):
    """Uses only past and current data."""
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])

# INVALID - Do not do this:
def invalid_reward(history):
    """WRONG: Accesses future data that wouldn't be available in real trading."""
    future_price = history["close", 0]  # This is a bug!
    return compute_reward_with_future_knowledge(future_price)
```

### 4. Test Reward Functions Independently

Validate your reward function produces expected values before training:

```python
def test_reward_function():
    """Test reward function logic."""
    env = gym.make("TradingEnv", df=df, reward_function=my_custom_reward)
    obs, info = env.reset()
    
    # Run a few steps and print rewards
    for i in range(10):
        action = env.action_space.sample()
        obs, reward, terminated, truncated, info = env.step(action)
        print(f"Step {i}: reward={reward:.6f}")
        
        if terminated or truncated:
            break
```

### 5. Document Reward Design Choices

Always document the rationale behind your reward function:

```python
def sharpe_inspired_reward(history):
    """
    Sharpe-inspired reward that balances return and volatility.
    
    Design rationale:
    - Encourages consistent returns over volatile gains
    - Uses rolling 20-step window for volatility estimation
    - Risk-free rate assumed to be 0 for simplicity
    
    Parameters tested:
    - Window size: 20 steps performed best empirically
    - Volatility scaling: 1.0 (no additional scaling needed)
    """
    window_size = 20
    returns = [history["portfolio_valuation", i] / history["portfolio_valuation", i-1] - 1 
               for i in range(-window_size, 0)]
    
    mean_return = np.mean(returns)
    volatility = np.std(returns) + 1e-8  # Avoid division by zero
    
    return mean_return / volatility
```

**Sources:** [docs/source/customization.rst:4-20]()

---

## Integration with Training Loop

The reward function integrates seamlessly with standard Gymnasium training loops:

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant reward_function
    participant History
    
    Agent->>TradingEnv: step(action)
    TradingEnv->>TradingEnv: Execute action
    TradingEnv->>TradingEnv: Update portfolio state
    TradingEnv->>History: Record new state
    TradingEnv->>reward_function: Call with history
    reward_function->>History: Access portfolio_valuation[-1]
    History-->>reward_function: Current valuation
    reward_function->>History: Access portfolio_valuation[-2]
    History-->>reward_function: Previous valuation
    reward_function->>reward_function: Compute reward
    reward_function-->>TradingEnv: Return reward value
    TradingEnv-->>Agent: (obs, reward, terminated, truncated, info)
```

**Sources:** [docs/source/customization.rst:4-20]()

---

## Summary

The reward function is a critical component that defines the optimization objective for RL agents in Gym-Trading-Env. The default logarithmic return implementation provides a stable, normalized signal suitable for many trading scenarios. Custom reward functions can be easily implemented by defining a function that takes the `History` object and returns a scalar reward.

Key points:
- Default reward: `ln(portfolio_valuation_t / portfolio_valuation_{t-1})`
- Custom rewards access historical state via the `History` object
- Reward functions are passed to `TradingEnv` via the `reward_function` parameter
- Best practices include normalization, transaction cost awareness, and avoiding look-ahead bias

For detailed customization examples, see [Custom Reward Functions](#8.1). For tracking additional performance indicators, see [Performance Metrics](#5.4).

**Sources:** [docs/source/environment_desc.rst:107-110](), [docs/source/customization.rst:4-20]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.rst](docs/source/customization.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



This page documents the performance metrics system in Gym-Trading-Env, which allows tracking and evaluating agent performance through both built-in and custom metrics. The metrics system computes summary statistics at the end of each episode and can display or return them for logging purposes.

For information about reward functions that guide agent learning during episodes, see [Reward Functions](#5.3). For details on the History object used to compute metrics, see [History Object](#8.4).

## Overview of the Metrics System

The metrics system in Gym-Trading-Env provides a framework for evaluating trading agent performance at the episode level. Metrics are distinct from step-level rewards: while rewards guide the agent's learning process during the episode, metrics provide summary statistics computed after episode termination for evaluation and logging purposes.

```mermaid
graph LR
    subgraph "Episode Execution"
        RESET["reset()"]
        STEP["step() loop"]
        DONE["Episode ends<br/>(done or truncated)"]
    end
    
    subgraph "Metrics System"
        CALC["calculate_metrics()"]
        STORE["results_metrics dict"]
        LOG["log()<br/>(if verbose > 0)"]
        GET["get_metrics()"]
    end
    
    subgraph "Metric Definitions"
        BUILTIN["Built-in:<br/>Market Return<br/>Portfolio Return"]
        CUSTOM["Custom metrics<br/>via add_metric()"]
    end
    
    RESET --> STEP
    STEP --> DONE
    DONE --> CALC
    BUILTIN --> CALC
    CUSTOM --> CALC
    CALC --> STORE
    STORE --> LOG
    STORE --> GET
    
    GET --> EXTERNAL["External logging<br/>systems"]
```

**Sources:** [src/gym_trading_env/environments.py:125-294](), [docs/source/customization.rst:22-70]()

## Built-in Performance Metrics

The TradingEnv automatically computes two core metrics at the end of each episode:

| Metric Name | Description | Calculation | Format |
|-------------|-------------|-------------|--------|
| **Market Return** | Buy-and-hold return of the underlying asset | `(close_price_final / close_price_initial - 1) * 100` | Percentage string (e.g., "25.30%") |
| **Portfolio Return** | Total return of the agent's portfolio | `(portfolio_value_final / portfolio_value_initial - 1) * 100` | Percentage string (e.g., "45.24%") |

These metrics provide a baseline comparison: an agent should ideally outperform the market return to justify its trading strategy.

### Implementation Details

The built-in metrics are computed in the `calculate_metrics()` method, which is automatically called when an episode terminates:

```mermaid
sequenceDiagram
    participant Agent
    participant Env["TradingEnv"]
    participant History["History Object"]
    participant Metrics["results_metrics dict"]
    
    Agent->>Env: step(action)
    Env->>Env: Check termination<br/>(done or truncated)
    
    alt Episode Terminated
        Env->>Env: calculate_metrics()
        Env->>History: Get initial values<br/>['data_close', 0]<br/>['portfolio_valuation', 0]
        Env->>History: Get final values<br/>['data_close', -1]<br/>['portfolio_valuation', -1]
        Env->>Metrics: Store Market Return
        Env->>Metrics: Store Portfolio Return
        
        loop For each custom metric
            Env->>Env: Execute metric function
            Env->>Metrics: Store custom metric
        end
        
        Env->>Env: log()<br/>(if verbose > 0)
    end
    
    Env->>Agent: Return obs, reward, done, truncated, info
```

**Sources:** [src/gym_trading_env/environments.py:269-271](), [src/gym_trading_env/environments.py:279-286]()

## Metric Calculation Lifecycle

Metrics follow a specific lifecycle within the environment:

```mermaid
stateDiagram-v2
    [*] --> Initialization: env = gym.make(...)
    Initialization --> MetricsRegistration: env.add_metric()
    MetricsRegistration --> MetricsRegistration: Add more metrics
    MetricsRegistration --> EpisodeStart: env.reset()
    
    EpisodeStart --> StepExecution: env.step()
    StepExecution --> StepExecution: Continue episode
    StepExecution --> MetricsCalculation: done or truncated
    
    MetricsCalculation --> ResultsStorage: Store in results_metrics
    ResultsStorage --> LogDisplay: log() if verbose > 0
    ResultsStorage --> ProgrammaticAccess: get_metrics()
    
    LogDisplay --> EpisodeStart: Next episode
    ProgrammaticAccess --> EpisodeStart: Next episode
    
    note right of MetricsRegistration
        log_metrics list populated
        with metric definitions
    end note
    
    note right of MetricsCalculation
        calculate_metrics() called
        Computes built-in + custom
    end note
```

### Key Implementation Points

1. **Initialization**: The `log_metrics` list is initialized as an empty list when the environment is created ([src/gym_trading_env/environments.py:125]()).

2. **Registration**: Custom metrics are added via `add_metric()` before training begins ([src/gym_trading_env/environments.py:274-278]()).

3. **Calculation**: Metrics are computed only at episode termination, accessed via the `calculate_metrics()` method ([src/gym_trading_env/environments.py:279-286]()).

4. **Storage**: Results are stored in the `results_metrics` dictionary as instance attributes ([src/gym_trading_env/environments.py:280]()).

**Sources:** [src/gym_trading_env/environments.py:125-294](), [src/gym_trading_env/environments.py:269-272]()

## Adding Custom Metrics

Custom metrics are added using the `add_metric(name, function)` method. The method signature and structure:

```mermaid
classDiagram
    class TradingEnv {
        +log_metrics: list
        +results_metrics: dict
        +add_metric(name: str, function: callable)
        +calculate_metrics()
        +get_metrics() dict
        +log()
    }
    
    class MetricDefinition {
        +name: str
        +function: callable
    }
    
    class History {
        +__getitem__(key)
        +columns
    }
    
    TradingEnv "1" --> "*" MetricDefinition: stores in log_metrics
    MetricDefinition --> History: function receives
    
    note for MetricDefinition "Dictionary with 'name' and 'function' keys"
    note for History "Passed to metric function\nfor computation"
```

### Method Signature

The `add_metric()` method accepts two parameters:

- **`name`** (str): The display name for the metric in logs and returned dictionary
- **`function`** (callable): A function that takes a `History` object and returns a computed value

The function is stored in the `log_metrics` list as a dictionary:

```python
{
    'name': name,
    'function': function
}
```

### Example Custom Metrics

Common custom metrics that can be added:

```mermaid
graph TB
    subgraph "Trading Activity Metrics"
        POS_CHANGES["Position Changes<br/>Count position transitions"]
        TRADE_FREQ["Trade Frequency<br/>Trades per episode"]
    end
    
    subgraph "Risk Metrics"
        MAX_DD["Maximum Drawdown<br/>Largest peak-to-trough decline"]
        VOLATILITY["Portfolio Volatility<br/>Standard deviation of returns"]
    end
    
    subgraph "Episode Characteristics"
        EP_LENGTH["Episode Length<br/>Number of steps"]
        AVG_POS["Average Position<br/>Mean position held"]
    end
    
    subgraph "History Object"
        HIST["history['position']<br/>history['portfolio_valuation']<br/>history['reward']<br/>..."]
    end
    
    HIST --> POS_CHANGES
    HIST --> TRADE_FREQ
    HIST --> MAX_DD
    HIST --> VOLATILITY
    HIST --> EP_LENGTH
    HIST --> AVG_POS
```

Examples from the documentation:

```python
# Position Changes: Count how many times the position changed
env.add_metric('Position Changes', 
    lambda history: np.sum(np.diff(history['position']) != 0))

# Episode Length: Total number of steps
env.add_metric('Episode Length', 
    lambda history: len(history['position']))
```

**Sources:** [src/gym_trading_env/environments.py:274-278](), [docs/source/customization.rst:31-50]()

## Accessing Metric Values

### Console Display (Verbose Mode)

When the `verbose` parameter is set to 1 or higher during environment initialization, metrics are automatically printed to the console at the end of each episode:

```mermaid
flowchart LR
    TERM["Episode<br/>Terminates"] --> CALC["calculate_metrics()"]
    CALC --> CHECK{"verbose > 0?"}
    CHECK -->|Yes| LOG["log()<br/>Print to console"]
    CHECK -->|No| SKIP["Skip display"]
    LOG --> FORMAT["Format:<br/>Key : Value | Key : Value"]
    
    FORMAT --> EXAMPLE["Example output:<br/>Market Return : 25.30%<br/>Portfolio Return : 45.24%<br/>Position Changes : 28417"]
```

The `log()` method implementation iterates through the `results_metrics` dictionary and formats the output ([src/gym_trading_env/environments.py:289-294]()).

### Programmatic Access

For integration with external logging systems, metrics can be accessed programmatically using `get_metrics()`:

```mermaid
sequenceDiagram
    participant Train["Training Loop"]
    participant Env["TradingEnv"]
    participant Logger["External Logger<br/>(TensorBoard, W&B, etc.)"]
    
    Train->>Env: step(action)
    Env->>Train: obs, reward, done, truncated, info
    
    alt Episode Done
        Train->>Env: get_metrics()
        Env->>Train: results_metrics dict
        Train->>Logger: Log metrics
        Logger->>Logger: Store/visualize
    end
```

The `get_metrics()` method returns the `results_metrics` dictionary containing all computed metrics ([src/gym_trading_env/environments.py:287-288]()):

```python
{
    "Market Return": "25.30%",
    "Portfolio Return": "45.24%",
    "Position Changes": 28417,
    "Episode Length": 33087
}
```

**Important**: Metrics are only available after episode termination. Calling `get_metrics()` mid-episode will return stale or empty results.

**Sources:** [src/gym_trading_env/environments.py:287-294](), [docs/source/customization.rst:52-68]()

## The History Object in Metric Computation

All metric functions (both built-in and custom) receive the `History` object as their parameter. The History object provides access to the complete episode trajectory:

```mermaid
graph TB
    subgraph "History Object Interface"
        GETITEM["__getitem__(key)<br/>Access via history[column, index]"]
        COLUMNS["columns property<br/>List available data"]
    end
    
    subgraph "Accessible Data"
        TRADING["Trading Data:<br/>position<br/>real_position<br/>position_index"]
        PORTFOLIO["Portfolio Data:<br/>portfolio_valuation<br/>portfolio_distribution"]
        MARKET["Market Data:<br/>data_close<br/>data_open<br/>data_high, data_low"]
        EPISODE["Episode Data:<br/>step<br/>idx<br/>date<br/>reward"]
    end
    
    subgraph "Indexing Schemes"
        POSITIVE["Positive: history['position', 0]<br/>First step"]
        NEGATIVE["Negative: history['position', -1]<br/>Last step"]
        SLICE["Slice: history['reward', :]<br/>All steps"]
    end
    
    GETITEM --> TRADING
    GETITEM --> PORTFOLIO
    GETITEM --> MARKET
    GETITEM --> EPISODE
    
    TRADING --> POSITIVE
    PORTFOLIO --> NEGATIVE
    MARKET --> SLICE
```

### Common History Access Patterns for Metrics

| Pattern | Example | Use Case |
|---------|---------|----------|
| Initial value | `history['portfolio_valuation', 0]` | Starting portfolio value |
| Final value | `history['portfolio_valuation', -1]` | Ending portfolio value |
| Previous value | `history['portfolio_valuation', -2]` | Second-to-last value |
| All values | `history['reward', :]` | Full trajectory array |
| Length | `len(history['position'])` | Episode duration |

### Built-in Metrics Implementation

The default metrics demonstrate History object usage:

```python
# Market Return calculation
market_return = (history['data_close', -1] / history['data_close', 0] - 1) * 100

# Portfolio Return calculation
portfolio_return = (history['portfolio_valuation', -1] / 
                   history['portfolio_valuation', 0] - 1) * 100
```

**Sources:** [src/gym_trading_env/environments.py:281-283](), [src/gym_trading_env/utils/history.py]()

## Integration with Training Workflows

Metrics integrate seamlessly with common RL training workflows:

```mermaid
flowchart TB
    subgraph "Environment Setup"
        CREATE["env = gym.make('TradingEnv', ...)"]
        ADD_METRICS["env.add_metric('name', function)<br/>env.add_metric('name2', function2)"]
    end
    
    subgraph "Training Loop"
        RESET["obs, info = env.reset()"]
        STEP["obs, reward, done, truncated, info = env.step(action)"]
        CHECK_DONE{"done or<br/>truncated?"}
    end
    
    subgraph "Metrics Processing"
        AUTO_CALC["Automatic:<br/>calculate_metrics()<br/>log()"]
        MANUAL_GET["Manual:<br/>metrics = env.get_metrics()"]
        LOGGER["Log to external system:<br/>tensorboard.add_scalars()<br/>wandb.log()"]
    end
    
    CREATE --> ADD_METRICS
    ADD_METRICS --> RESET
    RESET --> STEP
    STEP --> CHECK_DONE
    CHECK_DONE -->|No| STEP
    CHECK_DONE -->|Yes| AUTO_CALC
    AUTO_CALC --> MANUAL_GET
    MANUAL_GET --> LOGGER
    LOGGER --> RESET
```

### Example Integration Patterns

**With TensorBoard:**
```python
obs, info = env.reset()
done = False
while not done:
    action = agent.get_action(obs)
    obs, reward, done, truncated, info = env.step(action)
    
if done or truncated:
    metrics = env.get_metrics()
    for key, value in metrics.items():
        # Parse percentage strings if needed
        writer.add_scalar(f'Episode/{key}', value, episode_num)
```

**With Weights & Biases:**
```python
if done or truncated:
    wandb.log({
        f"episode/{k}": v 
        for k, v in env.get_metrics().items()
    })
```

**Sources:** [src/gym_trading_env/environments.py:269-272](), [docs/source/customization.rst:52-59]()

## Metric Computation Flow

The complete flow from metric registration to computation:

```mermaid
flowchart TD
    START["Environment Initialization"] --> INIT_LIST["log_metrics = []<br/>Line 125"]
    
    INIT_LIST --> ADD_PHASE["Metric Registration Phase"]
    ADD_PHASE --> ADD1["add_metric(name1, func1)"]
    ADD1 --> APPEND1["log_metrics.append(<br/>{'name': name1, 'function': func1})<br/>Lines 275-278"]
    APPEND1 --> ADD2["add_metric(name2, func2)"]
    ADD2 --> APPEND2["log_metrics.append(...)<br/>Lines 275-278"]
    
    APPEND2 --> TRAINING["Training Phase<br/>Multiple Episodes"]
    
    TRAINING --> EPISODE_END{"Episode<br/>Terminates?<br/>Lines 269-271"}
    EPISODE_END -->|Yes| CALC_START["calculate_metrics()<br/>Line 279"]
    
    CALC_START --> INIT_DICT["results_metrics = {}<br/>Line 280"]
    INIT_DICT --> BUILTIN["Add Built-in Metrics:<br/>Market Return<br/>Portfolio Return<br/>Lines 281-283"]
    
    BUILTIN --> LOOP_START{"For metric in<br/>log_metrics<br/>Lines 285-286"}
    LOOP_START -->|More metrics| EXEC_FUNC["Execute metric['function']<br/>(history)"]
    EXEC_FUNC --> STORE["results_metrics[name] = result"]
    STORE --> LOOP_START
    
    LOOP_START -->|Done| OUTPUT["Metrics Available"]
    OUTPUT --> LOG_CHECK{"verbose > 0?<br/>Lines 289-294"}
    LOG_CHECK -->|Yes| PRINT["Print to console"]
    LOG_CHECK -->|No| SKIP["No display"]
    
    PRINT --> ACCESSIBLE["Accessible via<br/>get_metrics()"]
    SKIP --> ACCESSIBLE
    
    ACCESSIBLE --> TRAINING
    
    EPISODE_END -->|No| TRAINING
```

**Sources:** [src/gym_trading_env/environments.py:125-294]()

## Best Practices

### Metric Function Design

1. **Return Type Consistency**: Prefer strings for display metrics to avoid formatting issues
   ```python
   # Good: Consistent string return
   lambda history: f"{value:.2f}%"
   
   # Also valid: Numeric for downstream processing
   lambda history: float_value
   ```

2. **Error Handling**: Handle edge cases (empty history, division by zero)
   ```python
   lambda history: (
       len(history['position']) if len(history['position']) > 0 else 0
   )
   ```

3. **Performance**: Keep metric functions computationally lightweight since they run at every episode end

### Organization

- Add all metrics before training begins
- Group related metrics logically
- Use descriptive names that clearly indicate what is measured
- Document custom metric meanings for reproducibility

**Sources:** [docs/source/customization.rst:46-50](), [src/gym_trading_env/environments.py:274-286]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/multi_datasets.rst](docs/source/multi_datasets.rst)
- [docs/source/vectorize_env.rst](docs/source/vectorize_env.rst)

</details>



## Purpose and Scope

This section covers advanced capabilities of Gym-Trading-Env that enable sophisticated trading strategies and improved training performance. These features build upon the core functionality documented in [Trading Environments](#3) and [Training RL Agents](#5).

**Covered Topics:**
- Multi-dataset training for improved generalization ([Section 6.1](#6.1))
- Vectorized environment execution for parallel training ([Section 6.2](#6.2))
- Complex trading operations including short selling and margin ([Section 6.3](#6.3))
- Limit order systems for advanced order execution ([Section 6.4](#6.4))

**Prerequisites:** Familiarity with basic environment usage (see [Quick Start Tutorial](#2.2)) and core concepts (see [Core Concepts](#2.3)).

---

## Overview of Advanced Capabilities

The advanced features in Gym-Trading-Env address three primary concerns in reinforcement learning for trading:

1. **Overfitting Prevention**: Single-dataset training leads to agents that memorize specific market patterns rather than learning generalizable strategies. Multi-dataset environments mitigate this by rotating through multiple market datasets.

2. **Training Efficiency**: Standard sequential training is slow. Vectorized environments parallelize execution across multiple CPU cores, significantly reducing wall-clock training time.

3. **Strategy Complexity**: Real trading involves sophisticated operations beyond simple buy/hold positions. The framework supports short selling, margin trading, interest calculations, and limit orders to model realistic trading scenarios.

### Feature Comparison

| Feature | Use Case | Performance Impact | Complexity |
|---------|----------|-------------------|------------|
| Multi-Dataset Training | Prevent overfitting, improve generalization | Minimal overhead | Low |
| Vectorized Environments | Accelerate training with parallel execution | 2-8x speedup (CPU-dependent) | Low |
| Complex Trading Operations | Model realistic margin, short positions | Slight overhead for interest calculations | Medium |
| Limit Orders | Execute conditional trades, avoid slippage | Additional state tracking | Medium |

Sources: [docs/source/multi_datasets.rst:1-85](), [docs/source/vectorize_env.rst:1-66]()

---

## System Architecture: Advanced Features

```mermaid
graph TB
    subgraph "Core Environment"
        TE["TradingEnv<br/>Single Dataset"]
        P["Portfolio<br/>Asset Management"]
        H["History<br/>State Tracking"]
    end
    
    subgraph "Multi-Dataset System"
        MDE["MultiDatasetTradingEnv<br/>Dataset Rotation"]
        DL["Dataset Loader<br/>glob pattern matching"]
        PP["Preprocess Function<br/>Optional transform"]
        DS1["Dataset 1<br/>.pkl file"]
        DS2["Dataset 2<br/>.pkl file"]
        DSN["Dataset N<br/>.pkl file"]
    end
    
    subgraph "Vectorization Layer"
        VE["gym.vector.make()<br/>or SyncVectorEnv"]
        ENV1["Environment Instance 1"]
        ENV2["Environment Instance 2"]
        ENVN["Environment Instance N"]
    end
    
    subgraph "Complex Operations"
        POS["Position System<br/>Long/Short/Margin"]
        BORROW["Borrowing Mechanics<br/>Asset & Fiat"]
        INT["Interest Calculation<br/>Per-step accrual"]
        FEES["Transaction Fees<br/>Configurable rates"]
    end
    
    subgraph "Limit Order System"
        LO["Limit Orders<br/>Conditional execution"]
        TP["TargetPortfolio<br/>Desired allocation"]
        EXEC["Order Execution<br/>Price-based triggers"]
    end
    
    TE -->|"Inherits from"| MDE
    MDE -->|"Loads datasets"| DL
    DL -->|"Reads"| DS1
    DL -->|"Reads"| DS2
    DL -->|"Reads"| DSN
    MDE -->|"Applies"| PP
    
    VE -->|"Creates"| ENV1
    VE -->|"Creates"| ENV2
    VE -->|"Creates"| ENVN
    ENV1 -.->|"Can be"| MDE
    ENV2 -.->|"Can be"| MDE
    ENVN -.->|"Can be"| MDE
    
    TE -->|"Uses"| P
    TE -->|"Uses"| H
    P -->|"Implements"| POS
    P -->|"Manages"| BORROW
    P -->|"Calculates"| INT
    P -->|"Applies"| FEES
    
    TE -->|"Supports"| LO
    LO -->|"Uses"| TP
    LO -->|"Triggers"| EXEC
```

This diagram shows how advanced features integrate with the core `TradingEnv` class. The `MultiDatasetTradingEnv` extends the base environment to handle dataset rotation, while vectorization wraps multiple environment instances for parallel execution. Complex trading operations are implemented within the `Portfolio` class, and limit orders utilize the `TargetPortfolio` system.

Sources: [docs/source/multi_datasets.rst:10-16](), [docs/source/vectorize_env.rst:4-21]()

---

## Multi-Dataset Training

### Motivation

Training on a single dataset typically provides ~100,000 data points, insufficient for RL agents that require millions of training steps. The agent learns to exploit specific patterns in that dataset rather than developing robust trading strategies.

### Implementation Overview

The `MultiDatasetTradingEnv` class [src/gym_trading_env/environments.py]() inherits from `TradingEnv` and automatically rotates through multiple datasets at episode boundaries. Each `reset()` call selects a new dataset, exposing the agent to diverse market conditions.

**Key Features:**
- **Glob Pattern Loading**: Specify datasets using glob patterns (e.g., `"data/*.pkl"`)
- **Dynamic Preprocessing**: Apply transformations on-the-fly with the `preprocess` parameter
- **Automatic Rotation**: Seamless dataset switching between episodes
- **Consistent Interface**: Identical API to `TradingEnv`

### Basic Usage Pattern

```python
import gymnasium as gym
import gym_trading_env

env = gym.make(
    'MultiDatasetTradingEnv',
    dataset_dir='preprocessed_data/*.pkl',  # Glob pattern
)

# Training loop automatically uses different datasets
for episode in range(1000):
    obs, info = env.reset()  # Loads new dataset
    # ... training code
```

**For detailed documentation, see [Multi-Dataset Training](#6.1).**

Sources: [docs/source/multi_datasets.rst:1-34]()

---

## Vectorized Environments

### Motivation

Sequential environment execution is the primary bottleneck in on-policy RL training. A single environment can only generate experience at the rate of step computation, typically limited by Python's single-threaded execution.

### Implementation Overview

Gym-Trading-Env is fully compatible with Gymnasium's vectorization API, which spawns multiple environment processes and collects experiences in parallel. This provides near-linear speedup based on the number of CPU cores.

```mermaid
flowchart LR
    Agent["RL Agent<br/>Policy Network"]
    VE["Vectorized Env Wrapper<br/>gym.vector.make()"]
    
    subgraph "Parallel Processes"
        E1["Env 1<br/>Process 1"]
        E2["Env 2<br/>Process 2"]
        E3["Env N<br/>Process N"]
    end
    
    Agent -->|"Actions [N]"| VE
    VE -->|"Distribute"| E1
    VE -->|"Distribute"| E2
    VE -->|"Distribute"| E3
    
    E1 -->|"Obs 1"| VE
    E2 -->|"Obs 2"| VE
    E3 -->|"Obs N"| VE
    VE -->|"Batch Obs [N]"| Agent
```

### Basic Usage Pattern

```python
import gymnasium as gym
import gym_trading_env

# Create 4 parallel environments
envs = gym.vector.make(
    "MultiDatasetTradingEnv",
    dataset_dir="preprocessed_data/*.pkl",
    num_envs=4
)

obs, info = envs.reset()
# obs shape: (4, obs_dim) - batched observations
```

**For detailed documentation including special cases (Jupyter notebooks), see [Vectorized Environments](#6.2).**

Sources: [docs/source/vectorize_env.rst:1-66]()

---

## Complex Trading Operations

### Supported Operations

The `Portfolio` class [src/gym_trading_env/environments.py]() implements sophisticated trading mechanics beyond simple long positions:

| Operation | Description | Key Parameters |
|-----------|-------------|----------------|
| **Long Positions** | Standard asset ownership | `portfolio_initial_value` |
| **Short Positions** | Borrow and sell assets | `borrow_interest_rate` |
| **Margin Trading** | Leverage positions beyond available capital | `max_episode_duration` |
| **Borrowing** | Asset and fiat borrowing with interest | `borrow_interest_rate` |

### Interest Calculation

Interest accrues on borrowed assets and fiat at each timestep based on `borrow_interest_rate`. The calculation is performed in the `Portfolio` class and tracked in the `History` object under:
- `portfolio_distribution_interest_asset`
- `portfolio_distribution_interest_fiat`

### Position State Tracking

```mermaid
graph LR
    subgraph "Portfolio State"
        FIAT["Fiat Balance<br/>portfolio_distribution_fiat"]
        ASSET["Asset Holdings<br/>portfolio_distribution_asset"]
        B_FIAT["Borrowed Fiat<br/>portfolio_distribution_borrowed_fiat"]
        B_ASSET["Borrowed Asset<br/>portfolio_distribution_borrowed_asset"]
        I_FIAT["Interest on Fiat<br/>portfolio_distribution_interest_fiat"]
        I_ASSET["Interest on Asset<br/>portfolio_distribution_interest_asset"]
    end
    
    VAL["Total Portfolio Valuation<br/>portfolio_valuation"]
    
    FIAT --> VAL
    ASSET --> VAL
    B_FIAT -.->|"Negative"| VAL
    B_ASSET -.->|"Negative"| VAL
    I_FIAT -.->|"Negative"| VAL
    I_ASSET -.->|"Negative"| VAL
```

**For detailed documentation on short selling and margin mechanics, see [Complex Trading Operations](#6.3).**

Sources: Repository structure analysis (Portfolio class functionality)

---

## Limit Orders

### System Overview

Limit orders allow the agent to specify conditional trades that execute when price conditions are met. This enables more sophisticated strategies than immediate market orders.

### Key Classes

- **`TargetPortfolio`** [src/gym_trading_env/environments.py](): Represents desired portfolio allocation
- **Limit Order Logic**: Executed during the environment's `step()` method when price thresholds are crossed

### Usage Pattern

The limit order system is integrated into the position action space. When an agent takes an action, it can specify a target position that will be executed at limit prices rather than immediately.

**For detailed documentation on limit order configuration and execution, see [Limit Orders](#6.4).**

Sources: Repository structure analysis (TargetPortfolio and limit order system)

---

## Integration Example

The following example demonstrates combining multiple advanced features:

```python
import gymnasium as gym
import gym_trading_env

# Multi-dataset with vectorization
def make_env():
    return gym.make(
        "MultiDatasetTradingEnv",
        dataset_dir="data/*.pkl",
        borrow_interest_rate=0.0003,  # Complex operations
    )

# Create 8 parallel environments
envs = gym.vector.SyncVectorEnv([make_env for _ in range(8)])

# Training loop
obs, info = envs.reset()
for step in range(1_000_000):
    actions = agent.predict(obs)  # Shape: (8,)
    obs, rewards, dones, truncated, infos = envs.step(actions)
    agent.learn(obs, rewards, dones)
```

This configuration provides:
- **8x training speedup** from vectorization
- **Diverse experience** from multi-dataset rotation
- **Realistic trading** with interest on borrowed assets

Sources: [docs/source/vectorize_env.rst:42-56](), [docs/source/multi_datasets.rst:59-63]()

---

## Performance Considerations

### Multi-Dataset Training
- **Memory**: Datasets are loaded on-demand, only one active per environment
- **I/O**: Initial dataset loading may cause brief pauses on `reset()`
- **Preprocessing**: Applied once per dataset load; results can be cached

### Vectorized Environments
- **CPU Utilization**: Scales linearly up to available cores
- **Memory**: Linear increase (N environments × memory per env)
- **IPC Overhead**: Minimal for observation/action transfer via shared memory

### Complex Operations
- **Computation**: Interest calculation adds ~5-10% overhead per step
- **State Size**: Portfolio state includes 6 additional tracking variables
- **Numerical Stability**: Interest compounds each step; use reasonable rates

Sources: [docs/source/vectorize_env.rst:4-9](), [docs/source/multi_datasets.rst:4-8]()

---

## Common Patterns

### Pattern 1: Multi-Dataset + Vectorization

Most production training pipelines combine these features:

```python
# Maximum training efficiency
envs = gym.vector.make(
    "MultiDatasetTradingEnv",
    dataset_dir="data/*.pkl",
    num_envs=8,
)
```

### Pattern 2: Complex Operations + Custom Rewards

Sophisticated strategies require custom reward functions that account for borrowing costs:

```python
def reward_with_interest(history):
    return history["portfolio_valuation", -1] - \
           history["portfolio_distribution_interest_fiat", -1] - \
           history["portfolio_distribution_interest_asset", -1]

env = gym.make(
    "TradingEnv",
    df=data,
    reward_function=reward_with_interest,
    borrow_interest_rate=0.0003,
)
```

### Pattern 3: Conditional Limit Orders

Limit orders combined with technical analysis features:

```python
# Agent observes price levels and sets limit orders
# Implementation delegated to TargetPortfolio system
env = gym.make(
    "TradingEnv",
    df=data_with_features,  # Include price levels as features
    # Limit order configuration...
)
```

Sources: [docs/source/multi_datasets.rst:59-63](), [docs/source/vectorize_env.rst:16-21]()

---

## Next Steps

- **[Multi-Dataset Training](#6.1)**: Detailed guide to dataset management and preprocessing
- **[Vectorized Environments](#6.2)**: Platform-specific considerations and debugging
- **[Complex Trading Operations](#6.3)**: Mathematical formulations for margin and interest
- **[Limit Orders](#6.4)**: Order execution logic and strategy examples

For integration with RL frameworks using these features, see [Integration with RL Frameworks](#12).

Sources: Table of contents structure

---

# Page: Multi-Dataset Training

# Multi-Dataset Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/multi_datasets.rst](docs/source/multi_datasets.rst)
- [examples/example_multi_environnement.py](examples/example_multi_environnement.py)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This document covers the `MultiDatasetTradingEnv` class and its mechanism for training RL agents across multiple market datasets to improve generalization and prevent overfitting. For basic environment setup and single-dataset usage, see [TradingEnv](#3.1). For information about data acquisition and preprocessing, see [Data Management](#4).

---

## The Overfitting Problem

Single-dataset training presents a fundamental challenge: typical market datasets contain ~100,000 data points, while RL agents require millions of steps to converge. Training exclusively on one dataset causes agents to memorize dataset-specific patterns rather than learning generalizable trading strategies.

### Solution Architecture

The `MultiDatasetTradingEnv` class addresses overfitting by:
- Rotating through multiple datasets during training
- Balancing dataset usage to ensure uniform exposure
- Supporting on-the-fly preprocessing for rapid iteration
- Maintaining full compatibility with the base `TradingEnv` API

**Sources:** [src/gym_trading_env/environments.py:309-401](), [docs/source/multi_datasets.rst:1-85]()

---

## Class Architecture

```mermaid
classDiagram
    class TradingEnv {
        +df: DataFrame
        +positions: list
        +reward_function: callable
        +trading_fees: float
        +reset() tuple
        +step(position_index) tuple
        +_set_df(df) void
        -_idx: int
        -_step: int
    }
    
    class MultiDatasetTradingEnv {
        +dataset_dir: str
        +preprocess: callable
        +episodes_between_dataset_switch: int
        +dataset_pathes: list
        +dataset_nb_uses: ndarray
        +next_dataset() DataFrame
        +reset() tuple
        -_episodes_on_this_dataset: int
    }
    
    TradingEnv <|-- MultiDatasetTradingEnv
    
    note for MultiDatasetTradingEnv "Inherits all TradingEnv functionality\nAdds dataset rotation logic"
```

The `MultiDatasetTradingEnv` inherits from `TradingEnv` [src/gym_trading_env/environments.py:309]() and overrides two key methods:
- **`next_dataset()`** - Selects and preprocesses the next dataset
- **`reset()`** - Triggers dataset switching when appropriate

**Sources:** [src/gym_trading_env/environments.py:309-401]()

---

## Dataset Selection Strategy

### Balanced Selection Algorithm

The environment maintains a usage counter for each dataset and selects from the least-used datasets to ensure balanced training exposure.

```mermaid
flowchart TD
    Start["reset() called"] --> CheckSwitch{"Episodes on dataset\n>= episodes_between_dataset_switch?"}
    CheckSwitch -->|"No"| UseCurrentDataset["Use current dataset\nself._episodes_on_this_dataset += 1"]
    CheckSwitch -->|"Yes"| FindMinUsage["Find datasets with\nmin(dataset_nb_uses)"]
    
    FindMinUsage --> SelectRandom["Randomly select from\nleast-used datasets"]
    SelectRandom --> LoadDataset["Load dataset via\npd.read_pickle()"]
    LoadDataset --> Preprocess["Apply preprocess() function"]
    Preprocess --> UpdateCounter["Increment dataset_nb_uses[idx]"]
    UpdateCounter --> SetDF["Call _set_df(df)"]
    SetDF --> ResetCounter["Set _episodes_on_this_dataset = 0"]
    ResetCounter --> CallParentReset["Call super().reset()"]
    
    UseCurrentDataset --> CallParentReset
    CallParentReset --> Return["Return observation, info"]
```

### Implementation Details

The selection logic [src/gym_trading_env/environments.py:380-391]() ensures:

| Behavior | Implementation |
|----------|----------------|
| **Balanced usage** | Tracks `dataset_nb_uses` array to identify least-used datasets |
| **Random selection** | When multiple datasets have equal usage, selects randomly |
| **Path resolution** | Uses `glob.glob()` to match dataset files from `dataset_dir` pattern |
| **Name tracking** | Sets `self.name` to dataset filename for logging |

**Sources:** [src/gym_trading_env/environments.py:380-391](), [src/gym_trading_env/environments.py:393-400]()

---

## Configuration Parameters

### Constructor Arguments

```python
MultiDatasetTradingEnv(
    dataset_dir: str,                           # Glob path to dataset files
    preprocess: callable = lambda df: df,       # Preprocessing function
    episodes_between_dataset_switch: int = 1,   # Episodes per dataset
    **kwargs                                     # All TradingEnv parameters
)
```

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `dataset_dir` | `str` | Glob pattern matching dataset `.pkl` files | Required |
| `preprocess` | `callable` | Function to transform each raw dataset | Identity function |
| `episodes_between_dataset_switch` | `int` | Number of episodes before switching datasets | `1` |

### Initialization Sequence

```mermaid
sequenceDiagram
    participant User
    participant MultiDatasetTradingEnv
    participant glob
    participant FileSystem
    participant TradingEnv
    
    User->>MultiDatasetTradingEnv: __init__(dataset_dir, ...)
    MultiDatasetTradingEnv->>glob: glob.glob(dataset_dir)
    glob->>FileSystem: Find matching files
    FileSystem-->>glob: List of file paths
    glob-->>MultiDatasetTradingEnv: dataset_pathes
    
    MultiDatasetTradingEnv->>MultiDatasetTradingEnv: Check len(dataset_pathes) > 0
    Note over MultiDatasetTradingEnv: Raise FileNotFoundError if empty
    
    MultiDatasetTradingEnv->>MultiDatasetTradingEnv: Initialize dataset_nb_uses = zeros
    MultiDatasetTradingEnv->>MultiDatasetTradingEnv: next_dataset()
    MultiDatasetTradingEnv->>TradingEnv: super().__init__(df, ...)
    TradingEnv-->>MultiDatasetTradingEnv: Environment ready
```

**Sources:** [src/gym_trading_env/environments.py:365-378]()

---

## Preprocessing Pipeline

### Purpose

The `preprocess` parameter allows dynamic feature engineering without pre-saving datasets. This is critical for:
- Rapid experimentation with different features
- Applying consistent transformations across all datasets
- Reducing storage requirements (store raw data only)

### Preprocessing Function Contract

```python
def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transform raw market data into environment-ready format.
    
    Requirements:
    - Input: Raw DataFrame with OHLCV data
    - Output: DataFrame with:
        * DatetimeIndex (ascending order)
        * 'close' column (required)
        * 'open', 'high', 'low', 'volume' (for rendering)
        * Columns containing 'feature' for observations
    """
    pass
```

### Example Preprocessing Implementation

The following example from [examples/example_multi_environnement.py:13-20]() demonstrates typical preprocessing:

```python
def preprocess(df: pd.DataFrame):
    # Percentage change features
    df["feature_close"] = df["close"].pct_change()
    
    # Normalized price ratios
    df["feature_open"] = df["open"] / df["close"]
    df["feature_high"] = df["high"] / df["close"]
    df["feature_low"] = df["low"] / df["close"]
    
    # Volume normalization
    df["feature_volume"] = df["volume"] / df["volume"].rolling(7*24).max()
    
    # Remove NaN values from rolling operations
    df.dropna(inplace=True)
    return df
```

### Preprocessing Data Flow

```mermaid
flowchart LR
    subgraph "File System"
        PKL1["dataset_1.pkl"]
        PKL2["dataset_2.pkl"]
        PKL3["dataset_N.pkl"]
    end
    
    subgraph "Loading Phase"
        Glob["glob.glob(dataset_dir)"]
        Select["Select least-used dataset"]
        Load["pd.read_pickle(path)"]
    end
    
    subgraph "Preprocessing Phase"
        Raw["Raw DataFrame\nOHLCV data"]
        Preprocess["preprocess(df)"]
        Processed["Processed DataFrame\nwith feature_* columns"]
    end
    
    subgraph "Environment Phase"
        SetDF["_set_df(df)"]
        ExtractFeatures["Extract feature columns"]
        Ready["Environment Ready"]
    end
    
    PKL1 --> Glob
    PKL2 --> Glob
    PKL3 --> Glob
    Glob --> Select
    Select --> Load
    Load --> Raw
    Raw --> Preprocess
    Preprocess --> Processed
    Processed --> SetDF
    SetDF --> ExtractFeatures
    ExtractFeatures --> Ready
```

**Sources:** [src/gym_trading_env/environments.py:380-391](), [examples/example_multi_environnement.py:13-20]()

---

## Usage Example

### Complete Setup

The following demonstrates full multi-dataset configuration from [examples/example_multi_environnement.py]():

```python
import gymnasium as gym
import gym_trading_env
import pandas as pd
import numpy as np

# Define preprocessing
def preprocess(df: pd.DataFrame):
    df["feature_close"] = df["close"].pct_change()
    df["feature_open"] = df["open"] / df["close"]
    df["feature_high"] = df["high"] / df["close"]
    df["feature_low"] = df["low"] / df["close"]
    df["feature_volume"] = df["volume"] / df["volume"].rolling(7*24).max()
    df.dropna(inplace=True)
    return df

# Create environment
env = gym.make(
    "MultiDatasetTradingEnv",
    dataset_dir='./examples/data/*.pkl',       # Glob pattern
    preprocess=preprocess,                      # Preprocessing function
    windows=5,                                  # Observation window
    positions=[-1, -0.5, 0, 0.5, 1, 1.5, 2],   # Position space
    initial_position=0,
    trading_fees=0.01/100,                      # 0.01%
    borrow_interest_rate=0.0003/100,            # Per timestep
    portfolio_initial_value=1000,
    max_episode_duration=500,
    episodes_between_dataset_switch=10          # Switch after 10 episodes
)
```

### Training Loop

The training loop is identical to single-dataset environments:

```python
for episode in range(100):
    # Environment automatically switches datasets as configured
    observation, info = env.reset()
    truncated = False
    
    while not truncated:
        action = agent.predict(observation)  # Your RL agent
        observation, reward, done, truncated, info = env.step(action)
```

**Sources:** [examples/example_multi_environnement.py:27-52]()

---

## Dataset Rotation Mechanics

### Episode-Based Switching

The `episodes_between_dataset_switch` parameter controls dataset persistence [src/gym_trading_env/environments.py:362-363]():

| Value | Behavior | Use Case |
|-------|----------|----------|
| `1` | Switch dataset every episode | Maximum diversity, slower when `max_episode_duration` is small |
| `10` | Switch after 10 episodes | Balanced performance and diversity |
| `100+` | Longer dataset persistence | Better performance, less diversity |

### State Tracking

```mermaid
stateDiagram-v2
    [*] --> LoadDataset: __init__()
    LoadDataset --> EpisodeN: reset() - Episode N
    EpisodeN --> EpisodeN: reset() if N < threshold
    EpisodeN --> SelectNewDataset: reset() if N == threshold
    SelectNewDataset --> LoadDataset: next_dataset()
    
    note right of EpisodeN
        _episodes_on_this_dataset
        increments each reset()
    end note
    
    note right of SelectNewDataset
        _episodes_on_this_dataset % 
        episodes_between_dataset_switch == 0
    end note
```

The implementation [src/gym_trading_env/environments.py:393-400]() maintains:
- `_episodes_on_this_dataset`: Current episode count on active dataset
- `dataset_nb_uses`: Global usage counter for all datasets

**Sources:** [src/gym_trading_env/environments.py:393-400]()

---

## Best Practices

### Dataset Diversity

| Strategy | Rationale |
|----------|-----------|
| **Multiple exchanges** | Different microstructure patterns |
| **Different timeframes** | Varied market conditions |
| **Different assets** | Diverse correlation structures |
| **Historical periods** | Bull/bear/sideways markets |

### Performance Optimization

**Preprocessing Cost**: The `preprocess` function runs on every dataset switch. For expensive operations:
- Increase `episodes_between_dataset_switch` to reduce preprocessing frequency
- Pre-compute features offline if possible
- Use vectorized pandas operations

**Memory Usage**: Only one dataset is loaded in memory at a time, making this approach memory-efficient for large dataset collections.

### Dataset Requirements

All datasets must satisfy [docs/source/multi_datasets.rst:32-33]():
- **DatetimeIndex** in ascending order
- **Required columns**: `close` (minimum), `open`, `high`, `low`, `volume` (for rendering)
- **Feature columns**: Columns containing `"feature"` in name for observations
- **Consistent structure**: Same feature set across all datasets (after preprocessing)

**Sources:** [docs/source/multi_datasets.rst:32-34](), [src/gym_trading_env/environments.py:365-378]()

---

## Error Handling

### Common Issues

| Error | Cause | Solution |
|-------|-------|----------|
| `FileNotFoundError` | No files match `dataset_dir` pattern | Verify glob path and file existence |
| Missing columns | Dataset lacks required columns after preprocessing | Ensure `preprocess` adds all required columns |
| Index errors | Non-DatetimeIndex or unsorted | Set proper DatetimeIndex in `preprocess` |
| Feature mismatch | Inconsistent features across datasets | Standardize preprocessing logic |

The environment validates dataset existence at initialization [src/gym_trading_env/environments.py:376]():

```python
if len(self.dataset_pathes) == 0:
    raise FileNotFoundError(f"No dataset found with the path : {self.dataset_dir}")
```

**Sources:** [src/gym_trading_env/environments.py:376]()

---

## Integration with Base Environment

The `MultiDatasetTradingEnv` maintains full API compatibility with `TradingEnv` by:

1. **Inheriting all methods**: `step()`, `add_metric()`, `add_limit_order()`, etc.
2. **Preserving parameters**: All `TradingEnv` constructor arguments pass through `**kwargs`
3. **Transparent switching**: Dataset changes occur only during `reset()`, invisible to training loops

This design allows drop-in replacement:

```python
# Single dataset
env = gym.make('TradingEnv', df=my_dataframe, ...)

# Multi dataset - same training code works
env = gym.make('MultiDatasetTradingEnv', dataset_dir='data/*.pkl', ...)
```

**Sources:** [src/gym_trading_env/environments.py:309-401](), [docs/source/multi_datasets.rst:82-84]()

---

# Page: Vectorized Environments

# Vectorized Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/vectorize_env.rst](docs/source/vectorize_env.rst)
- [src/gym_trading_env/downloader.py](src/gym_trading_env/downloader.py)

</details>



## Purpose and Scope

This page explains how to use vectorized environments in Gym-Trading-Env to parallelize multiple environment instances for faster and more diverse training. Vectorization allows simultaneous execution of multiple independent trading environments, providing multiple data sources during a single training iteration.

For basic environment usage, see [TradingEnv](#3.1) and [MultiDatasetTradingEnv](#3.2). For practical examples demonstrating vectorized environments in action, see [Vectorized Environment Example](#10.3).

---

## What are Vectorized Environments

Vectorized environments execute multiple independent environment instances in parallel, either synchronously or asynchronously. Instead of stepping through one environment at a time, vectorized environments batch observations, actions, and rewards across multiple environments simultaneously.

### Benefits

| Benefit | Description |
|---------|-------------|
| **Training Speed** | Multiple environments provide more samples per iteration, accelerating training |
| **Data Diversity** | Simultaneous exposure to different market conditions prevents overfitting |
| **Efficient Sampling** | Better utilization of computational resources during training |
| **Stable Learning** | Multiple concurrent data sources reduce variance in gradient estimates |

**Sources:** [docs/source/vectorize_env.rst:1-11]()

---

## Architecture Overview

The following diagram illustrates how vectorized environments integrate with Gym-Trading-Env:

```mermaid
graph TB
    subgraph "RL Training Loop"
        AGENT["RL Agent<br/>(e.g., Stable-Baselines3)"]
    end
    
    subgraph "Gymnasium Vectorization Layer"
        VECTOR_ENV["gym.vector.make()<br/>or<br/>gym.vector.SyncVectorEnv"]
    end
    
    subgraph "Environment Instances"
        ENV1["TradingEnv Instance 1<br/>Dataset A"]
        ENV2["TradingEnv Instance 2<br/>Dataset B"]
        ENV3["TradingEnv Instance 3<br/>Dataset C"]
    end
    
    subgraph "Data Sources"
        DATA1["Market Data 1<br/>(.pkl file)"]
        DATA2["Market Data 2<br/>(.pkl file)"]
        DATA3["Market Data 3<br/>(.pkl file)"]
    end
    
    AGENT -->|"Batched Actions<br/>[a1, a2, a3]"| VECTOR_ENV
    VECTOR_ENV -->|"Batched Observations<br/>shape: (num_envs, obs_dim)"| AGENT
    
    VECTOR_ENV -.->|"Manages"| ENV1
    VECTOR_ENV -.->|"Manages"| ENV2
    VECTOR_ENV -.->|"Manages"| ENV3
    
    ENV1 --> DATA1
    ENV2 --> DATA2
    ENV3 --> DATA3
```

**Sources:** [docs/source/vectorize_env.rst:1-66]()

---

## Creating Vectorized Environments

Gym-Trading-Env supports Gymnasium's vectorization API, providing two primary methods for creating vectorized environments.

### Method 1: gym.vector.make()

The simplest approach uses `gym.vector.make()` with the `num_envs` parameter:

```python
import gymnasium as gym
import gym_trading_env

if __name__ == "__main__":
    envs = gym.vector.make(
        "MultiDatasetTradingEnv",
        dataset_dir="preprocessed_data",
        num_envs=3
    )
    observation, info = envs.reset()
```

This method automatically creates `num_envs` parallel instances of the specified environment. When used with `MultiDatasetTradingEnv`, each instance loads a different dataset from the `dataset_dir`, providing diverse training data.

**Important:** The `if __name__ == "__main__":` guard is required to prevent multiprocessing errors, particularly on Windows systems.

**Sources:** [docs/source/vectorize_env.rst:11-22](), [docs/source/vectorize_env.rst:35-37]()

### Method 2: gym.vector.SyncVectorEnv

For special execution contexts (e.g., Jupyter Notebooks) where multiprocessing may cause crashes, use `SyncVectorEnv` explicitly:

```python
import gymnasium as gym
import gym_trading_env

def make_env():
    env = gym.make(
        "MultiDatasetTradingEnv",
        dataset_dir="preprocessed_data",
    )
    return env

envs = gym.vector.SyncVectorEnv([lambda: make_env() for _ in range(3)])
```

`SyncVectorEnv` runs environments sequentially in a single process, avoiding multiprocessing issues while maintaining the vectorized API.

**Sources:** [docs/source/vectorize_env.rst:39-56]()

### Comparison of Vectorization Methods

| Method | Use Case | Process Model | Performance |
|--------|----------|---------------|-------------|
| `gym.vector.make()` | Standard training scripts | Multi-process (default) | Highest (true parallelism) |
| `SyncVectorEnv` | Jupyter Notebooks, debugging | Single-process | Lower (sequential execution) |

---

## Environment Execution Flow

The following diagram shows how vectorized environments handle the step/reset cycle:

```mermaid
sequenceDiagram
    participant Agent
    participant VectorEnv as "gym.vector.make()"
    participant Env1 as "TradingEnv 1"
    participant Env2 as "TradingEnv 2"
    participant Env3 as "TradingEnv 3"
    
    Agent->>VectorEnv: reset()
    VectorEnv->>Env1: reset()
    VectorEnv->>Env2: reset()
    VectorEnv->>Env3: reset()
    Env1-->>VectorEnv: obs1, info1
    Env2-->>VectorEnv: obs2, info2
    Env3-->>VectorEnv: obs3, info3
    VectorEnv-->>Agent: batched_obs, batched_info
    
    loop Training Loop
        Agent->>VectorEnv: step([action1, action2, action3])
        VectorEnv->>Env1: step(action1)
        VectorEnv->>Env2: step(action2)
        VectorEnv->>Env3: step(action3)
        Env1-->>VectorEnv: obs1, reward1, done1, truncated1, info1
        Env2-->>VectorEnv: obs2, reward2, done2, truncated2, info2
        Env3-->>VectorEnv: obs3, reward3, done3, truncated3, info3
        VectorEnv-->>Agent: batched data
        
        alt Any environment done
            VectorEnv->>Env1: auto-reset if done1
            VectorEnv->>Env2: auto-reset if done2
            VectorEnv->>Env3: auto-reset if done3
        end
    end
```

**Sources:** [docs/source/vectorize_env.rst:57-66]()

---

## Interacting with Vectorized Environments

### Batched Data Structures

Vectorized environments return batched data where the first dimension corresponds to the environment index.

#### Observations

Observations are returned as a 2D NumPy array with shape `(num_envs, observation_dim)`:

```python
observation, info = envs.reset()
# observation shape: (3, 6) for 3 environments with 6 features each
# observation[0] = first environment's observation
# observation[1] = second environment's observation
# observation[2] = third environment's observation
```

**Sources:** [docs/source/vectorize_env.rst:23-33]()

#### Actions

Actions must be provided as a list or array with length equal to `num_envs`:

```python
actions = [0, 0, 0]  # Actions for 3 environments
observation, reward, done, truncated, info = envs.step(actions)
```

Each element corresponds to the action for one environment instance.

**Sources:** [docs/source/vectorize_env.rst:60-66]()

#### Rewards and Terminal Flags

Rewards, done flags, and truncated flags are returned as 1D arrays:

```python
# After step()
rewards = np.array([0.01, -0.005, 0.02])  # Shape: (3,)
dones = np.array([False, False, True])     # Shape: (3,)
truncated = np.array([False, False, False]) # Shape: (3,)
```

---

## Info Dictionary Structure

The `info` dictionary returned by vectorized environments contains batched metadata. Each key maps to an array where the first dimension is the environment index.

### Data Structure Mapping

```mermaid
graph LR
    subgraph "info Dictionary"
        INFO["info dict"]
    end
    
    subgraph "Scalar Arrays"
        STEP["'step'<br/>array([0, 0, 0])"]
        POSITION["'position'<br/>array([0, 0, 0])"]
        VALUATION["'portfolio_valuation'<br/>array([1000., 1000., 1000.])"]
    end
    
    subgraph "Object Arrays"
        DATE["'date'<br/>array([datetime1, datetime2, datetime3])"]
        CLOSE["'data_close'<br/>array([16944., 16943.57, 1264.07])"]
    end
    
    subgraph "Boolean Masks"
        STEP_MASK["'_step'<br/>array([True, True, True])"]
        DATE_MASK["'_date'<br/>array([True, True, True])"]
    end
    
    INFO --> STEP
    INFO --> POSITION
    INFO --> VALUATION
    INFO --> DATE
    INFO --> CLOSE
    INFO --> STEP_MASK
    INFO --> DATE_MASK
```

### Common Info Keys

| Key | Type | Description |
|-----|------|-------------|
| `step` | `array[int]` | Current step number for each environment |
| `date` | `array[datetime64]` | Current date/time for each environment |
| `position` | `array[int]` | Current position for each environment |
| `position_index` | `array[int]` | Position index for each environment |
| `portfolio_valuation` | `array[float]` | Portfolio value for each environment |
| `data_open`, `data_close`, etc. | `array[float]` | Current OHLC data for each environment |
| `reward` | `array[float]` | Reward received at current step |

Keys prefixed with `_` (e.g., `_step`, `_date`) are boolean masks indicating which info values have been updated.

**Sources:** [docs/source/vectorize_env.rst:23-33]()

---

## Best Practices and Considerations

### Main Guard Requirement

Always use the `if __name__ == "__main__":` guard when creating vectorized environments:

```python
if __name__ == "__main__":
    envs = gym.vector.make("MultiDatasetTradingEnv", num_envs=3, ...)
```

This prevents process spawning issues, especially on Windows systems where the default multiprocessing method requires this guard.

**Sources:** [docs/source/vectorize_env.rst:35-37]()

### Jupyter Notebook Compatibility

When running in Jupyter Notebooks, use `SyncVectorEnv` to avoid kernel crashes:

```python
# Recommended for Jupyter Notebooks
envs = gym.vector.SyncVectorEnv([make_env for _ in range(num_envs)])
```

The synchronous execution model is compatible with Jupyter's event loop.

**Sources:** [docs/source/vectorize_env.rst:39-56]()

### Optimal Number of Environments

The optimal `num_envs` depends on several factors:

| Factor | Consideration |
|--------|---------------|
| **Available CPU Cores** | Set `num_envs` ≤ number of physical cores for best performance |
| **Memory Constraints** | Each environment holds its own dataset; monitor RAM usage |
| **Dataset Diversity** | More environments = more diverse data, but diminishing returns beyond dataset count |
| **RL Algorithm** | On-policy algorithms (PPO, A2C) benefit more from vectorization than off-policy (DQN, SAC) |

### Integration with MultiDatasetTradingEnv

Vectorized environments work particularly well with `MultiDatasetTradingEnv` [see page 3.2](#3.2):

```python
envs = gym.vector.make(
    "MultiDatasetTradingEnv",
    dataset_dir="preprocessed_data",  # Directory with multiple .pkl files
    num_envs=3  # Each env loads a different dataset
)
```

Each environment instance automatically selects a different dataset from the directory, maximizing training diversity.

**Sources:** [docs/source/vectorize_env.rst:11-22]()

---

## Performance Benefits

### Training Acceleration

Vectorized environments provide linear speedup proportional to `num_envs` when:
- Environments run in separate processes (using `gym.vector.make()`)
- CPU resources are available
- Environment computation dominates training time

### Sample Efficiency

Multiple simultaneous environments provide:
- **Diverse gradients**: Reduces correlation between consecutive samples
- **Exploration variety**: Different market conditions explored simultaneously  
- **Stable updates**: Averaged gradients across environments reduce variance

### Implementation Notes

The Gymnasium vectorization layer handles:
- **Automatic reset**: Environments that terminate are automatically reset
- **Process management**: Spawning and cleanup of worker processes
- **Data serialization**: Efficient inter-process communication for observations/actions
- **Error handling**: Graceful handling of environment failures

**Sources:** [docs/source/vectorize_env.rst:1-11]()

---

## Code Entity Reference

### Key Classes and Functions

| Entity | Module | Description |
|--------|--------|-------------|
| `gym.vector.make()` | `gymnasium.vector` | Factory function for creating vectorized environments |
| `gym.vector.SyncVectorEnv` | `gymnasium.vector` | Synchronous vectorized environment wrapper |
| `MultiDatasetTradingEnv` | `gym_trading_env.environments` | Environment supporting multiple datasets |
| `TradingEnv` | `gym_trading_env.environments` | Base single-dataset environment |

### Environment Registration

The environment name `"MultiDatasetTradingEnv"` is registered with Gymnasium and can be instantiated via `gym.make()` or `gym.vector.make()`. This registration enables the vectorization layer to create multiple instances automatically.

**Sources:** [docs/source/vectorize_env.rst:16-20](), [docs/source/vectorize_env.rst:49-53]()

---

## Summary

Vectorized environments in Gym-Trading-Env provide:

1. **Parallel execution** of multiple trading environments for faster training
2. **Seamless integration** with Gymnasium's vectorization API
3. **Batched observations/actions/rewards** for efficient RL training
4. **Automatic dataset diversity** when combined with MultiDatasetTradingEnv
5. **Special execution modes** for Jupyter Notebooks and debugging

For practical implementation examples, see [Vectorized Environment Example](#10.3). For understanding the underlying environment architecture, see [TradingEnv](#3.1) and [MultiDatasetTradingEnv](#3.2).

---

# Page: Complex Trading Operations

# Complex Trading Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [src/gym_trading_env/utils/history.py](src/gym_trading_env/utils/history.py)
- [src/gym_trading_env/utils/portfolio.py](src/gym_trading_env/utils/portfolio.py)

</details>



## Purpose and Scope

This document details the advanced trading mechanics supported by Gym-Trading-Env, including short selling, margin trading, and leveraged positions. These features enable agents to execute sophisticated trading strategies beyond simple long positions. For basic position concepts, see [Position System](#5.2). For configuration parameters, see [Environment Configuration](#5.1).

## Position Value System

The environment uses a continuous position value system where positions are represented as floating-point numbers indicating portfolio allocation:

| Position Value | Meaning | Portfolio Composition |
|---------------|---------|----------------------|
| `1.0` | Full long | 100% in asset (BTC), 0% in fiat (USD) |
| `0.5` | Half long | 50% in asset, 50% in fiat |
| `0.0` | Flat/Neutral | 0% in asset, 100% in fiat |
| `-1.0` | Full short | Borrowed asset worth 100% of portfolio value |
| `2.0` | 2x long leverage | Borrowed fiat worth 100% of portfolio value |

**Sources:** [docs/source/rl_tutorial.rst:11-30]()

### Position Space Formula

The position value is calculated as:

```
position = (asset_quantity * price) / portfolio_value
```

Where `portfolio_value` accounts for borrowed assets and accumulated interest.

```mermaid
graph LR
    subgraph "Position Range"
        NEG_INF["-∞<br/>(Extreme Short)"]
        NEG_ONE["-1.0<br/>(Full Short)"]
        ZERO["0.0<br/>(Flat)"]
        HALF["0.5<br/>(Half Long)"]
        ONE["1.0<br/>(Full Long)"]
        TWO["2.0<br/>(2x Leverage)"]
        POS_INF["+∞<br/>(Extreme Leverage)"]
    end
    
    NEG_INF --> NEG_ONE
    NEG_ONE --> ZERO
    ZERO --> HALF
    HALF --> ONE
    ONE --> TWO
    TWO --> POS_INF
    
    NEG_ONE -.->|"Borrow Asset"| BORROW_ASSET["interest_asset > 0"]
    TWO -.->|"Borrow Fiat"| BORROW_FIAT["interest_fiat > 0"]
```

**Sources:** [docs/source/rl_tutorial.rst:14-27](), [src/gym_trading_env/utils/portfolio.py:14-17]()

## Short Selling Mechanics

### How Short Selling Works

Short selling (negative positions) involves borrowing the asset and selling it, with the expectation that the price will decline:

```mermaid
sequenceDiagram
    participant Agent
    participant Portfolio
    participant "Imaginary Lender"
    participant Market
    
    Note over Agent,Market: Opening Short Position (position = -1.0)
    Agent->>Portfolio: trade_to_position(-1.0)
    Portfolio->>Imaginary Lender: Borrow asset worth 100% of portfolio
    Portfolio->>Market: Sell borrowed asset
    Market-->>Portfolio: Receive fiat
    
    Note over Agent,Market: Time passes, interest accumulates
    Portfolio->>Portfolio: update_interest()
    
    Note over Agent,Market: Closing Short Position (position = 0.0)
    Agent->>Portfolio: trade_to_position(0.0)
    Portfolio->>Market: Buy asset to repay loan
    Market-->>Portfolio: Receive asset
    Portfolio->>Imaginary Lender: Repay borrowed asset + interest
```

**Sources:** [docs/source/rl_tutorial.rst:37-38]()

### Short Position Implementation

The `Portfolio` class tracks borrowed assets separately from owned assets:

- **`asset`**: Net asset quantity (negative when borrowed)
- **`fiat`**: Net fiat quantity (negative when borrowed)
- **`interest_asset`**: Accumulated interest on borrowed asset
- **`interest_fiat`**: Accumulated interest on borrowed fiat

When `position = -1.0`, the portfolio state is:
- `asset < 0` (borrowed and sold)
- `fiat > portfolio_value` (proceeds from sale)
- `interest_asset > 0` (rent owed to lender)

**Sources:** [src/gym_trading_env/utils/portfolio.py:1-13]()

## Leverage Trading

### Long Leverage (Positions > 1.0)

Positions greater than 1.0 involve borrowing fiat to purchase additional assets:

```mermaid
graph TB
    subgraph "Portfolio State at position = 2.0"
        ASSET["asset = 2.0 * portfolio_value / price<br/>(200% exposure)"]
        FIAT["fiat = -1.0 * portfolio_value<br/>(borrowed)"]
        INT_FIAT["interest_fiat > 0<br/>(accumulating)"]
    end
    
    subgraph "Price Movement Impact"
        UP["Price +10%"]
        DOWN["Price -10%"]
    end
    
    UP -->|"Gain"| GAIN["+20% return<br/>(2x multiplier)"]
    DOWN -->|"Loss"| LOSS["-20% return<br/>(2x multiplier)"]
    
    LOSS -.->|"If loss >= 50%"| LIQUIDATION["Portfolio value → 0<br/>GAME OVER"]
```

**Sources:** [docs/source/rl_tutorial.rst:38-39]()

### Risk Management

High leverage positions carry liquidation risk. From [docs/source/rl_tutorial.rst:42-44]():

> "if the BTC price rises by 10%, you need to repay the original 1000% of your portfolio valuation at 1100% (1000%*1.10) of your current portfolio valuation. Well, 100% (1100% - 1000%) of your portfolio is used to repay your debt. GAME OVER, you have 0$ left."

The maximum safe leverage depends on expected volatility and risk tolerance.

**Sources:** [docs/source/rl_tutorial.rst:40-44]()

## Portfolio Class Implementation

### Core Data Structure

The `Portfolio` class implements all trading mechanics:

```mermaid
classDiagram
    class Portfolio {
        +float asset
        +float fiat
        +float interest_asset
        +float interest_fiat
        +valorisation(price) float
        +position(price) float
        +real_position(price) float
        +trade_to_position(position, price, trading_fees)
        +update_interest(borrow_interest_rate)
        +get_portfolio_distribution() dict
    }
    
    class TargetPortfolio {
        +__init__(position, value, price)
    }
    
    Portfolio <|-- TargetPortfolio
    
    note for Portfolio "Tracks owned and borrowed\nassets with interest"
    note for TargetPortfolio "Helper to initialize\nportfolio at target position"
```

**Sources:** [src/gym_trading_env/utils/portfolio.py:1-67]()

### Valuation Calculation

The `valorisation()` method computes total portfolio value accounting for all assets and liabilities:

```python
def valorisation(self, price):
    return sum([
        self.asset * price,        # Asset value
        self.fiat,                 # Fiat value
        - self.interest_asset * price,  # Asset interest owed
        - self.interest_fiat       # Fiat interest owed
    ])
```

This formula ensures that borrowed amounts and interest reduce the portfolio value.

**Sources:** [src/gym_trading_env/utils/portfolio.py:7-13]()

### Position vs Real Position

Two position metrics are tracked:

- **`position(price)`**: Gross position including borrowed assets [src/gym_trading_env/utils/portfolio.py:16-17]()
- **`real_position(price)`**: Net position excluding borrowed assets [src/gym_trading_env/utils/portfolio.py:14-15]()

For a short position:
- `position()` may return -1.0
- `real_position()` accounts for the fact that the trader doesn't actually own the borrowed asset

**Sources:** [src/gym_trading_env/utils/portfolio.py:14-17]()

## Trading to Target Position

### Trade Execution Flow

The `trade_to_position()` method handles the complex logic of moving between positions:

```mermaid
flowchart TD
    START["trade_to_position(target_position, price, fees)"]
    
    START --> CALC_CURRENT["Calculate current_position"]
    CALC_CURRENT --> CHECK_INTEREST["Check if interest reduction needed"]
    
    CHECK_INTEREST --> SHORT_TO_SHORT{"Staying in<br/>short range?"}
    SHORT_TO_SHORT -->|Yes| REDUCE_SHORT["Reduce interest_asset<br/>proportionally"]
    SHORT_TO_SHORT -->|No| LONG_TO_LONG
    
    LONG_TO_LONG{"Staying in<br/>long leverage?"}
    LONG_TO_LONG -->|Yes| REDUCE_LONG["Reduce interest_fiat<br/>proportionally"]
    LONG_TO_LONG -->|No| TRADE
    
    REDUCE_SHORT --> TRADE["Calculate asset_trade needed"]
    REDUCE_LONG --> TRADE
    
    TRADE --> BUY_OR_SELL{"asset_trade > 0?"}
    BUY_OR_SELL -->|Yes| BUY["Buy asset<br/>Apply fees to purchase"]
    BUY_OR_SELL -->|No| SELL["Sell asset<br/>Apply fees to proceeds"]
    
    BUY --> UPDATE_PORTFOLIO["Update asset and fiat"]
    SELL --> UPDATE_PORTFOLIO
    
    UPDATE_PORTFOLIO --> END["Return"]
```

**Sources:** [src/gym_trading_env/utils/portfolio.py:18-43]()

### Interest Reduction Logic

When closing or reducing borrowed positions, interest must be repaid proportionally [src/gym_trading_env/utils/portfolio.py:19-30]():

```
interest_reduction_ratio = min(1, target_position / current_position)
```

This ensures that:
- Fully closing a short position (0.0) repays all borrowed asset
- Reducing leverage repays proportional amount of borrowed fiat
- Interest is repaid before executing the trade

**Sources:** [src/gym_trading_env/utils/portfolio.py:19-30]()

### Fee Calculation

Trading fees are applied differently for buys vs sells [src/gym_trading_env/utils/portfolio.py:32-43]():

**For asset purchases (asset_trade > 0):**
```
effective_purchase = asset_trade / (1 - trading_fees + trading_fees * position)
asset_received = effective_purchase * (1 - trading_fees)
```

**For asset sales (asset_trade < 0):**
```
asset_sold = asset_trade / (1 - trading_fees * position)
fiat_received = (-asset_sold) * price * (1 - trading_fees)
```

The formula accounts for the fact that borrowed positions affect the fee calculation.

**Sources:** [src/gym_trading_env/utils/portfolio.py:32-43]()

## Interest Calculation

### Interest Update Mechanism

The `update_interest()` method is called at each timestep to accumulate borrowing costs:

```python
def update_interest(self, borrow_interest_rate):
    self.interest_asset = max(0, -self.asset) * borrow_interest_rate
    self.interest_fiat = max(0, -self.fiat) * borrow_interest_rate
```

This calculates interest only on borrowed amounts (negative asset/fiat values).

**Sources:** [src/gym_trading_env/utils/portfolio.py:44-46]()

### Interest Rate Configuration

The `borrow_interest_rate` parameter is set during environment initialization. From the tutorial example [docs/source/rl_tutorial.rst:141]():

```python
env = gym.make("TradingEnv",
    borrow_interest_rate=0.0003/100,  # 0.0003% per timestep (hourly)
)
```

For a 1-hour timestep, this represents approximately 2.6% annual interest rate:
```
0.0003% * 24 hours * 365 days ≈ 2.6% per year
```

**Sources:** [docs/source/rl_tutorial.rst:141]()

## Portfolio Distribution Tracking

The `get_portfolio_distribution()` method provides detailed breakdown of portfolio composition:

```python
{
    "asset": max(0, self.asset),           # Owned asset quantity
    "fiat": max(0, self.fiat),             # Owned fiat quantity
    "borrowed_asset": max(0, -self.asset), # Borrowed asset quantity
    "borrowed_fiat": max(0, -self.fiat),   # Borrowed fiat quantity
    "interest_asset": self.interest_asset, # Interest owed on asset
    "interest_fiat": self.interest_fiat,   # Interest owed on fiat
}
```

This breakdown is useful for:
- Monitoring leverage exposure
- Tracking borrowing costs
- Visualizing portfolio state in renders
- Computing custom metrics

**Sources:** [src/gym_trading_env/utils/portfolio.py:49-57]()

## Code Entity Reference

### Key Classes and Methods

| Entity | Location | Purpose |
|--------|----------|---------|
| `Portfolio` | [src/gym_trading_env/utils/portfolio.py:1-58]() | Core class implementing trading mechanics |
| `Portfolio.valorisation()` | [src/gym_trading_env/utils/portfolio.py:7-13]() | Calculate portfolio value including debts |
| `Portfolio.position()` | [src/gym_trading_env/utils/portfolio.py:16-17]() | Calculate gross position |
| `Portfolio.real_position()` | [src/gym_trading_env/utils/portfolio.py:14-15]() | Calculate net position |
| `Portfolio.trade_to_position()` | [src/gym_trading_env/utils/portfolio.py:18-43]() | Execute trade to reach target position |
| `Portfolio.update_interest()` | [src/gym_trading_env/utils/portfolio.py:44-46]() | Accumulate borrowing interest |
| `Portfolio.get_portfolio_distribution()` | [src/gym_trading_env/utils/portfolio.py:49-57]() | Get detailed portfolio breakdown |
| `TargetPortfolio` | [src/gym_trading_env/utils/portfolio.py:59-67]() | Initialize portfolio at target position |

**Sources:** [src/gym_trading_env/utils/portfolio.py:1-67]()

### Configuration Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `positions` | `List[float]` | Allowed position values for action space | `[-1, -0.5, 0, 0.5, 1, 2]` |
| `trading_fees` | `float` | Fee rate per trade (as decimal) | `0.01/100` (0.01%) |
| `borrow_interest_rate` | `float` | Interest rate per timestep on borrowed amounts | `0.0003/100` (0.0003%) |

**Sources:** [docs/source/rl_tutorial.rst:139-142]()

## Summary

Complex trading operations in Gym-Trading-Env enable sophisticated strategies through:

1. **Continuous position values** from -∞ to +∞ representing portfolio allocation
2. **Short selling** via asset borrowing with interest charges
3. **Leverage trading** via fiat borrowing for amplified exposure
4. **Interest mechanics** that accumulate costs on borrowed positions
5. **Sophisticated fee handling** that accounts for position types

The `Portfolio` class encapsulates all trading logic, maintaining separate tracking of owned vs borrowed assets and accumulated interest. This design enables agents to learn complex trading behaviors while maintaining computational efficiency and numerical stability.

---

# Page: Limit Orders

# Limit Orders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This document describes the limit order system in Gym-Trading-Env, which allows trading agents to place conditional orders that execute automatically when the market price reaches a specified level. Limit orders enable more sophisticated trading strategies beyond direct position changes.

For information about basic position-based trading, see [Position System](#5.2). For details on the overall step execution flow, see [Episode Lifecycle](#3.4).

---

## Overview

The limit order system allows users to place orders that execute automatically when the asset price reaches a specified threshold during an episode. Unlike standard position actions that execute immediately, limit orders wait for favorable price conditions before executing.

**Key Characteristics:**
- Orders execute automatically when price conditions are met
- Multiple limit orders can be active simultaneously for different positions
- Orders can be persistent (remain active after execution) or one-time
- Execution occurs within the `step()` method before reward calculation
- Orders execute at the exact limit price, not the close price

Sources: [src/gym_trading_env/environments.py:217-231]()

---

## Limit Order Data Structure

### Internal Representation

Limit orders are stored in a dictionary attribute `_limit_orders` on the `TradingEnv` instance. The dictionary is initialized during environment reset and maps position values to order parameters.

```mermaid
graph LR
    ENV["TradingEnv<br/>instance"]
    DICT["_limit_orders<br/>(dict)"]
    POS1["Position 1<br/>(key)"]
    POS2["Position 0.5<br/>(key)"]
    PARAMS1["Order Parameters<br/>{'limit': 45000,<br/>'persistent': False}"]
    PARAMS2["Order Parameters<br/>{'limit': 50000,<br/>'persistent': True}"]
    
    ENV -->|"contains"| DICT
    DICT -->|"maps"| POS1
    DICT -->|"maps"| POS2
    POS1 -->|"to"| PARAMS1
    POS2 -->|"to"| PARAMS2
```

**Dictionary Structure:**
- **Key:** Position value (float or int) from the `positions` list
- **Value:** Dictionary containing:
  - `'limit'`: Target price (float) at which the order should execute
  - `'persistent'`: Boolean flag indicating if order remains after execution

Sources: [src/gym_trading_env/environments.py:168](), [src/gym_trading_env/environments.py:227-231]()

---

## Adding Limit Orders

### The `add_limit_order()` Method

The public method `add_limit_order()` is used to place or update limit orders during an episode.

**Method Signature:**
```python
def add_limit_order(self, position, limit, persistent = False)
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `position` | float/int | Target position (must be in `self.positions` list) |
| `limit` | float | Price level at which order should execute |
| `persistent` | bool | If `True`, order remains active after execution; if `False`, order is removed after execution |

**Behavior:**
- Overwrites any existing limit order for the same position
- Does not validate that the position exists in the `positions` list
- Order becomes active immediately and will be checked on subsequent steps

Sources: [src/gym_trading_env/environments.py:227-231]()

---

## Order Execution Mechanism

### Execution Logic Flow

```mermaid
flowchart TD
    START["step() called"]
    ACTION["Execute position_index action<br/>_take_action()"]
    IDX["Increment _idx<br/>and _step"]
    CHECK_LIMIT["_take_action_order_limit()"]
    CHECK_EMPTY{"_limit_orders<br/>empty?"}
    GET_TICKER["Get current ticker<br/>_get_ticker()"]
    ITERATE["For each position, params<br/>in _limit_orders"]
    CHECK_POS{"position !=<br/>_position?"}
    CHECK_PRICE{"limit <= high<br/>AND<br/>limit >= low?"}
    EXECUTE["Execute trade<br/>_trade(position, price=limit)"]
    CHECK_PERSIST{"persistent<br/>== False?"}
    DELETE["Delete order from<br/>_limit_orders"]
    CONTINUE["Continue to next order"]
    UPDATE["Update portfolio<br/>interest and valuation"]
    REWARD["Calculate reward"]
    
    START --> ACTION
    ACTION --> IDX
    IDX --> CHECK_LIMIT
    CHECK_LIMIT --> CHECK_EMPTY
    CHECK_EMPTY -->|"Yes"| UPDATE
    CHECK_EMPTY -->|"No"| GET_TICKER
    GET_TICKER --> ITERATE
    ITERATE --> CHECK_POS
    CHECK_POS -->|"No"| CONTINUE
    CHECK_POS -->|"Yes"| CHECK_PRICE
    CHECK_PRICE -->|"No"| CONTINUE
    CHECK_PRICE -->|"Yes"| EXECUTE
    EXECUTE --> CHECK_PERSIST
    CHECK_PERSIST -->|"Yes"| DELETE
    CHECK_PERSIST -->|"No"| CONTINUE
    DELETE --> CONTINUE
    CONTINUE -->|"More orders"| ITERATE
    CONTINUE -->|"Done"| UPDATE
    UPDATE --> REWARD
```

Sources: [src/gym_trading_env/environments.py:217-224](), [src/gym_trading_env/environments.py:233-272]()

---

## Price Matching Algorithm

### Execution Conditions

A limit order executes when the price specified by the `limit` parameter falls within the trading range (high-low) of the current candle. This simulates realistic order execution where a limit order would be filled if the market price touched the limit level during the period.

**Execution Condition:**
```
params['limit'] <= ticker["high"] AND params['limit'] >= ticker["low"]
```

**Key Points:**
- The order executes at exactly the `limit` price, not at `open`, `close`, `high`, or `low`
- Requires DataFrame to contain `"high"` and `"low"` columns for limit order functionality
- If multiple orders meet execution criteria in the same step, all execute in iteration order
- Orders only execute if they would change the current position

### Execution Price

When a limit order executes, the trade occurs at the specified limit price via:
```python
self._trade(position, price= params['limit'])
```

This differs from standard position actions, which execute at the current close price. The limit price is used for:
- Trading fee calculation
- Portfolio rebalancing
- Historical tracking

Sources: [src/gym_trading_env/environments.py:217-223]()

---

## Persistent vs Non-Persistent Orders

### Non-Persistent Orders (Default)

**Behavior:**
- `persistent = False` (default)
- Order is removed from `_limit_orders` after execution
- Suitable for one-time conditional trades

**Example Use Case:**
Setting a take-profit order that executes once when the price reaches a target level.

### Persistent Orders

**Behavior:**
- `persistent = True`
- Order remains in `_limit_orders` after execution
- Will execute again if conditions are met in future steps

**Example Use Case:**
Maintaining a standing order to enter a position whenever the price dips to a certain level, regardless of how many times it happens during an episode.

### Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Added: add_limit_order()
    Added --> Active: Order stored in _limit_orders
    Active --> Checking: Each step()
    Checking --> Active: Conditions not met
    Checking --> Executing: Price in range & position != current
    Executing --> Active: persistent = True
    Executing --> Removed: persistent = False
    Removed --> [*]
    Active --> Removed: reset() called
```

Sources: [src/gym_trading_env/environments.py:217-231]()

---

## Integration with Environment Lifecycle

### Initialization and Reset

The `_limit_orders` dictionary is initialized during `reset()`:

```python
def reset(self, seed = None, options=None, **kwargs):
    # ... other initialization ...
    self._limit_orders = {}
    # ... continue reset ...
```

**Implications:**
- All limit orders are cleared at the start of each episode
- Orders must be re-added after each reset
- No limit orders persist across episodes

### Step Execution Order

Limit orders are checked after the agent's action but before portfolio interest and reward calculation:

**Step Sequence:**
1. Execute agent's position action (if provided)
2. Increment step counter and DataFrame index
3. **Execute limit orders** (`_take_action_order_limit()`)
4. Update portfolio interest
5. Calculate portfolio valuation
6. Calculate reward
7. Check termination conditions

This ordering ensures limit orders execute at the current timestep's prices before rewards are computed.

Sources: [src/gym_trading_env/environments.py:163-199](), [src/gym_trading_env/environments.py:233-272]()

---

## Code Entity Reference

### Key Methods and Attributes

| Entity | Type | Location | Description |
|--------|------|----------|-------------|
| `_limit_orders` | dict | `TradingEnv` | Stores active limit orders |
| `add_limit_order()` | method | `TradingEnv` | Public API to add limit orders |
| `_take_action_order_limit()` | method | `TradingEnv` | Checks and executes limit orders |
| `_trade()` | method | `TradingEnv` | Executes position changes |
| `_get_ticker()` | method | `TradingEnv` | Retrieves current candle data |

### Method Call Graph

```mermaid
graph TD
    RESET["reset()<br/>line 163"]
    STEP["step()<br/>line 233"]
    ADD["add_limit_order()<br/>line 227"]
    TAKE_LIMIT["_take_action_order_limit()<br/>line 217"]
    TRADE["_trade()<br/>line 204"]
    GET_TICKER["_get_ticker()<br/>line 147"]
    
    RESET -->|"initializes"| DICT["_limit_orders = {}<br/>line 168"]
    ADD -->|"updates"| DICT
    STEP -->|"calls"| TAKE_LIMIT
    TAKE_LIMIT -->|"calls"| GET_TICKER
    TAKE_LIMIT -->|"calls"| TRADE
    TAKE_LIMIT -->|"deletes from"| DICT
```

Sources: [src/gym_trading_env/environments.py:147-231]()

---

## Usage Examples

### Basic One-Time Limit Order

```python
import gymnasium as gym
import gym_trading_env

env = gym.make("TradingEnv", df=df, positions=[0, 1])
obs, info = env.reset()

# Place a limit order to go long (position 1) when price drops to 45000
env.add_limit_order(position=1, limit=45000.0, persistent=False)

# Order will execute automatically in subsequent steps if price reaches 45000
for step in range(100):
    obs, reward, done, truncated, info = env.step()
    if done or truncated:
        break
```

### Multiple Limit Orders

```python
# Set multiple conditional orders at different price levels
env.add_limit_order(position=1, limit=45000.0)   # Buy at 45000
env.add_limit_order(position=0, limit=55000.0)   # Sell at 55000
env.add_limit_order(position=0.5, limit=50000.0) # Half position at 50000
```

### Persistent Standing Order

```python
# Maintain a standing order that executes repeatedly
env.add_limit_order(position=1, limit=45000.0, persistent=True)

# This order will execute every time the price touches 45000
# Useful for dollar-cost averaging or recurring entry strategies
```

---

## Limitations and Considerations

### Order Constraints

**Single Order Per Position:**
- Only one limit order can exist for each position value
- Adding a new order for the same position overwrites the previous order
- To maintain multiple price levels, use different position values

**No Order Priority:**
- If multiple orders execute in the same step, they execute in dictionary iteration order
- No control over execution sequence when multiple conditions are met

### Price Execution Model

**Simplified Execution:**
- Assumes infinite liquidity at the limit price
- No slippage modeling beyond the limit price
- No partial fills (entire position change occurs instantly)

**Data Requirements:**
- Requires `"high"` and `"low"` columns in the DataFrame
- Without these columns, limit orders cannot function properly

### Position Validation

**No Validation on Addition:**
- `add_limit_order()` does not verify the position exists in `self.positions`
- Invalid positions will be silently stored but never execute
- Runtime errors may occur if position is not in the positions list

### Episode Boundaries

**No Persistence Across Episodes:**
- All limit orders are cleared on `reset()`
- Orders must be re-established after each episode begins
- Cannot set "standing orders" that persist across training

Sources: [src/gym_trading_env/environments.py:217-231]()

---

## Implementation Details

### Dictionary Key-Value Structure

The `_limit_orders` dictionary uses position values as keys, which means:
- Positions must be hashable (int or float)
- Dictionary lookup is O(1) for checking/updating orders
- Only one order per position is supported by design

### Execution at Exact Price

The execution mechanism:
```python
self._trade(position, price= params['limit'])
```

This calls the internal `_trade()` method with an explicit price parameter, which:
- Overrides the default close price
- Ensures trading fees are calculated on the limit price
- Provides accurate historical tracking of execution prices

Sources: [src/gym_trading_env/environments.py:204-211](), [src/gym_trading_env/environments.py:217-223]()

---

## Relationship to Other Systems

### Portfolio Management

Limit orders interact with the portfolio system through `_trade()`:
- Portfolio rebalancing occurs at the limit price
- Trading fees apply based on the limit price
- Portfolio valuation reflects the executed trade

For more details, see [Position System](#5.2).

### Historical Tracking

When a limit order executes:
- The `_position` attribute is updated
- Historical info records the position change
- The position change affects subsequent observations (via dynamic features)

For more details, see [History Object](#8.4).

### Multi-Dataset Environments

The `MultiDatasetTradingEnv` class inherits the limit order functionality without modification:
- Limit orders work identically in multi-dataset scenarios
- Orders are cleared when switching between datasets (on reset)
- No special handling required for multi-dataset training

For more details, see [MultiDatasetTradingEnv](#3.2).

Sources: [src/gym_trading_env/environments.py:309-401]()

---

# Page: Visualization and Rendering

# Visualization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/render.rst](docs/source/render.rst)
- [src/gym_trading_env/renderer.py](src/gym_trading_env/renderer.py)

</details>



## Purpose and Scope

This section covers the visualization system for analyzing trading episodes and agent performance. The renderer is a Flask-based web application that loads saved episode logs and displays interactive charts using pyecharts. The system is designed to run separately from training to avoid performance overhead during agent learning.

For information about how to save episode logs during training, see the `save_for_render` method in [TradingEnv API](#9.1). For details on custom metrics tracked during training, see [Performance Metrics](#5.4). For information on the History object structure that underlies the visualization data, see [History Object](#8.4).

---

## Architecture Overview

The visualization system follows a **decoupled architecture** where training and rendering occur in separate processes. This design prevents rendering overhead from impacting training performance.

```mermaid
graph TB
    subgraph "Training Process"
        ENV["TradingEnv / MultiDatasetTradingEnv"]
        HISTORY["History Object<br/>(episode state)"]
        SAVE["save_for_render()"]
        ENV --> HISTORY
        HISTORY --> SAVE
    end
    
    subgraph "File System"
        PKL["Episode Logs<br/>.pkl files"]
        SAVE --> PKL
    end
    
    subgraph "Visualization Process"
        RENDERER["Renderer Class"]
        FLASK["Flask Web Server<br/>localhost:5000"]
        PYECHARTS["pyecharts Charts<br/>Interactive Visualization"]
        
        PKL --> RENDERER
        RENDERER --> FLASK
        FLASK --> PYECHARTS
    end
    
    subgraph "User Interface"
        BROWSER["Web Browser"]
        PYECHARTS --> BROWSER
    end
```

**Sources:** [src/gym_trading_env/renderer.py:1-66](), [docs/source/render.rst:1-99]()

---

## Two-Script Workflow

The visualization system requires two separate Python scripts to maintain training performance:

### Training Script

In the training script, call `save_for_render()` at the end of episodes you want to visualize:

```python
# Training script
env = gym.make("TradingEnv", ...)

for episode in range(num_episodes):
    obs, info = env.reset()
    done = False
    
    while not done:
        action = agent.predict(obs)
        obs, reward, done, truncated, info = env.step(action)
    
    # Save episode for visualization
    env.save_for_render(dir="render_logs")
```

### Rendering Script

In a separate script, create a `Renderer` instance and launch the web server:

```python
# render_script.py
from gym_trading_env.renderer import Renderer

renderer = Renderer(render_logs_dir="render_logs")
renderer.run()
```

This launches a Flask server typically at `http://127.0.0.1:5000`.

**Sources:** [docs/source/render.rst:13-42]()

---

## Renderer Class Architecture

The `Renderer` class [src/gym_trading_env/renderer.py:13-66]() manages the Flask application and chart generation:

```mermaid
graph TB
    subgraph "Renderer Class"
        INIT["__init__(render_logs_dir)"]
        ADD_METRIC["add_metric(name, function)"]
        ADD_LINE["add_line(name, function, line_options)"]
        COMPUTE["compute_metrics(df)"]
        RUN["run()"]
    end
    
    subgraph "Flask Application"
        ROUTE_INDEX["Route: /<br/>Lists available episodes"]
        ROUTE_UPDATE["Route: /update_data/&lt;name&gt;<br/>Loads episode data"]
        ROUTE_METRICS["Route: /metrics<br/>Returns computed metrics"]
    end
    
    subgraph "Internal State"
        APP["self.app (Flask)"]
        DF["self.df (DataFrame)"]
        METRICS["self.metrics (list)"]
        LINES["self.lines (list)"]
    end
    
    INIT --> APP
    INIT --> METRICS
    INIT --> LINES
    ADD_METRIC --> METRICS
    ADD_LINE --> LINES
    RUN --> ROUTE_INDEX
    RUN --> ROUTE_UPDATE
    RUN --> ROUTE_METRICS
    ROUTE_UPDATE --> DF
    ROUTE_METRICS --> COMPUTE
```

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `self.app` | Flask | Web server instance |
| `self.df` | DataFrame | Currently loaded episode data |
| `self.metrics` | list | Metric definitions (name, function) |
| `self.lines` | list | Custom line definitions (name, function, options) |
| `render_logs_dir` | str | Directory containing .pkl files |

**Sources:** [src/gym_trading_env/renderer.py:13-31]()

---

## Flask Routes and Endpoints

The renderer exposes three HTTP endpoints:

```mermaid
graph LR
    subgraph "Client Browser"
        PAGE["HTML Page"]
        JS["JavaScript"]
    end
    
    subgraph "Flask Routes"
        ROOT["GET /<br/>index.html"]
        UPDATE["GET /update_data/&lt;name&gt;<br/>Returns chart config"]
        METRICS["GET /metrics<br/>Returns JSON metrics"]
    end
    
    subgraph "Backend Processing"
        GLOB["glob.glob()<br/>Find .pkl files"]
        PICKLE["pd.read_pickle()<br/>Load DataFrame"]
        CHARTS["charts(df, lines)<br/>Generate visualization"]
        COMPUTE["compute_metrics(df)<br/>Calculate values"]
    end
    
    PAGE -->|Initial request| ROOT
    ROOT --> GLOB
    JS -->|AJAX request| UPDATE
    UPDATE --> PICKLE
    PICKLE --> CHARTS
    JS -->|AJAX request| METRICS
    METRICS --> COMPUTE
```

### Route: `/` (Index)
- **Purpose:** Displays the main page with episode selector
- **Implementation:** [src/gym_trading_env/renderer.py:45-49]()
- **Behavior:** Scans `render_logs_dir` for `.pkl` files and passes filenames to template

### Route: `/update_data/<name>`
- **Purpose:** Loads episode data and returns chart configuration
- **Implementation:** [src/gym_trading_env/renderer.py:51-58]()
- **Behavior:** 
  - Reads specified `.pkl` file using `pd.read_pickle()`
  - Calls `charts()` function from `utils.charts` module
  - Returns pyecharts configuration as JSON

### Route: `/metrics`
- **Purpose:** Computes and returns metric values for current episode
- **Implementation:** [src/gym_trading_env/renderer.py:60-63]()
- **Behavior:** Executes metric functions on current DataFrame and returns JSON

**Sources:** [src/gym_trading_env/renderer.py:45-65]()

---

## Episode Log File Format

Episode logs are saved as pickled pandas DataFrames containing the complete History object state:

### File Structure

| Property | Description |
|----------|-------------|
| **Format** | Pickle (.pkl) |
| **Content** | pandas DataFrame (converted from History object) |
| **Naming** | User-specified or auto-generated |
| **Location** | Directory specified in `save_for_render(dir=...)` |

### DataFrame Columns

The DataFrame includes all data tracked by the History object:

| Column Type | Examples | Source |
|-------------|----------|--------|
| **Price Data** | `open`, `high`, `low`, `close`, `volume` | Original market data |
| **Portfolio State** | `portfolio_valuation`, `portfolio_distribution` | Portfolio calculations |
| **Position Info** | `position`, `real_position` | Trading positions |
| **Transaction Costs** | `fee`, `interest_payed` | Cost tracking |
| **Custom Metrics** | User-defined via `add_metric()` | Custom tracking |
| **Features** | All observation features | Feature engineering output |

### DataFrame Index

The DataFrame index contains timestamps from the original market data, enabling time-series analysis and annualized return calculations.

**Sources:** [src/gym_trading_env/renderer.py:56](), [docs/source/render.rst:18-23]()

---

## Default Metrics

The Renderer includes two built-in metrics calculated on episode load:

```mermaid
graph LR
    subgraph "Built-in Metrics"
        MR["Market Return<br/>(close[-1] / close[0] - 1) * 100"]
        PR["Portfolio Return<br/>(portfolio_valuation[-1] / portfolio_valuation[0] - 1) * 100"]
    end
    
    subgraph "DataFrame"
        CLOSE["df['close']"]
        PORT["df['portfolio_valuation']"]
    end
    
    CLOSE --> MR
    PORT --> PR
```

### Implementation

Default metrics are defined in the Renderer constructor [src/gym_trading_env/renderer.py:20-29]():

| Metric | Formula | Format |
|--------|---------|--------|
| **Market Return** | `(close[-1] / close[0] - 1) * 100` | Percentage (2 decimals) |
| **Portfolio Return** | `(portfolio_valuation[-1] / portfolio_valuation[0] - 1) * 100` | Percentage (2 decimals) |

**Sources:** [src/gym_trading_env/renderer.py:20-29]()

---

## Adding Custom Lines

Custom lines overlay additional data series on the price chart. The `add_line()` method accepts a function that processes the History DataFrame:

### Method Signature

```python
renderer.add_line(name, function, line_options=None)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Display name for the line |
| `function` | callable | Function that takes DataFrame and returns Series/array |
| `line_options` | dict (optional) | Visual styling: `{"color": str, "width": int}` |

### Example: Moving Averages

```python
renderer = Renderer(render_logs_dir="render_logs")

# Add 10-period simple moving average
renderer.add_line(
    name="sma10",
    function=lambda df: df["close"].rolling(10).mean(),
    line_options={"width": 1, "color": "purple"}
)

# Add 20-period simple moving average
renderer.add_line(
    name="sma20",
    function=lambda df: df["close"].rolling(20).mean(),
    line_options={"width": 1, "color": "blue"}
)

renderer.run()
```

### Function Contract

The function parameter must:
- Accept a pandas DataFrame (the History object converted to DataFrame)
- Return a pandas Series, 1-D numpy array, or list
- Return values with length equal to `len(df)`
- Handle any missing data appropriately (e.g., NaN for rolling calculations)

**Sources:** [docs/source/render.rst:44-69](), [src/gym_trading_env/renderer.py:36-40]()

---

## Adding Custom Metrics

Custom metrics display scalar values computed from episode data. The `add_metric()` method accepts a function that processes the History DataFrame:

### Method Signature

```python
renderer.add_metric(name, function)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Display name for the metric |
| `function` | callable | Function that takes DataFrame and returns formatted string |

### Example: Annualized Returns

```python
renderer = Renderer(render_logs_dir="render_logs")

# Annualized market return
renderer.add_metric(
    name="Annual Market Return",
    function=lambda df: (
        f"{((df['close'].iloc[-1] / df['close'].iloc[0]) ** "
        f"(pd.Timedelta(days=365) / (df.index.values[-1] - df.index.values[0])) - 1) * 100:0.2f}%"
    )
)

# Annualized portfolio return
renderer.add_metric(
    name="Annual Portfolio Return",
    function=lambda df: (
        f"{((df['portfolio_valuation'].iloc[-1] / df['portfolio_valuation'].iloc[0]) ** "
        f"(pd.Timedelta(days=365) / (df.index.values[-1] - df.index.values[0])) - 1) * 100:0.2f}%"
    )
)

renderer.run()
```

### Function Contract

The function parameter must:
- Accept a pandas DataFrame (the History object converted to DataFrame)
- Return a string (formatted for display)
- Handle any edge cases (division by zero, empty data, etc.)

### Metric Computation Flow

```mermaid
sequenceDiagram
    participant Browser
    participant Flask
    participant Renderer
    participant MetricFunctions
    
    Browser->>Flask: GET /metrics
    Flask->>Renderer: compute_metrics(self.df)
    loop For each metric
        Renderer->>MetricFunctions: metric["function"](df)
        MetricFunctions-->>Renderer: formatted string
        Renderer->>Renderer: metric["value"] = result
    end
    Renderer-->>Flask: List of {name, value} dicts
    Flask-->>Browser: JSON response
```

**Sources:** [docs/source/render.rst:72-99](), [src/gym_trading_env/renderer.py:32-35](), [src/gym_trading_env/renderer.py:41-43]()

---

## Visualization Technology Stack

The renderer uses a modern web technology stack for interactive charting:

```mermaid
graph TB
    subgraph "Backend"
        FLASK["Flask 2.x<br/>Web Framework"]
        PANDAS["pandas<br/>Data Processing"]
        PYECHARTS["pyecharts<br/>Chart Generation"]
    end
    
    subgraph "Frontend"
        HTML["HTML Template<br/>index.html"]
        ECHARTS["Apache ECharts<br/>JavaScript Library"]
        AJAX["AJAX Requests<br/>Dynamic Updates"]
    end
    
    subgraph "Configuration"
        CURRENT_CONFIG["CurrentConfig<br/>pyecharts settings"]
        OPTS["opts module<br/>Chart options"]
    end
    
    FLASK --> HTML
    PYECHARTS --> ECHARTS
    PYECHARTS --> CURRENT_CONFIG
    PYECHARTS --> OPTS
    HTML --> AJAX
    AJAX --> FLASK
    PANDAS --> PYECHARTS
```

### Key Dependencies

| Library | Purpose | Version Reference |
|---------|---------|-------------------|
| **Flask** | HTTP server and routing | [src/gym_trading_env/renderer.py:1]() |
| **pyecharts** | Python bindings for Apache ECharts | [src/gym_trading_env/renderer.py:3-5]() |
| **pandas** | DataFrame operations | [src/gym_trading_env/renderer.py:10]() |

### Template System

The renderer uses Flask's template rendering:
- **Static files:** Served from `./templates/` directory [src/gym_trading_env/renderer.py:15]()
- **Template loading:** Debug mode with explicit template loading [src/gym_trading_env/renderer.py:17]()
- **Main template:** `index.html` displays episode selector and charts [src/gym_trading_env/renderer.py:49]()

**Sources:** [src/gym_trading_env/renderer.py:1-17](), [docs/source/render.rst:6-8]()

---

## Performance Considerations

The visualization system is designed with specific performance characteristics:

### Design Principles

| Principle | Rationale | Implementation |
|-----------|-----------|----------------|
| **Decoupled Processes** | Training performance unaffected by rendering | Separate scripts [docs/source/render.rst:16]() |
| **Lazy Loading** | Charts generated on-demand | Episode loaded only when selected [src/gym_trading_env/renderer.py:56]() |
| **Post-Processing** | Complex calculations after training complete | Metrics computed in render script [src/gym_trading_env/renderer.py:41-43]() |
| **File-Based Storage** | No real-time streaming overhead | Pickle serialization [src/gym_trading_env/renderer.py:56]() |

### Performance Note from Documentation

> "For the render not to perturb the training, it needs to be performed in a separate python script. This way you can explore your episode results without disturbing your RL-agent training."

This architecture ensures that:
- Training runs at maximum speed without Flask/charting overhead
- Multiple episodes can be saved and compared later
- Heavy computations (custom metrics, line calculations) occur offline
- Interactive exploration doesn't impact agent learning

**Sources:** [docs/source/render.rst:16]()

---

## Summary

The visualization system provides:

1. **Decoupled Architecture:** Separate training and visualization processes for optimal performance
2. **File-Based Logs:** Episode data saved as pickled DataFrames for offline analysis
3. **Web Interface:** Flask-based server with pyecharts for interactive charting
4. **Extensibility:** Custom lines and metrics via function-based API
5. **Default Metrics:** Built-in market and portfolio return calculations
6. **HTTP API:** RESTful endpoints for episode selection and metric computation

The system balances ease of use (simple two-script workflow) with flexibility (customizable visualizations) while maintaining training performance through complete process separation.

**Sources:** [docs/source/render.rst:1-99](), [src/gym_trading_env/renderer.py:1-66]()

---

# Page: Renderer System

# Renderer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/render.rst](docs/source/render.rst)
- [src/gym_trading_env/renderer.py](src/gym_trading_env/renderer.py)

</details>



## Purpose and Scope

The Renderer System provides web-based visualization of trading episodes through a Flask application. It enables users to inspect agent performance, portfolio evolution, and market conditions after training completes. The system operates independently from the training loop to prevent visualization overhead from impacting training performance.

This page covers the Flask-based renderer architecture, web interface routes, customization mechanisms, and the file-based communication protocol between training and rendering. For information about saving episode logs, see [Saving Episode Logs](#7.2). For adding custom visualization metrics during training, see [Custom Metrics](#8.2).

**Sources:** [docs/source/render.rst:1-16](), [src/gym_trading_env/renderer.py:1-67]()

---

## System Architecture

The Renderer System consists of three main components that communicate through serialized episode logs:

```mermaid
graph TB
    subgraph "Training Process"
        ENV["TradingEnv"]
        HISTORY["History Object"]
        ENV -->|"step() updates"| HISTORY
        ENV -->|"save_for_render()"| LOGS
    end
    
    subgraph "File System"
        LOGS["Episode Logs<br/>.pkl files"]
    end
    
    subgraph "Renderer Process (Separate Python Script)"
        RENDERER["Renderer Class"]
        FLASK["Flask App"]
        ROUTES["Route Handlers<br/>/, /update_data, /metrics"]
        CHARTS["charts() Function<br/>pyecharts generation"]
        
        RENDERER -->|"initializes"| FLASK
        RENDERER -->|"configures"| ROUTES
        ROUTES -->|"loads from"| LOGS
        ROUTES -->|"generates"| CHARTS
    end
    
    subgraph "Web Browser"
        UI["HTML Interface<br/>index.html"]
        ECHARTS["Interactive Charts<br/>pyecharts visualization"]
    end
    
    LOGS -.->|"pd.read_pickle()"| ROUTES
    ROUTES -->|"HTTP responses"| UI
    CHARTS -->|"JSON options"| ECHARTS
    UI -->|"AJAX requests"| ROUTES
```

**Decoupled Architecture:** The training and rendering processes execute in separate Python scripts. Training saves episode state to `.pkl` files using `env.save_for_render()`, while the renderer loads these files on-demand. This separation ensures training performance remains unaffected by visualization overhead.

**Sources:** [docs/source/render.rst:16-39](), [src/gym_trading_env/renderer.py:13-65]()

---

## Renderer Class Structure

The `Renderer` class encapsulates all visualization functionality:

```mermaid
classDiagram
    class Renderer {
        -Flask app
        -str render_logs_dir
        -DataFrame df
        -list~dict~ metrics
        -list~dict~ lines
        
        +__init__(render_logs_dir)
        +add_metric(name, function)
        +add_line(name, function, line_options)
        +compute_metrics(df)
        +run()
    }
    
    class Flask {
        +route(path)
        +render_template(template, **kwargs)
        +jsonify(data)
        +run()
    }
    
    class charts {
        <<function>>
        +charts(df, lines)
    }
    
    Renderer --> Flask : contains
    Renderer --> charts : calls
```

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `app` | `Flask` | Flask application instance |
| `render_logs_dir` | `str` | Directory containing `.pkl` episode logs |
| `df` | `DataFrame` | Currently loaded episode data |
| `metrics` | `list[dict]` | Metric definitions with name and calculation function |
| `lines` | `list[dict]` | Custom line definitions for chart overlays |

**Default Metrics:** The renderer initializes with two built-in metrics at [src/gym_trading_env/renderer.py:20-29]():
- **Market Return:** Percentage change in close price from episode start to end
- **Portfolio Return:** Percentage change in portfolio valuation from start to end

**Sources:** [src/gym_trading_env/renderer.py:13-30]()

---

## Flask Route System

The renderer exposes three HTTP routes that handle the web interface and data serving:

```mermaid
sequenceDiagram
    participant Browser
    participant Route_Index as "/ route"
    participant Route_Update as "/update_data/<name> route"
    participant Route_Metrics as "/metrics route"
    participant FileSystem as "*.pkl Files"
    participant Charts as "charts() Function"
    
    Browser->>Route_Index: GET /
    Route_Index->>FileSystem: glob(render_logs_dir/*.pkl)
    FileSystem-->>Route_Index: List of .pkl files
    Route_Index-->>Browser: render_template('index.html', render_names)
    
    Browser->>Route_Update: GET /update_data/episode_001.pkl
    Route_Update->>FileSystem: pd.read_pickle(file)
    FileSystem-->>Route_Update: DataFrame
    Route_Update->>Charts: charts(df, lines)
    Charts-->>Route_Update: Chart options (JSON)
    Route_Update-->>Browser: dump_options_with_quotes()
    
    Browser->>Route_Metrics: GET /metrics
    Route_Metrics->>Route_Metrics: compute_metrics(df)
    Route_Metrics-->>Browser: jsonify(metrics)
```

### Route Details

**Index Route (`/`)** [src/gym_trading_env/renderer.py:45-49]()
- Scans `render_logs_dir` for all `.pkl` files using `glob.glob()`
- Extracts filenames with `Path(path).name`
- Renders `index.html` template with list of available episodes
- Serves as the landing page for episode selection

**Update Data Route (`/update_data/<name>`)** [src/gym_trading_env/renderer.py:51-58]()
- Accepts episode filename as URL parameter
- Loads episode data with `pd.read_pickle()`
- Stores DataFrame in `self.df` for metric computation
- Calls `charts(self.df, self.lines)` to generate pyecharts configuration
- Returns chart options as JSON via `dump_options_with_quotes()`

**Metrics Route (`/metrics`)** [src/gym_trading_env/renderer.py:60-63]()
- Computes all registered metrics using `compute_metrics()`
- Returns JSON array of `{name, value}` objects
- Metrics display in web interface sidebar

**Sources:** [src/gym_trading_env/renderer.py:44-65]()

---

## Basic Usage Workflow

The typical workflow involves two separate Python scripts:

### Step 1: Save Episode Logs (Training Script)

```python
# During or after training
env.save_for_render(dir="render_logs")
```

This saves the History object as a serialized DataFrame to `render_logs/` directory.

### Step 2: Launch Renderer (Separate Script)

```python
from gym_trading_env.renderer import Renderer

renderer = Renderer(render_logs_dir="render_logs")
renderer.run()
```

**Console Output:**
```
* Running on http://127.0.0.1:5000
```

### Step 3: Access Web Interface

Navigate to `http://127.0.0.1:5000` in a web browser to view:
- Episode selection dropdown
- Interactive price chart with portfolio overlay
- Position indicators (long/short/neutral)
- Performance metrics panel

**Sources:** [docs/source/render.rst:13-42]()

---

## Customization: Adding Lines

Custom lines overlay additional data series on the main chart. Lines are defined by a computation function that processes the episode DataFrame:

```mermaid
graph LR
    RENDERER["Renderer Instance"]
    ADD_LINE["add_line(name, function, line_options)"]
    LINES_LIST["lines attribute<br/>list of dicts"]
    CHARTS_FUNC["charts() function"]
    PYECHARTS["pyecharts Line"]
    
    RENDERER -->|"method call"| ADD_LINE
    ADD_LINE -->|"appends to"| LINES_LIST
    LINES_LIST -->|"passed to"| CHARTS_FUNC
    CHARTS_FUNC -->|"creates"| PYECHARTS
```

### Interface Definition

**Method Signature:** [src/gym_trading_env/renderer.py:36-40]()

```python
def add_line(self, name, function, line_options=None)
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | `str` | Yes | Display name for the line in chart legend |
| `function` | `callable` | Yes | Takes DataFrame, returns Series/array/list of equal length |
| `line_options` | `dict` | No | Visual styling with keys `color` (str) and `width` (int) |

### Example: Moving Averages

```python
renderer = Renderer(render_logs_dir="render_logs")

# 10-period Simple Moving Average
renderer.add_line(
    name="sma10",
    function=lambda df: df["close"].rolling(10).mean(),
    line_options={"width": 1, "color": "purple"}
)

# 20-period Simple Moving Average
renderer.add_line(
    name="sma20",
    function=lambda df: df["close"].rolling(20).mean(),
    line_options={"width": 1, "color": "blue"}
)

renderer.run()
```

**Function Contract:** The lambda/function receives the History object converted to a pandas DataFrame [docs/source/render.rst:67](). It must return data matching the DataFrame's row count. The conversion to DataFrame occurs because "performance does not really matter anymore during renders" [docs/source/render.rst:67]().

**Sources:** [docs/source/render.rst:44-68](), [src/gym_trading_env/renderer.py:36-40]()

---

## Customization: Adding Metrics

Custom metrics display computed statistics in the web interface sidebar. Unlike lines, metrics return formatted strings rather than data series:

```mermaid
graph TB
    RENDERER["Renderer Instance"]
    ADD_METRIC["add_metric(name, function)"]
    METRICS_LIST["metrics attribute<br/>list of dicts"]
    COMPUTE["compute_metrics(df)"]
    ROUTE["/metrics route"]
    BROWSER["Web Interface Sidebar"]
    
    RENDERER -->|"method call"| ADD_METRIC
    ADD_METRIC -->|"appends to"| METRICS_LIST
    METRICS_LIST -->|"iterated by"| COMPUTE
    COMPUTE -->|"called from"| ROUTE
    ROUTE -->|"JSON response"| BROWSER
```

### Interface Definition

**Method Signature:** [src/gym_trading_env/renderer.py:32-35]()

```python
def add_metric(self, name, function)
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | `str` | Yes | Display label for the metric |
| `function` | `callable` | Yes | Takes DataFrame, returns formatted string |

### Example: Annualized Returns

```python
import pandas as pd

renderer = Renderer(render_logs_dir="render_logs")

# Annualized market return
renderer.add_metric(
    name="Annual Market Return",
    function=lambda df: f"{((df['close'].iloc[-1] / df['close'].iloc[0]) ** "
                        f"(pd.Timedelta(days=365) / (df.index.values[-1] - df.index.values[0])) - 1) * 100:0.2f}%"
)

# Annualized portfolio return
renderer.add_metric(
    name="Annual Portfolio Return",
    function=lambda df: f"{((df['portfolio_valuation'].iloc[-1] / df['portfolio_valuation'].iloc[0]) ** "
                        f"(pd.Timedelta(days=365) / (df.index.values[-1] - df.index.values[0])) - 1) * 100:0.2f}%"
)

renderer.run()
```

**Function Contract:** The function receives a DataFrame (converted from History object) and must return a string. The `compute_metrics()` method at [src/gym_trading_env/renderer.py:41-43]() executes all metric functions and stores results in the `value` key of each metric dictionary.

**Sources:** [docs/source/render.rst:72-98](), [src/gym_trading_env/renderer.py:32-43]()

---

## Data Format and Communication

The renderer communicates with training through serialized pandas DataFrames:

### Episode Log Structure

**File Format:** Pickle (`.pkl`) files written by `env.save_for_render()`

**DataFrame Columns:** The serialized DataFrame contains all History object data, including:
- Market data columns (`open`, `close`, `high`, `low`, `volume`)
- Portfolio state (`portfolio_valuation`, `position`)
- Trading actions and rewards
- Custom metrics added via `env.add_metric()`

**Index:** DateTime index representing episode timestamps

### Loading Process

```mermaid
flowchart LR
    PKL["episode_001.pkl<br/>Serialized DataFrame"]
    GLOB["glob.glob()<br/>File Discovery"]
    READ["pd.read_pickle()<br/>Deserialization"]
    DF["self.df<br/>DataFrame Instance"]
    CHARTS["charts() Function<br/>Visualization Generation"]
    
    PKL -->|"scanned by"| GLOB
    PKL -->|"loaded by"| READ
    READ -->|"stored in"| DF
    DF -->|"passed to"| CHARTS
    DF -->|"used by"| METRICS["compute_metrics()"]
```

**File Discovery:** [src/gym_trading_env/renderer.py:47]() uses `glob.glob(f"{self.render_logs_dir}/*.pkl")` to find all episode logs.

**Deserialization:** [src/gym_trading_env/renderer.py:56]() loads files with `pd.read_pickle()`, which reconstructs the DataFrame object from disk.

**State Management:** The `self.df` attribute [src/gym_trading_env/renderer.py:18]() maintains the currently loaded episode, enabling metric computation and chart generation from the same data.

**Sources:** [src/gym_trading_env/renderer.py:14-58]()

---

## Flask Application Configuration

The Flask application is configured for local development with specific settings:

### Initialization

[src/gym_trading_env/renderer.py:14-19]()

```python
self.app = Flask(__name__, static_folder="./templates/")
self.app.config["EXPLAIN_TEMPLATE_LOADING"] = True
```

**Key Configuration:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `static_folder` | `"./templates/"` | Serves static assets from templates directory |
| `EXPLAIN_TEMPLATE_LOADING` | `True` | Enables template loading diagnostics |

### Server Launch

[src/gym_trading_env/renderer.py:65]()

```python
self.app.run()
```

By default, Flask runs on:
- **Host:** `127.0.0.1` (localhost only)
- **Port:** `5000`
- **Debug Mode:** Disabled (commented out at line 16)

**Security Note:** The renderer binds to localhost, making it accessible only from the local machine. This is appropriate for local analysis but requires SSH tunneling for remote server access.

**Sources:** [src/gym_trading_env/renderer.py:13-65]()

---

## Chart Generation System

The `charts()` function from [src/gym_trading_env/utils/charts.py]() generates pyecharts visualization configurations:

```mermaid
graph TB
    UPDATE_ROUTE["/update_data/<name> route"]
    DATAFRAME["DataFrame<br/>(loaded episode)"]
    LINES_PARAM["lines parameter<br/>list of custom lines"]
    CHARTS_FUNC["charts(df, lines)"]
    PYECHARTS["pyecharts API<br/>Line, Kline, Bar charts"]
    OPTIONS["Chart Options<br/>JSON configuration"]
    DUMP["dump_options_with_quotes()"]
    BROWSER["Browser JavaScript<br/>ECharts rendering"]
    
    UPDATE_ROUTE -->|"self.df"| DATAFRAME
    UPDATE_ROUTE -->|"self.lines"| LINES_PARAM
    DATAFRAME -->|"passed to"| CHARTS_FUNC
    LINES_PARAM -->|"passed to"| CHARTS_FUNC
    CHARTS_FUNC -->|"creates"| PYECHARTS
    PYECHARTS -->|"generates"| OPTIONS
    OPTIONS -->|"serializes via"| DUMP
    DUMP -->|"HTTP response"| BROWSER
```

**Integration Point:** [src/gym_trading_env/renderer.py:57]() calls `charts(self.df, self.lines)` and returns the result via `dump_options_with_quotes()`, which serializes the pyecharts configuration to JSON that ECharts can render in the browser.

**Custom Line Processing:** The `lines` parameter passes custom line definitions to the chart generator. Each line's `function` is executed against the DataFrame to compute overlay data.

**Sources:** [src/gym_trading_env/renderer.py:7](), [src/gym_trading_env/renderer.py:57-58]()

---

## Thread Safety and Limitations

### Single-Episode State

The renderer maintains a single `self.df` attribute [src/gym_trading_env/renderer.py:18]() that stores the currently loaded episode. This design has implications:

- **State Mutation:** The `/update_data/<name>` route modifies `self.df` when loading a new episode
- **Metric Timing:** The `/metrics` route relies on `self.df` containing the most recently loaded episode
- **Race Condition:** Concurrent requests from multiple browser tabs could interleave episode loads and metric computations

**Recommendation:** Access the renderer from a single browser instance to avoid state inconsistencies.

### Performance Considerations

**DataFrame Conversion:** The documentation at [docs/source/render.rst:67]() explicitly notes that History objects are converted to DataFrames "because performance does not really matter anymore during renders." This trade-off prioritizes ease of use (pandas API) over execution speed.

**File I/O:** Each episode selection triggers `pd.read_pickle()` [src/gym_trading_env/renderer.py:56](), which reads from disk. For large episodes or slow storage, this may introduce noticeable latency.

**Sources:** [src/gym_trading_env/renderer.py:18](), [src/gym_trading_env/renderer.py:56](), [docs/source/render.rst:67]()

---

## Dependencies

The Renderer System requires the following external libraries:

| Library | Purpose | Import Location |
|---------|---------|-----------------|
| `flask` | Web application framework | [src/gym_trading_env/renderer.py:1]() |
| `pyecharts` | Interactive chart generation | [src/gym_trading_env/renderer.py:3-5]() |
| `pandas` | DataFrame operations | [src/gym_trading_env/renderer.py:10]() |
| `pathlib` | File path manipulation | [src/gym_trading_env/renderer.py:8]() |
| `glob` | Pattern-based file search | [src/gym_trading_env/renderer.py:9]() |

**pyecharts Configuration:** [src/gym_trading_env/renderer.py:3]() imports `CurrentConfig` from pyecharts.globals, which may be used for global chart configuration (though not explicitly set in the visible code).

**Sources:** [src/gym_trading_env/renderer.py:1-10]()

---

# Page: Saving Episode Logs

# Saving Episode Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/render.rst](docs/source/render.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



This page documents the mechanism for saving episode data to disk for later visualization. The `save_for_render()` method captures the complete state history of a trading episode and persists it as a pickle file that can be loaded by the Renderer system.

For information about visualizing saved logs, see [Renderer System](#7.1). For details about the History object that tracks episode state, see [History Object](#8.4).

---

## Purpose and Workflow

Episode logs enable decoupled visualization—training runs are not slowed down by rendering overhead, and episodes can be analyzed later through the web-based Renderer. The `save_for_render()` method serializes all relevant episode data including market prices, portfolio valuations, positions, and any custom metrics tracked during the episode.

**Typical Workflow:**

```mermaid
flowchart LR
    TRAIN["Training Script<br/>env.step() loop"]
    SAVE["save_for_render()<br/>Called at episode end"]
    PKL["Pickle File<br/>.pkl format"]
    RENDER["Renderer Script<br/>Separate process"]
    WEB["Web Interface<br/>Flask + pyecharts"]
    
    TRAIN -->|"Episode completes"| SAVE
    SAVE -->|"Serializes to disk"| PKL
    PKL -->|"Loads data"| RENDER
    RENDER -->|"Visualizes"| WEB
```

Sources: [docs/source/render.rst:13-39](), [src/gym_trading_env/environments.py:296-308]()

---

## Using `save_for_render()`

The method should be called after an episode completes, typically within the training loop when `done` or `truncated` flags are True.

### Method Signature

```python
def save_for_render(self, dir = "render_logs"):
    """
    Save episode data for later visualization.
    
    Parameters
    ----------
    dir : str, optional
        Directory path where log files will be saved (default: "render_logs")
    """
```

### Basic Usage

```python
import gymnasium as gym
import gym_trading_env

env = gym.make('TradingEnv', df=df, name="BTC/USDT")

# Training loop
done = False
obs, info = env.reset()
while not done:
    action = agent.predict(obs)
    obs, reward, done, truncated, info = env.step(action)

# Save episode data after completion
env.save_for_render(dir="render_logs")
```

### Multi-Episode Saving

Each call creates a timestamped file, allowing multiple episodes to be saved:

```python
for episode in range(100):
    obs, info = env.reset()
    done = False
    while not done:
        action = agent.predict(obs)
        obs, reward, done, truncated, info = env.step(action)
    
    # Save every 10 episodes
    if episode % 10 == 0:
        env.save_for_render(dir="training_logs")
```

Sources: [docs/source/render.rst:18-23](), [src/gym_trading_env/environments.py:296-308]()

---

## Log File Format

### File Naming Convention

Files are saved with the following naming pattern:

```
{env_name}_{timestamp}.pkl
```

- **env_name**: The environment's `name` parameter (set during initialization)
- **timestamp**: Current datetime in format `YYYY-MM-DD_HH-MM-SS`

Example filenames:
- `BTC/USDT_2024-01-15_14-30-45.pkl`
- `Stock_2024-01-15_15-22-10.pkl`

### File Format

Files are saved using pandas' pickle format (`.pkl`), which efficiently serializes DataFrame objects while preserving data types and index information.

Sources: [src/gym_trading_env/environments.py:307-308]()

---

## Data Structure Details

The saved file contains a pandas DataFrame that merges market data with historical episode state. This section explains the data construction process.

### Data Construction Process

```mermaid
flowchart TB
    HISTORY["History Object<br/>self.historical_info"]
    DF["Market DataFrame<br/>self.df"]
    EXTRACT["Extract Columns<br/>Remove date_ prefixes"]
    HISTORY_DF["History DataFrame<br/>Indexed by date"]
    JOIN["Inner Join<br/>On date index"]
    RENDER_DF["Render DataFrame<br/>Complete episode data"]
    PICKLE["Pickle File<br/>.pkl format"]
    
    HISTORY -->|"Select columns"| EXTRACT
    EXTRACT -->|"Convert to DataFrame"| HISTORY_DF
    DF -->|"Market data"| JOIN
    HISTORY_DF -->|"Episode state"| JOIN
    JOIN -->|"Merged data"| RENDER_DF
    RENDER_DF -->|"to_pickle()"| PICKLE
```

Sources: [src/gym_trading_env/environments.py:298-307]()

### Column Selection Logic

The method filters columns from the History object before saving:

1. **Included Columns**: All history columns except those prefixed with `date_` for info columns
2. **Reason**: The `_info_columns` are already present in the market DataFrame (`self.df`), so their dated versions from History are redundant

```python
# From save_for_render implementation
columns = list(set(self.historical_info.columns) - 
               set([f"date_{col}" for col in self._info_columns]))
```

Sources: [src/gym_trading_env/environments.py:298-299]()

### Resulting DataFrame Structure

The final DataFrame contains the following column categories:

| Column Category | Examples | Source |
|----------------|----------|--------|
| **Market Data** | `open`, `high`, `low`, `close`, `volume` | Original market DataFrame |
| **Features** | `feature_close`, `feature_rsi`, etc. | Original market DataFrame |
| **Episode State** | `step`, `position`, `real_position` | History object |
| **Portfolio Data** | `portfolio_valuation`, `portfolio_distribution` | History object |
| **Metrics** | `reward`, `position_index` | History object |

**Index**: DatetimeIndex matching the episode's time range

Sources: [src/gym_trading_env/environments.py:299-304]()

---

## Data Join and Index Handling

### Join Operation

The method performs an inner join between market data and episode history:

```python
render_df = self.df.join(history_df, how = "inner")
```

- **Join Type**: Inner join ensures only timesteps where trading occurred are included
- **Index**: Both DataFrames must share the same DatetimeIndex
- **Result**: Combined DataFrame with market data and episode state aligned by timestamp

### Index Processing Steps

```mermaid
flowchart LR
    HISTORY["History Array<br/>Unindexed data"]
    DATE_INDEX["Set Date Index<br/>history_df.set_index('date')"]
    SORT["Sort Index<br/>sort_index()"]
    JOIN["Join with Market DF<br/>inner join"]
    ALIGNED["Aligned DataFrame<br/>Chronological order"]
    
    HISTORY -->|"Convert to DF"| DATE_INDEX
    DATE_INDEX -->|"Ensure order"| SORT
    SORT -->|"Merge"| JOIN
    JOIN -->|"Output"| ALIGNED
```

The date-based index alignment ensures:
1. Correct temporal ordering of events
2. Matching of market data with portfolio state at each timestep
3. Proper handling of episodes that don't span the entire dataset

Sources: [src/gym_trading_env/environments.py:302-304]()

---

## Directory Management

### Automatic Directory Creation

The method automatically creates the target directory if it doesn't exist:

```python
if not os.path.exists(dir):
    os.makedirs(dir)
```

This ensures the save operation won't fail due to missing directories.

### Directory Structure Example

```
project/
├── train.py              # Training script
├── render.py             # Rendering script
└── render_logs/          # Created automatically
    ├── BTC_2024-01-15_10-30-00.pkl
    ├── BTC_2024-01-15_10-35-12.pkl
    └── ETH_2024-01-15_11-20-45.pkl
```

Sources: [src/gym_trading_env/environments.py:306-307]()

---

## Requirements and Validation

### OHLC Column Requirement

The method validates that the market DataFrame contains required price columns:

```python
assert "open" in self.df and "high" in self.df and \
       "low" in self.df and "close" in self.df, \
       "Your DataFrame needs to contain columns : open, high, low, close to render !"
```

**Required Columns:**
- `open`: Opening price
- `high`: Period high price  
- `low`: Period low price
- `close`: Closing price

**Reason**: The Renderer creates candlestick charts that require OHLC data for proper visualization.

### When Validation Occurs

The validation happens at the start of `save_for_render()`, so errors are caught immediately rather than when the Renderer attempts to load the file.

Sources: [src/gym_trading_env/environments.py:297]()

---

## Integration with TradingEnv Components

### Data Flow Architecture

```mermaid
flowchart TB
    subgraph "During Episode"
        STEP["env.step()"]
        HISTORY["History Object<br/>historical_info"]
        PORTFOLIO["Portfolio Object<br/>_portfolio"]
    end
    
    subgraph "Episode End"
        CALC["calculate_metrics()"]
        SAVE["save_for_render()"]
    end
    
    subgraph "Saved Data"
        PKL["Pickle File<br/>{name}_{timestamp}.pkl"]
    end
    
    subgraph "Components Accessed"
        DF["Market DataFrame<br/>self.df"]
        INFO_COLS["Info Columns<br/>self._info_columns"]
        NAME["Environment Name<br/>self.name"]
    end
    
    STEP -->|"Updates"| HISTORY
    STEP -->|"Manages"| PORTFOLIO
    PORTFOLIO -->|"Valuation data"| HISTORY
    HISTORY -->|"Episode complete"| CALC
    CALC -->|"Metrics calculated"| SAVE
    
    SAVE -->|"Reads"| DF
    SAVE -->|"Reads"| HISTORY
    SAVE -->|"Uses"| INFO_COLS
    SAVE -->|"Uses for filename"| NAME
    SAVE -->|"Writes"| PKL
```

Sources: [src/gym_trading_env/environments.py:233-272](), [src/gym_trading_env/environments.py:296-308]()

### Relationship with History Object

The `save_for_render()` method directly accesses `self.historical_info`, which is a `History` object that accumulates state throughout the episode:

| History Attribute | Added By | Purpose |
|------------------|----------|---------|
| `idx` | `step()` | DataFrame index position |
| `step` | `step()` | Episode step counter |
| `date` | `step()` | Timestamp from DataFrame index |
| `position` | `step()` | Current trading position |
| `real_position` | `step()` | Actual position adjusted for price |
| `portfolio_valuation` | `step()` | Portfolio value in base currency |
| `portfolio_distribution` | `step()` | Asset distribution dictionary |
| `reward` | `step()` | Step reward from reward function |

Sources: [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-264]()

---

## MultiDatasetTradingEnv Behavior

The `save_for_render()` method works identically in `MultiDatasetTradingEnv`, with one key difference: the `self.name` attribute is automatically set to the dataset filename.

### Dataset Name in Filenames

For multi-dataset environments:

```python
# From MultiDatasetTradingEnv.next_dataset()
self.name = Path(dataset_path).name
```

This results in filenames like:
- `binance_btcusdt.pkl_2024-01-15_10-30-00.pkl`
- `coinbase_ethusd.pkl_2024-01-15_10-35-00.pkl`

The dataset filename is embedded in the saved log filename, making it easy to identify which dataset each episode used during training.

Sources: [src/gym_trading_env/environments.py:390](), [src/gym_trading_env/environments.py:309-401]()

---

## Usage Patterns and Best Practices

### Pattern 1: Save All Episodes

```python
env = gym.make('TradingEnv', df=df, name="BTC")
for episode in range(1000):
    obs, info = env.reset()
    done = False
    while not done:
        obs, reward, done, truncated, info = env.step(action)
    env.save_for_render(dir=f"logs/episode_{episode}")
```

**Use Case**: Detailed analysis of training progression

### Pattern 2: Selective Saving

```python
best_return = -float('inf')
for episode in range(1000):
    obs, info = env.reset()
    done = False
    while not done:
        obs, reward, done, truncated, info = env.step(action)
    
    # Save only if performance improves
    final_return = env.historical_info['portfolio_valuation', -1]
    if final_return > best_return:
        best_return = final_return
        env.save_for_render(dir="best_episodes")
```

**Use Case**: Saving only high-performing episodes

### Pattern 3: Periodic Checkpoints

```python
for episode in range(10000):
    obs, info = env.reset()
    done = False
    while not done:
        obs, reward, done, truncated, info = env.step(action)
    
    # Save every 100 episodes
    if episode % 100 == 0:
        env.save_for_render(dir="checkpoints")
```

**Use Case**: Regular monitoring without excessive disk usage

Sources: [docs/source/render.rst:18-23]()

---

## File Size Considerations

The pickle file size depends on:

1. **Episode Length**: Longer episodes → more rows → larger files
2. **Number of Features**: More feature columns → wider DataFrame → larger files
3. **Custom Metrics**: Additional tracked metrics increase size
4. **Portfolio Distribution**: Complex portfolio states add data

**Typical Sizes:**
- Short episode (100 steps, basic features): ~10-50 KB
- Medium episode (1000 steps, many features): ~100-500 KB  
- Long episode (10000 steps, extensive tracking): ~1-5 MB

Sources: [src/gym_trading_env/environments.py:296-308]()

---

## Error Handling

### Missing OHLC Columns

If the market DataFrame lacks required price columns:

```
AssertionError: Your DataFrame needs to contain columns : open, high, low, close to render !
```

**Solution**: Ensure your market DataFrame includes all OHLC columns before creating the environment.

### Permission Errors

If the script lacks write permissions for the target directory:

```
PermissionError: [Errno 13] Permission denied: 'render_logs/...'
```

**Solution**: Ensure the process has write permissions or change the target directory.

### Disk Space

Large training runs can generate many log files. Monitor disk usage and implement cleanup strategies:

```python
import glob
import os

# Remove old logs (keep last 50)
log_files = sorted(glob.glob("render_logs/*.pkl"))
for old_file in log_files[:-50]:
    os.remove(old_file)
```

Sources: [src/gym_trading_env/environments.py:297](), [src/gym_trading_env/environments.py:306-308]()

---

## Summary Table

| Aspect | Details |
|--------|---------|
| **Method** | `env.save_for_render(dir="render_logs")` |
| **When to Call** | After episode completion (when `done` or `truncated` is True) |
| **File Format** | Pandas pickle (`.pkl`) |
| **File Naming** | `{env_name}_{YYYY-MM-DD_HH-MM-SS}.pkl` |
| **Data Source** | Merge of `self.df` (market data) and `self.historical_info` (episode state) |
| **Requirements** | DataFrame must contain `open`, `high`, `low`, `close` columns |
| **Index** | DatetimeIndex from market data |
| **Directory** | Automatically created if missing |
| **Use With** | Renderer class (see [Renderer System](#7.1)) |

Sources: [src/gym_trading_env/environments.py:296-308]()

---

# Page: Custom Visualizations

# Custom Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/render.rst](docs/source/render.rst)
- [src/gym_trading_env/renderer.py](src/gym_trading_env/renderer.py)

</details>



This document explains how to enhance rendered trading episodes with custom lines and metrics. Custom lines overlay technical indicators or other computed values on the price chart, while custom metrics display calculated statistics in the web interface sidebar.

For information about setting up the renderer and launching the web interface, see [Renderer System](#7.1). For details about saving episode logs for rendering, see [Saving Episode Logs](#7.2).

**Sources:** [docs/source/render.rst:1-99]()

---

## Overview

The `Renderer` class provides two customization methods that allow you to extend the default visualization with domain-specific calculations. Both methods accept functions that operate on the episode's `History` object (converted to a pandas DataFrame) and produce visual or textual output:

- **Custom Lines**: Overlay computed series (e.g., moving averages, Bollinger bands) on the price chart
- **Custom Metrics**: Display calculated statistics (e.g., annualized returns, Sharpe ratio) in the sidebar

Custom visualizations are computed at render time, not during training, ensuring zero impact on training performance. The functions you provide execute when a user selects an episode in the web interface.

**Sources:** [docs/source/render.rst:44-99](), [src/gym_trading_env/renderer.py:13-66]()

---

## Customization Workflow

```mermaid
flowchart TD
    CREATE["Create Renderer instance<br/>(render_logs_dir)"]
    ADD_LINES["Call add_line()<br/>for each custom line"]
    ADD_METRICS["Call add_metric()<br/>for each custom metric"]
    RUN["Call renderer.run()"]
    USER_SELECT["User selects episode<br/>in web interface"]
    LOAD_DF["Load .pkl file as DataFrame<br/>(History → pd.DataFrame)"]
    COMPUTE_LINES["Execute line functions<br/>on DataFrame"]
    COMPUTE_METRICS["Execute metric functions<br/>on DataFrame"]
    DISPLAY["Render charts and metrics<br/>in browser"]

    CREATE --> ADD_LINES
    CREATE --> ADD_METRICS
    ADD_LINES --> RUN
    ADD_METRICS --> RUN
    RUN --> USER_SELECT
    USER_SELECT --> LOAD_DF
    LOAD_DF --> COMPUTE_LINES
    LOAD_DF --> COMPUTE_METRICS
    COMPUTE_LINES --> DISPLAY
    COMPUTE_METRICS --> DISPLAY
```

**Sources:** [src/gym_trading_env/renderer.py:44-65](), [docs/source/render.rst:45-99]()

---

## Custom Lines

Custom lines overlay computed series on the main price chart. The `add_line()` method accepts a function that transforms the episode DataFrame into a time-indexed series.

### Method Signature

```python
renderer.add_line(name, function, line_options=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Display name for the line in the chart legend |
| `function` | `callable` | Function that takes a DataFrame and returns a Series, array, or list |
| `line_options` | `dict` (optional) | Visual styling: `{"color": str, "width": int}` |

The `function` parameter must return data with length equal to the DataFrame's length. The returned series is plotted as a line on the price chart with the x-axis aligned to the episode timeline.

**Sources:** [docs/source/render.rst:47-68](), [src/gym_trading_env/renderer.py:36-40]()

### Implementation Details

```mermaid
flowchart LR
    subgraph "Renderer Storage"
        LINES_LIST["self.lines = [<br/>{name, function, line_options},<br/>...]"]
    end
    
    subgraph "add_line() Method"
        ADD["Append dict to self.lines<br/>[renderer.py:36-40]"]
    end
    
    subgraph "Render Time"
        ROUTE["/update_data/<name><br/>route triggered"]
        LOAD["Load episode .pkl<br/>as DataFrame"]
        CHARTS["charts(df, self.lines)<br/>[utils/charts.py]"]
        EXECUTE["For each line:<br/>result = function(df)"]
        PLOT["Add series to pyecharts<br/>Line object"]
    end
    
    ADD --> LINES_LIST
    ROUTE --> LOAD
    LOAD --> CHARTS
    CHARTS --> EXECUTE
    EXECUTE --> PLOT
```

**Sources:** [src/gym_trading_env/renderer.py:36-40](), [src/gym_trading_env/renderer.py:51-58]()

### Common Line Examples

The following table shows typical use cases for custom lines:

| Indicator Type | Example Code | Purpose |
|----------------|--------------|---------|
| Simple Moving Average | `lambda df: df["close"].rolling(10).mean()` | Trend identification |
| Exponential Moving Average | `lambda df: df["close"].ewm(span=12).mean()` | Weighted trend |
| Bollinger Bands | `lambda df: df["close"].rolling(20).mean() + 2*df["close"].rolling(20).std()` | Volatility bands |
| Support/Resistance | `lambda df: [df["low"].min()] * len(df)` | Price levels |
| Portfolio Value | `lambda df: df["portfolio_valuation"]` | Agent performance |

**Example from documentation:**

```python
renderer = Renderer(render_logs_dir="render_logs")

# Add Simple Moving Averages
renderer.add_line(
    name="sma10", 
    function=lambda df: df["close"].rolling(10).mean(), 
    line_options={"width": 1, "color": "purple"}
)
renderer.add_line(
    name="sma20", 
    function=lambda df: df["close"].rolling(20).mean(), 
    line_options={"width": 1, "color": "blue"}
)

renderer.run()
```

**Sources:** [docs/source/render.rst:50-62]()

---

## Custom Metrics

Custom metrics display calculated statistics in the web interface sidebar. The `add_metric()` method accepts a function that computes a string value from the episode DataFrame.

### Method Signature

```python
renderer.add_metric(name, function)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Display label for the metric |
| `function` | `callable` | Function that takes a DataFrame and returns a formatted string |

The function must return a string. Formatting (including percentage signs, decimal places, units) is the function's responsibility.

**Sources:** [docs/source/render.rst:72-98](), [src/gym_trading_env/renderer.py:32-35]()

### Implementation Details

```mermaid
flowchart LR
    subgraph "Renderer Storage"
        METRICS_LIST["self.metrics = [<br/>{name, function, value},<br/>...]<br/><br/>Default metrics:<br/>- Market Return<br/>- Portfolio Return"]
    end
    
    subgraph "add_metric() Method"
        ADD["Append dict to self.metrics<br/>[renderer.py:32-35]"]
    end
    
    subgraph "Render Time"
        ROUTE["/metrics route<br/>triggered"]
        COMPUTE["compute_metrics(df)<br/>[renderer.py:41-43]"]
        EXECUTE["For each metric:<br/>value = function(df)"]
        JSON["Return JSON array<br/>to frontend"]
        DISPLAY["Display in sidebar"]
    end
    
    ADD --> METRICS_LIST
    ROUTE --> COMPUTE
    COMPUTE --> EXECUTE
    EXECUTE --> JSON
    JSON --> DISPLAY
```

**Sources:** [src/gym_trading_env/renderer.py:20-29](), [src/gym_trading_env/renderer.py:32-35](), [src/gym_trading_env/renderer.py:41-43](), [src/gym_trading_env/renderer.py:60-63]()

### Default Metrics

The `Renderer` class initializes with two default metrics defined in [src/gym_trading_env/renderer.py:20-29]():

| Metric Name | Calculation |
|-------------|-------------|
| Market Return | `(df['close'].iloc[-1] / df['close'].iloc[0] - 1) * 100` |
| Portfolio Return | `(df['portfolio_valuation'].iloc[-1] / df['portfolio_valuation'].iloc[0] - 1) * 100` |

Custom metrics are appended to this list and displayed below the defaults.

**Sources:** [src/gym_trading_env/renderer.py:20-29]()

### Common Metric Examples

| Metric Type | Example Code | Purpose |
|-------------|--------------|---------|
| Annualized Return | `lambda df: f"{((df['close'].iloc[-1] / df['close'].iloc[0])**(pd.Timedelta(days=365)/(df.index[-1] - df.index[0]))-1)*100:.2f}%"` | Standardized performance |
| Sharpe Ratio | `lambda df: f"{df['portfolio_valuation'].pct_change().mean() / df['portfolio_valuation'].pct_change().std():.3f}"` | Risk-adjusted return |
| Max Drawdown | `lambda df: f"{(df['portfolio_valuation'] / df['portfolio_valuation'].cummax() - 1).min()*100:.2f}%"` | Worst decline |
| Trade Count | `lambda df: f"{(df['position'].diff() != 0).sum()}"` | Activity level |
| Win Rate | `lambda df: f"{(df['reward'] > 0).sum() / len(df) * 100:.1f}%"` | Success frequency |

**Example from documentation:**

```python
renderer = Renderer(render_logs_dir="render_logs")

# Add Annualized Metrics
renderer.add_metric(
    name="Annual Market Return",
    function=lambda df: f"{((df['close'].iloc[-1] / df['close'].iloc[0])**(pd.Timedelta(days=365)/(df.index.values[-1] - df.index.values[0]))-1)*100:0.2f}%"
)
renderer.add_metric(
    name="Annual Portfolio Return",
    function=lambda df: f"{((df['portfolio_valuation'].iloc[-1] / df['portfolio_valuation'].iloc[0])**(pd.Timedelta(days=365)/(df.index.values[-1] - df.index.values[0]))-1)*100:0.2f}%"
)

renderer.run()
```

**Sources:** [docs/source/render.rst:75-93]()

---

## DataFrame Schema

Both `add_line()` and `add_metric()` functions receive the same DataFrame schema, which contains the episode's `History` object serialized to pandas:

```mermaid
graph TD
    subgraph "Episode Execution"
        ENV["TradingEnv"]
        HISTORY["History object<br/>(internal state)"]
    end
    
    subgraph "Save Operation"
        SAVE["env.save_for_render()"]
        PKL["episode.pkl<br/>(serialized History)"]
    end
    
    subgraph "Load Operation"
        LOAD["pd.read_pickle()"]
        DF["DataFrame<br/>(DatetimeIndex)"]
    end
    
    subgraph "DataFrame Columns"
        PRICE_COLS["Price data:<br/>- open<br/>- high<br/>- low<br/>- close<br/>- volume"]
        FEATURE_COLS["Feature columns:<br/>(custom technical indicators)"]
        STATE_COLS["State data:<br/>- position<br/>- portfolio_valuation<br/>- portfolio_distribution"]
        REWARD_COL["- reward"]
    end
    
    ENV --> HISTORY
    HISTORY --> SAVE
    SAVE --> PKL
    PKL --> LOAD
    LOAD --> DF
    DF --> PRICE_COLS
    DF --> FEATURE_COLS
    DF --> STATE_COLS
    DF --> REWARD_COL
```

**Available Column Categories:**

| Category | Columns | Source |
|----------|---------|--------|
| Price Data | `open`, `high`, `low`, `close`, `volume` | Original DataFrame passed to environment |
| Features | Custom feature columns | Added via feature engineering |
| Position | `position` | Agent's action at each step |
| Portfolio | `portfolio_valuation`, `portfolio_distribution` | Calculated by environment |
| Reward | `reward` | Reward function output |

The DataFrame index is a `DatetimeIndex` matching the original data's timeline.

**Sources:** [docs/source/render.rst:67](), [docs/source/render.rst:98](), [src/gym_trading_env/renderer.py:56]()

---

## Function Execution Context

```mermaid
sequenceDiagram
    participant User
    participant Flask as "Flask App<br/>[renderer.py:44-65]"
    participant Renderer
    participant DF as "DataFrame"
    participant Function as "Custom Function"

    User->>Flask: GET /update_data/<name>
    Flask->>Renderer: Load episode.pkl
    Renderer->>DF: pd.read_pickle()
    Flask->>Renderer: charts(df, self.lines)
    loop For each custom line
        Renderer->>Function: function(df)
        Function->>DF: Access columns, compute
        Function-->>Renderer: Return Series/array
    end
    Renderer-->>Flask: Return chart JSON
    
    User->>Flask: GET /metrics
    Flask->>Renderer: compute_metrics(self.df)
    loop For each custom metric
        Renderer->>Function: function(df)
        Function->>DF: Access columns, compute
        Function-->>Renderer: Return string
        Renderer->>Renderer: Store in metric['value']
    end
    Renderer-->>Flask: Return metrics JSON
```

**Key execution characteristics:**

1. **Lazy Evaluation**: Functions execute only when a user selects an episode in the web interface
2. **DataFrame Access**: Functions receive the full episode DataFrame with all columns
3. **Error Handling**: Function exceptions propagate to Flask error handlers
4. **Performance**: Functions should complete quickly (< 1 second) to maintain responsive UI

**Sources:** [src/gym_trading_env/renderer.py:44-65]()

---

## Complete Example

The following example demonstrates both custom lines and metrics in a single renderer configuration:

```python
from gym_trading_env.renderer import Renderer
import pandas as pd

renderer = Renderer(render_logs_dir="render_logs")

# Technical Indicator Lines
renderer.add_line(
    name="SMA_20", 
    function=lambda df: df["close"].rolling(20).mean(),
    line_options={"width": 2, "color": "blue"}
)
renderer.add_line(
    name="EMA_12", 
    function=lambda df: df["close"].ewm(span=12).mean(),
    line_options={"width": 1, "color": "orange"}
)
renderer.add_line(
    name="Upper_BB", 
    function=lambda df: df["close"].rolling(20).mean() + 2*df["close"].rolling(20).std(),
    line_options={"width": 1, "color": "gray"}
)

# Performance Metrics
renderer.add_metric(
    name="Total Trades",
    function=lambda df: f"{(df['position'].diff() != 0).sum()}"
)
renderer.add_metric(
    name="Max Drawdown",
    function=lambda df: f"{(df['portfolio_valuation'] / df['portfolio_valuation'].cummax() - 1).min()*100:.2f}%"
)
renderer.add_metric(
    name="Sharpe Ratio",
    function=lambda df: f"{df['portfolio_valuation'].pct_change().mean() / df['portfolio_valuation'].pct_change().std() * (252**0.5):.3f}"
)

renderer.run()
```

This configuration produces:
- Three technical indicator overlays on the price chart
- Six total metrics in the sidebar (3 custom + 2 default)

**Sources:** [docs/source/render.rst:50-93]()

---

## Data Access Patterns

Custom functions can access any column in the History DataFrame. The following patterns are commonly used:

### Price-Based Calculations

```python
# Access OHLCV columns
lambda df: df["close"]           # Direct access
lambda df: df["high"] - df["low"]  # Range
lambda df: (df["close"] - df["open"]) / df["open"]  # Returns
```

### Time-Series Analysis

```python
# Rolling window operations
lambda df: df["close"].rolling(window=20).mean()
lambda df: df["close"].rolling(window=20).std()
lambda df: df["volume"].rolling(window=10).sum()

# Exponential weighting
lambda df: df["close"].ewm(span=12).mean()
```

### State Variables

```python
# Access environment state
lambda df: df["position"]                    # Agent positions
lambda df: df["portfolio_valuation"]        # Portfolio value
lambda df: df["portfolio_distribution"]     # Asset allocation
lambda df: df["reward"]                     # Rewards
```

### Temporal Calculations

```python
# Use DatetimeIndex for time-based metrics
lambda df: f"{(df.index[-1] - df.index[0]).days} days"
lambda df: f"{pd.Timedelta(days=365) / (df.index[-1] - df.index[0]):.2f}"  # Annualization factor
```

**Sources:** [docs/source/render.rst:55-86]()

---

## Best Practices

### Function Design

1. **Return Type Consistency**: `add_line()` functions must return Series/arrays; `add_metric()` functions must return strings
2. **Length Matching**: Line functions must return data with `len(result) == len(df)`
3. **Null Handling**: Use `.fillna()` or `.dropna()` for rolling calculations that produce NaN values
4. **String Formatting**: Include units and appropriate decimal precision in metric strings

### Performance Considerations

1. **Avoid Heavy Computation**: Functions execute in the Flask request handler; keep execution time < 1 second
2. **Cache Intermediate Results**: For complex calculations, compute once and reference multiple times
3. **Vectorized Operations**: Use pandas vectorized operations instead of iterative loops

### Visual Clarity

1. **Limit Line Count**: Display 3-5 lines maximum to avoid chart clutter
2. **Color Contrast**: Choose distinguishable colors in `line_options`
3. **Metric Formatting**: Use consistent number formats (e.g., always 2 decimal places for percentages)

**Sources:** [docs/source/render.rst:64-68](), [docs/source/render.rst:95-98]()

---

# Page: Customization Guide

# Customization Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.rst](docs/source/customization.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This guide provides a comprehensive overview of customizing Gym-Trading-Env to meet specific research and trading requirements. The framework is designed with extensibility as a core principle, allowing users to modify reward calculation, tracking metrics, feature engineering, and data preprocessing without altering core environment behavior.

For specific implementation details, see:
- Custom reward functions: [8.1](#8.1)
- Custom metrics and logging: [8.2](#8.2)  
- Dynamic and static features: [8.3](#8.3)
- History object usage: [8.4](#8.4)
- Environment configuration parameters: [5.1](#5.1)

## Customization Architecture

The framework provides five primary customization points that integrate into the environment lifecycle:

```mermaid
graph TB
    subgraph "Environment Initialization"
        INIT["TradingEnv.__init__()"]
        PARAMS["Configuration Parameters"]
    end
    
    subgraph "Customization Points"
        REWARD["reward_function"]
        DYNAMIC["dynamic_feature_functions"]
        METRICS["log_metrics"]
        PREPROCESS["preprocess (Multi-Dataset)"]
        POSITIONS["positions"]
    end
    
    subgraph "Core Systems"
        HISTORY["History Object"]
        PORTFOLIO["Portfolio/TargetPortfolio"]
        OBS["Observation Space"]
        STEP["step() Method"]
    end
    
    subgraph "Episode Lifecycle"
        RESET["reset()"]
        STEP_LOOP["step() Loop"]
        CALC_METRICS["calculate_metrics()"]
        LOG["log()"]
    end
    
    INIT --> REWARD
    INIT --> DYNAMIC
    INIT --> METRICS
    INIT --> POSITIONS
    INIT --> PREPROCESS
    
    REWARD --> STEP
    DYNAMIC --> OBS
    METRICS --> CALC_METRICS
    PREPROCESS --> INIT
    POSITIONS --> STEP
    
    RESET --> HISTORY
    STEP_LOOP --> HISTORY
    STEP_LOOP --> PORTFOLIO
    STEP_LOOP --> STEP
    
    HISTORY --> REWARD
    HISTORY --> DYNAMIC
    HISTORY --> METRICS
    
    STEP --> CALC_METRICS
    CALC_METRICS --> LOG
```

**Sources:** [src/gym_trading_env/environments.py:79-125]()

## Customization Points Overview

| Customization Type | Parameter/Method | When Applied | Input | Output | Page Reference |
|-------------------|------------------|--------------|-------|--------|----------------|
| Reward Function | `reward_function` | Every `step()` | `History` object | `float` | [8.1](#8.1) |
| Dynamic Features | `dynamic_feature_functions` | Observation generation | `History` object | `float` or numeric | [8.3](#8.3) |
| Metrics | `add_metric()` | End of episode | `History` object | Any (preferably `str`) | [8.2](#8.2) |
| Data Preprocessing | `preprocess` | Dataset loading | `pd.DataFrame` | `pd.DataFrame` | [6.1](#6.1) |
| Position Space | `positions` | Initialization | N/A | `list[float]` | [5.2](#5.2) |

**Sources:** [src/gym_trading_env/environments.py:40-106](), [docs/source/customization.rst:1-70]()

## Core Customization Components

### History Object

The `History` object is the central interface for all customization functions. It provides indexed access to episode state data including portfolio valuations, positions, prices, and custom data fields.

```mermaid
flowchart LR
    subgraph "History Object Interface"
        HISTORY["History Instance<br/>(historical_info)"]
        ACCESS["Indexed Access<br/>history[key, index]"]
    end
    
    subgraph "Data Storage"
        PORTFOLIO_VAL["portfolio_valuation"]
        POSITION["position"]
        REAL_POS["real_position"]
        DATA["data_* (OHLCV)"]
        REWARD["reward"]
        CUSTOM["Custom Fields"]
    end
    
    subgraph "Consumers"
        REWARD_FN["reward_function"]
        DYNAMIC_FN["dynamic_feature_functions"]
        METRIC_FN["metric functions"]
    end
    
    HISTORY --> ACCESS
    
    ACCESS --> PORTFOLIO_VAL
    ACCESS --> POSITION
    ACCESS --> REAL_POS
    ACCESS --> DATA
    ACCESS --> REWARD
    ACCESS --> CUSTOM
    
    PORTFOLIO_VAL --> REWARD_FN
    PORTFOLIO_VAL --> METRIC_FN
    POSITION --> DYNAMIC_FN
    REAL_POS --> DYNAMIC_FN
    DATA --> REWARD_FN
    DATA --> METRIC_FN
```

**Sources:** [src/gym_trading_env/environments.py:10](), [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-264]()

The `History` object is instantiated at `reset()` and updated at each `step()`, providing negative indexing (-1 for most recent, -2 for previous, etc.) for temporal data access.

**Sources:** [src/gym_trading_env/environments.py:185]()

### Reward Function Customization

The `reward_function` parameter accepts any callable that takes a `History` object and returns a float. This function is invoked at every step after portfolio valuation is updated.

**Default Implementation:**
```python
def basic_reward_function(history : History):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

**Sources:** [src/gym_trading_env/environments.py:17-18]()

The default reward is the log return of portfolio valuation between consecutive steps. This function is called at line 266 within the `step()` method, only when the episode is not done (portfolio value > 0).

**Sources:** [src/gym_trading_env/environments.py:265-267]()

For detailed examples and best practices, see [8.1](#8.1).

### Dynamic Feature Functions

Dynamic feature functions generate observation components that change based on environment state, complementing static features from the input DataFrame. Each function receives the `History` object and returns a numeric value appended to the observation vector.

```mermaid
flowchart TB
    subgraph "Feature Generation Pipeline"
        DF["Input DataFrame"]
        STATIC["Static Features<br/>(columns with 'feature')"]
        DYNAMIC_LIST["dynamic_feature_functions"]
    end
    
    subgraph "Default Dynamic Features"
        LAST_POS["dynamic_feature_last_position_taken<br/>history['position', -1]"]
        REAL_POS["dynamic_feature_real_position<br/>history['real_position', -1]"]
    end
    
    subgraph "Observation Assembly"
        OBS_ARRAY["_obs_array"]
        GET_OBS["_get_obs()"]
    end
    
    DF --> STATIC
    DYNAMIC_LIST --> LAST_POS
    DYNAMIC_LIST --> REAL_POS
    
    STATIC --> OBS_ARRAY
    LAST_POS --> OBS_ARRAY
    REAL_POS --> OBS_ARRAY
    
    OBS_ARRAY --> GET_OBS
    
    GET_OBS --> AGENT["RL Agent"]
```

**Sources:** [src/gym_trading_env/environments.py:20-24](), [src/gym_trading_env/environments.py:82](), [src/gym_trading_env/environments.py:135-138](), [src/gym_trading_env/environments.py:152-160]()

The framework adds placeholder columns for dynamic features during initialization and populates them during observation generation. The number of dynamic features determines the observation space dimensionality alongside static features.

**Sources:** [src/gym_trading_env/environments.py:135-138]()

For comprehensive feature engineering guidance, see [8.3](#8.3).

### Custom Metrics

The `add_metric()` method registers custom logging functions that execute at episode termination. These metrics appear in verbose output and are accessible via `get_metrics()`.

**Method Signature:**
```python
def add_metric(self, name, function):
    self.log_metrics.append({
        'name': name,
        'function': function
    })
```

**Sources:** [src/gym_trading_env/environments.py:274-278]()

Metrics are calculated in `calculate_metrics()` which iterates through `log_metrics` and invokes each function with the `History` object:

**Sources:** [src/gym_trading_env/environments.py:279-288]()

The results are stored in `self.results_metrics` dictionary and displayed if `verbose > 0`:

**Sources:** [src/gym_trading_env/environments.py:289-294]()

For detailed metric implementation patterns, see [8.2](#8.2).

### Data Preprocessing

For `MultiDatasetTradingEnv`, the `preprocess` parameter accepts a function that transforms DataFrames before environment initialization. This enables consistent feature engineering across multiple datasets.

```mermaid
flowchart LR
    subgraph "Multi-Dataset Loading"
        GLOB["glob.glob(dataset_dir)"]
        PATHS["Dataset Paths"]
    end
    
    subgraph "Dataset Selection"
        SELECT["next_dataset()"]
        LEAST_USED["Select least-used dataset"]
    end
    
    subgraph "Preprocessing"
        READ["pd.read_pickle()"]
        PREPROCESS["preprocess function"]
        PROCESSED["Processed DataFrame"]
    end
    
    subgraph "Environment Setup"
        SET_DF["_set_df()"]
        FEATURES["Extract feature columns"]
        OBS_SPACE["Observation Space"]
    end
    
    GLOB --> PATHS
    PATHS --> SELECT
    SELECT --> LEAST_USED
    LEAST_USED --> READ
    READ --> PREPROCESS
    PREPROCESS --> PROCESSED
    PROCESSED --> SET_DF
    SET_DF --> FEATURES
    FEATURES --> OBS_SPACE
```

**Sources:** [src/gym_trading_env/environments.py:365-401]()

The preprocessing function is applied at line 391 when loading each dataset:

**Sources:** [src/gym_trading_env/environments.py:380-391]()

The `preprocess` function must return a DataFrame with the required structure (OHLCV columns, DatetimeIndex, feature columns). See [4.2](#4.2) for data format requirements.

**Sources:** [src/gym_trading_env/environments.py:332-359]()

## Integration Flow

The following diagram illustrates how custom components integrate with the environment's execution flow:

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant History
    participant Portfolio
    participant CustomFunctions
    
    Agent->>TradingEnv: reset()
    TradingEnv->>History: Create new History instance
    TradingEnv->>Portfolio: Initialize TargetPortfolio
    TradingEnv->>History: Set initial state
    TradingEnv->>CustomFunctions: Call dynamic_feature_functions
    CustomFunctions-->>TradingEnv: Feature values
    TradingEnv-->>Agent: Initial observation
    
    loop Episode Steps
        Agent->>TradingEnv: step(action)
        TradingEnv->>Portfolio: Update positions & interest
        TradingEnv->>History: Add step data
        TradingEnv->>CustomFunctions: Call reward_function(History)
        CustomFunctions-->>TradingEnv: Reward value
        TradingEnv->>History: Store reward
        TradingEnv->>CustomFunctions: Call dynamic_feature_functions
        CustomFunctions-->>TradingEnv: Feature values
        TradingEnv-->>Agent: observation, reward, done, info
    end
    
    Note over TradingEnv,CustomFunctions: Episode Termination
    TradingEnv->>CustomFunctions: Call all metric functions
    CustomFunctions-->>TradingEnv: Metric values
    TradingEnv->>TradingEnv: log() metrics
```

**Sources:** [src/gym_trading_env/environments.py:163-272]()

## Customization Best Practices

### Function Signatures

All custom functions follow consistent interfaces:

| Function Type | Signature | Return Type |
|--------------|-----------|-------------|
| Reward Function | `f(history: History) -> float` | `float` |
| Dynamic Feature | `f(history: History) -> numeric` | `float` or `int` |
| Metric Function | `f(history: History) -> any` | Any (prefer `str` for display) |
| Preprocess | `f(df: pd.DataFrame) -> pd.DataFrame` | `pd.DataFrame` |

**Sources:** [src/gym_trading_env/environments.py:17-24](), [docs/source/customization.rst:13-14](), [docs/source/customization.rst:38]()

### State Access Patterns

Custom functions access historical state through the `History` object using tuple indexing:

- `history[key, -1]` - Most recent value
- `history[key, -2]` - Previous value  
- `history[key]` - All values as array

Common keys include:
- `"portfolio_valuation"` - Total portfolio value
- `"position"` - Target position taken
- `"real_position"` - Actual position after price changes
- `"data_close"` - Close price (and other OHLCV: `data_open`, `data_high`, `data_low`)
- `"reward"` - Reward at each step

**Sources:** [src/gym_trading_env/environments.py:186-197](), [src/gym_trading_env/environments.py:253-264]()

### Error Handling

The framework includes warnings-as-errors for numerical operations:

**Sources:** [src/gym_trading_env/environments.py:14-15]()

Custom functions should handle edge cases (division by zero, NaN values) to prevent environment failures during training.

## Parameter Reference

### TradingEnv Customization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `positions` | `list[float]` | `[0, 1]` | Allowed position values |
| `dynamic_feature_functions` | `list[callable]` | `[last_position, real_position]` | Functions generating dynamic observations |
| `reward_function` | `callable` | `basic_reward_function` | Reward calculation function |
| `windows` | `int` or `None` | `None` | Historical window size for observations |
| `trading_fees` | `float` | `0` | Transaction cost percentage |
| `borrow_interest_rate` | `float` | `0` | Per-step interest rate for leverage |
| `portfolio_initial_value` | `float` | `1000` | Starting portfolio value |
| `initial_position` | `float` or `"random"` | `"random"` | Initial position |
| `max_episode_duration` | `int` or `"max"` | `"max"` | Episode length in steps |
| `verbose` | `int` | `1` | Logging verbosity (0, 1, 2) |

**Sources:** [src/gym_trading_env/environments.py:79-93]()

### MultiDatasetTradingEnv Additional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_dir` | `str` | Required | Glob pattern for dataset files |
| `preprocess` | `callable` | `lambda df: df` | DataFrame preprocessing function |
| `episodes_between_dataset_switch` | `int` | `1` | Episodes before switching datasets |

**Sources:** [src/gym_trading_env/environments.py:365-374]()

## Related Documentation

- **Detailed Customization Guides:**
  - Custom reward functions: [8.1](#8.1)
  - Custom metrics: [8.2](#8.2)
  - Dynamic and static features: [8.3](#8.3)
  - History object API: [8.4](#8.4)

- **Related Topics:**
  - Environment configuration: [5.1](#5.1)
  - Position system: [5.2](#5.2)
  - Feature engineering: [4.3](#4.3)
  - Multi-dataset training: [6.1](#6.1)

**Sources:** [docs/source/customization.rst:1-70]()

---

# Page: Custom Reward Functions

# Custom Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.rst](docs/source/customization.rst)
- [examples/example_environnement.py](examples/example_environnement.py)

</details>



## Purpose and Scope

This page provides a detailed guide to implementing custom reward calculation logic for the Gym-Trading-Env framework. Reward functions define how the environment evaluates agent actions and are crucial for shaping agent behavior during reinforcement learning training.

This page focuses on the implementation details and patterns for creating custom reward functions. For general information about reward functions and the default reward calculation, see [Reward Functions](#5.3). For accessing historical state data within reward functions, see [History Object](#8.4).

---

## Overview

In reinforcement learning, the reward function determines what behavior is reinforced. The Gym-Trading-Env framework provides a flexible reward system that allows you to define custom reward calculation logic based on the complete trading history.

### Reward Function Interface

Reward functions in Gym-Trading-Env follow a simple callable interface:

```python
def reward_function(history: History) -> float:
    # Calculate reward based on history
    return reward_value
```

The function receives a `History` object containing all episode state data and returns a scalar reward value.

**Sources:** [docs/source/customization.rst:4-20](), [examples/example_environnement.py:26-28]()

---

## Reward Function Execution Flow

```mermaid
flowchart TB
    Agent["Agent"] -->|"action"| Step["env.step(action)"]
    Step --> UpdateState["Update Environment State"]
    UpdateState --> UpdateHistory["Update History Object"]
    UpdateHistory --> CallReward["Call reward_function(history)"]
    CallReward --> RewardFunc["User-Defined reward_function"]
    RewardFunc --> AccessHistory["Access History Data<br/>history['portfolio_valuation', -1]<br/>history['position', -2]"]
    AccessHistory --> ComputeReward["Compute Reward Value"]
    ComputeReward --> ReturnReward["Return float"]
    ReturnReward --> StepReturn["env.step() returns<br/>(obs, reward, done, truncated, info)"]
    StepReturn --> Agent
    
    subgraph "Environment Internal"
        UpdateState
        UpdateHistory
        CallReward
    end
    
    subgraph "User Implementation"
        RewardFunc
        AccessHistory
        ComputeReward
        ReturnReward
    end
```

**Reward Function Execution Flow**

This diagram illustrates how the reward function is invoked during the environment step cycle. After updating the environment state, the `History` object is updated with the latest data, then the user-defined `reward_function` is called with the `History` object as its parameter.

**Sources:** [docs/source/customization.rst:4-20](), [examples/example_environnement.py:26-56]()

---

## The History Object

The `History` object is the primary interface for accessing historical state data within reward functions. It stores time-series data for all tracked metrics throughout the episode.

### Indexing Syntax

The `History` object uses tuple-based indexing:

```python
history[metric_name, time_index]
```

- **`metric_name`**: String identifier for the metric (e.g., `"portfolio_valuation"`, `"position"`)
- **`time_index`**: Integer index relative to current timestep
  - `-1`: Current timestep
  - `-2`: Previous timestep  
  - `-n`: n timesteps ago
  - Positive indices: Absolute position from episode start

### Available History Metrics

```mermaid
graph LR
    History["History Object"]
    
    History --> Portfolio["Portfolio Metrics"]
    History --> Position["Position Metrics"]
    History --> Market["Market Metrics"]
    History --> Custom["Custom Metrics"]
    
    Portfolio --> PV["portfolio_valuation"]
    Portfolio --> Cash["cash"]
    Portfolio --> Assets["assets_value"]
    
    Position --> Pos["position"]
    Position --> PosChanges["position_changes"]
    
    Market --> Price["market_price"]
    Market --> Returns["market_returns"]
    
    Custom --> UserDefined["User-added metrics"]
```

**History Object Metric Categories**

**Sources:** [docs/source/customization.rst:7-14]()

---

## Implementing Custom Reward Functions

### Basic Implementation Pattern

The standard pattern for implementing a custom reward function:

1. Define a function that accepts a `History` parameter
2. Extract relevant historical data using tuple indexing
3. Compute and return the reward value
4. Pass the function to `gym.make()` as the `reward_function` parameter

### Default Reward Function

The default reward function calculates the logarithmic return of portfolio valuation:

```python
def default_reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

This implements: $r_t = \ln\left(\frac{p_t}{p_{t-1}}\right)$ where $p_t$ is the portfolio valuation at timestep $t$.

**Sources:** [docs/source/customization.rst:7-14](), [examples/example_environnement.py:26-28]()

### Example: Simple Return-Based Reward

```python
import numpy as np

def reward_function(history):
    """
    Reward based on logarithmic portfolio returns
    """
    current_value = history["portfolio_valuation", -1]
    previous_value = history["portfolio_valuation", -2]
    return np.log(current_value / previous_value)
```

This is equivalent to the default implementation shown in [examples/example_environnement.py:27-28]().

**Sources:** [examples/example_environnement.py:26-28]()

---

## Configuration and Registration

### Passing Reward Functions to Environments

Custom reward functions are configured during environment initialization:

```python
import gymnasium as gym

env = gym.make(
    "TradingEnv",
    df=df,
    reward_function=reward_function,  # Pass custom function here
    # ... other parameters
)
```

The `reward_function` parameter accepts any callable that matches the expected signature.

**Sources:** [docs/source/customization.rst:16-20](), [examples/example_environnement.py:30-43]()

---

## Reward Function Design Patterns

### Pattern 1: Portfolio-Based Rewards

```python
def portfolio_growth_reward(history):
    """
    Simple percentage change in portfolio value
    """
    current = history["portfolio_valuation", -1]
    previous = history["portfolio_valuation", -2]
    return (current - previous) / previous
```

### Pattern 2: Risk-Adjusted Rewards

```python
def sharpe_ratio_reward(history):
    """
    Reward based on recent Sharpe ratio
    """
    returns = []
    window = 10
    for i in range(-window, 0):
        if i == -window:
            continue
        ret = np.log(history["portfolio_valuation", i] / 
                     history["portfolio_valuation", i-1])
        returns.append(ret)
    
    if len(returns) < 2:
        return 0.0
    
    mean_return = np.mean(returns)
    std_return = np.std(returns)
    
    if std_return == 0:
        return 0.0
    
    return mean_return / std_return
```

### Pattern 3: Action-Aware Rewards

```python
def position_stability_reward(history):
    """
    Penalize frequent position changes
    """
    # Base reward from portfolio growth
    portfolio_reward = np.log(
        history["portfolio_valuation", -1] / 
        history["portfolio_valuation", -2]
    )
    
    # Penalty for position changes
    position_changed = (history["position", -1] != history["position", -2])
    penalty = -0.001 if position_changed else 0.0
    
    return portfolio_reward + penalty
```

### Pattern 4: Market-Relative Rewards

```python
def excess_return_reward(history):
    """
    Reward based on returns exceeding market returns
    """
    portfolio_return = np.log(
        history["portfolio_valuation", -1] / 
        history["portfolio_valuation", -2]
    )
    
    market_return = np.log(
        history["market_price", -1] / 
        history["market_price", -2]
    )
    
    # Reward excess returns over market
    return portfolio_return - market_return
```

**Sources:** [docs/source/customization.rst:7-14]()

---

## Component Integration

```mermaid
graph TB
    User["User Code"]
    GymMake["gym.make()"]
    TradingEnv["TradingEnv Class"]
    RewardFunc["reward_function Parameter"]
    History["History Object"]
    StepMethod["step() Method"]
    
    User -->|"Defines"| CustomReward["Custom reward_function(history)"]
    User -->|"Calls with reward_function param"| GymMake
    
    GymMake -->|"Instantiates"| TradingEnv
    GymMake -->|"Passes"| RewardFunc
    
    TradingEnv -->|"Stores reference"| RewardFunc
    TradingEnv -->|"Contains"| History
    TradingEnv -->|"Implements"| StepMethod
    
    StepMethod -->|"Updates"| History
    StepMethod -->|"Calls with"| RewardFunc
    RewardFunc -->|"Receives"| History
    RewardFunc -->|"Returns reward to"| StepMethod
    
    CustomReward -->|"Assigned to"| RewardFunc
```

**Reward Function Integration Architecture**

This diagram shows how custom reward functions integrate with the environment architecture. The user-defined function is passed to `gym.make()`, stored by the `TradingEnv` instance, and invoked during each `step()` call with the current `History` object.

**Sources:** [docs/source/customization.rst:4-20](), [examples/example_environnement.py:30-43]()

---

## Advanced Techniques

### Stateful Reward Functions

For reward functions that need to maintain state across timesteps, use class-based callables:

```python
class StatefulReward:
    def __init__(self):
        self.episode_start_value = None
    
    def __call__(self, history):
        # Initialize on first call of episode
        if self.episode_start_value is None:
            self.episode_start_value = history["portfolio_valuation", 0]
        
        # Calculate reward relative to episode start
        current_value = history["portfolio_valuation", -1]
        return (current_value - self.episode_start_value) / self.episode_start_value
    
    def reset(self):
        """Call this at episode reset"""
        self.episode_start_value = None

# Usage
reward_calculator = StatefulReward()
env = gym.make("TradingEnv", reward_function=reward_calculator, ...)
```

### Multi-Objective Rewards

Combine multiple objectives with weighted sums:

```python
def multi_objective_reward(history):
    """
    Combine profit, risk, and trading frequency objectives
    """
    # Profit component
    profit = np.log(
        history["portfolio_valuation", -1] / 
        history["portfolio_valuation", -2]
    )
    
    # Risk component (volatility penalty)
    returns_window = []
    for i in range(-10, 0):
        if i == -10:
            continue
        ret = history["portfolio_valuation", i] / history["portfolio_valuation", i-1] - 1
        returns_window.append(ret)
    volatility = np.std(returns_window) if len(returns_window) > 1 else 0
    
    # Trading frequency component
    position_changed = (history["position", -1] != history["position", -2])
    trading_penalty = 0.001 if position_changed else 0.0
    
    # Weighted combination
    return 1.0 * profit - 0.5 * volatility - trading_penalty
```

**Sources:** [docs/source/customization.rst:4-20]()

---

## Best Practices

### Numerical Stability

| Issue | Problem | Solution |
|-------|---------|----------|
| Division by zero | `history["portfolio_valuation", -2]` could be zero | Add epsilon: `value / (previous + 1e-10)` |
| Logarithm of zero | `np.log(0)` is undefined | Clip values: `np.log(max(value, 1e-10))` |
| NaN propagation | Operations with NaN values | Use `np.nan_to_num()` or explicit checks |

### Performance Considerations

1. **Minimize History Access**: Each history access has overhead. Extract values once and reuse:
   ```python
   # Good
   current = history["portfolio_valuation", -1]
   previous = history["portfolio_valuation", -2]
   reward = np.log(current / previous)
   
   # Avoid
   reward = np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
   ```

2. **Avoid Expensive Computations**: The reward function is called at every step. Keep computations lightweight.

3. **Vectorize Operations**: Use NumPy vectorized operations when possible for better performance.

### Debugging Reward Functions

1. **Print Intermediate Values**: During development, print history values to understand data:
   ```python
   def debug_reward(history):
       current = history["portfolio_valuation", -1]
       previous = history["portfolio_valuation", -2]
       print(f"Current: {current}, Previous: {previous}")
       return np.log(current / previous)
   ```

2. **Handle Edge Cases**: The first step of an episode may not have previous values. Check history length if needed.

3. **Return Finite Values**: Always ensure the reward function returns a finite float value. Infinite or NaN rewards can break training.

**Sources:** [docs/source/customization.rst:4-20](), [examples/example_environnement.py:26-28]()

---

## Complete Example

Here is a complete working example from the codebase demonstrating custom reward function usage:

**File Structure:**
- Reward function definition: [examples/example_environnement.py:27-28]()
- Environment configuration: [examples/example_environnement.py:30-43]()
- Environment execution: [examples/example_environnement.py:48-54]()

```python
import gymnasium as gym
import numpy as np

# Define custom reward function
def reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])

# Create environment with custom reward
env = gym.make(
    "TradingEnv",
    name="BTCUSD",
    df=df,
    windows=5,
    positions=[-1, -0.5, 0, 0.5, 1, 1.5, 2],
    initial_position='random',
    trading_fees=0.01/100,
    borrow_interest_rate=0.0003/100,
    reward_function=reward_function,  # Pass custom function
    portfolio_initial_value=1000,
    max_episode_duration=500,
    disable_env_checker=True
)

# Run episode
observation, info = env.reset()
done, truncated = False, False

while not done and not truncated:
    action = env.action_space.sample()
    observation, reward, done, truncated, info = env.step(action)
```

**Sources:** [examples/example_environnement.py:1-56]()

---

## Common Pitfalls

### Accessing Invalid Timesteps

```python
# WRONG: Accessing future timesteps
def bad_reward(history):
    return history["portfolio_valuation", 0]  # Always episode start
    
# CORRECT: Access recent timesteps
def good_reward(history):
    return history["portfolio_valuation", -1]  # Current timestep
```

### Ignoring Episode Boundaries

At the first timestep, `history["portfolio_valuation", -2]` may not exist or may refer to initialization values. Always consider episode boundaries when accessing historical data.

### Inconsistent Reward Scales

Reward functions should return values in a consistent scale. Extremely large or small rewards can destabilize training. Consider normalizing or scaling rewards appropriately.

**Sources:** [docs/source/customization.rst:4-20]()

---

## Relationship to Other Customization Features

```mermaid
graph TB
    CustomReward["Custom Reward Functions<br/>(Page 8.1)"]
    CustomMetrics["Custom Metrics<br/>(Page 8.2)"]
    History["History Object<br/>(Page 8.4)"]
    DynamicFeatures["Dynamic Features<br/>(Page 8.3)"]
    
    CustomReward -->|"Uses"| History
    CustomMetrics -->|"Uses"| History
    DynamicFeatures -->|"Adds data to"| History
    
    CustomReward -->|"Affects training"| Training["RL Training Loop"]
    CustomMetrics -->|"Tracks performance"| Evaluation["Performance Evaluation"]
    
    History -->|"Provides data for"| CustomReward
    History -->|"Provides data for"| CustomMetrics
```

**Customization System Relationships**

Custom reward functions are part of a broader customization system. They work alongside custom metrics ([Custom Metrics](#8.2)) and dynamic features ([Dynamic and Static Features](#8.3)), all accessing data through the History object ([History Object](#8.4)).

**Sources:** [docs/source/customization.rst:1-70]()

---

## Summary

Custom reward functions provide fine-grained control over agent learning objectives. Key points:

| Aspect | Details |
|--------|---------|
| **Interface** | `def reward_function(history: History) -> float` |
| **Configuration** | Pass to `gym.make()` as `reward_function` parameter |
| **Data Access** | Use `history[metric_name, time_index]` syntax |
| **Invocation** | Called automatically during each `env.step()` |
| **Return Type** | Must return a finite float value |

For practical examples of reward functions in action, see [Single Environment Example](#10.1) and [Multi-Environment Example](#10.2). For information on tracking additional metrics alongside rewards, see [Custom Metrics](#8.2).

**Sources:** [docs/source/customization.rst:4-20](), [examples/example_environnement.py:26-43]()

---

# Page: Custom Metrics

# Custom Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.rst](docs/source/customization.rst)
- [examples/example_environnement.py](examples/example_environnement.py)

</details>



## Purpose and Scope

This document explains how to add custom logging metrics to track specific performance indicators during training episodes. Custom metrics allow you to monitor any computed value derived from the environment's state history, such as position changes, trade frequency, Sharpe ratio, or any other performance measure relevant to your trading strategy.

For information about the default built-in metrics and reward functions, see [Performance Metrics](#5.4). For details about the History object used to compute metrics, see [History Object](#8.4). For custom reward function implementation, see [Custom Reward Functions](#8.1).

---

## Overview

Custom metrics provide a flexible way to monitor and log any performance indicator during training. The environment displays these metrics in the console output when `verbose` is set to `1` or `2`, and they can be accessed programmatically at episode end via `env.get_metrics()`.

By default, the environment displays two metrics:
- **Market Return**: The percentage change in asset price over the episode
- **Portfolio Return**: The percentage return of the portfolio value over the episode

Custom metrics extend this display with any additional indicators you want to track.

**Sources:** [docs/source/customization.rst:22-70]()

---

## Metric System Architecture

The following diagram illustrates how custom metrics integrate with the environment's episode lifecycle:

```mermaid
flowchart TD
    ENV["TradingEnv"]
    HIST["History Object"]
    METRIC_FUNCS["Metric Functions\n{name: func}"]
    VERBOSE["Console Display\n(verbose=1,2)"]
    GET_METRICS["get_metrics() method"]
    
    ENV -->|"maintains"| HIST
    ENV -->|"stores"| METRIC_FUNCS
    
    RESET["reset()"] -->|"initializes"| HIST
    STEP["step()"] -->|"updates"| HIST
    DONE["episode done"] -->|"computes"| METRIC_FUNCS
    
    METRIC_FUNCS -->|"reads"| HIST
    METRIC_FUNCS -->|"returns dict"| VERBOSE
    METRIC_FUNCS -->|"returns dict"| GET_METRICS
    
    USER["User Code"]
    USER -->|"add_metric(name, func)"| METRIC_FUNCS
    USER -->|"calls"| GET_METRICS
```

**Diagram: Custom Metrics Integration with Environment Lifecycle**

The environment maintains a collection of metric functions that are evaluated at episode completion by reading from the History object.

**Sources:** [docs/source/customization.rst:22-51]()

---

## Adding Custom Metrics

### The `add_metric()` Method

Custom metrics are added to an environment instance using the `add_metric()` method after environment initialization:

```python
env.add_metric(name, function)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | The display name for the metric |
| `function` | `callable` | A function that takes a `History` object and returns a computed value |

The metric function receives the complete History object containing all state variables from the episode and must return a single value (preferably a string or numeric type).

**Sources:** [docs/source/customization.rst:31-51]()

### Example Usage

The following example from the codebase demonstrates adding custom metrics:

[examples/example_environnement.py:45-46]()

```python
env.add_metric('Position Changes', lambda history : np.sum(np.diff(history['position']) != 0) )
env.add_metric('Episode Lenght', lambda history : len(history['position']) )
```

This adds two metrics:
- **Position Changes**: Counts how many times the position changed during the episode
- **Episode Length**: Records the total number of timesteps in the episode

**Sources:** [examples/example_environnement.py:45-46]()

---

## Metric Display System

### Console Output (Verbose Mode)

When the environment's `verbose` parameter is set to `1` or `2`, metrics are automatically displayed at episode completion:

**Default Display:**
```
Market Return :  25.30%   |   Portfolio Return : 45.24%
```

**With Custom Metrics:**
```
Market Return :  25.30%   |   Portfolio Return : 45.24%   |   Position Changes : 28417   |   Episode Lenght : 33087
```

The metrics are displayed in a single line with pipe separators, showing both built-in and custom metrics.

**Sources:** [docs/source/customization.rst:25-44]()

### Metric Computation Flow

The following diagram shows how metrics are computed and displayed:

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant History
    participant MetricFunctions
    participant Display
    
    Agent->>TradingEnv: step(action)
    TradingEnv->>History: update state
    
    Note over TradingEnv: Episode continues...
    
    Agent->>TradingEnv: step(action)
    TradingEnv->>TradingEnv: check done/truncated
    
    alt Episode Complete
        TradingEnv->>MetricFunctions: compute all metrics
        MetricFunctions->>History: read historical data
        History-->>MetricFunctions: return data arrays
        MetricFunctions-->>TradingEnv: metric results dict
        
        alt verbose >= 1
            TradingEnv->>Display: format and print metrics
            Display-->>Agent: console output
        end
        
        TradingEnv-->>Agent: done=True, info
    end
```

**Diagram: Metric Computation Sequence**

Metrics are computed only when an episode completes (done or truncated), ensuring all historical data is available.

**Sources:** [docs/source/customization.rst:25-51]()

---

## Programmatic Access

### The `get_metrics()` Method

For programmatic access to metric values (e.g., for logging to TensorBoard, saving to files, or tracking across multiple episodes), call `env.get_metrics()` at the end of an episode:

```python
metrics = env.get_metrics()
# Returns: {"Market Return": "25.30%", "Portfolio Return": "45.24%", 
#           "Position Changes": 28417, "Episode Lenght": 33087}
```

The method returns a dictionary mapping metric names to their computed values.

**Important:** `get_metrics()` must be called after an episode completes but before the next `reset()` to access the completed episode's metrics.

**Sources:** [docs/source/customization.rst:52-69]()

### Integration with Logging Systems

```mermaid
flowchart LR
    ENV["TradingEnv"]
    GET_METRICS["get_metrics()"]
    DICT["metrics dict"]
    
    ENV --> GET_METRICS
    GET_METRICS --> DICT
    
    DICT --> TB["TensorBoard Logger"]
    DICT --> WB["Weights & Biases"]
    DICT --> CSV["CSV File"]
    DICT --> CUSTOM["Custom Logger"]
    
    TB --> DASHBOARD["Training Dashboard"]
    WB --> CLOUD["Cloud Tracking"]
    CSV --> ANALYSIS["Post-hoc Analysis"]
    CUSTOM --> APP["Custom Application"]
```

**Diagram: Metric Export to External Systems**

The dictionary returned by `get_metrics()` can be integrated with any logging or tracking system.

**Sources:** [docs/source/customization.rst:52-69]()

---

## Using the History Object

### Accessing Historical State

All metric functions receive a `History` object that provides array-based access to historical state variables. The History object supports indexing:

```python
# Access the last value
history["portfolio_valuation", -1]

# Access the second-to-last value
history["portfolio_valuation", -2]

# Access full array
history["position"]
```

For complete details on the History object's API and available state variables, see [History Object](#8.4).

**Sources:** [docs/source/customization.rst:25-51]()

### History Object Data Flow

```mermaid
flowchart TD
    subgraph "Episode Execution"
        STEP1["step t=0"]
        STEP2["step t=1"]
        STEPN["step t=n"]
    end
    
    subgraph "History Storage"
        HIST["History Object"]
        ARRAYS["position[]\nportfolio_valuation[]\ndata_index[]\n..."]
    end
    
    subgraph "Metric Computation"
        MF1["Metric Function 1"]
        MF2["Metric Function 2"]
        MFN["Metric Function N"]
    end
    
    STEP1 -->|"append"| ARRAYS
    STEP2 -->|"append"| ARRAYS
    STEPN -->|"append"| ARRAYS
    
    ARRAYS --> HIST
    
    HIST -->|"history param"| MF1
    HIST -->|"history param"| MF2
    HIST -->|"history param"| MFN
    
    MF1 --> RESULT["Metrics Dictionary"]
    MF2 --> RESULT
    MFN --> RESULT
```

**Diagram: History Object as Metric Computation Data Source**

The History object accumulates state throughout the episode and provides the data source for all metric computations.

**Sources:** [docs/source/customization.rst:25-51](), [examples/example_environnement.py:45-46]()

---

## Common Metric Examples

### Trade Activity Metrics

**Position Changes:**
```python
env.add_metric('Position Changes', 
               lambda history: np.sum(np.diff(history['position']) != 0))
```
Counts the number of times the agent changed its position.

**Trade Frequency:**
```python
env.add_metric('Trade Frequency', 
               lambda history: np.sum(np.diff(history['position']) != 0) / len(history['position']))
```
Calculates trades per timestep.

**Sources:** [examples/example_environnement.py:45]()

### Episode Statistics

**Episode Length:**
```python
env.add_metric('Episode Length', 
               lambda history: len(history['position']))
```
Records the total number of timesteps.

**Max Drawdown:**
```python
def max_drawdown(history):
    portfolio_values = history['portfolio_valuation']
    running_max = np.maximum.accumulate(portfolio_values)
    drawdown = (portfolio_values - running_max) / running_max
    return f"{np.min(drawdown) * 100:.2f}%"

env.add_metric('Max Drawdown', max_drawdown)
```
Computes the maximum portfolio drawdown percentage.

**Sources:** [docs/source/customization.rst:38-39]()

### Portfolio Metrics

**Final Portfolio Value:**
```python
env.add_metric('Final Value', 
               lambda history: f"${history['portfolio_valuation', -1]:.2f}")
```

**Average Position:**
```python
env.add_metric('Avg Position', 
               lambda history: f"{np.mean(history['position']):.2f}")
```

**Sources:** [docs/source/customization.rst:31-51]()

---

## Metric Function Best Practices

### Return Type Recommendations

| Metric Type | Recommended Return Type | Example |
|-------------|------------------------|---------|
| Percentages | `str` (formatted) | `"25.30%"` |
| Counts | `int` | `28417` |
| Ratios | `float` or formatted `str` | `1.85` or `"1.85"` |
| Monetary values | formatted `str` | `"$1,234.56"` |

Returning strings prevents type-related errors in display and ensures consistent formatting.

**Sources:** [docs/source/customization.rst:50]()

### Error Handling

Metric functions should handle edge cases gracefully:

```python
def safe_sharpe_ratio(history):
    returns = np.diff(history['portfolio_valuation']) / history['portfolio_valuation'][:-1]
    if len(returns) < 2 or np.std(returns) == 0:
        return "N/A"
    return f"{np.mean(returns) / np.std(returns):.4f}"

env.add_metric('Sharpe Ratio', safe_sharpe_ratio)
```

Always check for division by zero, insufficient data, or other edge conditions.

**Sources:** [docs/source/customization.rst:46-51]()

---

## Workflow Summary

```mermaid
flowchart TD
    INIT["Initialize Environment"]
    ADD["Add Custom Metrics\nenv.add_metric(name, func)"]
    TRAIN["Run Episode\nreset() / step() loop"]
    COMPLETE["Episode Completes"]
    DISPLAY["Metrics Auto-Display\n(if verbose >= 1)"]
    ACCESS["Access Programmatically\nenv.get_metrics()"]
    LOG["Log to External System"]
    
    INIT --> ADD
    ADD --> TRAIN
    TRAIN --> COMPLETE
    COMPLETE --> DISPLAY
    COMPLETE --> ACCESS
    ACCESS --> LOG
    
    LOG -.->|"Next episode"| TRAIN
```

**Diagram: Custom Metrics Workflow**

The typical workflow: initialize environment, add metrics once, then run multiple episodes with automatic metric computation and optional programmatic access.

**Sources:** [docs/source/customization.rst:31-69](), [examples/example_environnement.py:30-56]()

---

## Summary

Custom metrics in Gym-Trading-Env provide:

1. **Flexible monitoring** via lambda functions or custom functions that read from the History object
2. **Automatic console display** when verbose mode is enabled
3. **Programmatic access** through `env.get_metrics()` for integration with logging systems
4. **Episode-level aggregation** computed only when episodes complete

The system uses the History object as the single source of truth for all metric computations, ensuring consistency between metrics, reward functions, and other customizations.

**Sources:** [docs/source/customization.rst:22-70](), [examples/example_environnement.py:45-46]()

---

# Page: Dynamic and Static Features

# Dynamic and Static Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



This page explains the two types of features that form agent observations in Gym-Trading-Env: **static features** (pre-computed from DataFrame columns) and **dynamic features** (computed at each step from environment state). It covers how each type is detected, processed, and how to create custom features of both types.

For information about creating custom metrics for episode logging, see [Custom Metrics](#8.2). For information about accessing historical data during feature computation, see [History Object](#8.4). For general feature engineering guidance during data preparation, see [Feature Engineering](#4.3).

## Overview

The observation returned at each environment step consists of two feature categories concatenated together:

- **Static Features**: Derived from DataFrame columns containing the string `"feature"` in their name. These are computed once during data preprocessing and remain constant throughout training.
- **Dynamic Features**: Computed at each step based on the current environment state (portfolio position, historical data, etc.). These capture time-varying aspects of the agent's situation.

This separation enables efficient preprocessing of market data while maintaining flexibility to include stateful information in observations.

**Key Characteristics**

| Feature Type | Computation Time | Data Source | Mutability | Typical Use Cases |
|--------------|------------------|-------------|------------|-------------------|
| Static | Pre-environment | DataFrame columns | Immutable | Market indicators, price ratios, technical features |
| Dynamic | Every step | Environment state | Mutable | Current position, portfolio state, historical metrics |

Sources: [src/gym_trading_env/environments.py:130-143]()

## Static Features

### Detection and Registration

Static features are automatically detected from the input DataFrame during environment initialization. Any column whose name contains the substring `"feature"` is registered as a static feature and included in the observation space.

```mermaid
flowchart TD
    DF["Input DataFrame<br/>(with all columns)"]
    DETECT["Feature Detection<br/>_set_df() method"]
    FILTER["Filter columns containing<br/>'feature' substring"]
    STORE["Store in<br/>_features_columns list"]
    ARRAY["Convert to NumPy array<br/>_obs_array"]
    
    DF --> DETECT
    DETECT --> FILTER
    FILTER --> STORE
    STORE --> ARRAY
    
    FILTER -.->|"Example columns"| EX["'feature_close'<br/>'feature_volume'<br/>'feature_rsi'"]
    FILTER -.->|"Excluded"| NEX["'open', 'high', 'low',<br/>'close', 'volume'"]
```

**Detection Process (Code Flow)**

Sources: [src/gym_trading_env/environments.py:128-144]()

The detection occurs in the `_set_df()` method:

1. **Column Filtering** [line 130](): Identifies all columns containing `"feature"` in their name
2. **Count Tracking** [line 132](): Stores the count as `_nb_static_features`
3. **Array Conversion** [line 141](): Converts filtered columns to a NumPy array `_obs_array` for efficient access

### Creating Static Features

Static features are created by adding appropriately named columns to the DataFrame before passing it to the environment.

**Example: Basic Technical Features**

```python
import pandas as pd

# Assume df has columns: open, high, low, close, volume

# Price change percentage
df["feature_close"] = df["close"].pct_change()

# Normalized open price
df["feature_open"] = df["open"] / df["close"]

# Normalized high/low
df["feature_high"] = df["high"] / df["close"]
df["feature_low"] = df["low"] / df["close"]

# Relative volume
df["feature_volume"] = df["volume"] / df["volume"].rolling(7*24).max()

# Clean NaN values from calculations
df.dropna(inplace=True)
```

Sources: [docs/source/rl_tutorial.rst:98-119]()

**Naming Convention**

The substring `"feature"` can appear anywhere in the column name. Common patterns include:

- `feature_close`, `feature_volume` (prefix)
- `close_feature`, `volume_feature` (suffix)
- `technical_feature_rsi` (middle)

All will be detected and included in observations.

### Static Feature Processing

```mermaid
flowchart LR
    subgraph "Initialization Phase"
        IN["DataFrame with<br/>feature columns"]
        SETUP["_set_df()"]
        COLS["_features_columns list"]
        ARR["_obs_array<br/>(NumPy array)"]
        
        IN --> SETUP
        SETUP --> COLS
        SETUP --> ARR
    end
    
    subgraph "Runtime Phase"
        STEP["Environment step()"]
        GETOBS["_get_obs()"]
        INDEX["Index _obs_array[_idx]"]
        OBS["Observation returned"]
        
        STEP --> GETOBS
        GETOBS --> INDEX
        INDEX --> OBS
    end
    
    ARR -.->|"Pre-computed values"| INDEX
```

Sources: [src/gym_trading_env/environments.py:128-161]()

During runtime, static features are accessed via array indexing rather than re-computed, providing efficient observation retrieval.

## Dynamic Features

### Purpose and Behavior

Dynamic features are functions that compute values at each environment step based on the current state. They enable the agent to observe its own position, portfolio metrics, and historical patterns that change over time.

**Default Dynamic Features**

The environment provides two default dynamic feature functions [lines 20-24]():

1. **`dynamic_feature_last_position_taken`**: Returns the agent's current position index
2. **`dynamic_feature_real_position`**: Returns the actual position (accounting for price changes)

These functions receive the `History` object as input, allowing access to all historical episode data.

Sources: [src/gym_trading_env/environments.py:20-24](), [src/gym_trading_env/environments.py:82]()

### Dynamic Feature Architecture

```mermaid
flowchart TB
    subgraph "Initialization"
        INIT["TradingEnv.__init__()"]
        FUNCS["dynamic_feature_functions<br/>parameter"]
        ALLOC["Allocate columns in _obs_array<br/>for dynamic features"]
        
        INIT --> FUNCS
        FUNCS --> ALLOC
    end
    
    subgraph "Each Step Execution"
        GETOBS["_get_obs() called"]
        LOOP["Loop through<br/>dynamic_feature_functions"]
        EXEC["Execute function(history)"]
        STORE["Store result in<br/>_obs_array[_idx, static_offset + i]"]
        
        GETOBS --> LOOP
        LOOP --> EXEC
        EXEC --> STORE
    end
    
    subgraph "History Access"
        HIST["History Object"]
        POS["'position', -1"]
        REALPOS["'real_position', -1"]
        VAL["'portfolio_valuation', -1"]
        
        EXEC -.->|"Reads from"| HIST
        HIST --> POS
        HIST --> REALPOS
        HIST --> VAL
    end
    
    ALLOC -.->|"Pre-allocated"| STORE
```

Sources: [src/gym_trading_env/environments.py:135-154]()

### Dynamic Feature Registration

During `_set_df()` [lines 135-138](), the environment:

1. Creates placeholder columns named `dynamic_feature__{i}` in the DataFrame
2. Appends these column names to `_features_columns`
3. Increments `_nb_features` to account for dynamic features

This ensures dynamic features have allocated space in the observation array.

### Creating Custom Dynamic Features

Dynamic feature functions must accept a `History` object as their sole parameter and return a numeric value (int or float).

**Function Signature**

```python
def custom_dynamic_feature(history: History) -> float:
    # Access historical data and compute feature
    return computed_value
```

**Example: Portfolio Value Change Rate**

```python
def dynamic_feature_portfolio_velocity(history):
    """Returns the rate of portfolio valuation change."""
    if len(history) < 2:
        return 0.0
    return (history["portfolio_valuation", -1] / 
            history["portfolio_valuation", -2]) - 1.0
```

**Example: Position Holding Duration**

```python
def dynamic_feature_position_duration(history):
    """Returns how many steps the current position has been held."""
    if len(history) < 2:
        return 0
    
    current_position = history["position", -1]
    duration = 1
    
    # Count backwards until position changes
    for i in range(2, len(history) + 1):
        if history["position", -i] != current_position:
            break
        duration += 1
    
    return duration
```

**Example: Trailing Drawdown**

```python
def dynamic_feature_drawdown(history):
    """Returns current drawdown from peak portfolio value."""
    if len(history) < 1:
        return 0.0
    
    peak_value = max(history["portfolio_valuation"])
    current_value = history["portfolio_valuation", -1]
    
    return (current_value - peak_value) / peak_value
```

### Registering Dynamic Features

Pass custom dynamic feature functions to the environment via the `dynamic_feature_functions` parameter:

```python
import gymnasium as gym
import gym_trading_env

env = gym.make(
    "TradingEnv",
    df=df,
    dynamic_feature_functions=[
        dynamic_feature_last_position_taken,     # Default
        dynamic_feature_real_position,           # Default
        dynamic_feature_portfolio_velocity,      # Custom
        dynamic_feature_position_duration,       # Custom
        dynamic_feature_drawdown                 # Custom
    ],
    positions=[0, 1],
    # ... other parameters
)
```

Sources: [src/gym_trading_env/environments.py:82](), [src/gym_trading_env/environments.py:99]()

## Complete Feature Pipeline

The following diagram illustrates how static and dynamic features flow from data preparation through observation generation:

```mermaid
flowchart TB
    subgraph "Data Preparation Phase"
        RAW["Raw DataFrame<br/>(open, high, low, close, volume)"]
        ENGINEER["Feature Engineering<br/>(User preprocessing)"]
        FEATURED["DataFrame with<br/>feature_* columns"]
        
        RAW --> ENGINEER
        ENGINEER --> FEATURED
    end
    
    subgraph "Environment Initialization"
        INIT["TradingEnv.__init__()"]
        SETDF["_set_df() method"]
        DETECT["Detect static features<br/>(columns with 'feature')"]
        ALLOCATE["Allocate dynamic feature slots<br/>(one per function)"]
        OBSARRAY["Create _obs_array<br/>(NumPy array)"]
        
        FEATURED --> INIT
        INIT --> SETDF
        SETDF --> DETECT
        SETDF --> ALLOCATE
        DETECT --> OBSARRAY
        ALLOCATE --> OBSARRAY
    end
    
    subgraph "Runtime - Each Step"
        STEP["step() called"]
        UPDATEHIST["Update History object"]
        GETOBS["_get_obs() called"]
        COMPUTE["Compute dynamic features<br/>(call each function with history)"]
        STORE["Store in _obs_array[_idx]"]
        RETURN["Return observation"]
        
        STEP --> UPDATEHIST
        UPDATEHIST --> GETOBS
        GETOBS --> COMPUTE
        COMPUTE --> STORE
        STORE --> RETURN
    end
    
    OBSARRAY -.->|"Static features<br/>pre-populated"| STORE
    
    subgraph "Observation Structure"
        OBS["Final Observation Array"]
        STATIC["[0:n_static]<br/>Static Features"]
        DYNAMIC["[n_static:n_static+n_dynamic]<br/>Dynamic Features"]
        
        OBS --> STATIC
        OBS --> DYNAMIC
    end
    
    RETURN --> OBS
```

Sources: [src/gym_trading_env/environments.py:128-161]()

## Observation Space Construction

The observation space dimensions are determined by the total number of features:

```mermaid
flowchart LR
    STATIC["Static Features Count<br/>_nb_static_features"]
    DYNAMIC["Dynamic Features Count<br/>len(dynamic_feature_functions)"]
    TOTAL["Total Features<br/>_nb_features"]
    SPACE["observation_space<br/>Box shape=[_nb_features]"]
    
    STATIC -->|"+"| TOTAL
    DYNAMIC -->|"+"| TOTAL
    TOTAL --> SPACE
    
    WINDOWS{"windows parameter<br/>set?"}
    SPACE --> WINDOWS
    WINDOWS -->|"Yes"| WINDOWED["observation_space<br/>Box shape=[windows, _nb_features]"]
    WINDOWS -->|"No"| FLAT["observation_space<br/>Box shape=[_nb_features]"]
```

Sources: [src/gym_trading_env/environments.py:113-123]()

**Without Windows** [lines 113-117](): Shape is `[_nb_features]`

**With Windows** [lines 118-123](): Shape is `[windows, _nb_features]`, providing a sliding window of past observations for recurrent networks.

## History Object Access

Dynamic feature functions receive the `History` object, which provides dictionary-like access to all historical episode data. Key access patterns:

**Recent Values**

```python
def my_feature(history):
    # Most recent values
    latest_position = history["position", -1]
    previous_position = history["position", -2]
    
    # Portfolio valuation
    current_value = history["portfolio_valuation", -1]
    
    # Market data
    close_price = history["data_close", -1]
```

**Historical Ranges**

```python
def my_feature(history):
    # All portfolio valuations
    all_values = history["portfolio_valuation"]
    
    # Last 10 steps of positions
    recent_positions = [history["position", -i] for i in range(1, 11)]
    
    # Calculate from history
    max_value = max(all_values)
    mean_reward = sum(history["reward"]) / len(history)
```

For complete History API details, see [History Object](#8.4).

Sources: [src/gym_trading_env/environments.py:20-24](), [src/gym_trading_env/utils/history.py]()

## Best Practices

### When to Use Static Features

Use static features for:

- **Market data transformations**: Price changes, normalized prices, volatility
- **Technical indicators**: RSI, MACD, Bollinger Bands, moving averages
- **Pre-computed patterns**: Support/resistance levels, trend indicators
- **High-frequency calculations**: Values that would be expensive to compute repeatedly

**Advantages**: Computed once, efficient runtime access, suitable for parallelization

### When to Use Dynamic Features

Use dynamic features for:

- **Agent state**: Current position, position duration, number of trades
- **Portfolio metrics**: Drawdown, profit/loss, exposure level
- **Historical patterns**: Position change frequency, recent reward trends
- **Adaptive indicators**: Values that depend on the agent's action history

**Advantages**: Access to complete episode state, can capture agent behavior patterns

### Performance Considerations

**Static Features**

- Zero runtime overhead (pre-computed)
- Memory footprint proportional to dataset size × feature count
- Ideal for large feature sets or vectorized environments

**Dynamic Features**

- Computed at every step for every environment
- Function execution time impacts step performance
- Keep functions lightweight; avoid complex loops over history
- Consider caching if the same computation occurs in multiple functions

### Feature Scaling

Both static and dynamic features should be appropriately scaled for neural network training:

**Static Features**: Apply scaling during preprocessing

```python
# Normalize price features to [0, 1] range
df["feature_close_norm"] = (df["close"] - df["close"].min()) / (df["close"].max() - df["close"].min())

# Standardize (mean=0, std=1)
df["feature_volume_std"] = (df["volume"] - df["volume"].mean()) / df["volume"].std()
```

**Dynamic Features**: Apply scaling within the function

```python
def dynamic_feature_position_scaled(history):
    """Returns position scaled to [-1, 1] range."""
    position = history["position", -1]
    # Assuming positions range from -1 to +2
    return (position + 1) / 1.5  # Maps [-1, 2] to [0, 2] then divides by 1.5
```

## Complete Example: Multi-Feature Environment

This example demonstrates creating an environment with both static and dynamic features:

```python
import pandas as pd
import numpy as np
import gymnasium as gym
import gym_trading_env

# ===== 1. Load and prepare data =====
df = pd.read_pickle("./data/binance-BTCUSDT-1h.pkl")

# ===== 2. Create static features =====
# Price features
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"] / df["close"]
df["feature_high"] = df["high"] / df["close"]
df["feature_low"] = df["low"] / df["close"]

# Volume feature
df["feature_volume"] = df["volume"] / df["volume"].rolling(7*24).max()

# Technical indicators
df["feature_rsi"] = compute_rsi(df["close"], periods=14)
df["feature_macd"] = compute_macd(df["close"])

df.dropna(inplace=True)

# ===== 3. Define custom dynamic features =====
def dynamic_feature_position_duration(history):
    """Count steps holding current position."""
    if len(history) < 2:
        return 0
    current_pos = history["position", -1]
    duration = 1
    for i in range(2, len(history) + 1):
        if history["position", -i] != current_pos:
            break
        duration += 1
    return duration

def dynamic_feature_profit_ratio(history):
    """Current profit relative to initial value."""
    initial = history["portfolio_valuation", 0]
    current = history["portfolio_valuation", -1]
    return (current - initial) / initial

def dynamic_feature_drawdown(history):
    """Current drawdown from peak."""
    peak = max(history["portfolio_valuation"])
    current = history["portfolio_valuation", -1]
    return (current - peak) / peak if peak > 0 else 0

# ===== 4. Create environment =====
env = gym.make(
    "TradingEnv",
    name="BTCUSDT",
    df=df,
    positions=[-1, 0, 1],  # Short, Neutral, Long
    dynamic_feature_functions=[
        # Default features
        gym_trading_env.environments.dynamic_feature_last_position_taken,
        gym_trading_env.environments.dynamic_feature_real_position,
        # Custom features
        dynamic_feature_position_duration,
        dynamic_feature_profit_ratio,
        dynamic_feature_drawdown
    ],
    trading_fees=0.01/100,
    borrow_interest_rate=0.0003/100,
    portfolio_initial_value=1000,
    max_episode_duration=1000
)

# ===== 5. Check observation space =====
print(f"Observation shape: {env.observation_space.shape}")
# Output: Observation shape: (12,)
# 7 static features + 5 dynamic features = 12 total features

# ===== 6. Run episode =====
obs, info = env.reset()
done, truncated = False, False

while not done and not truncated:
    action = env.action_space.sample()
    obs, reward, done, truncated, info = env.step(action)
    
    # obs contains:
    # [0:7]  -> Static features (from DataFrame columns)
    # [7:12] -> Dynamic features (computed each step)
```

Sources: [src/gym_trading_env/environments.py:79-124](), [docs/source/rl_tutorial.rst:88-143]()

## Summary

| Aspect | Static Features | Dynamic Features |
|--------|-----------------|------------------|
| **Definition** | DataFrame columns with `"feature"` in name | Functions computing values from History |
| **Computation** | Once during data preprocessing | Every environment step |
| **Source** | Market data, technical indicators | Environment state, agent actions |
| **Access** | Direct array indexing | Function call with History object |
| **Performance** | Zero runtime cost | Per-step function execution |
| **Typical Count** | 5-50+ features | 2-10 features |
| **Memory** | Stored in `_obs_array` | Computed on-demand |
| **Use Cases** | Price data, indicators | Position state, portfolio metrics |

The combination of static and dynamic features provides a flexible observation space that efficiently captures both market conditions and agent state, enabling sophisticated trading strategies.

Sources: [src/gym_trading_env/environments.py:128-161]()

---

# Page: History Object

# History Object

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.rst](docs/source/customization.rst)
- [docs/source/history.rst](docs/source/history.rst)
- [src/gym_trading_env/utils/history.py](src/gym_trading_env/utils/history.py)
- [src/gym_trading_env/utils/portfolio.py](src/gym_trading_env/utils/portfolio.py)

</details>



The History Object is a specialized data structure for storing and accessing episode state information during training. It provides a DataFrame-like interface optimized for fast sequential access to training metrics, market data, and portfolio state at each timestep. This object is primarily used when implementing custom reward functions ([8.1](#8.1)) and custom metrics ([8.2](#8.2)).

For complete API reference of the History class, see [9.5](#9.5).

---

## Purpose and Design

The `History` class is designed as a high-performance alternative to pandas DataFrames for storing time-series training data. It trades some flexibility for speed by using a pre-allocated numpy array and supporting only sequential appends.

### Key Design Goals

| Goal | Implementation |
|------|----------------|
| **Fast Access** | Direct numpy array indexing without DataFrame overhead |
| **Sequential Storage** | Pre-allocated array with size tracking |
| **Multiple Access Patterns** | Column-based, row-based, and scalar access |
| **Memory Efficiency** | Fixed maximum size with object dtype for mixed types |

Sources: [src/gym_trading_env/utils/history.py:1-76](), [docs/source/history.rst:1-47]()

---

## Architecture and Data Flow

The following diagram shows how the History Object integrates with the trading environment ecosystem:

```mermaid
graph TD
    subgraph "Data Sources"
        DF["Input DataFrame<br/>(Market Data)"]
        ENV_STATE["Environment State<br/>(step, date, position)"]
        PORT["Portfolio Object<br/>(valuation, distribution)"]
    end
    
    subgraph "History Object"
        HIST_INIT["History.__init__()<br/>Pre-allocate storage"]
        HIST_SET["History.set()<br/>Initialize columns"]
        HIST_ADD["History.add()<br/>Append row"]
        HIST_STORAGE["history_storage<br/>numpy.ndarray"]
        HIST_META["Metadata<br/>(columns, size)"]
    end
    
    subgraph "Consumers"
        REWARD["reward_function(history)<br/>Custom Rewards"]
        METRICS["add_metric(name, fn)<br/>Custom Metrics"]
        RENDER["save_for_render()<br/>Episode Logs"]
    end
    
    ENV_STATE -->|"step, date, position,<br/>reward, etc."| HIST_ADD
    DF -->|"data_close, data_open,<br/>data_volume, etc."| HIST_ADD
    PORT -->|"portfolio_valuation,<br/>portfolio_distribution_*"| HIST_ADD
    
    HIST_INIT --> HIST_STORAGE
    HIST_INIT --> HIST_META
    HIST_SET -->|"Define structure"| HIST_META
    HIST_ADD -->|"Append values"| HIST_STORAGE
    
    HIST_STORAGE --> REWARD
    HIST_META --> REWARD
    HIST_STORAGE --> METRICS
    HIST_META --> METRICS
    HIST_STORAGE --> RENDER
    HIST_META --> RENDER
```

Sources: [src/gym_trading_env/utils/history.py:1-76](), [docs/source/customization.rst:1-70]()

---

## Internal Data Structure

The History Object uses a flattened storage model to accommodate nested data structures:

```mermaid
graph LR
    subgraph "Input Structure"
        INPUT["set(**kwargs)<br/>{<br/>  'step': 0,<br/>  'position': 1,<br/>  'portfolio': {<br/>    'asset': 0.5,<br/>    'fiat': 100<br/>  }<br/>}"]
    end
    
    subgraph "Flattening Process"
        FLATTEN["Column Name Generation<br/>- scalars: 'step'<br/>- dict keys: 'portfolio_asset'<br/>- list items: 'features_0'"]
    end
    
    subgraph "Storage Arrays"
        COLUMNS["columns = [<br/>  'step',<br/>  'position',<br/>  'portfolio_asset',<br/>  'portfolio_fiat'<br/>]"]
        STORAGE["history_storage[t] = [<br/>  0,  # step<br/>  1,  # position<br/>  0.5,  # portfolio_asset<br/>  100  # portfolio_fiat<br/>]"]
    end
    
    INPUT --> FLATTEN
    FLATTEN --> COLUMNS
    FLATTEN --> STORAGE
```

**Implementation Details:**

- **Storage**: `history_storage` is a 2D numpy array with shape `(max_size, num_columns)` and dtype `'O'` (object) to handle mixed types [src/gym_trading_env/utils/history.py:18]()
- **Column Naming**: Nested structures are flattened with underscore separators [src/gym_trading_env/utils/history.py:9-15]()
- **Size Tracking**: `size` attribute tracks the number of rows filled [src/gym_trading_env/utils/history.py:19]()

Sources: [src/gym_trading_env/utils/history.py:3-39]()

---

## Access Patterns

The History Object supports four distinct access patterns through the `__getitem__` method:

### 1. Scalar Access: `history[column, t]`

Returns a single value at a specific column and timestep.

```python
# Get portfolio valuation at timestep 100
value = history["portfolio_valuation", 100]
```

**Implementation**: [src/gym_trading_env/utils/history.py:43-49]()

### 2. Column Access: `history[column]`

Returns a numpy array containing all values for a column from timestep 0 to current.

```python
# Get all portfolio valuations
valuations = history["portfolio_valuation"]  # numpy array
```

**Implementation**: [src/gym_trading_env/utils/history.py:53-59]()

### 3. Row Access: `history[t]`

Returns a dictionary of all columns and their values at timestep `t`.

```python
# Get complete state at timestep 100
state = history[100]  # dict with all column names as keys
```

**Implementation**: [src/gym_trading_env/utils/history.py:50-52]()

### 4. Multi-Column Access: `history[[col1, col2]]`

Returns a 2D numpy array with selected columns.

```python
# Get multiple columns
data = history[["data_close", "data_volume"]]  # shape: (t, 2)
```

**Implementation**: [src/gym_trading_env/utils/history.py:60-68]()

### Access Pattern Summary

| Pattern | Syntax | Return Type | Use Case |
|---------|--------|-------------|----------|
| Scalar | `history["col", t]` | Single value | Specific value at specific time |
| Column | `history["col"]` | 1D numpy array | Time series of one metric |
| Row | `history[t]` | dict | Complete state at one time |
| Multi-Column | `history[["col1", "col2"]]` | 2D numpy array | Multiple time series |

Sources: [src/gym_trading_env/utils/history.py:42-69](), [docs/source/history.rst:4-9]()

---

## Stored Information Categories

The History Object stores three categories of information at each timestep:

### Training Information

Core environment state tracked during episode execution:

| Column Name | Type | Description |
|-------------|------|-------------|
| `step` | int | Current timestep (t) |
| `date` | numpy.datetime64 | Timestamp from DataFrame index |
| `position` | float | Target position taken by agent |
| `position_index` | int | Index in positions list |
| `real_position` | float | Actual portfolio position accounting for borrowed assets |
| `reward` | float | Reward received at this step |

Sources: [docs/source/history.rst:19-26]()

### Market Data

All columns from the input DataFrame (except features) are prefixed with `data_`:

| Original Column | History Column | Example Value |
|-----------------|----------------|---------------|
| `close` | `data_close` | 43312.27 |
| `open` | `data_open` | 43221.71 |
| `high` | `data_high` | 43626.49 |
| `low` | `data_low` | 43185.48 |
| `volume` | `data_volume` | 52.05632 |
| `symbol` | `data_symbol` | "BTC/USD" |

Sources: [docs/source/history.rst:28-36]()

### Portfolio State

Portfolio valuation and asset distribution from the Portfolio object:

```mermaid
graph TD
    PORTFOLIO["Portfolio Object"]
    
    subgraph "History Columns"
        VAL["portfolio_valuation<br/>(total value)"]
        ASSET["portfolio_distribution_asset<br/>(owned asset)"]
        FIAT["portfolio_distribution_fiat<br/>(owned fiat)"]
        BORROWED_ASSET["portfolio_distribution_borrowed_asset<br/>(borrowed asset)"]
        BORROWED_FIAT["portfolio_distribution_borrowed_fiat<br/>(borrowed fiat)"]
        INT_ASSET["portfolio_distribution_interest_asset<br/>(asset interest)"]
        INT_FIAT["portfolio_distribution_interest_fiat<br/>(fiat interest)"]
    end
    
    PORTFOLIO -->|"valorisation(price)"| VAL
    PORTFOLIO -->|"get_portfolio_distribution()"| ASSET
    PORTFOLIO -->|"get_portfolio_distribution()"| FIAT
    PORTFOLIO -->|"get_portfolio_distribution()"| BORROWED_ASSET
    PORTFOLIO -->|"get_portfolio_distribution()"| BORROWED_FIAT
    PORTFOLIO -->|"get_portfolio_distribution()"| INT_ASSET
    PORTFOLIO -->|"get_portfolio_distribution()"| INT_FIAT
```

**Portfolio Distribution Details:**
- `portfolio_valuation`: Global portfolio value calculated by `Portfolio.valorisation()` [src/gym_trading_env/utils/portfolio.py:7-13]()
- Distribution fields: Derived from `Portfolio.get_portfolio_distribution()` [src/gym_trading_env/utils/portfolio.py:49-57]()
- Negative values split: Borrowed assets stored separately from owned assets

Sources: [docs/source/history.rst:38-46](), [src/gym_trading_env/utils/portfolio.py:1-67]()

---

## Common Use Cases

### Custom Reward Functions

The History Object is passed to custom reward functions to compute rewards based on historical state:

```python
def reward_function(history):
    # Default reward: log return of portfolio
    return np.log(
        history["portfolio_valuation", -1] / 
        history["portfolio_valuation", -2]
    )

env = gym.make("TradingEnv",
    reward_function=reward_function
)
```

**Key Points:**
- Function receives History Object as sole parameter
- Use negative indexing: `-1` for current step, `-2` for previous
- Access patterns allow complex calculations across multiple columns/timesteps

Sources: [docs/source/customization.rst:4-20]()

### Custom Metrics

Metrics use the History Object to compute episode-level statistics:

```python
env.add_metric(
    'Position Changes', 
    lambda history: np.sum(np.diff(history['position']) != 0)
)

env.add_metric(
    'Episode Length', 
    lambda history: len(history['position'])
)
```

**Metric Function Requirements:**
- Takes History Object as parameter
- Returns a value (preferably string to avoid display errors)
- Executed at episode end when `env.get_metrics()` is called

Sources: [docs/source/customization.rst:22-70]()

### Reward Function Data Flow

```mermaid
sequenceDiagram
    participant ENV as "TradingEnv"
    participant HIST as "History Object"
    participant PORT as "Portfolio"
    participant REWARD as "reward_function"
    
    ENV->>+HIST: add(step=t, position=p, ...)
    ENV->>+PORT: get_portfolio_distribution()
    PORT-->>-ENV: {asset, fiat, borrowed_*, interest_*}
    ENV->>+PORT: valorisation(price)
    PORT-->>-ENV: total_value
    ENV->>HIST: add(portfolio_valuation=total_value, portfolio_distribution_*=...)
    HIST-->>-ENV: (stored)
    
    ENV->>+REWARD: reward_function(history)
    REWARD->>HIST: history["portfolio_valuation", -1]
    HIST-->>REWARD: current_value
    REWARD->>HIST: history["portfolio_valuation", -2]
    HIST-->>REWARD: previous_value
    REWARD-->>-ENV: reward
```

Sources: [docs/source/customization.rst:4-20](), [src/gym_trading_env/utils/portfolio.py:7-13]()

---

## Implementation Details

### Initialization and Setup

The History Object follows a two-phase initialization:

**Phase 1: Pre-allocation** [src/gym_trading_env/utils/history.py:4-5]()
```python
def __init__(self, max_size=10000):
    self.height = max_size
```

**Phase 2: Column Definition** [src/gym_trading_env/utils/history.py:6-20]()
```python
def set(self, **kwargs):
    # Flatten nested structures to column names
    # Create numpy array: (max_size, num_columns)
    # Add first row
```

### Adding Data

Data must match the column structure defined in `set()`:

```mermaid
graph TD
    ADD_CALL["add(**kwargs)"]
    FLATTEN["Flatten input:<br/>scalars, lists, dicts"]
    VALIDATE["Validate columns<br/>match initial structure"]
    STORE["Store in<br/>history_storage[size, :]"]
    INCREMENT["Increment size<br/>(capped at height)"]
    ERROR["Raise ValueError:<br/>Column mismatch"]
    
    ADD_CALL --> FLATTEN
    FLATTEN --> VALIDATE
    VALIDATE -->|"Match"| STORE
    VALIDATE -->|"Mismatch"| ERROR
    STORE --> INCREMENT
```

**Column Validation**: [src/gym_trading_env/utils/history.py:35-39]()
- Input columns must exactly match the structure from `set()`
- Raises `ValueError` if structure changes

### Modifying Values

The History Object supports in-place modification via `__setitem__`:

```python
history["portfolio_valuation", 100] = new_value
```

**Implementation**: [src/gym_trading_env/utils/history.py:70-76]()

**Warning**: Direct modification is rarely needed and can lead to inconsistent state. The History Object is designed primarily for sequential appends.

Sources: [src/gym_trading_env/utils/history.py:3-76]()

---

## Performance Characteristics

### Speed Optimization

The History Object achieves fast access through:

1. **Direct Array Indexing**: No pandas overhead [src/gym_trading_env/utils/history.py:49]()
2. **Pre-allocated Storage**: Avoids dynamic resizing [src/gym_trading_env/utils/history.py:18]()
3. **Slicing to Current Size**: `history_storage[:self.size]` provides clean views [src/gym_trading_env/utils/history.py:49]()

### Memory Considerations

| Aspect | Value | Notes |
|--------|-------|-------|
| Default max_size | 10,000 rows | Configurable via `__init__` |
| Storage dtype | `'O'` (object) | Supports mixed types but less memory efficient |
| Growth | Fixed | No dynamic resizing; size capped at `max_size` |

### Comparison to DataFrame

| Feature | History Object | pandas DataFrame |
|---------|----------------|------------------|
| Sequential Access | ✓ Fast | ✓ Fast |
| Random Access | ✓ Fast | ✓ Fast |
| Complex Queries | ✗ Limited | ✓ Extensive |
| Memory Usage | Lower (fixed) | Higher (dynamic) |
| Setup Overhead | Minimal | Higher |
| Use Case | Episode tracking | General analysis |

Sources: [docs/source/history.rst:4](), [src/gym_trading_env/utils/history.py:1-76]()

---

## Error Handling

The History Object raises `ValueError` in the following scenarios:

### Column Not Found

```python
# Raises: ValueError: Feature unknown_col does not exist
value = history["unknown_col", 0]
```

**Location**: [src/gym_trading_env/utils/history.py:47-48](), [src/gym_trading_env/utils/history.py:57-58]()

### Column Mismatch on Add

```python
history.set(step=0, position=1)
# Raises: ValueError: Make sur that your inputs match the initial ones
history.add(step=1, wrong_col=2)
```

**Location**: [src/gym_trading_env/utils/history.py:39]()

### Invalid Column on Set

```python
# Raises: ValueError: Feature invalid_col does not exist
history["invalid_col", 0] = value
```

**Location**: [src/gym_trading_env/utils/history.py:74-75]()

Sources: [src/gym_trading_env/utils/history.py:38-76]()

---

## Integration Examples

### Complete Reward Function Example

```python
import numpy as np
import gymnasium as gym

def sharpe_reward(history):
    """Reward based on Sharpe ratio over last 100 steps"""
    if len(history) < 100:
        return 0.0
    
    # Get last 100 portfolio valuations
    valuations = history["portfolio_valuation"][-100:]
    returns = np.diff(np.log(valuations))
    
    if returns.std() == 0:
        return 0.0
    
    return returns.mean() / returns.std()

env = gym.make("TradingEnv",
    df=df,
    reward_function=sharpe_reward
)
```

### Multi-Column Metric Example

```python
def trading_activity_metric(history):
    """Compute trading activity score"""
    positions = history["position"]
    changes = np.sum(np.diff(positions) != 0)
    
    fees_paid = np.sum(np.abs(np.diff(positions))) * 0.001  # Assume 0.1% fee
    
    return f"Trades: {changes}, Fees: ${fees_paid:.2f}"

env.add_metric("Trading Activity", trading_activity_metric)
```

Sources: [docs/source/customization.rst:4-70]()

---

## Related Documentation

- **Custom Reward Functions**: See [8.1](#8.1) for detailed reward function implementation patterns
- **Custom Metrics**: See [8.2](#8.2) for comprehensive metric creation guide
- **API Reference**: See [9.5](#9.5) for complete class documentation
- **Portfolio Object**: Provides the portfolio state stored in History
- **TradingEnv**: Main consumer of History Object

Sources: [docs/source/customization.rst:1-70](), [docs/source/history.rst:1-47]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/documentation.rst](docs/source/documentation.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



This document provides a comprehensive overview of the Gym-Trading-Env public API. It serves as an entry point to the detailed API documentation for all classes, functions, and modules in the library.

**Scope**: This page covers the high-level organization of the API, relationships between major components, and quick reference summaries. For detailed method signatures, parameters, and examples, see the specific API reference pages listed below.

**Related Pages**:
- For usage patterns and configuration examples, see [Environment Configuration](#5.1)
- For conceptual explanations of trading mechanics, see [Position System](#5.2)
- For customization patterns, see [Customization Guide](#8)

## API Module Organization

The Gym-Trading-Env API is organized into five primary modules, each serving a distinct purpose in the trading environment workflow:

```mermaid
graph TB
    subgraph "gym_trading_env Package"
        ENVIRONMENTS["environments.py<br/>TradingEnv<br/>MultiDatasetTradingEnv"]
        DOWNLOADER["downloader/<br/>download()<br/>EXCHANGE_LIMIT_RATES"]
        RENDERER["renderer/<br/>Renderer"]
        UTILS["utils/<br/>History<br/>Portfolio<br/>TargetPortfolio"]
    end
    
    subgraph "External Interface"
        USER["User Code"]
        GYM["gymnasium.Env"]
    end
    
    USER -->|"gym.make('TradingEnv')"| ENVIRONMENTS
    USER -->|"download()"| DOWNLOADER
    USER -->|"Renderer()"| RENDERER
    
    ENVIRONMENTS -->|"Inherits from"| GYM
    ENVIRONMENTS -->|"Uses"| UTILS
    
    DOWNLOADER -->|"Provides data to"| ENVIRONMENTS
    RENDERER -->|"Loads logs from"| ENVIRONMENTS
    
    style ENVIRONMENTS fill:#e1f5ff
    style UTILS fill:#fff4e1
```

**Sources**: [src/gym_trading_env/environments.py:1-402]()

## Core API Components

The following table summarizes the main classes and functions available in the public API:

| Component | Module | Purpose | Detailed Docs |
|-----------|--------|---------|---------------|
| `TradingEnv` | `environments` | Single-dataset Gymnasium environment for RL trading | [TradingEnv API](#9.1) |
| `MultiDatasetTradingEnv` | `environments` | Multi-dataset environment with automatic dataset rotation | [MultiDatasetTradingEnv API](#9.2) |
| `download()` | `downloader` | Async function to fetch OHLCV data from cryptocurrency exchanges | [Downloader API](#9.3) |
| `EXCHANGE_LIMIT_RATES` | `downloader` | Dictionary of rate limits for supported exchanges | [Downloader API](#9.3) |
| `Renderer` | `renderer` | Flask-based web application for visualizing episode logs | [Renderer API](#9.4) |
| `History` | `utils.history` | Container for tracking historical state across episodes | [Utility Classes](#9.5) |
| `Portfolio` | `utils.portfolio` | Asset valuation and distribution tracking | [Utility Classes](#9.5) |
| `TargetPortfolio` | `utils.portfolio` | Portfolio with target position management | [Utility Classes](#9.5) |

## Environment API Structure

The environment classes follow the Gymnasium API contract and expose the following key interfaces:

```mermaid
graph LR
    subgraph "TradingEnv Class"
        INIT["__init__()<br/>Configuration"]
        RESET["reset()<br/>Returns obs, info"]
        STEP["step(action)<br/>Returns obs, reward,<br/>done, truncated, info"]
        RENDER["render()<br/>Display logs"]
        SAVE["save_for_render()<br/>Serialize episode"]
    end
    
    subgraph "Configuration Parameters"
        DF["df: DataFrame<br/>Market data"]
        POSITIONS["positions: list<br/>Allowed positions"]
        REWARD["reward_function<br/>Custom rewards"]
        FEES["trading_fees<br/>Transaction costs"]
    end
    
    subgraph "State Management"
        HISTORY_API["historical_info<br/>History object"]
        PORTFOLIO_API["_portfolio<br/>TargetPortfolio"]
    end
    
    subgraph "Customization API"
        METRIC["add_metric()<br/>Custom logging"]
        LIMIT["add_limit_order()<br/>Order management"]
    end
    
    INIT -->|"Accepts"| DF
    INIT -->|"Accepts"| POSITIONS
    INIT -->|"Accepts"| REWARD
    INIT -->|"Accepts"| FEES
    
    RESET -->|"Initializes"| HISTORY_API
    RESET -->|"Creates"| PORTFOLIO_API
    
    STEP -->|"Updates"| HISTORY_API
    STEP -->|"Updates"| PORTFOLIO_API
    
    SAVE -->|"Serializes"| HISTORY_API
    
    style INIT fill:#e1f5ff
    style RESET fill:#e1f5ff
    style STEP fill:#e1f5ff
```

**Sources**: [src/gym_trading_env/environments.py:26-308]()

## Function and Reward API

Several functions are exposed for customization and feature engineering:

```mermaid
graph TB
    subgraph "Reward Functions"
        BASIC_REWARD["basic_reward_function(history)<br/>Default log-return reward"]
        CUSTOM_REWARD["Custom reward_function<br/>User-defined"]
    end
    
    subgraph "Dynamic Feature Functions"
        LAST_POS["dynamic_feature_last_position_taken(history)<br/>Returns last position"]
        REAL_POS["dynamic_feature_real_position(history)<br/>Returns current position value"]
        CUSTOM_FEATURE["Custom dynamic features<br/>User-defined"]
    end
    
    subgraph "History Object API"
        HISTORY_ACCESS["history[key, index]<br/>Access historical data"]
        HISTORY_COLUMNS["history.columns<br/>Available keys"]
    end
    
    BASIC_REWARD -->|"Reads from"| HISTORY_ACCESS
    CUSTOM_REWARD -->|"Reads from"| HISTORY_ACCESS
    
    LAST_POS -->|"Reads from"| HISTORY_ACCESS
    REAL_POS -->|"Reads from"| HISTORY_ACCESS
    CUSTOM_FEATURE -->|"Reads from"| HISTORY_ACCESS
    
    style HISTORY_ACCESS fill:#fff4e1
```

**Sources**: [src/gym_trading_env/environments.py:17-24]()

## API Usage Flow

This diagram shows the typical sequence of API calls for a complete training workflow:

```mermaid
sequenceDiagram
    participant User
    participant download
    participant TradingEnv
    participant History
    participant Portfolio
    participant Renderer
    
    User->>download: download(exchange, symbol)
    download-->>User: OHLCV DataFrame
    
    User->>User: Preprocess DataFrame
    
    User->>TradingEnv: gym.make('TradingEnv', df=df, ...)
    TradingEnv-->>User: env instance
    
    User->>TradingEnv: reset()
    TradingEnv->>History: Initialize
    TradingEnv->>Portfolio: Create with initial_position
    TradingEnv-->>User: obs, info
    
    loop Training Loop
        User->>TradingEnv: step(action)
        TradingEnv->>Portfolio: Update position & value
        TradingEnv->>History: Record step data
        TradingEnv-->>User: obs, reward, done, truncated, info
    end
    
    User->>TradingEnv: save_for_render(dir)
    TradingEnv->>History: Serialize to .pkl
    
    User->>Renderer: Renderer(render_logs_dir)
    Renderer-->>User: Flask web app
    
    User->>Renderer: run()
    Renderer-->>User: Interactive charts
```

**Sources**: [src/gym_trading_env/environments.py:163-308]()

## Parameter Categories

The `TradingEnv` initialization parameters are organized into functional categories:

| Category | Parameters | Description |
|----------|------------|-------------|
| **Data** | `df` | Market data DataFrame with OHLCV and features |
| **Trading Rules** | `positions`, `trading_fees`, `borrow_interest_rate` | Position constraints and transaction costs |
| **Portfolio** | `portfolio_initial_value`, `initial_position` | Starting capital and position |
| **Episode Control** | `max_episode_duration`, `windows` | Episode length and observation window size |
| **Customization** | `reward_function`, `dynamic_feature_functions` | Custom reward and feature logic |
| **Logging** | `verbose`, `name`, `render_mode` | Output control and identification |

**Sources**: [src/gym_trading_env/environments.py:79-93]()

## MultiDatasetTradingEnv Extensions

The `MultiDatasetTradingEnv` extends `TradingEnv` with dataset management capabilities:

```mermaid
graph TB
    subgraph "MultiDatasetTradingEnv"
        MULTI_INIT["__init__()<br/>Accepts dataset_dir"]
        NEXT_DATASET["next_dataset()<br/>Selects next file"]
        PREPROCESS["preprocess function<br/>Applied to each dataset"]
        DATASET_TRACKING["dataset_nb_uses<br/>Tracks usage counts"]
    end
    
    subgraph "Dataset Selection Logic"
        GLOB["glob.glob(dataset_dir)<br/>Find all datasets"]
        SELECT["Select least-used dataset<br/>Balanced exploration"]
        LOAD["pd.read_pickle()<br/>Load DataFrame"]
    end
    
    MULTI_INIT -->|"Calls"| GLOB
    GLOB -->|"Returns paths"| DATASET_TRACKING
    
    NEXT_DATASET -->|"Uses"| DATASET_TRACKING
    NEXT_DATASET -->|"Calls"| SELECT
    SELECT -->|"Calls"| LOAD
    LOAD -->|"Applies"| PREPROCESS
    
    style MULTI_INIT fill:#e1f5ff
    style NEXT_DATASET fill:#e1f5ff
```

**Sources**: [src/gym_trading_env/environments.py:309-401]()

## Detailed API Documentation

The complete method signatures, parameters, return values, and examples for each component are available in the following dedicated pages:

### Environment APIs
- **[TradingEnv API](#9.1)**: Complete reference for the single-dataset environment including `reset()`, `step()`, `add_metric()`, and `add_limit_order()`
- **[MultiDatasetTradingEnv API](#9.2)**: Dataset management methods and parameters

### Data and Rendering APIs
- **[Downloader API](#9.3)**: Async download function signature, supported exchanges, and rate limit configuration
- **[Renderer API](#9.4)**: Flask application initialization, configuration, and visualization methods

### Utility APIs
- **[Utility Classes](#9.5)**: `History`, `Portfolio`, and `TargetPortfolio` class references including indexing, valuation, and distribution methods

## Common API Patterns

The following code patterns appear frequently when using the API:

### Pattern 1: Environment Creation
```python
import gymnasium as gym
import gym_trading_env

env = gym.make(
    'TradingEnv',
    df=df,  # Preprocessed DataFrame
    positions=[0, 0.5, 1],  # Allowed positions
    trading_fees=0.001,  # 0.1% fees
    reward_function=custom_reward
)
```

### Pattern 2: History Access
```python
# In reward function or dynamic feature
def my_function(history):
    current_value = history['portfolio_valuation', -1]
    prev_value = history['portfolio_valuation', -2]
    return current_value / prev_value - 1
```

### Pattern 3: Custom Metric Registration
```python
def sharpe_ratio(history):
    returns = np.diff(history['portfolio_valuation'])
    return np.mean(returns) / np.std(returns)

env.add_metric('Sharpe', sharpe_ratio)
```

**Sources**: [src/gym_trading_env/environments.py:26-308](), [docs/source/documentation.rst:1-8]()

---

# Page: TradingEnv API

# TradingEnv API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/documentation.rst](docs/source/documentation.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



This page provides the complete API reference for the `TradingEnv` class, the core single-dataset trading environment. For conceptual understanding of TradingEnv, see [TradingEnv](#3.1). For multi-dataset training, see [MultiDatasetTradingEnv API](#9.2). For practical configuration guidance, see [Environment Configuration](#5.1).

## Overview

The `TradingEnv` class is a Gymnasium-compliant reinforcement learning environment for algorithmic trading. It implements the standard `gym.Env` interface with discrete action spaces (position selection) and continuous observation spaces (market features).

**Key Characteristics:**
- Inherits from `gymnasium.Env`
- Position-based action space (discrete)
- Feature-based observation space (continuous, optionally windowed)
- Supports complex trading operations (short selling, margin, limit orders)
- Tracks complete episode history via `History` object
- Customizable reward functions and metrics

**Location:** [src/gym_trading_env/environments.py:26-308]()

Sources: [src/gym_trading_env/environments.py:26-77]()

## Class Hierarchy

```mermaid
classDiagram
    class gym_Env {
        <<abstract>>
        +action_space
        +observation_space
        +reset()
        +step()
        +render()
    }
    
    class TradingEnv {
        +df: DataFrame
        +positions: list
        +historical_info: History
        -_portfolio: TargetPortfolio
        -_idx: int
        -_step: int
        +__init__(df, positions, ...)
        +reset(seed, options) tuple
        +step(position_index) tuple
        +add_metric(name, function)
        +add_limit_order(position, limit, persistent)
        +save_for_render(dir)
        +get_metrics() dict
        -_set_df(df)
        -_get_obs() ndarray
        -_take_action(position)
        -_take_action_order_limit()
    }
    
    class MultiDatasetTradingEnv {
        +dataset_dir: str
        +preprocess: function
        +next_dataset() DataFrame
    }
    
    class History {
        +set()
        +add()
        +__getitem__()
    }
    
    class TargetPortfolio {
        +position: float
        +value: float
        +trade_to_position()
        +valorisation()
        +update_interest()
    }
    
    gym_Env <|-- TradingEnv
    TradingEnv <|-- MultiDatasetTradingEnv
    TradingEnv --> History : uses
    TradingEnv --> TargetPortfolio : manages
```

Sources: [src/gym_trading_env/environments.py:26-308](), [src/gym_trading_env/utils/history.py](), [src/gym_trading_env/utils/portfolio.py]()

## Constructor

### Signature

```python
TradingEnv(
    df: pd.DataFrame,
    positions: list = [0, 1],
    dynamic_feature_functions: list = [dynamic_feature_last_position_taken, dynamic_feature_real_position],
    reward_function: callable = basic_reward_function,
    windows: int | None = None,
    trading_fees: float = 0,
    borrow_interest_rate: float = 0,
    portfolio_initial_value: float | int = 1000,
    initial_position: float | int | str = 'random',
    max_episode_duration: int | str = 'max',
    verbose: int = 1,
    name: str = "Stock",
    render_mode: str = "logs"
)
```

Sources: [src/gym_trading_env/environments.py:79-93]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `df` | `pd.DataFrame` | **Required** | Market DataFrame with OHLC data. Must have `DatetimeIndex`. Columns containing "feature" are used as observations. Must include: `open`, `high`, `low`, `close`. |
| `positions` | `list[int\|float]` | `[0, 1]` | Allowed position values. `0` = no position (all cash), `1` = fully invested, `<0` = short, `>1` = leveraged long. |
| `dynamic_feature_functions` | `list[callable]` | `[dynamic_feature_last_position_taken, dynamic_feature_real_position]` | Functions that compute dynamic features at each step. Each function receives `History` object and returns a float. |
| `reward_function` | `callable` | `basic_reward_function` | Function computing step reward. Signature: `(History) -> float`. Default returns log return of portfolio value. |
| `windows` | `int \| None` | `None` | If set to `N`, observations return last `N` timesteps. Useful for RNNs. Changes observation shape from `[features]` to `[N, features]`. |
| `trading_fees` | `float` | `0` | Transaction fees as decimal (e.g., `0.01` = 1% per trade). Applied on both buy and sell. |
| `borrow_interest_rate` | `float` | `0` | Interest rate per step for borrowed capital (when `position < 0` or `position > 1`). E.g., `0.0001` = 0.01% per step. |
| `portfolio_initial_value` | `float \| int` | `1000` | Starting portfolio valuation in currency units. |
| `initial_position` | `float \| int \| str` | `'random'` | Starting position. Must be in `positions` list or `'random'`. |
| `max_episode_duration` | `int \| str` | `'max'` | Episode length in steps. `'max'` uses entire dataset. Integer value enables random episode starts. |
| `verbose` | `int` | `1` | Logging level. `0` = silent, `1` = episode results, `>1` = additional debug info. |
| `name` | `str` | `"Stock"` | Environment name for logging and rendering (e.g., `"BTC/USDT"`). |
| `render_mode` | `str` | `"logs"` | Render mode. Must be in `metadata["render_modes"]`. |

Sources: [src/gym_trading_env/environments.py:37-77](), [src/gym_trading_env/environments.py:79-93]()

### Initialization Behavior

```mermaid
flowchart TD
    START["__init__ called"] --> VALIDATE["Validate initial_position in positions"]
    VALIDATE --> SET_DF["_set_df(df)"]
    SET_DF --> PARSE_COLS["Parse feature columns<br/>(contain 'feature')"]
    PARSE_COLS --> ADD_DYN["Add dynamic_feature__ columns"]
    ADD_DYN --> CREATE_ARRAYS["Create numpy arrays:<br/>_obs_array, _info_array, _price_array"]
    CREATE_ARRAYS --> SET_SPACES["Set action_space: Discrete(len(positions))<br/>Set observation_space: Box shape"]
    SET_SPACES --> CHECK_WINDOWS{"windows != None?"}
    CHECK_WINDOWS -->|Yes| WINDOW_SPACE["observation_space shape:<br/>[windows, features]"]
    CHECK_WINDOWS -->|No| FLAT_SPACE["observation_space shape:<br/>[features]"]
    WINDOW_SPACE --> INIT_METRICS
    FLAT_SPACE --> INIT_METRICS["Initialize log_metrics = []"]
    INIT_METRICS --> END["Ready for reset()"]
```

Sources: [src/gym_trading_env/environments.py:128-143](), [src/gym_trading_env/environments.py:112-123]()

## Core Attributes

### Public Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `action_space` | `spaces.Discrete` | Discrete action space with size `len(positions)`. Each action index maps to a position. |
| `observation_space` | `spaces.Box` | Continuous observation space. Shape `[features]` or `[windows, features]` if windowing enabled. |
| `metadata` | `dict` | Gymnasium metadata. Contains `{"render_modes": ["logs"]}`. |
| `historical_info` | `History` | Episode history object. Stores complete state trajectory. See [History Object](#8.4). |
| `df` | `pd.DataFrame` | Market data DataFrame with features and OHLC data. |
| `positions` | `list` | Allowed position values configured at initialization. |
| `log_metrics` | `list[dict]` | Custom metrics to calculate at episode end. See [add_metric()](#add_metric). |

### Private Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `_idx` | `int` | Current index in the DataFrame (timestep pointer). |
| `_step` | `int` | Current step number in episode (starts at 0). |
| `_position` | `float` | Current target position held by the portfolio. |
| `_portfolio` | `TargetPortfolio` | Portfolio management object handling valuations and trades. |
| `_limit_orders` | `dict` | Active limit orders: `{position: {"limit": float, "persistent": bool}}`. |
| `_obs_array` | `np.ndarray` | Cached observation array for efficient access. |
| `_info_array` | `np.ndarray` | Cached info array (non-feature columns). |
| `_price_array` | `np.ndarray` | Cached close prices for efficient access. |
| `_features_columns` | `list[str]` | Column names used as features (includes dynamic features). |
| `_info_columns` | `list[str]` | Column names not used as features (OHLC, volume, etc.). |
| `_nb_features` | `int` | Total number of features (static + dynamic). |
| `_nb_static_features` | `int` | Number of static features from DataFrame. |

Sources: [src/gym_trading_env/environments.py:94-125](), [src/gym_trading_env/environments.py:128-143](), [src/gym_trading_env/environments.py:163-199]()

## Methods

### reset()

Resets the environment to start a new episode.

**Signature:**
```python
def reset(
    self,
    seed: int | None = None,
    options: dict | None = None,
    **kwargs
) -> tuple[np.ndarray, dict]
```

**Parameters:**
- `seed` (int | None): Random seed for reproducibility. Passed to parent `gym.Env.reset()`.
- `options` (dict | None): Additional options (unused in base implementation).
- `**kwargs`: Additional keyword arguments.

**Returns:**
- `tuple[np.ndarray, dict]`: 
  - `observation` (np.ndarray): Initial observation vector (or window if `windows` set).
  - `info` (dict): Initial info dictionary from `historical_info[0]`.

**Behavior:**

```mermaid
flowchart TD
    START["reset() called"] --> PARENT["super().reset(seed, options)"]
    PARENT --> INIT_STATE["_step = 0<br/>_limit_orders = {}"]
    INIT_STATE --> SET_POS{"initial_position == 'random'?"}
    SET_POS -->|Yes| RANDOM_POS["_position = random.choice(positions)"]
    SET_POS -->|No| FIXED_POS["_position = initial_position"]
    RANDOM_POS --> SET_IDX
    FIXED_POS --> SET_IDX["_idx = 0 (or windows-1)"]
    SET_IDX --> CHECK_MAX{"max_episode_duration != 'max'?"}
    CHECK_MAX -->|Yes| RANDOM_START["_idx = random.randint(low, high)<br/>(random episode start)"]
    CHECK_MAX -->|No| FULL_START["_idx at beginning"]
    RANDOM_START --> CREATE_PORT
    FULL_START --> CREATE_PORT["Create TargetPortfolio<br/>(position, value, price)"]
    CREATE_PORT --> INIT_HIST["Initialize History object<br/>Set initial state"]
    INIT_HIST --> GET_OBS["observation = _get_obs()"]
    GET_OBS --> RETURN["return observation, info"]
```

**Details:**
- Sets internal counters: `_step = 0`, `_idx` to starting position
- Clears limit orders
- Randomly selects position if `initial_position == 'random'`
- If `max_episode_duration` is integer, randomly selects episode start point
- Creates fresh `TargetPortfolio` with initial position and value
- Initializes `History` object with first state
- Returns initial observation and info dictionary

Sources: [src/gym_trading_env/environments.py:163-199]()

---

### step()

Executes one timestep in the environment.

**Signature:**
```python
def step(
    self,
    position_index: int | None = None
) -> tuple[np.ndarray, float, bool, bool, dict]
```

**Parameters:**
- `position_index` (int | None): Index into `positions` list. If `None`, no position change attempted. Maps to `self.positions[position_index]`.

**Returns:**
- `tuple[np.ndarray, float, bool, bool, dict]`:
  - `observation` (np.ndarray): Next observation vector.
  - `reward` (float): Reward for this step (from `reward_function`).
  - `terminated` (bool): `True` if portfolio value <= 0 (bankruptcy).
  - `truncated` (bool): `True` if episode length limit reached.
  - `info` (dict): Info dictionary with complete state from `historical_info[-1]`.

**Step Execution Flow:**

```mermaid
flowchart TD
    START["step(position_index)"] --> ACTION{"position_index != None?"}
    ACTION -->|Yes| TAKE_ACTION["_take_action(positions[position_index])<br/>(may execute trade)"]
    ACTION -->|No| INCREMENT
    TAKE_ACTION --> INCREMENT["_idx += 1<br/>_step += 1"]
    INCREMENT --> LIMIT_ORDERS["_take_action_order_limit()<br/>(check limit orders)"]
    LIMIT_ORDERS --> UPDATE_PORT["_portfolio.update_interest()<br/>(apply borrow costs)"]
    UPDATE_PORT --> VALORIZE["portfolio_value = _portfolio.valorisation(price)"]
    VALORIZE --> CHECK_TERM{"portfolio_value <= 0?"}
    CHECK_TERM -->|Yes| TERMINATED["terminated = True"]
    CHECK_TERM -->|No| CHECK_TRUNC
    TERMINATED --> ADD_HIST
    CHECK_TRUNC{"_idx >= len(df)-1 OR<br/>_step >= max_episode_duration-1?"}
    CHECK_TRUNC -->|Yes| TRUNCATED["truncated = True"]
    CHECK_TRUNC -->|No| ADD_HIST
    TRUNCATED --> ADD_HIST["historical_info.add()<br/>(store state)"]
    ADD_HIST --> CALC_REWARD{"terminated?"}
    CALC_REWARD -->|No| REWARD["reward = reward_function(historical_info)<br/>Store in history"]
    CALC_REWARD -->|Yes| ZERO_REWARD["reward = 0<br/>(no reward on terminal state)"]
    REWARD --> CHECK_DONE
    ZERO_REWARD --> CHECK_DONE{"done OR truncated?"}
    CHECK_DONE -->|Yes| METRICS["calculate_metrics()<br/>log()"]
    CHECK_DONE -->|No| RETURN
    METRICS --> RETURN["return obs, reward, done, truncated, info"]
```

**Termination Conditions:**
- **Terminated**: Portfolio value drops to 0 or below (bankruptcy)
- **Truncated**: Reached end of DataFrame (`_idx >= len(df) - 1`) or max episode duration

**Side Effects:**
- Updates portfolio position if action differs from current position
- Processes limit orders if price crosses limit
- Applies borrow interest charges
- Updates `historical_info` with new state
- Calculates and logs metrics on episode end

Sources: [src/gym_trading_env/environments.py:233-272]()

---

### add_metric()

Registers a custom metric to be calculated and logged at episode end.

**Signature:**
```python
def add_metric(
    self,
    name: str,
    function: callable
)
```

**Parameters:**
- `name` (str): Display name for the metric.
- `function` (callable): Function with signature `(History) -> Any`. Receives `historical_info` object and returns metric value.

**Example Usage:**
```python
def max_drawdown(history):
    portfolio_values = history["portfolio_valuation"]
    cummax = np.maximum.accumulate(portfolio_values)
    drawdown = (portfolio_values - cummax) / cummax
    return f"{drawdown.min()*100:.2f}%"

env.add_metric("Max Drawdown", max_drawdown)
```

**Details:**
- Metrics are stored in `self.log_metrics` list
- Computed via `calculate_metrics()` at episode end
- Accessible via `get_metrics()` after episode completion
- See [Custom Metrics](#8.2) for detailed guide

Sources: [src/gym_trading_env/environments.py:274-278]()

---

### add_limit_order()

Places a limit order to automatically execute a position change when price crosses a threshold.

**Signature:**
```python
def add_limit_order(
    self,
    position: float,
    limit: float,
    persistent: bool = False
)
```

**Parameters:**
- `position` (float): Target position to take when limit is reached. Must be in `self.positions`.
- `limit` (float): Price threshold. Order executes if `low <= limit <= high` for the step's candlestick.
- `persistent` (bool): If `True`, order persists after execution. If `False`, removed after single execution.

**Execution Logic:**
- Checked at start of each `step()` via `_take_action_order_limit()`
- Executes if current position differs from order position AND limit price is within step's `[low, high]` range
- Trade executes at exact limit price (not market price)
- Multiple limit orders can be active simultaneously

**Example:**
```python
env.reset()
current_price = env._get_price()
env.add_limit_order(position=0, limit=current_price * 0.95)  # Stop loss
env.add_limit_order(position=1, limit=current_price * 1.05, persistent=True)  # Take profit
```

Sources: [src/gym_trading_env/environments.py:227-231](), [src/gym_trading_env/environments.py:217-223]()

---

### save_for_render()

Saves episode history to disk for later visualization with the Renderer.

**Signature:**
```python
def save_for_render(
    self,
    dir: str = "render_logs"
)
```

**Parameters:**
- `dir` (str): Directory path to save render logs. Created if doesn't exist.

**Output:**
- Creates `.pkl` file: `{dir}/{name}_{timestamp}.pkl`
- Filename format: `BTC-USDT_2024-01-15_14-30-45.pkl`

**Saved Data:**
- Merges `df` (OHLC data) with `historical_info` (episode history)
- Includes: positions, portfolio values, rewards, all metrics
- Indexed by datetime for rendering

**Requirements:**
- DataFrame must contain: `open`, `high`, `low`, `close` columns
- Raises `AssertionError` if OHLC columns missing

**Usage:**
```python
env = gym.make("TradingEnv", df=df, name="BTC-USDT")
# ... run episode ...
env.save_for_render(dir="my_logs")
```

See [Renderer System](#7.1) for visualization details.

Sources: [src/gym_trading_env/environments.py:296-307]()

---

### get_metrics()

Returns dictionary of calculated metrics from the last completed episode.

**Signature:**
```python
def get_metrics(self) -> dict
```

**Returns:**
- `dict`: Metrics dictionary with string keys and formatted values.

**Default Metrics:**
- `"Market Return"`: Percentage return of buy-and-hold strategy
- `"Portfolio Return"`: Percentage return of agent's portfolio

**Example Output:**
```python
{
    "Market Return": " 15.23%",
    "Portfolio Return": " 42.17%",
    "Max Drawdown": "-8.45%"  # if custom metric added
}
```

**Availability:**
- Only valid after episode completes (terminated or truncated)
- Updated by `calculate_metrics()` called from `step()`

Sources: [src/gym_trading_env/environments.py:287-288]()

---

### render()

Placeholder method for Gymnasium compatibility.

**Signature:**
```python
def render(self)
```

**Behavior:**
- Does nothing (pass statement)
- Rendering is decoupled and handled by separate `Renderer` class
- Use `save_for_render()` and `Renderer` for visualization

Sources: [src/gym_trading_env/environments.py:201-202]()

## Private/Internal Methods

These methods are not intended for direct external use but are important for understanding internal behavior.

### _set_df()

Processes and stores the market DataFrame.

**Key Operations:**
- Identifies feature columns (contain "feature" in name)
- Separates info columns (OHLC, volume, etc.)
- Adds placeholder columns for dynamic features
- Creates cached numpy arrays for performance

Sources: [src/gym_trading_env/environments.py:128-143]()

---

### _get_obs()

Computes current observation vector.

**Process:**
1. Evaluates all dynamic feature functions
2. Updates dynamic feature values in `_obs_array`
3. Returns observation (single timestep or window)

Sources: [src/gym_trading_env/environments.py:152-160]()

---

### _take_action()

Executes a position change if necessary.

**Parameters:**
- `position` (float): Target position

**Behavior:**
- Only trades if position differs from current
- Calls `_portfolio.trade_to_position()`
- Applies trading fees

Sources: [src/gym_trading_env/environments.py:213-215]()

---

### _take_action_order_limit()

Checks and executes limit orders.

**Process:**
- Iterates through active limit orders
- Checks if current step's `[low, high]` contains limit price
- Executes trade at limit price if conditions met
- Removes non-persistent orders after execution

Sources: [src/gym_trading_env/environments.py:217-223]()

---

### _get_price() / _get_ticker()

Efficient accessors for price data.

**_get_price(delta=0)**: Returns close price at `_idx + delta`  
**_get_ticker(delta=0)**: Returns full row at `_idx + delta`

Sources: [src/gym_trading_env/environments.py:147-150]()

## Data Flow

```mermaid
flowchart LR
    subgraph "Input Data"
        DF["DataFrame<br/>(OHLC + features)"]
    end
    
    subgraph "Initialization"
        SET_DF["_set_df()"]
        PARSE["Parse columns:<br/>features vs info"]
        ARRAYS["Create numpy arrays:<br/>_obs_array<br/>_price_array<br/>_info_array"]
    end
    
    subgraph "Episode Loop"
        RESET["reset()<br/>Initialize state"]
        STEP["step(action)"]
        GET_OBS["_get_obs()<br/>Compute observation"]
        TAKE_ACTION["_take_action()<br/>Execute trades"]
        UPDATE_PORT["Portfolio update<br/>Interest, valuation"]
        REWARD["reward_function()<br/>Compute reward"]
        HISTORY["historical_info<br/>Store state"]
    end
    
    subgraph "Output"
        OBS["observation"]
        REW["reward"]
        INFO["info dict"]
        LOGS["Render logs<br/>(.pkl files)"]
    end
    
    DF --> SET_DF
    SET_DF --> PARSE
    PARSE --> ARRAYS
    
    ARRAYS --> RESET
    RESET --> GET_OBS
    RESET --> OBS
    
    STEP --> TAKE_ACTION
    STEP --> UPDATE_PORT
    STEP --> GET_OBS
    STEP --> REWARD
    STEP --> HISTORY
    
    GET_OBS --> OBS
    REWARD --> REW
    HISTORY --> INFO
    HISTORY --> LOGS
    
    UPDATE_PORT --> HISTORY
```

Sources: [src/gym_trading_env/environments.py:26-308]()

## Default Functions

### basic_reward_function()

Default reward function computing log return of portfolio value.

**Signature:**
```python
def basic_reward_function(history: History) -> float
```

**Formula:**
```python
return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

**Characteristics:**
- Returns log return between last two steps
- Symmetric for gains and losses
- Penalizes large drawdowns more than small ones
- Rewards portfolio growth

Sources: [src/gym_trading_env/environments.py:17-18]()

---

### dynamic_feature_last_position_taken()

Dynamic feature returning the last position taken by the agent.

**Signature:**
```python
def dynamic_feature_last_position_taken(history: History) -> float
```

**Returns:** `history['position', -1]`

Sources: [src/gym_trading_env/environments.py:20-21]()

---

### dynamic_feature_real_position()

Dynamic feature returning the actual portfolio position (varies with price).

**Signature:**
```python
def dynamic_feature_real_position(history: History) -> float
```

**Returns:** `history['real_position', -1]`

**Note:** Real position differs from target position due to price movements affecting asset-to-cash ratio.

Sources: [src/gym_trading_env/environments.py:23-24]()

## Practical Usage Pattern

```mermaid
sequenceDiagram
    participant User
    participant TradingEnv
    participant History
    participant Portfolio
    
    User->>TradingEnv: __init__(df, positions, ...)
    TradingEnv->>TradingEnv: _set_df(df)
    TradingEnv->>TradingEnv: Create action/observation spaces
    
    User->>TradingEnv: add_metric(name, function)
    TradingEnv->>TradingEnv: Append to log_metrics
    
    User->>TradingEnv: reset()
    TradingEnv->>Portfolio: Create TargetPortfolio
    TradingEnv->>History: Initialize with initial state
    TradingEnv-->>User: observation, info
    
    loop Episode Steps
        User->>TradingEnv: step(action)
        TradingEnv->>TradingEnv: _take_action(position)
        TradingEnv->>Portfolio: trade_to_position()
        TradingEnv->>Portfolio: update_interest()
        TradingEnv->>Portfolio: valorisation()
        TradingEnv->>History: add(state)
        TradingEnv->>TradingEnv: reward_function(history)
        TradingEnv-->>User: obs, reward, done, truncated, info
    end
    
    TradingEnv->>TradingEnv: calculate_metrics()
    TradingEnv->>TradingEnv: log()
    
    User->>TradingEnv: save_for_render()
    TradingEnv->>TradingEnv: Save history to .pkl file
```

Sources: [src/gym_trading_env/environments.py:26-308]()

## Integration with Gymnasium

The `TradingEnv` fully implements the Gymnasium API contract:

| Gymnasium Requirement | Implementation |
|-----------------------|----------------|
| `action_space` attribute | `spaces.Discrete(len(positions))` |
| `observation_space` attribute | `spaces.Box(-np.inf, np.inf, shape=[features])` |
| `reset(seed, options)` method | Returns `(observation, info)` tuple |
| `step(action)` method | Returns `(obs, reward, terminated, truncated, info)` |
| `render()` method | Implemented (no-op) |
| `metadata` attribute | `{'render_modes': ['logs']}` |

**Compatibility:**
- Works with any Gymnasium-compatible RL library (Stable-Baselines3, RLlib, etc.)
- Supports vectorized environments via `gym.vector.SyncVectorEnv`
- Compatible with Gymnasium wrappers

Sources: [src/gym_trading_env/environments.py:26-27](), [src/gym_trading_env/environments.py:78](), [src/gym_trading_env/environments.py:112-123]()

## Related Classes

For complete API references of related components:

- **MultiDatasetTradingEnv**: [MultiDatasetTradingEnv API](#9.2)
- **History**: [Utility Classes - History](#9.5)
- **Portfolio / TargetPortfolio**: [Utility Classes - Portfolio](#9.5)
- **Renderer**: [Renderer API](#9.4)

Sources: [src/gym_trading_env/environments.py:26-401]()

---

# Page: MultiDatasetTradingEnv API

# MultiDatasetTradingEnv API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/documentation.rst](docs/source/documentation.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page provides the complete API reference for the `MultiDatasetTradingEnv` class. This class extends `TradingEnv` to support training RL agents across multiple datasets by automatically rotating between them at episode boundaries. This functionality helps prevent overfitting by providing diversity in training data.

For conceptual information about multi-dataset training, see [Multi-Dataset Training](#6.1). For the base environment API, see [TradingEnv API](#9.1). For practical examples, see [Multi-Environment Example](#10.2).

Sources: [src/gym_trading_env/environments.py:309-401]()

---

## Class Definition

### Inheritance Hierarchy

```mermaid
classDiagram
    class gym_Env {
        <<gymnasium>>
        +reset()
        +step()
        +render()
    }
    
    class TradingEnv {
        +__init__(df, positions, ...)
        +reset(seed, options)
        +step(position_index)
        +_set_df(df)
        -df: DataFrame
        -_idx: int
        -_step: int
    }
    
    class MultiDatasetTradingEnv {
        +__init__(dataset_dir, preprocess, ...)
        +next_dataset() DataFrame
        +reset(seed, options)
        +dataset_dir: str
        +dataset_pathes: list
        +dataset_nb_uses: ndarray
        +preprocess: function
        +episodes_between_dataset_switch: int
        -_episodes_on_this_dataset: int
    }
    
    gym_Env <|-- TradingEnv
    TradingEnv <|-- MultiDatasetTradingEnv
```

**Class Signature**: `MultiDatasetTradingEnv(TradingEnv)`

The class inherits all functionality from `TradingEnv` and adds dataset management capabilities. It overrides `reset()` to implement dataset switching and introduces `next_dataset()` for dataset selection logic.

Sources: [src/gym_trading_env/environments.py:309]()

---

## Constructor

### Method Signature

```python
MultiDatasetTradingEnv(
    dataset_dir,
    *args,
    preprocess=lambda df: df,
    episodes_between_dataset_switch=1,
    **kwargs
)
```

Sources: [src/gym_trading_env/environments.py:365-378]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_dir` | `str` | Required | Glob pattern matching dataset files (e.g., `'data/*.pkl'`). See Python's [glob documentation](https://docs.python.org/3.6/library/glob.html) for pattern syntax. All matched files must be pickle files containing DataFrames. |
| `preprocess` | `function` | `lambda df: df` | Function that takes a `pandas.DataFrame` and returns a preprocessed `pandas.DataFrame`. Applied to each dataset before use. Must ensure output matches TradingEnv requirements (contains 'open', 'high', 'low', 'close', and feature columns). |
| `episodes_between_dataset_switch` | `int` | `1` | Number of episodes to run on a dataset before switching to the next one. Higher values reduce dataset loading overhead when using short episodes. |
| `*args` | various | - | Positional arguments passed to parent `TradingEnv` constructor. |
| `**kwargs` | various | - | Keyword arguments passed to parent `TradingEnv` constructor. See [TradingEnv API](#9.1) for available parameters: `positions`, `dynamic_feature_functions`, `reward_function`, `windows`, `trading_fees`, `borrow_interest_rate`, `portfolio_initial_value`, `initial_position`, `max_episode_duration`, `verbose`, `name`, `render_mode`. |

Sources: [src/gym_trading_env/environments.py:365-374]()

### Constructor Behavior

```mermaid
flowchart TD
    START["__init__() called"] --> STORE["Store dataset_dir, preprocess,<br/>episodes_between_dataset_switch"]
    STORE --> GLOB["Execute glob.glob(dataset_dir)<br/>to find dataset files"]
    GLOB --> CHECK{Found files?}
    CHECK -->|No| ERROR["Raise FileNotFoundError"]
    CHECK -->|Yes| INIT_ARRAY["Initialize dataset_nb_uses<br/>as zeros array"]
    INIT_ARRAY --> LOAD["Call next_dataset()<br/>to load first dataset"]
    LOAD --> PARENT["Call TradingEnv.__init__()<br/>with loaded DataFrame"]
    PARENT --> END["MultiDatasetTradingEnv ready"]
    
    ERROR --> FAIL["Exception raised"]
```

**Initialization Steps**:

1. **Parameter Storage**: Stores `dataset_dir`, `preprocess`, and `episodes_between_dataset_switch` as instance attributes [src/gym_trading_env/environments.py:372-374]()
2. **File Discovery**: Uses `glob.glob()` to find all files matching the `dataset_dir` pattern [src/gym_trading_env/environments.py:375]()
3. **Validation**: Raises `FileNotFoundError` if no files are found [src/gym_trading_env/environments.py:376]()
4. **Usage Tracking**: Initializes `dataset_nb_uses` as a zero array with length equal to number of datasets [src/gym_trading_env/environments.py:377]()
5. **Initial Dataset**: Calls `next_dataset()` to select and load the first dataset [src/gym_trading_env/environments.py:378]()
6. **Parent Initialization**: Calls `TradingEnv.__init__()` with the loaded DataFrame and all other arguments [src/gym_trading_env/environments.py:378]()

Sources: [src/gym_trading_env/environments.py:365-378]()

---

## Methods

### next_dataset()

```python
def next_dataset(self) -> pandas.DataFrame
```

Selects the next dataset to use based on usage frequency and returns the preprocessed DataFrame.

**Selection Algorithm**:
1. Resets episode counter for the new dataset
2. Finds all datasets with minimum usage count (least explored)
3. Randomly selects one from the least-used datasets
4. Increments usage counter for selected dataset
5. Updates `self.name` to the dataset filename
6. Loads dataset with `pd.read_pickle()`
7. Applies `preprocess` function
8. Returns preprocessed DataFrame

**Returns**: `pandas.DataFrame` - Preprocessed dataset ready for use in the environment.

**Side Effects**:
- Increments `dataset_nb_uses[dataset_idx]`
- Sets `self._episodes_on_this_dataset = 0`
- Updates `self.name` to dataset filename

```mermaid
flowchart TD
    START["next_dataset() called"] --> RESET["_episodes_on_this_dataset = 0"]
    RESET --> FIND["Find indices where<br/>dataset_nb_uses == min"]
    FIND --> RANDOM["Randomly select one<br/>from least-used datasets"]
    RANDOM --> GET_PATH["Get dataset_pathes[idx]"]
    GET_PATH --> INCREMENT["Increment dataset_nb_uses[idx]"]
    INCREMENT --> UPDATE_NAME["self.name = Path(path).name"]
    UPDATE_NAME --> LOAD["df = pd.read_pickle(path)"]
    LOAD --> PREPROCESS["df = self.preprocess(df)"]
    PREPROCESS --> RETURN["Return preprocessed df"]
```

Sources: [src/gym_trading_env/environments.py:380-391]()

### reset()

```python
def reset(self, seed=None, options=None, **kwargs) -> tuple
```

Overrides parent `reset()` to implement dataset switching logic. Switches to a new dataset when the episode count threshold is reached.

**Parameters**:
- `seed` (`int`, optional): Random seed for reproducibility
- `options` (`dict`, optional): Additional reset options
- `**kwargs`: Additional keyword arguments passed to parent `reset()`

**Returns**: `tuple` - `(observation, info)` where:
- `observation` (`numpy.ndarray`): Initial observation from the new episode
- `info` (`dict`): Historical info dictionary for the initial step

**Dataset Switching Logic**:

```mermaid
flowchart TD
    START["reset() called"] --> INCREMENT["_episodes_on_this_dataset += 1"]
    INCREMENT --> CHECK{_episodes_on_this_dataset %<br/>episodes_between_dataset_switch<br/>== 0?}
    CHECK -->|Yes| SWITCH["Load new dataset:<br/>_set_df(next_dataset())"]
    CHECK -->|No| SKIP["Use current dataset"]
    SWITCH --> VERBOSE{verbose > 1?}
    SKIP --> VERBOSE
    VERBOSE -->|Yes| PRINT["Print selected dataset name"]
    VERBOSE -->|No| PARENT
    PRINT --> PARENT["Call TradingEnv.reset()"]
    PARENT --> RETURN["Return (obs, info)"]
```

**Behavior**:
1. Increments `_episodes_on_this_dataset` counter [src/gym_trading_env/environments.py:394]()
2. Checks if counter is divisible by `episodes_between_dataset_switch` [src/gym_trading_env/environments.py:395]()
3. If true, calls `next_dataset()` and `_set_df()` to switch datasets [src/gym_trading_env/environments.py:396-398]()
4. If `verbose > 1`, prints the selected dataset name [src/gym_trading_env/environments.py:399]()
5. Calls parent `TradingEnv.reset()` with all arguments [src/gym_trading_env/environments.py:400]()

Sources: [src/gym_trading_env/environments.py:393-400]()

---

## Instance Attributes

### Public Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `dataset_dir` | `str` | Glob pattern used to find dataset files. Set during initialization. |
| `preprocess` | `function` | Preprocessing function applied to each dataset. Signature: `DataFrame -> DataFrame`. |
| `episodes_between_dataset_switch` | `int` | Number of episodes before switching to a different dataset. |
| `dataset_pathes` | `list[str]` | List of all dataset file paths found by `glob.glob()`. |
| `dataset_nb_uses` | `numpy.ndarray` | Array tracking usage count for each dataset. Shape: `(n_datasets,)`. Used for balanced dataset selection. |
| `name` | `str` | Current dataset filename (inherited from `TradingEnv`, updated by `next_dataset()`). |

### Private Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `_episodes_on_this_dataset` | `int` | Counter for episodes run on current dataset. Reset to 0 when switching datasets. |

**Note**: All attributes inherited from `TradingEnv` are also available. See [TradingEnv API](#9.1) for the complete list.

Sources: [src/gym_trading_env/environments.py:372-377](), [src/gym_trading_env/environments.py:381](), [src/gym_trading_env/environments.py:390](), [src/gym_trading_env/environments.py:394]()

---

## Inherited Methods

`MultiDatasetTradingEnv` inherits all methods from `TradingEnv` without modification, except for `reset()` which is overridden. The following methods are available:

| Method | Description | Reference |
|--------|-------------|-----------|
| `step(position_index)` | Execute one environment step | [TradingEnv API](#9.1) |
| `render()` | Render the environment (no-op by default) | [TradingEnv API](#9.1) |
| `add_limit_order(position, limit, persistent)` | Add a limit order | [TradingEnv API](#9.1) |
| `add_metric(name, function)` | Add a custom metric | [TradingEnv API](#9.1) |
| `calculate_metrics()` | Calculate performance metrics | [TradingEnv API](#9.1) |
| `get_metrics()` | Retrieve calculated metrics | [TradingEnv API](#9.1) |
| `log()` | Print episode results | [TradingEnv API](#9.1) |
| `save_for_render(dir)` | Save episode logs for visualization | [TradingEnv API](#9.1) |
| `_set_df(df)` | Internal: Update environment DataFrame | [TradingEnv API](#9.1) |
| `_get_obs()` | Internal: Get current observation | [TradingEnv API](#9.1) |
| `_trade(position, price)` | Internal: Execute trade | [TradingEnv API](#9.1) |

Sources: [src/gym_trading_env/environments.py:309]()

---

## Gymnasium API Compliance

### Action Space

Inherited from `TradingEnv`: `spaces.Discrete(len(positions))`

The action space is discrete with size equal to the number of allowed positions. Actions are position indices, not positions directly.

### Observation Space

Inherited from `TradingEnv`:
- Without windows: `spaces.Box(-np.inf, np.inf, shape=[n_features])`
- With windows: `spaces.Box(-np.inf, np.inf, shape=[windows, n_features])`

Where `n_features` includes static features (columns with 'feature' in name) plus dynamic features.

Sources: [src/gym_trading_env/environments.py:112-123]()

---

## Dataset Management System

### Dataset Selection Flow

```mermaid
sequenceDiagram
    participant Agent
    participant MultiDatasetTradingEnv
    participant TradingEnv
    participant FileSystem
    
    Agent->>MultiDatasetTradingEnv: reset()
    MultiDatasetTradingEnv->>MultiDatasetTradingEnv: _episodes_on_this_dataset += 1
    
    alt Episode threshold reached
        MultiDatasetTradingEnv->>MultiDatasetTradingEnv: next_dataset()
        MultiDatasetTradingEnv->>MultiDatasetTradingEnv: Find least-used dataset
        MultiDatasetTradingEnv->>FileSystem: pd.read_pickle(dataset_path)
        FileSystem-->>MultiDatasetTradingEnv: Raw DataFrame
        MultiDatasetTradingEnv->>MultiDatasetTradingEnv: preprocess(df)
        MultiDatasetTradingEnv->>TradingEnv: _set_df(preprocessed_df)
    end
    
    MultiDatasetTradingEnv->>TradingEnv: reset(seed, options)
    TradingEnv-->>MultiDatasetTradingEnv: (obs, info)
    MultiDatasetTradingEnv-->>Agent: (obs, info)
```

### Usage Balancing Algorithm

The environment ensures balanced dataset usage through the `dataset_nb_uses` tracking array:

1. **Initialization**: All datasets start with usage count 0
2. **Selection**: Only datasets with minimum usage count are candidates
3. **Random Choice**: One candidate is randomly selected
4. **Update**: Selected dataset's usage count increments
5. **Repeat**: Over time, all datasets receive approximately equal usage

**Example**: With 3 datasets and usage counts `[2, 2, 3]`:
- Candidates: datasets 0 and 1 (both have minimum count 2)
- Random selection chooses one
- After selection: counts become `[3, 2, 3]` or `[2, 3, 3]`

Sources: [src/gym_trading_env/environments.py:377](), [src/gym_trading_env/environments.py:380-388]()

---

## Usage Examples

### Basic Multi-Dataset Environment

```python
import gymnasium as gym
import gym_trading_env

env = gym.make(
    'MultiDatasetTradingEnv',
    dataset_dir='data/*.pkl',
    episodes_between_dataset_switch=1,
    positions=[0, 1],
    trading_fees=0.01,
    borrow_interest_rate=0.0003
)
```

Sources: [src/gym_trading_env/environments.py:316-325]()

### With Preprocessing Function

```python
import pandas as pd
import numpy as np
import gymnasium as gym

def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    """Add technical features to DataFrame"""
    df["feature_close"] = df["close"].pct_change()
    df["feature_open"] = df["open"] / df["close"]
    df["feature_high"] = df["high"] / df["close"]
    df["feature_low"] = df["low"] / df["close"]
    df["feature_volume"] = df["volume"] / df["volume"].rolling(7*24).max()
    df.dropna(inplace=True)
    return df

env = gym.make(
    'MultiDatasetTradingEnv',
    dataset_dir='examples/data/*.pkl',
    preprocess=preprocess,
    episodes_between_dataset_switch=5
)
```

Sources: [src/gym_trading_env/environments.py:332-358]()

### Training Loop with Dataset Switching

```python
import gymnasium as gym

env = gym.make('MultiDatasetTradingEnv', dataset_dir='data/*.pkl')

for episode in range(100):
    obs, info = env.reset()
    done = False
    truncated = False
    
    while not (done or truncated):
        # Your RL agent selects action
        action = agent.predict(obs)
        obs, reward, done, truncated, info = env.step(action)
    
    # Dataset automatically switches every N episodes
    # based on episodes_between_dataset_switch parameter
```

**Note**: The environment name (`env.name`) changes when datasets switch, which can be useful for logging and debugging.

Sources: [src/gym_trading_env/environments.py:393-400]()

---

## Error Handling

### FileNotFoundError

**Condition**: No files match the `dataset_dir` glob pattern.

**Raised At**: Constructor initialization [src/gym_trading_env/environments.py:376]()

**Example**:
```python
# This will raise FileNotFoundError if no .pkl files exist in data/
env = gym.make('MultiDatasetTradingEnv', dataset_dir='data/*.pkl')
```

### DataFrame Validation Errors

The `preprocess` function must return DataFrames that meet `TradingEnv` requirements:
- Must contain columns: 'open', 'high', 'low', 'close'
- Must have `DatetimeIndex`
- Must contain at least one column with 'feature' in its name
- See [Data Format and Requirements](#4.2) for complete specifications

These errors are raised by the parent `TradingEnv` during initialization or `_set_df()` calls.

Sources: [src/gym_trading_env/environments.py:128-143]()

---

## Performance Considerations

### episodes_between_dataset_switch Parameter

The `episodes_between_dataset_switch` parameter affects performance:

| Value | Behavior | Use Case |
|-------|----------|----------|
| `1` | Switch dataset every episode | Maximum diversity, higher I/O overhead |
| `5-10` | Balance between diversity and performance | Recommended for most cases |
| `50+` | Minimal dataset switching | Very short episodes where I/O dominates |

**Trade-off**: Higher values reduce file I/O overhead but may reduce training diversity within a given timeframe.

### Preprocessing Cost

The `preprocess` function runs every time a dataset is loaded:
- With `episodes_between_dataset_switch=1`: runs every episode
- With `episodes_between_dataset_switch=10`: runs every 10 episodes

**Recommendation**: If preprocessing is expensive, increase `episodes_between_dataset_switch` or cache preprocessed datasets.

Sources: [src/gym_trading_env/environments.py:362-363](), [src/gym_trading_env/environments.py:395-398]()

---

## Registration with Gymnasium

To use `MultiDatasetTradingEnv` with `gym.make()`, it must be registered. This is typically done in the package's `__init__.py`:

```python
from gymnasium.envs.registration import register

register(
    id='MultiDatasetTradingEnv',
    entry_point='gym_trading_env.environments:MultiDatasetTradingEnv'
)
```

After registration, the environment can be instantiated with:

```python
env = gym.make('MultiDatasetTradingEnv', dataset_dir='data/*.pkl', ...)
```

Sources: [docs/source/documentation.rst:7]()

---

## Related Components

| Component | Description | Reference |
|-----------|-------------|-----------|
| `TradingEnv` | Parent class providing core trading environment | [TradingEnv API](#9.1) |
| `History` | State tracking object inherited from parent | [Utility Classes](#9.5) |
| `Portfolio` | Portfolio management inherited from parent | [Utility Classes](#9.5) |
| `download()` | Function for downloading market data | [Downloader API](#9.3) |

Sources: [src/gym_trading_env/environments.py:1-11](), [src/gym_trading_env/environments.py:309]()

---

# Page: Downloader API

# Downloader API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/download.rst](docs/source/download.rst)
- [src/gym_trading_env/downloader.py](src/gym_trading_env/downloader.py)

</details>



## Purpose and Scope

This page provides the complete API reference for the downloader module, which handles asynchronous downloading of OHLCV (Open, High, Low, Close, Volume) market data from cryptocurrency exchanges. The downloader uses the `ccxt` library and Python's `asyncio` for concurrent data fetching.

For guidance on using the downloader in practice, see [Downloading Market Data](#4.1). For information about data format requirements after downloading, see [Data Format and Requirements](#4.2).

**Sources:** [src/gym_trading_env/downloader.py:1-106](), [docs/source/download.rst:1-77]()

---

## Module Overview

```mermaid
graph TB
    User["User Code"]
    download["download()<br/>Public Entry Point"]
    EXCHANGE_LIMIT_RATES["EXCHANGE_LIMIT_RATES<br/>Configuration Dict"]
    _download["_download()<br/>Async Coordinator"]
    _download_symbols["_download_symbols()<br/>Per-Exchange Handler"]
    _download_symbol["_download_symbol()<br/>Per-Symbol Handler"]
    _ohlcv["_ohlcv()<br/>Single Request"]
    
    ccxt_exchange["ccxt Exchange Objects<br/>binance, bitfinex2, huobi"]
    exchange_api["Exchange REST APIs"]
    pickle_files["Pickle Files<br/>.pkl format"]
    
    User --> download
    User -.->|"can modify"| EXCHANGE_LIMIT_RATES
    download --> _download
    EXCHANGE_LIMIT_RATES -.->|"rate limit config"| _download
    _download --> _download_symbols
    _download_symbols --> _download_symbol
    _download_symbol --> _ohlcv
    _ohlcv --> ccxt_exchange
    ccxt_exchange --> exchange_api
    _download_symbol --> pickle_files
    
    style download fill:#e1f5ff
    style EXCHANGE_LIMIT_RATES fill:#fff4e1
```

**Sources:** [src/gym_trading_env/downloader.py:1-106]()

---

## Public API

### download()

The main entry point for downloading market data. This function downloads OHLCV data from specified exchanges and saves it as pickle files.

**Function Signature:**
```python
def download(
    exchange_names: list[str],
    symbols: list[str],
    timeframe: str,
    dir: str,
    since: datetime.datetime,
    until: datetime.datetime = datetime.datetime.now()
) -> None
```

**Location:** [src/gym_trading_env/downloader.py:87-91]()

#### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `exchange_names` | `list[str]` | Yes | List of exchange identifiers (e.g., `["binance", "bitfinex2", "huobi"]`). Must match keys in `EXCHANGE_LIMIT_RATES`. |
| `symbols` | `list[str]` | Yes | List of trading pairs in format `"BASE/QUOTE"` (e.g., `["BTC/USDT", "ETH/USDT"]`). |
| `timeframe` | `str` | Yes | Candlestick interval (e.g., `"1h"`, `"5m"`, `"30m"`, `"1d"`). Uses pandas timedelta format. |
| `dir` | `str` | Yes | Directory path where pickle files will be saved. Directory must exist. |
| `since` | `datetime.datetime` | Yes | Start date for data download. |
| `until` | `datetime.datetime` | No | End date for data download. Defaults to current time. |

#### Return Value

Returns `None`. The function saves data to disk as pickle files.

#### Output Files

Files are saved in the format: `{dir}/{exchange_name}-{SYMBOL}-{timeframe}.pkl`

Example: `data/binance-BTCUSDT-1h.pkl`

The slash (`/`) in the symbol is removed in the filename.

**Sources:** [src/gym_trading_env/downloader.py:87-91](), [src/gym_trading_env/downloader.py:67-69](), [docs/source/download.rst:12-38]()

#### DataFrame Format

Each pickle file contains a pandas DataFrame with the following structure:

| Column | Type | Description |
|--------|------|-------------|
| `date_open` (index) | `datetime64[ns]` | Opening timestamp of the candlestick. Set as DataFrame index. |
| `open` | `float` | Opening price. |
| `high` | `float` | Highest price during the period. |
| `low` | `float` | Lowest price during the period. |
| `close` | `float` | Closing price. |
| `volume` | `float` | Trading volume during the period. |
| `date_close` | `datetime64[ns]` | Closing timestamp of the candlestick. |

The DataFrame is sorted by index, with duplicates and NaN values removed.

**Sources:** [src/gym_trading_env/downloader.py:32-61]()

---

### EXCHANGE_LIMIT_RATES

A configuration dictionary that defines rate limiting parameters for each supported exchange. Users can modify this dictionary to add new exchanges or adjust rate limits.

**Location:** [src/gym_trading_env/downloader.py:12-28]()

**Type:** `dict[str, dict[str, int]]`

#### Default Configuration

| Exchange | `limit` | `pause_every` | `pause` (seconds) | Description |
|----------|---------|---------------|-------------------|-------------|
| `binance` | 1,000 | 10 | 1 | Binance exchange limits. |
| `bitfinex2` | 10,000 | 1 | 3 | Bitfinex API v2 limits. |
| `huobi` | 1,000 | 10 | 1 | Huobi exchange limits. |

#### Configuration Parameters

Each exchange entry contains three parameters:

- **`limit`**: Number of data points (candlesticks) to request per API call. Higher values reduce total requests but may exceed API limits.
- **`pause_every`**: Number of requests to make before pausing. Controls request batching.
- **`pause`**: Duration in seconds to pause after `pause_every` requests. Prevents rate limit violations.

**Sources:** [src/gym_trading_env/downloader.py:12-28](), [docs/source/download.rst:47-63]()

---

## Architecture and Data Flow

```mermaid
flowchart LR
    subgraph "User Space"
        user_call["download() call"]
        config["EXCHANGE_LIMIT_RATES<br/>configuration"]
    end
    
    subgraph "Async Orchestration"
        _download["_download()<br/>Creates tasks per exchange"]
        _download_symbols["_download_symbols()<br/>Creates tasks per symbol"]
        _download_symbol["_download_symbol()<br/>Chunks time range"]
    end
    
    subgraph "Request Layer"
        _ohlcv["_ohlcv()<br/>Single API request"]
        ccxt_lib["ccxt.async_support<br/>HTTP client"]
    end
    
    subgraph "Processing"
        concat["pd.concat()<br/>Merge chunks"]
        clean["Deduplicate<br/>Remove NaN<br/>Sort by time"]
    end
    
    subgraph "Output"
        pickle["to_pickle()<br/>Save to disk"]
    end
    
    user_call --> _download
    config --> _download
    _download --> _download_symbols
    _download_symbols --> _download_symbol
    _download_symbol --> _ohlcv
    _ohlcv --> ccxt_lib
    ccxt_lib -.->|"OHLCV arrays"| _ohlcv
    _ohlcv -.->|"DataFrames"| _download_symbol
    _download_symbol --> concat
    concat --> clean
    clean --> pickle
    
    style _download fill:#e1f5ff
    style _ohlcv fill:#fff4e1
```

**Sources:** [src/gym_trading_env/downloader.py:30-91]()

---

## Implementation Details

### Async Architecture

The downloader uses a three-level async task hierarchy for maximum concurrency:

1. **Exchange Level** ([src/gym_trading_env/downloader.py:72-86]()): Multiple exchanges are queried in parallel
2. **Symbol Level** ([src/gym_trading_env/downloader.py:63-70]()): Multiple symbols are queried in parallel per exchange
3. **Time Chunk Level** ([src/gym_trading_env/downloader.py:40-61]()): Time range is split into chunks and queried in parallel

This architecture minimizes total download time when fetching data from multiple exchanges and symbols.

```mermaid
graph TB
    subgraph "Level 1: Exchange Parallelism"
        binance_task["binance task"]
        bitfinex_task["bitfinex2 task"]
        huobi_task["huobi task"]
    end
    
    subgraph "Level 2: Symbol Parallelism (per exchange)"
        btc_task["BTC/USDT task"]
        eth_task["ETH/USDT task"]
    end
    
    subgraph "Level 3: Time Chunk Parallelism (per symbol)"
        chunk1["2019-01-01 to 2019-02-10"]
        chunk2["2019-02-10 to 2019-03-22"]
        chunk3["2019-03-22 to 2019-05-01"]
        pause["pause (rate limiting)"]
    end
    
    binance_task --> btc_task
    binance_task --> eth_task
    btc_task --> chunk1
    btc_task --> chunk2
    btc_task --> chunk3
    chunk2 --> pause
    pause --> chunk3
```

**Sources:** [src/gym_trading_env/downloader.py:40-86]()

### Rate Limiting Strategy

Rate limiting is implemented at the time chunk level using a pause mechanism:

1. Create `pause_every` concurrent tasks
2. Await all tasks with `asyncio.gather()`
3. Pause for `pause` seconds
4. Continue with next batch

This batching approach respects API rate limits while maintaining high concurrency.

**Location:** [src/gym_trading_env/downloader.py:44-53]()

**Sources:** [src/gym_trading_env/downloader.py:40-61]()

---

## Usage Examples

### Basic Usage

```python
from gym_trading_env.downloader import download
import datetime

download(
    exchange_names=["binance", "bitfinex2", "huobi"],
    symbols=["BTC/USDT", "ETH/USDT"],
    timeframe="1h",
    dir="data",
    since=datetime.datetime(year=2019, month=1, day=1),
    until=datetime.datetime(year=2023, month=1, day=1),
)
```

**Console Output:**
```
BTC/USDT downloaded from binance and stored at data/binance-BTCUSDT-1h.pkl
BTC/USDT downloaded from huobi and stored at data/huobi-BTCUSDT-1h.pkl
ETH/USDT downloaded from binance and stored at data/binance-ETHUSDT-1h.pkl
ETH/USDT downloaded from huobi and stored at data/huobi-ETHUSDT-1h.pkl
BTC/USDT downloaded from bitfinex2 and stored at data/bitfinex2-BTCUSDT-1h.pkl
ETH/USDT downloaded from bitfinex2 and stored at data/bitfinex2-ETHUSDT-1h.pkl
```

**Sources:** [docs/source/download.rst:14-37]()

### Loading Downloaded Data

```python
import pandas as pd

df = pd.read_pickle('data/binance-BTCUSDT-1h.pkl')
print(df.head())
```

The DataFrame will have `date_open` as the index and columns: `open`, `high`, `low`, `close`, `volume`, `date_close`.

**Sources:** [docs/source/download.rst:39](), [src/gym_trading_env/downloader.py:32-36]()

### Adding New Exchanges

To add an exchange beyond the default three, modify `EXCHANGE_LIMIT_RATES` before calling `download()`:

```python
from gym_trading_env.downloader import download, EXCHANGE_LIMIT_RATES
import datetime

# Add Bybit exchange configuration
EXCHANGE_LIMIT_RATES["bybit"] = {
    "limit": 200,        # One request queries 200 candlesticks
    "pause_every": 120,  # Pause every 120 requests
    "pause": 2,          # Pause duration: 2 seconds
}

download(
    exchange_names=["binance", "bitfinex2", "huobi", "bybit"],
    symbols=["BTC/USDT", "ETH/USDT"],
    timeframe="1h",
    dir="examples/data",
    since=datetime.datetime(year=2023, month=1, day=1),
)
```

**Steps to determine rate limit parameters:**

1. Find the exchange `id` from [ccxt's list of exchanges](https://github.com/ccxt/ccxt/tree/master/python#certified-cryptocurrency-exchanges)
2. Check the exchange's API documentation for:
   - Maximum number of data points per request → `limit`
   - Request rate limits → `pause_every` and `pause`
3. Be conservative with rate limits to avoid API bans

**Sources:** [docs/source/download.rst:42-70]()

---

## Platform Compatibility

The downloader includes platform-specific event loop configuration for Windows compatibility:

```python
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
```

This ensures the async code runs correctly on Windows, where the default event loop policy may cause issues.

Additionally, `nest_asyncio.apply()` is called to allow the downloader to work in Jupyter notebooks, which have their own event loops.

**Location:** [src/gym_trading_env/downloader.py:6-10]()

**Sources:** [src/gym_trading_env/downloader.py:6-10]()

---

## Internal Functions Reference

While users typically only interact with `download()` and `EXCHANGE_LIMIT_RATES`, understanding the internal structure can help with debugging:

| Function | Async | Purpose | Location |
|----------|-------|---------|----------|
| `download()` | No | Public entry point; wraps `_download()` with `asyncio.run()` | [src/gym_trading_env/downloader.py:87-91]() |
| `_download()` | Yes | Creates tasks for each exchange and coordinates parallel execution | [src/gym_trading_env/downloader.py:72-86]() |
| `_download_symbols()` | Yes | Creates ccxt exchange object and downloads all symbols for one exchange | [src/gym_trading_env/downloader.py:63-70]() |
| `_download_symbol()` | Yes | Splits time range into chunks, manages rate limiting, and concatenates results | [src/gym_trading_env/downloader.py:40-61]() |
| `_ohlcv()` | Yes | Makes a single API request and converts to DataFrame | [src/gym_trading_env/downloader.py:30-38]() |

**Sources:** [src/gym_trading_env/downloader.py:30-91]()

---

## Error Handling

The downloader does not implement explicit error handling. Exceptions from the ccxt library or network errors will propagate to the caller. Common errors include:

- **Rate Limit Errors**: Adjust `pause_every` and `pause` parameters to be more conservative
- **Invalid Symbol**: The exchange doesn't support the requested trading pair
- **Invalid Timeframe**: The timeframe is not supported by the exchange
- **Network Errors**: Retry the download or check network connectivity

**Sources:** [src/gym_trading_env/downloader.py:1-106]()

---

## Performance Considerations

### Concurrency Levels

The downloader achieves high performance through three levels of parallelism:

- **N exchanges** run in parallel (limited only by system resources)
- **M symbols per exchange** run in parallel (limited only by system resources)
- **pause_every chunks per symbol** run in parallel (limited by rate limit configuration)

Total concurrent requests = `N exchanges × M symbols × pause_every`

For the example with 3 exchanges, 2 symbols, and `pause_every=10`, the maximum concurrent requests is 60.

### Memory Usage

All data for a single symbol is held in memory during download before being written to disk. For large date ranges:

- Memory usage = approximately `(data points × 7 columns × 8 bytes) + overhead`
- Example: 35,000 hourly candles ≈ 2 MB per symbol

### Download Time Estimation

Time to download depends on:
- Number of API requests = `ceiling((until - since) / (limit × timeframe))`
- Pauses required = `ceiling(requests / pause_every)`
- Total time ≈ `requests / pause_every × pause` seconds (plus network latency)

**Sources:** [src/gym_trading_env/downloader.py:40-61]()

---

# Page: Renderer API

# Renderer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/render.rst](docs/source/render.rst)
- [src/gym_trading_env/renderer.py](src/gym_trading_env/renderer.py)

</details>



This page provides complete API reference documentation for the `Renderer` class, which provides web-based visualization of trading environment episodes. For usage guides and examples, see [Renderer System](#7.1). For customization patterns, see [Custom Visualizations](#7.3).

The `Renderer` class is implemented in [src/gym_trading_env/renderer.py:13-66]() and provides a Flask-based web application that loads serialized episode logs and generates interactive charts using pyecharts.

**Sources:** [src/gym_trading_env/renderer.py:13-66](), [docs/source/render.rst:1-99]()

---

## Class Overview

The `Renderer` class architecture consists of a Flask application with HTTP routes that serve chart data and metrics to a web interface.

```mermaid
graph TB
    Renderer["Renderer<br/>(renderer.py:13)"]
    FlaskApp["Flask app<br/>(renderer.py:15)"]
    MetricsList["metrics list<br/>(renderer.py:20-29)"]
    LinesList["lines list<br/>(renderer.py:30)"]
    
    Renderer -->|"initializes"| FlaskApp
    Renderer -->|"contains"| MetricsList
    Renderer -->|"contains"| LinesList
    
    IndexRoute["/ route<br/>(renderer.py:45)"]
    UpdateRoute["/update_data/<name><br/>(renderer.py:51)"]
    MetricsRoute["/metrics route<br/>(renderer.py:60)"]
    
    FlaskApp -->|"defines"| IndexRoute
    FlaskApp -->|"defines"| UpdateRoute
    FlaskApp -->|"defines"| MetricsRoute
    
    AddMetric["add_metric()<br/>(renderer.py:32)"]
    AddLine["add_line()<br/>(renderer.py:36)"]
    ComputeMetrics["compute_metrics()<br/>(renderer.py:41)"]
    Run["run()<br/>(renderer.py:44)"]
    
    Renderer -->|"provides"| AddMetric
    Renderer -->|"provides"| AddLine
    Renderer -->|"provides"| ComputeMetrics
    Renderer -->|"provides"| Run
    
    AddMetric -->|"appends to"| MetricsList
    AddLine -->|"appends to"| LinesList
    Run -->|"starts"| FlaskApp
```

**Sources:** [src/gym_trading_env/renderer.py:13-66]()

---

## Renderer Class Initialization

### Constructor

```python
Renderer(render_logs_dir)
```

Creates a new `Renderer` instance that serves episode visualizations from the specified directory.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `render_logs_dir` | `str` | Path to directory containing `.pkl` episode log files saved via `env.save_for_render()` |

**Attributes Initialized:**

| Attribute | Type | Default Value | Description |
|-----------|------|---------------|-------------|
| `app` | `Flask` | Flask instance | Web application with static folder at `./templates/` |
| `df` | `pd.DataFrame` or `None` | `None` | Currently loaded episode DataFrame |
| `render_logs_dir` | `str` | User-provided | Directory path for log files |
| `metrics` | `list[dict]` | Default metrics | List of metric definitions (see Default Metrics) |
| `lines` | `list[dict]` | `[]` | List of custom line definitions |

**Implementation Details:**

The constructor initializes a Flask application with [src/gym_trading_env/renderer.py:15-17]():
- Sets static folder to `./templates/`
- Configures `EXPLAIN_TEMPLATE_LOADING = True`
- Initializes with two default metrics: Market Return and Portfolio Return

**Sources:** [src/gym_trading_env/renderer.py:14-30](), [docs/source/render.rst:29-31]()

---

## Methods

### add_metric

```python
add_metric(name, function)
```

Registers a custom metric to be displayed in the web interface.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Display name of the metric |
| `function` | `callable` | Function that takes a `pd.DataFrame` and returns a `str` |

**Behavior:**

Appends a new metric dictionary to `self.metrics` list [src/gym_trading_env/renderer.py:33-35](). The function parameter receives the episode history converted to a DataFrame and must return a string representation of the metric value.

**Function Signature:**
```python
def metric_function(df: pd.DataFrame) -> str:
    # df contains all history data for the episode
    # Must return formatted string
    pass
```

**Example from Documentation:**

```python
renderer.add_metric(
    name = "Annual Market Return",
    function = lambda df : f"{((df['close'].iloc[-1] / df['close'].iloc[0])**(pd.Timedelta(days=365)/(df.index.values[-1] - df.index.values[0]))-1)*100:0.2f}%"
)
```

**Sources:** [src/gym_trading_env/renderer.py:32-35](), [docs/source/render.rst:79-89](), [docs/source/render.rst:95-98]()

---

### add_line

```python
add_line(name, function, line_options=None)
```

Registers a custom line to be plotted on the price chart.

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str` | Required | Display name of the line |
| `function` | `callable` | Required | Function that takes a `pd.DataFrame` and returns array-like data |
| `line_options` | `dict` or `None` | `None` | Optional styling configuration |

**Behavior:**

Appends a new line dictionary to `self.lines` list [src/gym_trading_env/renderer.py:37-40](). The function parameter receives the episode history converted to a DataFrame and must return a Series, 1-D array, or list with length matching the DataFrame.

**Function Signature:**
```python
def line_function(df: pd.DataFrame) -> Union[pd.Series, np.ndarray, list]:
    # df contains all history data for the episode
    # Must return data with same length as df
    pass
```

**Line Options:**

The `line_options` parameter accepts a dictionary with the following keys:

| Key | Type | Description |
|-----|------|-------------|
| `color` | `str` | Color of the line (e.g., `"purple"`, `"blue"`) |
| `width` | `int` | Line width in pixels |

If `line_options` is provided, it is stored in the line dictionary at [src/gym_trading_env/renderer.py:40]().

**Example from Documentation:**

```python
renderer.add_line(
    name = "sma10",
    function = lambda df : df["close"].rolling(10).mean(),
    line_options = {"width": 1, "color": "purple"}
)
```

**Sources:** [src/gym_trading_env/renderer.py:36-40](), [docs/source/render.rst:55-68]()

---

### run

```python
run()
```

Starts the Flask web server to serve the visualization interface.

**Parameters:** None

**Returns:** None

**Behavior:**

Starts the Flask application's development server [src/gym_trading_env/renderer.py:65](). This method blocks and runs until the server is terminated. The application listens on `http://127.0.0.1:5000` by default.

**Flask Routes Registered:**

The `run()` method defines three HTTP routes within its scope:

1. **`/`** [src/gym_trading_env/renderer.py:45-49]() - Serves the main HTML interface with a list of available episode logs
2. **`/update_data/<name>`** [src/gym_trading_env/renderer.py:51-58]() - Loads a specific episode log and returns chart configuration
3. **`/metrics`** [src/gym_trading_env/renderer.py:60-63]() - Computes and returns metrics for the currently loaded episode

**Console Output:**

When invoked, Flask outputs server information including the local URL:
```
* Running on http://127.0.0.1:5000
```

**Sources:** [src/gym_trading_env/renderer.py:44-65](), [docs/source/render.rst:31-39]()

---

### compute_metrics

```python
compute_metrics(df)
```

Internal method that evaluates all registered metric functions on the provided DataFrame.

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `df` | `pd.DataFrame` | Episode history DataFrame |

**Returns:** None

**Behavior:**

Iterates through `self.metrics` and executes each metric's function, storing the result in a `"value"` key [src/gym_trading_env/renderer.py:42-43](). This method is called internally by the `/metrics` route.

**Sources:** [src/gym_trading_env/renderer.py:41-43]()

---

## Default Metrics

The `Renderer` class initializes with two default metrics at [src/gym_trading_env/renderer.py:20-29]():

### Market Return

Calculates the percentage return of the underlying asset from the first to last step of the episode.

**Implementation:**
```python
{
    "name": "Market Return",
    "function": lambda df : f"{(df['close'].iloc[-1] / df['close'].iloc[0] - 1)*100:0.2f}%"
}
```

**Formula:** `((final_close / initial_close) - 1) × 100%`

### Portfolio Return

Calculates the percentage return of the portfolio valuation from the first to last step of the episode.

**Implementation:**
```python
{
    "name": "Portfolio Return",
    "function": lambda df : f"{(df['portfolio_valuation'].iloc[-1] / df['portfolio_valuation'].iloc[0] - 1)*100:0.2f}%"
}
```

**Formula:** `((final_portfolio / initial_portfolio) - 1) × 100%`

**Sources:** [src/gym_trading_env/renderer.py:20-29]()

---

## Internal Architecture

### Flask Route Data Flow

The following diagram illustrates the request-response flow for the Renderer's HTTP endpoints:

```mermaid
sequenceDiagram
    participant Browser
    participant FlaskApp["Flask app"]
    participant RenderLogsDir["render_logs_dir/*.pkl"]
    participant ChartsUtil["charts() utility"]
    
    Browser->>FlaskApp: "GET /"
    FlaskApp->>RenderLogsDir: "glob.glob(*.pkl)"
    RenderLogsDir-->>FlaskApp: "list of .pkl files"
    FlaskApp-->>Browser: "render index.html with file list"
    
    Browser->>FlaskApp: "GET /update_data/<name>"
    FlaskApp->>RenderLogsDir: "pd.read_pickle(name)"
    RenderLogsDir-->>FlaskApp: "DataFrame (self.df)"
    FlaskApp->>ChartsUtil: "charts(self.df, self.lines)"
    ChartsUtil-->>FlaskApp: "pyecharts chart object"
    FlaskApp-->>Browser: "chart.dump_options_with_quotes()"
    
    Browser->>FlaskApp: "GET /metrics"
    FlaskApp->>FlaskApp: "compute_metrics(self.df)"
    FlaskApp-->>Browser: "JSON array of metrics"
```

**Sources:** [src/gym_trading_env/renderer.py:45-63]()

---

### Route Details

#### Index Route (`/`)

**Location:** [src/gym_trading_env/renderer.py:45-49]()

**Purpose:** Serves the main HTML interface

**Behavior:**
1. Uses `glob.glob()` to find all `.pkl` files in `render_logs_dir`
2. Extracts filenames using `Path.name`
3. Renders `templates/index.html` with the list of available episodes

#### Update Data Route (`/update_data/<name>`)

**Location:** [src/gym_trading_env/renderer.py:51-58]()

**Purpose:** Loads a specific episode log and returns chart data

**Parameters:**
- `name`: Filename of the `.pkl` file to load (optional, defaults to most recent)

**Behavior:**
1. If `name` is `None` or empty, selects the last file from `glob.glob()` results
2. Loads the pickle file into `self.df` using `pd.read_pickle()`
3. Calls `charts(self.df, self.lines)` from [src/gym_trading_env/utils/charts.py]()
4. Returns the chart configuration via `dump_options_with_quotes()`

#### Metrics Route (`/metrics`)

**Location:** [src/gym_trading_env/renderer.py:60-63]()

**Purpose:** Computes and returns all registered metrics

**Behavior:**
1. Calls `self.compute_metrics(self.df)` to evaluate all metric functions
2. Returns JSON array with structure: `[{"name": str, "value": str}, ...]`

**Sources:** [src/gym_trading_env/renderer.py:45-63]()

---

## Dependencies

The `Renderer` class imports and uses the following external libraries:

| Library | Purpose | Import Location |
|---------|---------|-----------------|
| `flask` | Web framework for HTTP server | [src/gym_trading_env/renderer.py:1]() |
| `pyecharts` | Interactive chart generation | [src/gym_trading_env/renderer.py:3-5]() |
| `pandas` | DataFrame operations for episode data | [src/gym_trading_env/renderer.py:10]() |
| `pathlib` | Path manipulation for file operations | [src/gym_trading_env/renderer.py:8]() |
| `glob` | File pattern matching for `.pkl` discovery | [src/gym_trading_env/renderer.py:9]() |

**Internal Dependency:**
- `gym_trading_env.utils.charts.charts` - Chart generation utility [src/gym_trading_env/renderer.py:7]()

**Sources:** [src/gym_trading_env/renderer.py:1-11]()

---

## Data Structure Reference

### Metric Dictionary Structure

Each metric in `self.metrics` has the following structure:

```python
{
    "name": str,           # Display name
    "function": callable,  # Metric computation function
    "value": str          # Computed value (added by compute_metrics)
}
```

**Source:** [src/gym_trading_env/renderer.py:21-28](), [src/gym_trading_env/renderer.py:33-35]()

### Line Dictionary Structure

Each line in `self.lines` has the following structure:

```python
{
    "name": str,              # Display name
    "function": callable,     # Line data computation function
    "line_options": dict      # Optional styling (added if provided)
}
```

The `line_options` sub-dictionary structure:
```python
{
    "color": str,   # Line color
    "width": int    # Line width in pixels
}
```

**Source:** [src/gym_trading_env/renderer.py:37-40]()

---

## Usage Pattern

The typical usage pattern for the Renderer API follows this sequence:

```mermaid
graph TD
    Init["renderer = Renderer(render_logs_dir)"]
    AddMetrics["renderer.add_metric(name, func)<br/>(optional, repeatable)"]
    AddLines["renderer.add_line(name, func, opts)<br/>(optional, repeatable)"]
    Run["renderer.run()"]
    Server["Flask server running<br/>on http://127.0.0.1:5000"]
    Browser["User accesses web interface"]
    
    Init --> AddMetrics
    Init --> AddLines
    Init --> Run
    AddMetrics --> AddMetrics
    AddMetrics --> AddLines
    AddMetrics --> Run
    AddLines --> AddLines
    AddLines --> Run
    Run --> Server
    Server --> Browser
```

**Example Code:**
```python
from gym_trading_env.renderer import Renderer

# Initialize with log directory
renderer = Renderer(render_logs_dir="render_logs")

# Optionally add custom metrics
renderer.add_metric("Custom Metric", lambda df: "...")

# Optionally add custom lines
renderer.add_line("SMA", lambda df: df["close"].rolling(20).mean())

# Start server (blocking call)
renderer.run()
```

**Sources:** [docs/source/render.rst:27-31](), [docs/source/render.rst:52-58](), [docs/source/render.rst:77-89]()

---

# Page: Utility Classes

# Utility Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/history.rst](docs/source/history.rst)
- [src/gym_trading_env/utils/history.py](src/gym_trading_env/utils/history.py)
- [src/gym_trading_env/utils/portfolio.py](src/gym_trading_env/utils/portfolio.py)

</details>



This page documents the internal utility classes used by the trading environments: `History`, `Portfolio`, and `TargetPortfolio`. These classes support core environment functionality by tracking episode state, managing portfolio positions, and calculating valuations. For environment-level APIs that use these utilities, see [TradingEnv API](#9.1) and [MultiDatasetTradingEnv API](#9.2). For working with the History object in custom rewards and metrics, see [History Object](#8.4).

## Overview

The utility classes in `gym_trading_env.utils` provide specialized data structures and financial calculations:

```mermaid
classDiagram
    class History {
        +int height
        +list columns
        +int width
        +ndarray history_storage
        +int size
        +__init__(max_size)
        +set(**kwargs)
        +add(**kwargs)
        +__getitem__(arg)
        +__setitem__(arg, value)
        +__len__()
    }
    
    class Portfolio {
        +float asset
        +float fiat
        +float interest_asset
        +float interest_fiat
        +__init__(asset, fiat, interest_asset, interest_fiat)
        +valorisation(price)
        +real_position(price)
        +position(price)
        +trade_to_position(position, price, trading_fees)
        +update_interest(borrow_interest_rate)
        +get_portfolio_distribution()
    }
    
    class TargetPortfolio {
        +__init__(position, value, price)
    }
    
    class TradingEnv {
        -History _history
        -Portfolio _portfolio
    }
    
    TargetPortfolio --|> Portfolio
    TradingEnv --> History : uses
    TradingEnv --> Portfolio : uses
```

**Sources:** [src/gym_trading_env/utils/history.py:1-76](), [src/gym_trading_env/utils/portfolio.py:1-67]()

---

## History Class

### Purpose

The `History` class is an optimized, DataFrame-like data structure designed for fast episode state tracking. It stores training information, market data, and portfolio metrics at each timestep.

### Class Definition

**Location:** [src/gym_trading_env/utils/history.py:3-76]()

### Initialization

```python
History(max_size=10000)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_size` | `int` | `10000` | Maximum number of timesteps to store |

The History object allocates a NumPy array of shape `(max_size, width)` where `width` is determined by the first call to `set()`.

**Sources:** [src/gym_trading_env/utils/history.py:4-5]()

### Initialization and Data Addition

#### `set(**kwargs)`

Initializes the History structure with column names and adds the first row of data. Must be called before `add()`.

- Flattens nested structures (lists, dicts) into individual columns
- Creates column names like `name_0`, `name_1` for lists or `name_key` for dicts
- Allocates storage array with dtype `'O'` (object) for flexibility

**Implementation:** [src/gym_trading_env/utils/history.py:6-20]()

#### `add(**kwargs)`

Adds a new timestep row. The keyword arguments must match the structure defined in `set()`.

- Validates that columns match the initial structure
- Raises `ValueError` if columns don't match
- Increments size counter (capped at `max_size`)

**Implementation:** [src/gym_trading_env/utils/history.py:21-39]()

**Sources:** [src/gym_trading_env/utils/history.py:6-39]()

### Data Access Patterns

The History class supports multiple indexing patterns through `__getitem__`:

```mermaid
graph TB
    subgraph "Access Patterns"
        A["history[arg]"]
        
        B["Tuple: ('column', t)"]
        C["Integer: t"]
        D["String: 'column'"]
        E["List: ['col1', 'col2']"]
        
        F["Returns: scalar value"]
        G["Returns: dict of all metrics at t"]
        H["Returns: numpy array"]
        I["Returns: 2D numpy array"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> G
    D --> H
    E --> I
```

| Access Pattern | Syntax | Return Type | Description |
|---------------|--------|-------------|-------------|
| Single value | `history['column', t]` | scalar | Value of `column` at timestep `t` |
| All values | `history['column']` | `ndarray` | All values of `column` from 0 to current |
| Timestep dict | `history[t]` | `dict` | Dictionary of all metrics at timestep `t` |
| Multiple columns | `history[['col1', 'col2']]` | `ndarray` | 2D array with selected columns |

**Implementation:** [src/gym_trading_env/utils/history.py:42-68]()

### Data Modification

#### `__setitem__(arg, value)`

Modifies a value in the history:

```python
history['column', t] = new_value
```

Requires a tuple of `(column, t)` and validates that the column exists.

**Implementation:** [src/gym_trading_env/utils/history.py:70-76]()

**Sources:** [src/gym_trading_env/utils/history.py:42-76]()

### Stored Data Types

The History object stores three categories of information:

| Category | Prefix | Examples | Description |
|----------|--------|----------|-------------|
| Training info | None | `step`, `date`, `position`, `reward` | Environment state at each timestep |
| DataFrame info | `data_` | `data_close`, `data_open`, `data_high` | Market data from input DataFrame |
| Portfolio info | `portfolio_` | `portfolio_valuation`, `portfolio_distribution_asset` | Portfolio state and distribution |

Example of a complete timestep record:

```python
history[33091]
# Returns:
{
    'step': 33091,
    'date': numpy.datetime64('2022-03-01T00:00:00.000000000'),
    'position_index': 2,
    'position': 1,
    'real_position': 1.09848,
    'reward': 0.0028838985262525257,
    'data_symbol': 'BTC/USD',
    'data_volume': 52.05632,
    'data_high': 43626.49,
    'data_close': 43312.27,
    'portfolio_valuation': 45.3857471834205,
    'portfolio_distribution_asset': 0.001047869568779473,
    'portfolio_distribution_fiat': 0.0001374956603967803,
    # ... additional fields
}
```

**Sources:** [docs/source/history.rst:1-47]()

---

## Portfolio Class

### Purpose

The `Portfolio` class manages the financial state of the trading agent, including asset holdings, fiat currency, borrowed amounts, and accumulated interest. It provides methods for position calculations and trade execution.

### Class Definition

**Location:** [src/gym_trading_env/utils/portfolio.py:1-57]()

### Initialization

```python
Portfolio(asset, fiat, interest_asset=0, interest_fiat=0)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `asset` | `float` | Required | Amount of asset owned (can be negative for borrowed) |
| `fiat` | `float` | Required | Amount of fiat currency owned (can be negative for borrowed) |
| `interest_asset` | `float` | `0` | Accumulated interest on borrowed asset |
| `interest_fiat` | `float` | `0` | Accumulated interest on borrowed fiat |

**Sources:** [src/gym_trading_env/utils/portfolio.py:1-6]()

### Valuation Methods

The Portfolio class provides three position-related calculations:

```mermaid
graph LR
    subgraph "Position Calculations"
        Price["Current Price"]
        
        Val["valorisation(price)"]
        Pos["position(price)"]
        RealPos["real_position(price)"]
        
        Price --> Val
        Price --> Pos
        Price --> RealPos
        
        Val --> |"asset*price + fiat<br/>- interest_asset*price<br/>- interest_fiat"| TotalValue["Total Value"]
        
        Pos --> |"asset*price /<br/>valorisation"| Position["Position Ratio"]
        
        RealPos --> |"(asset - interest_asset)*price<br/>/ valorisation"| RealPosition["Real Position Ratio"]
    end
```

#### `valorisation(price)`

Calculates total portfolio value in fiat currency:

```
valuation = asset * price + fiat - interest_asset * price - interest_fiat
```

**Implementation:** [src/gym_trading_env/utils/portfolio.py:7-13]()

#### `position(price)`

Calculates position ratio without considering interest:

```
position = asset * price / valorisation(price)
```

Returns values in range:
- `position < 0`: Short position (borrowed asset)
- `position = 0`: All in fiat
- `0 < position < 1`: Partial long
- `position = 1`: Fully invested in asset
- `position > 1`: Leveraged long (borrowed fiat)

**Implementation:** [src/gym_trading_env/utils/portfolio.py:16-17]()

#### `real_position(price)`

Calculates position considering accumulated interest:

```
real_position = (asset - interest_asset) * price / valorisation(price)
```

**Implementation:** [src/gym_trading_env/utils/portfolio.py:14-15]()

**Sources:** [src/gym_trading_env/utils/portfolio.py:7-17]()

### Trading Operations

#### `trade_to_position(position, price, trading_fees)`

Executes a trade to reach the target position, handling:
1. Interest repayment if reducing borrowed positions
2. Asset purchase/sale with fees
3. Fee calculation based on transaction direction

**Algorithm Flow:**

```mermaid
flowchart TD
    Start["trade_to_position(position, price, fees)"]
    
    CheckInterest{"Current position<br/>involves borrowing?"}
    
    CalcReduction["Calculate interest<br/>reduction ratio"]
    
    RepayInterest["Repay partial interest:<br/>asset -= (1-ratio)*interest_asset<br/>fiat -= (1-ratio)*interest_fiat"]
    
    CalcTrade["Calculate required<br/>asset trade amount"]
    
    IsBuy{"asset_trade > 0<br/>(buying)?"}
    
    BuyPath["Apply fees on purchase:<br/>asset += trade*(1-fees)<br/>fiat -= trade*price"]
    
    SellPath["Apply fees on sale:<br/>asset += trade<br/>fiat += trade*price*(1-fees)"]
    
    End["End"]
    
    Start --> CheckInterest
    CheckInterest -->|Yes| CalcReduction
    CheckInterest -->|No| CalcTrade
    CalcReduction --> RepayInterest
    RepayInterest --> CalcTrade
    CalcTrade --> IsBuy
    IsBuy -->|Yes| BuyPath
    IsBuy -->|No| SellPath
    BuyPath --> End
    SellPath --> End
```

**Implementation:** [src/gym_trading_env/utils/portfolio.py:18-43]()

#### `update_interest(borrow_interest_rate)`

Updates accumulated interest on borrowed amounts:

```python
interest_asset = max(0, -asset) * borrow_interest_rate
interest_fiat = max(0, -fiat) * borrow_interest_rate
```

Called each timestep to accrue interest on negative (borrowed) balances.

**Implementation:** [src/gym_trading_env/utils/portfolio.py:44-46]()

**Sources:** [src/gym_trading_env/utils/portfolio.py:18-46]()

### Portfolio Distribution

#### `get_portfolio_distribution()`

Returns a dictionary with the portfolio breakdown:

```python
{
    "asset": max(0, asset),              # Owned asset
    "fiat": max(0, fiat),                # Owned fiat
    "borrowed_asset": max(0, -asset),    # Borrowed asset
    "borrowed_fiat": max(0, -fiat),      # Borrowed fiat
    "interest_asset": interest_asset,    # Asset interest
    "interest_fiat": interest_fiat       # Fiat interest
}
```

This distribution is stored in the History object with the `portfolio_distribution_` prefix.

**Implementation:** [src/gym_trading_env/utils/portfolio.py:49-57]()

**Sources:** [src/gym_trading_env/utils/portfolio.py:49-57]()

---

## TargetPortfolio Class

### Purpose

The `TargetPortfolio` class is a convenience subclass of `Portfolio` that initializes from a target position and total value, rather than explicit asset/fiat amounts.

### Class Definition

**Location:** [src/gym_trading_env/utils/portfolio.py:59-67]()

### Initialization

```python
TargetPortfolio(position, value, price)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `position` | `float` | Target position ratio (0=all fiat, 1=all asset) |
| `value` | `float` | Total portfolio value in fiat |
| `price` | `float` | Current asset price |

**Calculation:**

```python
asset = position * value / price
fiat = (1 - position) * value
interest_asset = 0
interest_fiat = 0
```

This provides a clean way to initialize portfolios for starting positions or testing scenarios.

**Implementation:** [src/gym_trading_env/utils/portfolio.py:59-67]()

**Sources:** [src/gym_trading_env/utils/portfolio.py:59-67]()

---

## Usage in Trading Environments

The utility classes integrate with the trading environment lifecycle:

```mermaid
sequenceDiagram
    participant Env as TradingEnv
    participant Hist as History
    participant Port as Portfolio
    
    Note over Env: reset()
    Env->>Port: Create with initial_position
    Env->>Hist: set() with initial state
    
    loop Each step()
        Env->>Port: trade_to_position()
        Env->>Port: update_interest()
        Env->>Port: valorisation()
        Env->>Port: get_portfolio_distribution()
        Env->>Hist: add() with new state
    end
    
    Note over Env: Custom reward/metric
    Env->>Hist: Access via history['column']
    Env->>Hist: Access via history[t]
```

- `History` is accessible via `env._history` in custom reward functions and metrics
- `Portfolio` is managed internally by the environment
- Both are used to populate observations and calculate rewards

**Sources:** [src/gym_trading_env/utils/history.py:1-76](), [src/gym_trading_env/utils/portfolio.py:1-67](), [docs/source/history.rst:1-47]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_environnement.py](examples/example_environnement.py)
- [examples/example_multi_environnement.py](examples/example_multi_environnement.py)

</details>



This page provides an overview of the working code examples included in the Gym-Trading-Env repository. These examples demonstrate practical implementation patterns for common use cases, from basic single-dataset trading environments to advanced multi-dataset training workflows.

**Scope**: This page covers the structure, patterns, and execution flow of the example scripts. For detailed explanations of specific components used in these examples, see:
- Environment configuration: [Environment Configuration](#5.1)
- Multi-dataset training concepts: [Multi-Dataset Training](#6.1)
- Vectorized environments: [Vectorized Environments](#6.2)
- Rendering saved episodes: [Renderer System](#7.1)

For step-by-step walkthroughs of individual examples, see pages [10.1](#10.1), [10.2](#10.2), and [10.3](#10.3).

## Available Examples

The repository includes three primary example scripts that demonstrate progressively advanced usage patterns:

| Example File | Purpose | Key Features Demonstrated |
|--------------|---------|---------------------------|
| `example_environnement.py` | Single-dataset trading | Basic environment setup, custom rewards, metrics, random agent |
| `example_multi_environnement.py` | Multi-dataset training | Dataset rotation, preprocessing functions, overfitting prevention |
| `example_vectorized_environnement.py` | Parallel execution | Multiple environments running in parallel for faster training |

All examples are located in the `examples/` directory and follow a consistent structure that makes them easy to understand and adapt.

**Sources**: [examples/example_environnement.py:1-56](), [examples/example_multi_environnement.py:1-52]()

## Example Architecture and Workflow

The following diagram illustrates how the example scripts interact with core library components:

```mermaid
flowchart TB
    subgraph "Example Script"
        IMPORT["Import Libraries<br/>pandas, numpy, gym"]
        LOAD["Load/Download Data<br/>pd.read_csv() or dataset_dir"]
        PREPROCESS["Feature Engineering<br/>feature_* columns"]
        CREATE["Create Environment<br/>gym.make()"]
        CONFIG["Configure Parameters<br/>positions, fees, rewards"]
        LOOP["Execution Loop<br/>reset() → step()"]
        SAVE["Save Episode<br/>env.save_for_render()"]
    end
    
    subgraph "Gym-Trading-Env Core"
        TRADINGENV["TradingEnv"]
        MULTIENV["MultiDatasetTradingEnv"]
        HISTORY["History Object"]
        PORTFOLIO["Portfolio Object"]
    end
    
    subgraph "Data Files"
        CSV["CSV Files<br/>BTC_USD-Hourly.csv"]
        PKL["Pickle Files<br/>*.pkl"]
    end
    
    IMPORT --> LOAD
    LOAD --> CSV
    LOAD --> PKL
    LOAD --> PREPROCESS
    PREPROCESS --> CREATE
    CREATE --> CONFIG
    CONFIG --> TRADINGENV
    CONFIG --> MULTIENV
    TRADINGENV --> LOOP
    MULTIENV --> LOOP
    LOOP --> HISTORY
    LOOP --> PORTFOLIO
    LOOP --> SAVE
```

**Diagram**: Example Script Execution Flow

This workflow is consistent across all examples, with variations in the data loading and environment selection steps.

**Sources**: [examples/example_environnement.py:1-56](), [examples/example_multi_environnement.py:1-52]()

## Code Entity Mapping

The following diagram maps high-level concepts to specific code entities used in the examples:

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        DATA_CONCEPT["Market Data"]
        FEATURES_CONCEPT["Technical Features"]
        ENV_CONCEPT["Trading Environment"]
        REWARD_CONCEPT["Reward Function"]
        METRICS_CONCEPT["Performance Metrics"]
        AGENT_CONCEPT["Trading Agent"]
    end
    
    subgraph "Code Entities"
        DF["pd.DataFrame<br/>with OHLCV columns"]
        FEATURE_COLS["Columns containing<br/>'feature' keyword"]
        GYM_MAKE["gym.make()<br/>'TradingEnv' or<br/>'MultiDatasetTradingEnv'"]
        REWARD_FUNC["reward_function()<br/>def reward_function(history)"]
        ADD_METRIC["env.add_metric()<br/>lambda history: ..."]
        ACTION_SPACE["env.action_space.sample()<br/>or custom action"]
    end
    
    subgraph "Parameters"
        POSITIONS["positions parameter<br/>[-1, -0.5, 0, 0.5, 1, ...]"]
        FEES["trading_fees parameter<br/>0.01/100"]
        INTEREST["borrow_interest_rate<br/>0.0003/100"]
        INITIAL["portfolio_initial_value<br/>1000"]
        WINDOWS["windows parameter<br/>5"]
    end
    
    DATA_CONCEPT --> DF
    FEATURES_CONCEPT --> FEATURE_COLS
    ENV_CONCEPT --> GYM_MAKE
    REWARD_CONCEPT --> REWARD_FUNC
    METRICS_CONCEPT --> ADD_METRIC
    AGENT_CONCEPT --> ACTION_SPACE
    
    GYM_MAKE --> POSITIONS
    GYM_MAKE --> FEES
    GYM_MAKE --> INTEREST
    GYM_MAKE --> INITIAL
    GYM_MAKE --> WINDOWS
```

**Diagram**: Mapping Concepts to Code Entities

**Sources**: [examples/example_environnement.py:11-43](), [examples/example_multi_environnement.py:13-41]()

## Common Code Patterns

### Data Loading and Preparation

The examples demonstrate two primary data loading patterns:

**Pattern 1: Direct CSV Loading** (used in single-environment example)
```
df = pd.read_csv("examples/data/BTC_USD-Hourly.csv", ...)
df.sort_index(inplace=True)
df.dropna(inplace=True)
df.drop_duplicates(inplace=True)
```

Reference: [examples/example_environnement.py:11-14]()

**Pattern 2: Pickle File Wildcards** (used in multi-environment example)
```
dataset_dir='./examples/data/*.pkl'
```

Reference: [examples/example_multi_environnement.py:29]()

### Feature Engineering Convention

All examples follow a strict naming convention: feature columns must contain the keyword `"feature"`:

```
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"]/df["close"]
df["feature_high"] = df["high"]/df["close"]
df["feature_low"] = df["low"]/df["close"]
df["feature_volume"] = df["volume"] / df["volume"].rolling(7*24).max()
```

This convention is enforced by the environment and allows automatic detection of observation features.

**Sources**: [examples/example_environnement.py:16-23](), [examples/example_multi_environnement.py:13-20]()

### Custom Reward Functions

Both examples implement identical logarithmic return reward functions:

```python
def reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

The `history` object provides array-like access using `[key, index]` syntax, where negative indices refer to recent timesteps.

**Sources**: [examples/example_environnement.py:27-28](), [examples/example_multi_environnement.py:23-24]()

### Environment Creation

The following table shows the common parameters used across examples:

| Parameter | Single Env Value | Multi Env Value | Purpose |
|-----------|------------------|-----------------|---------|
| `name` | `"BTCUSD"` | Not used | Environment identifier |
| `df` | DataFrame object | Not used | Single dataset source |
| `dataset_dir` | Not used | `'./examples/data/*.pkl'` | Multi-dataset source |
| `preprocess` | Not used | Function | Preprocessing function for datasets |
| `windows` | `5` | `5` | Observation window size |
| `positions` | `[-1, -0.5, 0, 0.5, 1, 1.5, 2]` | Same | Discrete position space |
| `initial_position` | `'random'` | `0` | Starting position |
| `trading_fees` | `0.01/100` | `0.01/100` | 0.01% per trade |
| `borrow_interest_rate` | `0.0003/100` | `0.0003/100` | Borrowing cost per timestep |
| `portfolio_initial_value` | `1000` | `1000` | Initial portfolio value in FIAT |
| `max_episode_duration` | `500` | `500` | Maximum steps per episode |
| `episodes_between_dataset_switch` | Not used | `10` | Dataset rotation frequency |

**Sources**: [examples/example_environnement.py:30-43](), [examples/example_multi_environnement.py:27-41]()

### Adding Custom Metrics

The single environment example demonstrates adding custom metrics using `env.add_metric()`:

```python
env.add_metric('Position Changes', lambda history : np.sum(np.diff(history['position']) != 0))
env.add_metric('Episode Lenght', lambda history : len(history['position']))
```

Metrics are calculated from the `history` object and logged during episode execution.

**Sources**: [examples/example_environnement.py:45-46]()

## Execution Patterns

The following diagram shows the two main execution patterns used in the examples:

```mermaid
flowchart LR
    subgraph "Single Episode Pattern<br/>(example_environnement.py)"
        RESET1["observation, info = env.reset()"]
        LOOP1["while not done and not truncated:"]
        STEP1["env.step(action)"]
        
        RESET1 --> LOOP1
        LOOP1 --> STEP1
        STEP1 --> LOOP1
    end
    
    subgraph "Continuous Training Pattern<br/>(example_multi_environnement.py)"
        OUTER["while True:"]
        RESET2["observation, info = env.reset()"]
        INNER["while not truncated:"]
        STEP2["env.step(action)"]
        
        OUTER --> RESET2
        RESET2 --> INNER
        INNER --> STEP2
        STEP2 --> INNER
        INNER --> OUTER
    end
```

**Diagram**: Episode Execution Patterns

**Pattern 1 (Single Episode)**: Executes one episode then terminates. Suitable for testing and debugging.

Reference: [examples/example_environnement.py:48-54]()

**Pattern 2 (Continuous Training)**: Continuously resets and runs episodes. Suitable for long training runs with dataset rotation.

Reference: [examples/example_multi_environnement.py:44-49]()

**Sources**: [examples/example_environnement.py:48-54](), [examples/example_multi_environnement.py:44-49]()

## Action Selection

The examples demonstrate random action selection using the Gymnasium API:

```python
action = env.action_space.sample()
```

This is suitable for testing the environment. In practice, this would be replaced with:
- RL agent policy: `action = agent.predict(observation)`
- Manual input: `action = int(input("Action: "))`
- Custom algorithm: custom decision logic

**Sources**: [examples/example_environnement.py:52](), [examples/example_multi_environnement.py:48]()

## Rendering Episodes

Both examples include commented-out rendering functionality:

```python
# env.save_for_render()
```

When uncommented, this saves episode data to a `.pkl` file that can be visualized using the `Renderer` system. The rendering is decoupled from training to avoid performance overhead.

**Sources**: [examples/example_environnement.py:56](), [examples/example_multi_environnement.py:52]()

## Running the Examples

### Prerequisites

Before running the examples, ensure the following:

1. **Install the library**: `pip install gym-trading-env`
2. **Prepare data**:
   - For single environment: CSV data at `examples/data/BTC_USD-Hourly.csv`
   - For multi-environment: PKL files at `examples/data/*.pkl` (use `example_download.py` script)

### Execution Command

From the repository root:

```bash
# Single environment
python examples/example_environnement.py

# Multi-environment
python examples/example_multi_environnement.py
```

### Expected Output

The examples print observations and info dictionaries during execution:

- **Observations**: NumPy arrays containing feature values from the observation window
- **Info dictionaries**: Episode metrics, portfolio state, and custom metric values
- **Printed at each step**: Observation array showing the current market state

**Sources**: [examples/example_environnement.py:50-54](), [examples/example_multi_environnement.py:44-49]()

## Integration with RL Frameworks

While the examples use random action selection, they demonstrate the standard Gymnasium interface that works with any RL framework:

```
observation, info = env.reset()
action = <policy decision>  # Replace with RL agent
observation, reward, done, truncated, info = env.step(action)
```

For framework-specific integration examples, see:
- Stable-Baselines3: [Stable-Baselines3](#12.1)
- Ray RLlib: [Ray RLlib](#12.2)
- Custom algorithms: [Custom RL Algorithms](#12.3)

**Sources**: [examples/example_environnement.py:48-54](), [examples/example_multi_environnement.py:44-49]()

## Summary

The example scripts demonstrate:

1. **Data Management**: CSV loading with preprocessing, or wildcard PKL file loading
2. **Feature Engineering**: Convention-based feature naming with `"feature"` keyword
3. **Environment Configuration**: Comprehensive parameter setup for trading simulation
4. **Custom Components**: Reward functions and metrics using the `history` object
5. **Execution Patterns**: Single episode testing and continuous training loops
6. **Framework Compatibility**: Standard Gymnasium API for RL framework integration

These patterns provide templates that can be adapted for custom trading environments and strategies.

**Sources**: [examples/example_environnement.py:1-56](), [examples/example_multi_environnement.py:1-52]()

---

# Page: Single Environment Example

# Single Environment Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [examples/example_environnement.py](examples/example_environnement.py)

</details>



## Purpose and Scope

This page provides a detailed walkthrough of the basic single-dataset environment example located at [examples/example_environnement.py](). This example demonstrates the complete workflow for creating and running a `TradingEnv` with a single cryptocurrency dataset, including data loading, feature engineering, custom reward functions, and metric tracking.

For introductory guidance, see [Quick Start Tutorial](#2.2). For multi-dataset scenarios, see [Multi-Environment Example](#10.2). For parallel execution, see [Vectorized Environment Example](#10.3). For comprehensive parameter documentation, see [TradingEnv API](#9.1).

---

## Example Overview

The single environment example implements a complete reinforcement learning trading scenario using Bitcoin/USD hourly data. The workflow includes data preprocessing, custom feature engineering, reward function definition, environment configuration, and episode execution with random actions.

**Sources:** [examples/example_environnement.py:1-56]()

### Key Components

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| Data Loading | Import and clean historical OHLCV data | [examples/example_environnement.py:11-14]() |
| Feature Engineering | Create observation features from raw data | [examples/example_environnement.py:16-23]() |
| Reward Function | Define custom profit calculation | [examples/example_environnement.py:27-28]() |
| Environment Creation | Configure `TradingEnv` with `gym.make()` | [examples/example_environnement.py:30-43]() |
| Metric Tracking | Add custom performance metrics | [examples/example_environnement.py:45-46]() |
| Episode Execution | Run environment loop with agent | [examples/example_environnement.py:48-54]() |

**Sources:** [examples/example_environnement.py:1-56]()

---

## System Architecture

```mermaid
flowchart TD
    CSV["BTC_USD-Hourly.csv<br/>Raw Market Data"]
    LOAD["pd.read_csv()<br/>Data Loading"]
    CLEAN["Data Cleaning<br/>sort, dropna, drop_duplicates"]
    FEATURES["Feature Engineering<br/>feature_* columns"]
    DF["DataFrame<br/>OHLCV + Features"]
    
    REWARD["reward_function()<br/>Custom Reward Logic"]
    
    MAKE["gym.make('TradingEnv')<br/>Environment Factory"]
    ENV["TradingEnv Instance<br/>Configured Environment"]
    
    METRICS["env.add_metric()<br/>Custom Metrics"]
    
    RESET["env.reset()<br/>Initialize Episode"]
    STEP["env.step(action)<br/>Execute Action Loop"]
    
    AGENT["env.action_space.sample()<br/>Random Agent"]
    
    CSV --> LOAD
    LOAD --> CLEAN
    CLEAN --> FEATURES
    FEATURES --> DF
    
    DF --> MAKE
    REWARD --> MAKE
    MAKE --> ENV
    ENV --> METRICS
    METRICS --> RESET
    RESET --> STEP
    AGENT --> STEP
    STEP -->|"done or truncated"| STEP
```

**Sources:** [examples/example_environnement.py:1-56]()

---

## Step-by-Step Walkthrough

### Step 1: Data Loading and Preprocessing

The example begins by loading Bitcoin/USD hourly data from a CSV file and performing essential data cleaning operations.

```python
# examples/example_environnement.py:11-14
df = pd.read_csv("examples/data/BTC_USD-Hourly.csv", parse_dates=["date"], index_col= "date")
df.sort_index(inplace= True)
df.dropna(inplace= True)
df.drop_duplicates(inplace=True)
```

#### Required Data Structure

| Requirement | Specification |
|-------------|---------------|
| Index | `DatetimeIndex` (ascending order) |
| Required Column | `close` - closing price |
| Optional Columns | `open`, `high`, `low`, `volume` - for rendering |
| Format | Pandas DataFrame |

The data must be sorted chronologically and cleaned of missing values and duplicates to ensure consistent environment behavior.

**Sources:** [examples/example_environnement.py:11-14](), [docs/source/rl_tutorial.rst:49-62]()

---

### Step 2: Feature Engineering

The environment identifies observation features by column name convention: any column containing the keyword `"feature"` becomes part of the observation space.

```python
# examples/example_environnement.py:18-23
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"]/df["close"]
df["feature_high"] = df["high"]/df["close"]
df["feature_low"] = df["low"]/df["close"]
df["feature_volume"] = df["Volume USD"] / df["Volume USD"].rolling(7*24).max()
df.dropna(inplace= True)
```

#### Feature Definitions

```mermaid
flowchart LR
    subgraph "Static Features (Pre-computed)"
        FC["feature_close<br/>price change %"]
        FO["feature_open<br/>open/close ratio"]
        FH["feature_high<br/>high/close ratio"]
        FL["feature_low<br/>low/close ratio"]
        FV["feature_volume<br/>normalized volume"]
    end
    
    subgraph "Dynamic Features (Runtime)"
        DF1["position<br/>current position"]
        DF2["real_position<br/>actual portfolio state"]
    end
    
    RAW["Raw OHLCV Data"] --> FC
    RAW --> FO
    RAW --> FH
    RAW --> FL
    RAW --> FV
    
    FC --> OBS["Observation Vector"]
    FO --> OBS
    FH --> OBS
    FL --> OBS
    FV --> OBS
    DF1 --> OBS
    DF2 --> OBS
```

| Feature Name | Calculation | Purpose |
|--------------|-------------|---------|
| `feature_close` | `close[t] / close[t-1] - 1` | Price momentum |
| `feature_open` | `open[t] / close[t]` | Opening gap |
| `feature_high` | `high[t] / close[t]` | Intraday high range |
| `feature_low` | `low[t] / close[t]` | Intraday low range |
| `feature_volume` | `volume[t] / max(volume[t-168:t])` | Volume strength (7-day rolling) |

The final `dropna()` removes any rows with incomplete feature calculations (e.g., first row after `pct_change()`).

**Sources:** [examples/example_environnement.py:16-23](), [docs/source/rl_tutorial.rst:88-119]()

---

### Step 3: Custom Reward Function

The example defines a logarithmic return reward function that measures portfolio growth between consecutive timesteps.

```python
# examples/example_environnement.py:27-28
def reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

#### Reward Calculation Flow

```mermaid
flowchart LR
    HIST["History Object<br/>State Tracking"]
    VAL_T["portfolio_valuation[-1]<br/>Current Value"]
    VAL_T1["portfolio_valuation[-2]<br/>Previous Value"]
    
    RATIO["Ratio<br/>V(t) / V(t-1)"]
    LOG["np.log()<br/>Log Return"]
    REWARD["Reward Value"]
    
    HIST --> VAL_T
    HIST --> VAL_T1
    VAL_T --> RATIO
    VAL_T1 --> RATIO
    RATIO --> LOG
    LOG --> REWARD
```

**Formula:** `reward = log(portfolio_valuation_t / portfolio_valuation_t-1)`

This logarithmic formulation provides several advantages:
- Symmetric treatment of gains and losses
- Bounded reward magnitude
- Approximates percentage returns for small changes

The `history` parameter provides indexed access to historical state values. The syntax `history["key", -1]` retrieves the most recent value, `history["key", -2]` retrieves the previous value, etc.

**Sources:** [examples/example_environnement.py:26-28](), [docs/source/rl_tutorial.rst:27-28]()

---

### Step 4: Environment Creation

The environment is instantiated using Gymnasium's factory pattern with `gym.make()`, passing configuration parameters to `TradingEnv`.

```python
# examples/example_environnement.py:30-43
env = gym.make(
    "TradingEnv",
    name= "BTCUSD",
    df = df,
    windows= 5,
    positions = [ -1, -0.5, 0, 0.5, 1, 1.5, 2],
    initial_position = 'random',
    trading_fees = 0.01/100,
    borrow_interest_rate= 0.0003/100,
    reward_function = reward_function,
    portfolio_initial_value = 1000,
    max_episode_duration = 500,
    disable_env_checker= True
)
```

#### Configuration Parameters

```mermaid
graph TB
    subgraph "Core Configuration"
        NAME["name: 'BTCUSD'<br/>Environment Identifier"]
        DF["df: DataFrame<br/>Market Data + Features"]
        WINDOWS["windows: 5<br/>Observation Window Size"]
    end
    
    subgraph "Position Configuration"
        POSITIONS["positions: [-1, -0.5, 0, 0.5, 1, 1.5, 2]<br/>Action Space (7 discrete actions)"]
        INIT_POS["initial_position: 'random'<br/>Episode Start Position"]
    end
    
    subgraph "Economic Parameters"
        FEES["trading_fees: 0.0001<br/>0.01% per trade"]
        BORROW["borrow_interest_rate: 0.000003<br/>0.0003% per step"]
        INITIAL["portfolio_initial_value: 1000<br/>Starting Capital (USD)"]
    end
    
    subgraph "Episode Configuration"
        DURATION["max_episode_duration: 500<br/>Maximum Steps"]
        REWARD["reward_function: custom<br/>Log Return Function"]
    end
    
    MAKE["gym.make('TradingEnv', ...)"] --> NAME
    MAKE --> DF
    MAKE --> WINDOWS
    MAKE --> POSITIONS
    MAKE --> INIT_POS
    MAKE --> FEES
    MAKE --> BORROW
    MAKE --> INITIAL
    MAKE --> DURATION
    MAKE --> REWARD
```

| Parameter | Value | Interpretation |
|-----------|-------|----------------|
| `name` | `"BTCUSD"` | Environment identifier for logging |
| `df` | DataFrame with features | Market data and engineered features |
| `windows` | `5` | Number of timesteps in observation window |
| `positions` | `[-1, -0.5, 0, 0.5, 1, 1.5, 2]` | 7 discrete position levels: -100% SHORT to +200% LONG |
| `initial_position` | `'random'` | Random starting position each episode |
| `trading_fees` | `0.0001` | 0.01% fee on each trade (typical Binance fee) |
| `borrow_interest_rate` | `0.000003` | 0.0003% per hour for borrowed assets |
| `reward_function` | Custom function | Logarithmic portfolio returns |
| `portfolio_initial_value` | `1000` | Starting capital in USD |
| `max_episode_duration` | `500` | Maximum 500 hourly steps (~21 days) |

#### Position Space Interpretation

- **`-1`**: 100% SHORT - Borrow and sell BTC, hold USD
- **`0`**: OUT - 100% in USD (no BTC exposure)
- **`+1`**: LONG - 100% portfolio in BTC
- **`+2`**: 200% LONG - Borrow USD to buy 200% BTC (2x leverage)

**Sources:** [examples/example_environnement.py:30-43](), [docs/source/rl_tutorial.rst:133-144]()

---

### Step 5: Adding Custom Metrics

The example adds two custom metrics to track episode statistics beyond the default portfolio metrics.

```python
# examples/example_environnement.py:45-46
env.add_metric('Position Changes', lambda history : np.sum(np.diff(history['position']) != 0) )
env.add_metric('Episode Lenght', lambda history : len(history['position']) )
```

#### Metric Computation Flow

```mermaid
flowchart TB
    METRIC1["add_metric('Position Changes', ...)"]
    METRIC2["add_metric('Episode Lenght', ...)"]
    
    HIST["History Object<br/>Full Episode Data"]
    
    POS_ARRAY["history['position']<br/>Position Array"]
    DIFF["np.diff()<br/>Consecutive Differences"]
    COUNT["np.sum(... != 0)<br/>Count Non-Zero Changes"]
    
    LENGTH["len(history['position'])<br/>Total Steps"]
    
    EPISODE_END["Episode Termination"]
    PRINT["Episode Summary Output"]
    
    METRIC1 --> HIST
    METRIC2 --> HIST
    
    HIST --> POS_ARRAY
    POS_ARRAY --> DIFF
    DIFF --> COUNT
    
    HIST --> LENGTH
    
    EPISODE_END --> COUNT
    EPISODE_END --> LENGTH
    COUNT --> PRINT
    LENGTH --> PRINT
```

| Metric Name | Lambda Function | Purpose |
|-------------|-----------------|---------|
| Position Changes | `lambda history: np.sum(np.diff(history['position']) != 0)` | Counts how many times the agent changed positions |
| Episode Lenght | `lambda history: len(history['position'])` | Records episode duration in steps |

These metrics are computed at episode end and printed in the summary output. The `add_metric()` method accepts any callable that takes a `history` object and returns a numeric value.

**Sources:** [examples/example_environnement.py:45-46]()

---

### Step 6: Running the Environment

The example executes a single episode using random actions to demonstrate the environment loop.

```python
# examples/example_environnement.py:48-54
done, truncated = False, False
observation, info = env.reset()
print(info)
while not done and not truncated:
    action = env.action_space.sample()
    observation, reward, done, truncated, info = env.step(action)
    print(observation)
```

#### Episode Execution Flow

```mermaid
sequenceDiagram
    participant Agent as Random Agent
    participant Env as TradingEnv
    participant History as History Object
    participant Portfolio as Portfolio Manager
    
    Agent->>Env: reset()
    Env->>History: initialize()
    Env->>Portfolio: initialize(initial_value=1000)
    Env-->>Agent: observation, info
    
    loop Until done or truncated
        Agent->>Agent: action = action_space.sample()
        Agent->>Env: step(action)
        Env->>Portfolio: update_position(positions[action])
        Portfolio->>Portfolio: calculate fees & interest
        Env->>History: log(position, valuation, etc.)
        Env->>Env: calculate reward(history)
        Env->>Env: check termination
        Env-->>Agent: observation, reward, done, truncated, info
    end
    
    Env->>Env: compute metrics
    Env->>Env: print episode summary
```

#### Episode Lifecycle

1. **Reset Phase** ([examples/example_environnement.py:49]()):
   - Initializes `History` and `Portfolio` objects
   - Sets random initial position
   - Returns first observation and info dict

2. **Step Loop** ([examples/example_environnement.py:51-53]()):
   - Agent samples random action index (0-6)
   - Environment maps action to position value
   - Portfolio updates with fees and interest
   - Reward computed using custom function
   - Termination checked (max duration or portfolio depletion)

3. **Termination** (implicit):
   - Episode ends when `done=True` or `truncated=True`
   - Custom metrics computed and printed
   - Summary includes market return vs. portfolio return

#### Return Values

| Variable | Type | Contents |
|----------|------|----------|
| `observation` | `np.ndarray` | Feature window (shape: `[windows, num_features]`) |
| `reward` | `float` | Logarithmic portfolio return |
| `done` | `bool` | `True` if episode naturally completed (max steps) |
| `truncated` | `bool` | `True` if episode terminated early (e.g., bankruptcy) |
| `info` | `dict` | Episode metadata and statistics |

**Sources:** [examples/example_environnement.py:48-54](), [docs/source/rl_tutorial.rst:146-167]()

---

## Complete Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Data Preparation"
        CSV["BTC_USD-Hourly.csv"]
        LOAD["pd.read_csv()<br/>parse_dates=['date']<br/>index_col='date'"]
        CLEAN["Data Cleaning<br/>sort_index()<br/>dropna()<br/>drop_duplicates()"]
        FEATURE["Feature Engineering<br/>feature_close<br/>feature_open<br/>feature_high<br/>feature_low<br/>feature_volume"]
        DF_CLEAN["dropna()<br/>Remove incomplete rows"]
        DF_FINAL["Final DataFrame"]
        
        CSV --> LOAD
        LOAD --> CLEAN
        CLEAN --> FEATURE
        FEATURE --> DF_CLEAN
        DF_CLEAN --> DF_FINAL
    end
    
    subgraph "Environment Configuration"
        REWARD_DEF["def reward_function(history):<br/>log return calculation"]
        MAKE["gym.make('TradingEnv',<br/>name, df, windows,<br/>positions, fees, ...)"]
        ENV_INST["TradingEnv Instance"]
        ADD_METRICS["env.add_metric()<br/>Position Changes<br/>Episode Lenght"]
        
        DF_FINAL --> MAKE
        REWARD_DEF --> MAKE
        MAKE --> ENV_INST
        ENV_INST --> ADD_METRICS
    end
    
    subgraph "Episode Execution"
        RESET["env.reset()"]
        SAMPLE["env.action_space.sample()"]
        STEP["env.step(action)"]
        CHECK{"done or<br/>truncated?"}
        SUMMARY["Episode Summary<br/>Metrics Output"]
        
        ADD_METRICS --> RESET
        RESET --> SAMPLE
        SAMPLE --> STEP
        STEP --> CHECK
        CHECK -->|No| SAMPLE
        CHECK -->|Yes| SUMMARY
    end
    
    subgraph "Internal State Management"
        HISTORY["History Object<br/>portfolio_valuation<br/>position<br/>trades"]
        PORTFOLIO["Portfolio Object<br/>Asset balances<br/>Borrowed amounts"]
        
        STEP --> HISTORY
        STEP --> PORTFOLIO
        HISTORY --> REWARD_DEF
    end
```

**Sources:** [examples/example_environnement.py:1-56]()

---

## Code Entity Reference

This example demonstrates the following key code entities:

| Code Entity | Type | Location | Usage in Example |
|-------------|------|----------|------------------|
| `TradingEnv` | Class | `gym_trading_env.environments` | Environment class registered with Gymnasium |
| `gym.make()` | Function | `gymnasium` | Factory for creating environment instances |
| `env.reset()` | Method | `TradingEnv` | Initialize episode, return first observation |
| `env.step()` | Method | `TradingEnv` | Execute action, return transition tuple |
| `env.action_space.sample()` | Method | `gymnasium.Space` | Generate random action for testing |
| `env.add_metric()` | Method | `TradingEnv` | Register custom metric function |
| `env.save_for_render()` | Method | `TradingEnv` | Save episode logs (commented out) |
| `History` | Object | Injected into reward/metric functions | Access historical state values |

**Sources:** [examples/example_environnement.py:1-56]()

---

## Expected Output

When executed, the example produces console output including:

1. **Info dictionary** after reset (line 50)
2. **Observation arrays** for each step (line 54)
3. **Episode summary** with metrics:
   - Market Return (buy-and-hold BTC performance)
   - Portfolio Return (agent's trading performance)
   - Position Changes (custom metric)
   - Episode Lenght (custom metric)

Example summary output (from tutorial):
```
Market Return : 423.10%   |   Portfolio Return : -98.28%
```

The negative portfolio return demonstrates that random actions perform poorly compared to simple buy-and-hold strategy, establishing a baseline for RL agent training.

**Sources:** [examples/example_environnement.py:48-56](), [docs/source/rl_tutorial.rst:161-167]()

---

## Optional: Saving for Visualization

The example includes a commented line for saving episode data for later visualization:

```python
# examples/example_environnement.py:56
# env.save_for_render()
```

When uncommented, this method serializes the complete episode history to a `.pkl` file in the `render_logs` directory. These logs can be loaded by the `Renderer` class to generate interactive web-based visualizations. For details on rendering, see [Renderer System](#7.1).

**Sources:** [examples/example_environnement.py:56](), [docs/source/rl_tutorial.rst:167]()

---

# Page: Multi-Environment Example

# Multi-Environment Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/multi_datasets.rst](docs/source/multi_datasets.rst)
- [examples/example_multi_environnement.py](examples/example_multi_environnement.py)

</details>



## Purpose and Scope

This page walks through the complete multi-dataset environment example provided in the repository, demonstrating how to use `MultiDatasetTradingEnv` for training RL agents across multiple market datasets. The example illustrates preprocessing, custom reward functions, environment configuration, and the training loop.

For conceptual information about multi-dataset training, see [Multi-Dataset Training](#6.1). For API details, see [MultiDatasetTradingEnv API](#9.2). For the basic single-dataset example, see [Single Environment Example](#10.1).

---

## Example Overview

The multi-environment example demonstrates training an RL agent on multiple cryptocurrency datasets simultaneously to prevent overfitting. The example uses a glob pattern to load multiple `.pkl` files, applies a preprocessing function to generate features, implements a custom log-return reward function, and runs a continuous training loop.

**Example File Location**: [examples/example_multi_environnement.py:1-52]()

### Key Features Demonstrated

| Feature | Implementation | Lines |
|---------|---------------|-------|
| Dataset Loading | Glob pattern `'./examples/data/*.pkl'` | [examples/example_multi_environnement.py:29]() |
| Preprocessing | `preprocess()` function for feature engineering | [examples/example_multi_environnement.py:13-20]() |
| Custom Rewards | `reward_function()` using history object | [examples/example_multi_environnement.py:23-24]() |
| Position Diversity | 7 positions from -1 (full SHORT) to +2 (2x LONG) | [examples/example_multi_environnement.py:32]() |
| Dataset Switching | Automatic dataset rotation every 10 episodes | [examples/example_multi_environnement.py:39]() |

**Sources**: [examples/example_multi_environnement.py:1-52](), [docs/source/multi_datasets.rst:1-85]()

---

## Example Data Flow

```mermaid
flowchart TB
    subgraph "Data Input"
        DATA_DIR["'./examples/data/*.pkl'<br/>Multiple Dataset Files"]
        GLOB["Glob Pattern Matching"]
    end
    
    subgraph "Preprocessing Phase"
        RAW_DF["Raw DataFrame<br/>(timestamp, OHLCV)"]
        PREPROCESS_FN["preprocess() function"]
        FEATURE_DF["Feature DataFrame<br/>(feature_close, feature_open, etc.)"]
    end
    
    subgraph "Environment Creation"
        MULTI_ENV["MultiDatasetTradingEnv<br/>gym.make()"]
        CONFIG["Configuration<br/>windows=5, positions=7,<br/>fees, interest, etc."]
    end
    
    subgraph "Training Loop"
        RESET["env.reset()<br/>Loads dataset"]
        STEP["env.step(action)<br/>Executes trade"]
        REWARD_FN["reward_function()<br/>Log portfolio return"]
        HISTORY["History Object<br/>portfolio_valuation tracking"]
        SWITCH["Dataset Switch<br/>Every 10 episodes"]
    end
    
    DATA_DIR --> GLOB
    GLOB --> RAW_DF
    RAW_DF --> PREPROCESS_FN
    PREPROCESS_FN --> FEATURE_DF
    FEATURE_DF --> MULTI_ENV
    CONFIG --> MULTI_ENV
    
    MULTI_ENV --> RESET
    RESET --> STEP
    STEP --> REWARD_FN
    REWARD_FN --> HISTORY
    HISTORY --> STEP
    STEP --> SWITCH
    SWITCH --> RESET
```

**Sources**: [examples/example_multi_environnement.py:1-52](), [docs/source/multi_datasets.rst:17-85]()

---

## Code Structure

```mermaid
graph TB
    subgraph "Import Section"
        IMPORTS["sys, pandas, numpy,<br/>gymnasium, gym_trading_env"]
    end
    
    subgraph "Function Definitions"
        PREPROCESS["preprocess(df)<br/>Lines 13-20"]
        REWARD["reward_function(history)<br/>Lines 23-24"]
    end
    
    subgraph "Environment Setup"
        GYM_MAKE["gym.make()<br/>Lines 27-41"]
        PARAMS["Environment Parameters<br/>dataset_dir, preprocess,<br/>windows, positions, fees, etc."]
    end
    
    subgraph "Training Loop"
        OUTER_LOOP["while True<br/>Line 44"]
        RESET_CALL["env.reset()<br/>Line 46"]
        INNER_LOOP["while not truncated<br/>Line 47"]
        SAMPLE["env.action_space.sample()<br/>Line 48"]
        STEP_CALL["env.step(action)<br/>Line 49"]
    end
    
    subgraph "Optional"
        RENDER_SAVE["env.save_for_render()<br/>Line 52 (commented)"]
    end
    
    IMPORTS --> PREPROCESS
    IMPORTS --> REWARD
    PREPROCESS --> GYM_MAKE
    REWARD --> GYM_MAKE
    PARAMS --> GYM_MAKE
    GYM_MAKE --> OUTER_LOOP
    OUTER_LOOP --> RESET_CALL
    RESET_CALL --> INNER_LOOP
    INNER_LOOP --> SAMPLE
    SAMPLE --> STEP_CALL
    STEP_CALL --> INNER_LOOP
    STEP_CALL -.-> RENDER_SAVE
```

**Sources**: [examples/example_multi_environnement.py:1-52]()

---

## Preprocessing Function

The `preprocess()` function transforms raw OHLCV data into engineered features suitable for agent observations. All feature columns must contain the keyword `'feature'` in their name for the environment to recognize them as observation components.

**Implementation**: [examples/example_multi_environnement.py:13-20]()

### Feature Engineering Logic

| Feature Column | Calculation | Purpose |
|----------------|-------------|---------|
| `feature_close` | `close.pct_change()` | Price momentum (percentage change) |
| `feature_open` | `open / close` | Open-to-close ratio |
| `feature_high` | `high / close` | High-to-close ratio |
| `feature_low` | `low / close` | Low-to-close ratio |
| `feature_volume` | `volume / volume.rolling(7*24).max()` | Normalized volume (7-day max) |

### Feature Normalization Strategy

The preprocessing implements a mixed normalization approach:
- **Percentage change**: `feature_close` captures relative price movement
- **Ratio normalization**: Price ratios (`feature_open`, `feature_high`, `feature_low`) are scale-invariant
- **Rolling window normalization**: Volume is normalized against a 7-day (168-hour) maximum

**Note**: [examples/example_multi_environnement.py:19]() includes `df.dropna(inplace=True)` to remove NaN values created by `pct_change()` and `rolling()` operations.

**Sources**: [examples/example_multi_environnement.py:13-20](), [docs/source/multi_datasets.rst:39-63]()

---

## Custom Reward Function

The example implements a log-return reward function that calculates the logarithmic portfolio return between consecutive timesteps.

**Implementation**: [examples/example_multi_environnement.py:23-24]()

```python
def reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

### Reward Calculation Details

| Component | Description |
|-----------|-------------|
| `history["portfolio_valuation", -1]` | Current portfolio value at timestep `t` |
| `history["portfolio_valuation", -2]` | Previous portfolio value at timestep `t-1` |
| `np.log(...)` | Logarithmic transformation for numerical stability |
| Result | Log-return: `log(V_t / V_{t-1})` |

### Advantages of Log Returns

1. **Symmetry**: Equal magnitude gains and losses have equal absolute log returns
2. **Time-additivity**: Log returns can be summed across timesteps
3. **Numerical stability**: Avoids extreme values from percentage returns
4. **Standard in finance**: Common metric for portfolio performance

**Sources**: [examples/example_multi_environnement.py:22-24]()

---

## Environment Configuration

The environment is created using `gym.make()` with the `MultiDatasetTradingEnv` identifier and extensive configuration parameters.

**Configuration**: [examples/example_multi_environnement.py:27-41]()

### Parameter Breakdown

```mermaid
graph LR
    subgraph "Data Configuration"
        DATASET["dataset_dir<br/>'./examples/data/*.pkl'"]
        PREPROC["preprocess<br/>preprocess function"]
        WINDOWS["windows=5<br/>Observation window size"]
    end
    
    subgraph "Position Configuration"
        POSITIONS["positions<br/>[-1, -0.5, 0, 0.5, 1, 1.5, 2]"]
        INITIAL["initial_position=0<br/>Start neutral"]
    end
    
    subgraph "Cost Configuration"
        FEES["trading_fees<br/>0.01% = 0.0001"]
        INTEREST["borrow_interest_rate<br/>0.0003% per hour"]
    end
    
    subgraph "Episode Configuration"
        INITIAL_VAL["portfolio_initial_value<br/>1000 USD"]
        MAX_DUR["max_episode_duration<br/>500 timesteps"]
        SWITCH["episodes_between_dataset_switch<br/>10 episodes"]
    end
    
    subgraph "Custom Functions"
        REWARD_CFG["reward_function<br/>reward_function()"]
    end
```

### Detailed Parameter Table

| Parameter | Value | Description |
|-----------|-------|-------------|
| `dataset_dir` | `'./examples/data/*.pkl'` | Glob pattern matching all pickle files in data directory |
| `preprocess` | `preprocess` function | Applied to each dataset before use |
| `windows` | `5` | Number of historical timesteps in observation |
| `positions` | `[-1, -0.5, 0, 0.5, 1, 1.5, 2]` | 7 discrete position levels (short to leveraged long) |
| `initial_position` | `0` | Start with no position (neutral) |
| `trading_fees` | `0.0001` (0.01%) | Cost per trade as fraction of trade value |
| `borrow_interest_rate` | `0.000003` (0.0003%) | Hourly interest rate for borrowed assets |
| `reward_function` | `reward_function` | Custom log-return calculation |
| `portfolio_initial_value` | `1000` | Starting capital in USD |
| `max_episode_duration` | `500` | Maximum timesteps per episode |
| `episodes_between_dataset_switch` | `10` | Dataset rotation frequency |

### Position System Explanation

The 7-position action space enables diverse trading strategies:

| Action Index | Position Value | Interpretation |
|--------------|----------------|----------------|
| 0 | `-1.0` | Full SHORT (100% short) |
| 1 | `-0.5` | Half SHORT (50% short) |
| 2 | `0.0` | NEUTRAL (no position) |
| 3 | `0.5` | Half LONG (50% long) |
| 4 | `1.0` | Full LONG (100% long) |
| 5 | `1.5` | Leveraged LONG (150% long) |
| 6 | `2.0` | 2x Leveraged LONG (200% long) |

**Sources**: [examples/example_multi_environnement.py:27-41](), [docs/source/multi_datasets.rst:17-39]()

---

## Training Loop Structure

The example uses a nested loop structure for continuous training across multiple episodes and datasets.

**Training Loop**: [examples/example_multi_environnement.py:44-49]()

### Loop Architecture

```mermaid
flowchart TD
    START["Start Training<br/>Line 44: while True"]
    RESET["Episode Start<br/>Line 46: observation, info = env.reset()"]
    CHECK_TRUNCATED["Check Truncation<br/>Line 47: while not truncated"]
    SAMPLE_ACTION["Sample Action<br/>Line 48: action = env.action_space.sample()"]
    STEP["Execute Step<br/>Line 49: step(action)"]
    RECEIVE["Receive Feedback<br/>observation, reward, done, truncated, info"]
    
    START --> RESET
    RESET --> CHECK_TRUNCATED
    CHECK_TRUNCATED -->|"Not truncated"| SAMPLE_ACTION
    SAMPLE_ACTION --> STEP
    STEP --> RECEIVE
    RECEIVE --> CHECK_TRUNCATED
    CHECK_TRUNCATED -->|"Truncated"| RESET
```

### Loop Mechanics

**Outer Loop** (Infinite): [examples/example_multi_environnement.py:44]()
- Runs indefinitely (`while True`)
- Each iteration represents a complete episode
- Dataset switches automatically every 10 episodes (configured by `episodes_between_dataset_switch`)

**Episode Initialization**: [examples/example_multi_environnement.py:45-46]()
- Sets `truncated = False` to initialize episode state
- Calls `env.reset()` which:
  - Selects a dataset (rotating based on `episodes_between_dataset_switch`)
  - Returns initial `observation` and `info` dictionary

**Inner Loop** (Episode Execution): [examples/example_multi_environnement.py:47-49]()
- Continues until `truncated` becomes `True`
- **Action Selection**: Uses `env.action_space.sample()` for random exploration
  - In practice, replace with trained policy: `action = agent.predict(observation)`
- **Step Execution**: Calls `env.step(action)` which returns:
  - `observation`: Next state (windowed features)
  - `reward`: Log-return from custom `reward_function`
  - `done`: Episode termination flag (not used in this example)
  - `truncated`: Episode timeout flag (`True` after `max_episode_duration`)
  - `info`: Additional diagnostic information

**Sources**: [examples/example_multi_environnement.py:44-49](), [docs/source/multi_datasets.rst:67-84]()

---

## Dataset Switching Mechanism

```mermaid
sequenceDiagram
    participant Loop as "Training Loop"
    participant Env as "MultiDatasetTradingEnv"
    participant Datasets as "Dataset Collection"
    
    Note over Env: episodes_between_dataset_switch = 10
    
    Loop->>Env: reset() [Episode 1]
    Env->>Datasets: Load Dataset A
    Datasets-->>Env: Return Dataset A
    Note over Env: Train for 1 episode
    
    Loop->>Env: reset() [Episode 2-9]
    Note over Env: Continue with Dataset A<br/>(same dataset)
    
    Loop->>Env: reset() [Episode 10]
    Note over Env: Still Dataset A<br/>(10th episode)
    
    Loop->>Env: reset() [Episode 11]
    Env->>Datasets: Switch to Dataset B
    Datasets-->>Env: Return Dataset B
    Note over Env: Train for 10 episodes
    
    Loop->>Env: reset() [Episode 21]
    Env->>Datasets: Switch to Dataset C
    Datasets-->>Env: Return Dataset C
```

The `episodes_between_dataset_switch=10` parameter means the environment uses the same dataset for 10 consecutive episodes before rotating to the next dataset in the collection. This provides stability for the agent while still ensuring diversity across training.

**Sources**: [examples/example_multi_environnement.py:39](), [docs/source/multi_datasets.rst:72-75]()

---

## Optional Rendering

The example includes a commented-out rendering call for visualization after training.

**Render Setup**: [examples/example_multi_environnement.py:51-52]()

```python
# Render
# env.save_for_render()
```

To enable visualization:
1. Uncomment `env.save_for_render()` before or after the training loop
2. Run the example to generate episode log files
3. Use the `Renderer` class to visualize results in a web interface

For details on the rendering system, see [Renderer System](#7.1) and [Saving Episode Logs](#7.2).

**Sources**: [examples/example_multi_environnement.py:51-52]()

---

## Key Differences from Single Environment

| Aspect | Single Environment ([#10.1](#10.1)) | Multi-Environment (This Example) |
|--------|-------------------------------------|----------------------------------|
| **Environment Class** | `TradingEnv` | `MultiDatasetTradingEnv` |
| **Dataset Input** | Single DataFrame via `df` parameter | Multiple files via `dataset_dir` glob pattern |
| **Preprocessing** | Manual (pre-load) | Automatic via `preprocess` parameter |
| **Dataset Diversity** | One market period | Multiple markets/periods |
| **Overfitting Risk** | Higher (limited data) | Lower (dataset rotation) |
| **Configuration Param** | - | `episodes_between_dataset_switch` |
| **Use Case** | Quick testing, single-market focus | Production training, generalization |

**Sources**: [examples/example_multi_environnement.py:1-52](), [docs/source/multi_datasets.rst:1-85]()

---

## Prerequisites

Before running this example:

1. **Download Data**: Execute the data download script first
   - Script location: `examples/example_download.py`
   - Warning at [examples/example_multi_environnement.py:9]()
   - See [Downloading Market Data](#4.1) for details

2. **Data Directory**: Ensure `./examples/data/` contains multiple `.pkl` files
   - Each file should be a raw OHLCV DataFrame
   - Files will be matched by the glob pattern `'./examples/data/*.pkl'`

3. **Dependencies**: Install required packages
   - `gymnasium`, `gym_trading_env`, `pandas`, `numpy`
   - See [Installation](#2.1) for setup instructions

**Sources**: [examples/example_multi_environnement.py:1-10]()

---

## Running the Example

To execute the multi-environment example:

```bash
# Navigate to repository root
cd gym-trading-env

# Download data first (if not done already)
python examples/example_download.py

# Run the multi-environment example
python examples/example_multi_environnement.py
```

The example runs indefinitely (`while True` loop). Terminate with `Ctrl+C` when desired. The infinite loop allows continuous training across dataset rotations for as long as needed.

**Sources**: [examples/example_multi_environnement.py:44-49]()

---

# Page: Vectorized Environment Example

# Vectorized Environment Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/vectorize_env.rst](docs/source/vectorize_env.rst)
- [src/gym_trading_env/downloader.py](src/gym_trading_env/downloader.py)

</details>



## Purpose and Scope

This page provides a practical walkthrough of using vectorized environments with Gym-Trading-Env to execute multiple trading environments in parallel. Vectorization enables simultaneous training across multiple environment instances, providing diverse data streams and accelerating learning.

This example focuses on the practical implementation details. For conceptual background on vectorized environments, see [Vectorized Environments](#6.2). For basic environment usage, see [Single Environment Example](#10.1) and [Multi-Environment Example](#10.2).

## Overview: Vectorized Environment Architecture

The following diagram illustrates how `gym.vector.make()` wraps multiple `MultiDatasetTradingEnv` instances for parallel execution:

```mermaid
graph TB
    subgraph "External Layer"
        USER["RL Agent"]
        ACTIONS["actions: list[int]<br/>[0, 0, 0]"]
        OBS["observations: np.ndarray<br/>shape (num_envs, obs_dim)"]
    end
    
    subgraph "Vectorization Layer"
        VECTOR["gym.vector.AsyncVectorEnv<br/>or gym.vector.SyncVectorEnv"]
    end
    
    subgraph "Environment Instances"
        ENV1["MultiDatasetTradingEnv<br/>Instance 0"]
        ENV2["MultiDatasetTradingEnv<br/>Instance 1"]
        ENV3["MultiDatasetTradingEnv<br/>Instance 2"]
    end
    
    subgraph "Data Sources"
        DATASET1["Dataset A<br/>BTC-USDT"]
        DATASET2["Dataset B<br/>ETH-USDT"]
        DATASET3["Dataset C<br/>BTC-USDT"]
    end
    
    USER -->|"step(actions)"| VECTOR
    VECTOR -->|"action[0]"| ENV1
    VECTOR -->|"action[1]"| ENV2
    VECTOR -->|"action[2]"| ENV3
    
    ENV1 -->|"obs[0], reward[0], done[0]"| VECTOR
    ENV2 -->|"obs[1], reward[1], done[1]"| VECTOR
    ENV3 -->|"obs[2], reward[2], done[2]"| VECTOR
    
    VECTOR -->|"stacked observations"| OBS
    OBS --> USER
    
    DATASET1 --> ENV1
    DATASET2 --> ENV2
    DATASET3 --> ENV3
```

**Sources:** [docs/source/vectorize_env.rst:1-66]()

## Creating Vectorized Environments

### Using gym.vector.make()

The standard approach uses `gym.vector.make()` to create parallel environment instances. This method automatically handles process/thread management:

```python
import gymnasium as gym
import gym_trading_env

if __name__ == "__main__":
    envs = gym.vector.make(
        "MultiDatasetTradingEnv",
        dataset_dir="preprocessed_data",
        num_envs=3
    )
    observation, info = envs.reset()
```

The `num_envs` parameter specifies the number of parallel environment instances. Each instance independently samples from the dataset directory specified by `dataset_dir`.

**Important:** The `if __name__ == "__main__":` guard is required when using parallel execution. Without it, you may encounter multiprocessing errors due to recursive process spawning.

**Sources:** [docs/source/vectorize_env.rst:11-22](), [docs/source/vectorize_env.rst:35-37]()

### Environment Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant gym_vector["gym.vector.make()"]
    participant Env1["MultiDatasetTradingEnv[0]"]
    participant Env2["MultiDatasetTradingEnv[1]"]
    participant Env3["MultiDatasetTradingEnv[2]"]
    
    User->>gym_vector: "make('MultiDatasetTradingEnv', num_envs=3)"
    gym_vector->>Env1: "__init__(dataset_dir)"
    Env1-->>Env1: "Sample random dataset"
    gym_vector->>Env2: "__init__(dataset_dir)"
    Env2-->>Env2: "Sample random dataset"
    gym_vector->>Env3: "__init__(dataset_dir)"
    Env3-->>Env3: "Sample random dataset"
    gym_vector-->>User: "AsyncVectorEnv wrapping 3 envs"
    
    User->>gym_vector: "reset()"
    gym_vector->>Env1: "reset()"
    gym_vector->>Env2: "reset()"
    gym_vector->>Env3: "reset()"
    Env1-->>gym_vector: "obs[0], info[0]"
    Env2-->>gym_vector: "obs[1], info[1]"
    Env3-->>gym_vector: "obs[2], info[2]"
    gym_vector-->>User: "stacked obs array, merged info"
```

**Sources:** [docs/source/vectorize_env.rst:16-21]()

## Understanding Vectorized Output Format

### Observation Array Structure

When `reset()` is called on vectorized environments, observations are returned as a stacked NumPy array with shape `(num_envs, observation_dim)`:

```python
(array([[4.1329634e-04, 9.9952787e-01, 1.0001770e+00, 9.9935079e-01,
        2.4035616e-02, 0.0000000e+00],
       [4.2866479e-04, 9.9957150e-01, 1.0002638e+00, 9.9926108e-01,
        1.8846054e-01, 0.0000000e+00],
       [7.6002884e-04, 9.9924058e-01, 1.0001662e+00, 9.9836242e-01,
        7.7975184e-02, 0.0000000e+00]], dtype=float32), {...})
```

Each row represents the observation from one environment instance. In this example with 3 environments, the array has shape `(3, 6)`, where 6 is the observation dimension.

**Sources:** [docs/source/vectorize_env.rst:25-33]()

### Info Dictionary Structure

The `info` dictionary aggregates metadata from all environments. Each key maps to a NumPy array or list with `num_envs` elements:

| Key Pattern | Type | Shape | Description |
|------------|------|-------|-------------|
| `step` | `np.ndarray` | `(num_envs,)` | Current step index per environment |
| `date` | `np.ndarray` | `(num_envs,)` | Current timestamp per environment |
| `position` | `np.ndarray` | `(num_envs,)` | Current position per environment |
| `data_*` | `np.ndarray` | `(num_envs,)` | Market data fields (open, close, high, low, volume) |
| `portfolio_*` | `np.ndarray` | `(num_envs,)` | Portfolio state fields (valuation, distributions) |
| `reward` | `np.ndarray` | `(num_envs,)` | Reward value per environment |
| `_*` | `np.ndarray` | `(num_envs,)` | Boolean mask indicating if field changed this step |

Example structure:

```python
{
    'step': array([0, 0, 0]),
    '_step': array([True, True, True]),
    'date': array([Timestamp('2023-01-07 23:00:00'), ...]),
    'position': array([0, 0, 0]),
    'portfolio_valuation': array([1000., 1000., 1000.]),
    'reward': array([0, 0, 0])
}
```

**Sources:** [docs/source/vectorize_env.rst:25-33]()

## Running Vectorized Environments

### Step Loop Implementation

The vectorized step loop requires actions as a list or array with length `num_envs`:

```python
observation, info = envs.reset()
while True:
    actions = [0, 0, 0]  # 3-element list for 3 environments
    observation, reward, done, truncated, info = envs.step(actions)
    
    # Process vectorized outputs
    for i in range(num_envs):
        if done[i]:
            print(f"Environment {i} terminated")
```

Each element in the `actions` list is sent to the corresponding environment instance. The returned arrays contain results from all environments in parallel.

**Sources:** [docs/source/vectorize_env.rst:60-66]()

### Action-Observation Flow

```mermaid
flowchart LR
    subgraph "Input: Actions"
        A0["actions[0] = 0"]
        A1["actions[1] = 1"]
        A2["actions[2] = -1"]
    end
    
    subgraph "Processing"
        ENV0["env[0].step(0)"]
        ENV1["env[1].step(1)"]
        ENV2["env[2].step(-1)"]
    end
    
    subgraph "Output: Stacked Arrays"
        OBS["observations[num_envs, obs_dim]"]
        REW["rewards[num_envs]"]
        DONE["dones[num_envs]"]
        TRUNC["truncated[num_envs]"]
    end
    
    A0 --> ENV0
    A1 --> ENV1
    A2 --> ENV2
    
    ENV0 --> OBS
    ENV1 --> OBS
    ENV2 --> OBS
    
    ENV0 --> REW
    ENV1 --> REW
    ENV2 --> REW
    
    ENV0 --> DONE
    ENV1 --> DONE
    ENV2 --> DONE
    
    ENV0 --> TRUNC
    ENV1 --> TRUNC
    ENV2 --> TRUNC
```

**Sources:** [docs/source/vectorize_env.rst:60-66]()

## Special Case: SyncVectorEnv for Jupyter Notebooks

### Issue with AsyncVectorEnv

In certain execution environments, particularly Jupyter notebooks, the default `AsyncVectorEnv` may cause crashes due to multiprocessing limitations. The solution is to use `SyncVectorEnv`, which executes environments sequentially in the same process.

### Implementation

```python
import gymnasium as gym
import gym_trading_env

def make_env():
    env = gym.make(
        "MultiDatasetTradingEnv",
        dataset_dir="preprocessed_data",
    )
    return env

envs = gym.vector.SyncVectorEnv([lambda: make_env() for _ in range(3)])
```

The `SyncVectorEnv` constructor takes a list of callable functions, each returning an environment instance. This pattern ensures proper environment initialization within the synchronous wrapper.

**Sources:** [docs/source/vectorize_env.rst:39-56]()

### Async vs Sync Comparison

| Aspect | AsyncVectorEnv | SyncVectorEnv |
|--------|----------------|---------------|
| Execution | Parallel (multiprocessing) | Sequential (single process) |
| Performance | Faster with CPU-bound operations | Slower but more stable |
| Jupyter Compatibility | May crash | Works reliably |
| Use Case | Production training | Development, debugging, notebooks |
| Creation Method | `gym.vector.make()` | `gym.vector.SyncVectorEnv([...])` |

**Sources:** [docs/source/vectorize_env.rst:39-56]()

## Complete Example: Training with Vectorized Environments

The following diagram shows the complete workflow from environment creation through training:

```mermaid
flowchart TD
    START["Start"] --> CHECK{"Execution<br/>Environment?"}
    
    CHECK -->|"Standard Python"| ASYNC["Create AsyncVectorEnv<br/>gym.vector.make()"]
    CHECK -->|"Jupyter Notebook"| SYNC["Create SyncVectorEnv<br/>gym.vector.SyncVectorEnv()"]
    
    ASYNC --> INIT["Initialize with num_envs=3<br/>dataset_dir='preprocessed_data'"]
    SYNC --> INIT
    
    INIT --> RESET["envs.reset()<br/>returns obs[3, obs_dim], info"]
    
    RESET --> LOOP["Training Loop"]
    
    LOOP --> POLICY["RL Policy generates<br/>actions = [a0, a1, a2]"]
    POLICY --> STEP["envs.step(actions)"]
    STEP --> UNPACK["Unpack obs, rewards,<br/>dones, truncated, info"]
    
    UNPACK --> PROCESS["Process each environment:<br/>for i in range(num_envs)"]
    PROCESS --> DONE_CHECK{"done[i] == True?"}
    
    DONE_CHECK -->|"Yes"| LOG["Log episode results<br/>for env i"]
    DONE_CHECK -->|"No"| CONTINUE["Continue episode"]
    
    LOG --> CHECK_ALL{"All envs<br/>terminated?"}
    CONTINUE --> CHECK_ALL
    
    CHECK_ALL -->|"No"| LOOP
    CHECK_ALL -->|"Yes"| END["Training Complete"]
```

**Sources:** [docs/source/vectorize_env.rst:1-66]()

## Performance Considerations

### Parallelization Benefits

Vectorized environments provide several advantages:

1. **Diverse Data Streams**: Each environment instance samples different episodes from `dataset_dir`, reducing overfitting risk
2. **Training Speedup**: Parallel execution reduces wall-clock training time
3. **Stable Learning**: Multiple simultaneous experiences improve gradient estimation

### Implementation Notes

- **Process Management**: `AsyncVectorEnv` spawns separate processes for each environment. Ensure sufficient system resources.
- **Main Guard**: Always use `if __name__ == "__main__":` to prevent recursive process spawning errors.
- **Episode Termination**: When an environment in the vector terminates (`done[i] == True`), it automatically resets and begins a new episode.
- **Action Synchronization**: All environments step simultaneously. The slowest environment determines overall throughput.

**Sources:** [docs/source/vectorize_env.rst:1-10](), [docs/source/vectorize_env.rst:35-37]()

## Integration with Multi-Dataset Training

Vectorized environments complement multi-dataset training (see [Multi-Dataset Training](#6.1)). Each environment instance independently samples from the dataset directory:

```mermaid
graph TB
    subgraph "Dataset Directory: preprocessed_data/"
        DS1["binance-BTCUSDT-1h.pkl"]
        DS2["bitfinex2-ETHUSDT-1h.pkl"]
        DS3["huobi-BTCUSDT-1h.pkl"]
        DS4["binance-ETHUSDT-1h.pkl"]
    end
    
    subgraph "Vectorized Environments"
        ENV0["MultiDatasetTradingEnv[0]<br/>Episode: DS1"]
        ENV1["MultiDatasetTradingEnv[1]<br/>Episode: DS3"]
        ENV2["MultiDatasetTradingEnv[2]<br/>Episode: DS2"]
    end
    
    subgraph "On Reset"
        ENV0_NEW["MultiDatasetTradingEnv[0]<br/>New Episode: DS4"]
        ENV1_CONT["MultiDatasetTradingEnv[1]<br/>Continues: DS3"]
        ENV2_CONT["MultiDatasetTradingEnv[2]<br/>Continues: DS2"]
    end
    
    DS1 -.->|"Random sample"| ENV0
    DS3 -.->|"Random sample"| ENV1
    DS2 -.->|"Random sample"| ENV2
    
    ENV0 -->|"Episode complete"| ENV0_NEW
    DS4 -.->|"Random sample"| ENV0_NEW
    ENV1 -->|"Continues"| ENV1_CONT
    ENV2 -->|"Continues"| ENV2_CONT
```

Each environment randomly selects a dataset on initialization and episode reset, ensuring diverse training experiences across the vectorized ensemble.

**Sources:** [docs/source/vectorize_env.rst:16-21]()

## Summary

Vectorized environments in Gym-Trading-Env enable efficient parallel training through `gym.vector.make()` or `gym.vector.SyncVectorEnv()`. Key implementation requirements:

- Use `if __name__ == "__main__":` guard for parallel execution
- Provide actions as lists/arrays with `num_envs` elements
- Handle vectorized observations as stacked NumPy arrays
- Use `SyncVectorEnv` for Jupyter notebook compatibility

For integration with RL frameworks like Stable-Baselines3, see [Stable-Baselines3](#12.1). For advanced multi-dataset configuration, see [Multi-Dataset Training](#6.1).

**Sources:** [docs/source/vectorize_env.rst:1-66]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page provides guidance for developers who want to contribute to the Gym-Trading-Env project. It covers development environment setup, workflow, contribution guidelines, and the package build system. For detailed information about specific aspects, see:
- Project file structure and organization: [Project Structure](#11.1)
- Documentation system architecture and building docs: [Documentation System](#11.2)
- Package building and release process: [Build and Release](#11.3)

## Development Environment Setup

### Prerequisites

The project requires Python 3.7 or higher as specified in [pyproject.toml:14](). All development dependencies are managed through the project's dependency specification.

### Installing from Source

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/ClementPerroud/Gym-Trading-Env.git
cd Gym-Trading-Env

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with dependencies
pip install -e .
```

Installing in editable mode (`-e` flag) allows you to make changes to the source code and immediately test them without reinstalling the package.

**Sources:** [pyproject.toml:1-24]()

### Development Dependencies

The core runtime dependencies are specified in [pyproject.toml:20]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `pandas` | >=1.5.3 | DataFrame operations for market data |
| `numpy` | >=1.21.1 | Numerical array operations |
| `gymnasium` | >=0.28.1 | RL environment base classes |
| `flask` | >=2.2.3 | Web server for rendering system |
| `pyecharts` | >=2.0.2 | Interactive chart generation |
| `ccxt` | ==3.0.59 | Exchange API integration |
| `nest_asyncio` | (latest) | Async support in Jupyter notebooks |

**Sources:** [pyproject.toml:20]()

## Development Workflow

### Development Workflow Diagram

```mermaid
flowchart TD
    FORK["Fork Repository<br/>github.com/ClementPerroud/Gym-Trading-Env"]
    CLONE["Clone Forked Repo<br/>git clone"]
    BRANCH["Create Feature Branch<br/>git checkout -b feature/xyz"]
    
    SETUP["Install Editable<br/>pip install -e ."]
    
    CODE["Modify Source Code<br/>src/gym_trading_env/"]
    TEST["Test Changes<br/>Manual testing"]
    
    DOCS["Update Documentation<br/>docs/*.rst"]
    VERSION["Update Version<br/>pyproject.toml"]
    
    COMMIT["Commit Changes<br/>git commit -m"]
    PUSH["Push to Fork<br/>git push origin"]
    
    PR["Create Pull Request<br/>GitHub UI"]
    REVIEW["Code Review<br/>Maintainer feedback"]
    
    MERGE["Merge to Main<br/>By maintainer"]
    RELEASE["Release to PyPI<br/>By maintainer"]
    
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> SETUP
    
    SETUP --> CODE
    CODE --> TEST
    TEST -->|Issues found| CODE
    TEST -->|Tests pass| DOCS
    
    DOCS --> VERSION
    VERSION --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> REVIEW
    REVIEW -->|Changes requested| CODE
    REVIEW -->|Approved| MERGE
    
    MERGE --> RELEASE
```

**Sources:** [pyproject.toml:1-24](), [.gitignore:1-12]()

### Making Changes

1. **Source Code Modifications**: The main source code is located in `src/gym_trading_env/`. Key modules include:
   - Core environment classes
   - Data management utilities
   - Rendering system
   - Portfolio management

2. **Testing Changes**: After modifying code, test your changes by:
   - Running existing example scripts
   - Creating test trading environments
   - Verifying backward compatibility with existing code

3. **Documentation Updates**: If your changes affect the public API or add new features, update the corresponding `.rst` files in the `docs/` directory.

**Sources:** [pyproject.toml:5-7]()

## Project Organization Overview

### High-Level Repository Structure

```mermaid
graph TB
    ROOT["Repository Root<br/>Gym-Trading-Env/"]
    
    subgraph "Source Code"
        SRC["src/gym_trading_env/"]
        ENV_FILES["Environment classes<br/>TradingEnv, MultiDatasetTradingEnv"]
        RENDER_FILES["Rendering system<br/>Renderer class"]
        DATA_FILES["Data utilities<br/>download function"]
    end
    
    subgraph "Documentation"
        DOCS["docs/"]
        RST_FILES["*.rst files<br/>Sphinx source"]
        CONF["conf.py<br/>Sphinx configuration"]
        RTD_YAML[".readthedocs.yaml<br/>Build config"]
    end
    
    subgraph "Configuration Files"
        PYPROJECT["pyproject.toml<br/>Package metadata"]
        GITIGNORE[".gitignore<br/>VCS exclusions"]
        LICENSE["LICENSE.txt<br/>MIT License"]
        README["README.md<br/>Project overview"]
    end
    
    subgraph "Build Artifacts"
        DIST["dist/<br/>Built packages"]
        EGG["*.egg-info<br/>Package metadata"]
        PYCACHE["__pycache__<br/>Python bytecode"]
    end
    
    ROOT --> SRC
    ROOT --> DOCS
    ROOT --> PYPROJECT
    ROOT --> GITIGNORE
    ROOT --> LICENSE
    ROOT --> README
    
    SRC --> ENV_FILES
    SRC --> RENDER_FILES
    SRC --> DATA_FILES
    
    DOCS --> RST_FILES
    DOCS --> CONF
    DOCS --> RTD_YAML
    
    GITIGNORE -.->|Excludes| DIST
    GITIGNORE -.->|Excludes| EGG
    GITIGNORE -.->|Excludes| PYCACHE
```

**Sources:** [.gitignore:1-12](), [pyproject.toml:1-24]()

For detailed information about the source code structure, see [Project Structure](#11.1).

## Package Configuration

### pyproject.toml Structure

The `pyproject.toml` file follows the PEP 517/518 standard for Python package configuration. It defines three main sections:

#### Build System Configuration

```mermaid
graph LR
    BUILDSYS["[build-system]<br/>pyproject.toml:1-3"]
    SETUPTOOLS["setuptools>=61.0<br/>Build backend"]
    META["setuptools.build_meta<br/>Build entry point"]
    
    BUILDSYS --> SETUPTOOLS
    BUILDSYS --> META
    
    SETUPTOOLS --> WHEEL["Wheel creation<br/>.whl files"]
    SETUPTOOLS --> SDIST["Source distribution<br/>.tar.gz files"]
```

The build system uses `setuptools` as specified in [pyproject.toml:1-3](). This is the modern Python packaging standard that replaced `setup.py`.

#### Project Metadata

Key metadata fields defined in [pyproject.toml:5-19]():

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | "gym-trading-env" | PyPI package name |
| `version` | "0.3.2" | Current package version |
| `license` | {file = "LICENSE.txt"} | MIT License reference |
| `authors` | Clement Perroud | Package maintainer |
| `description` | Short project description | PyPI summary |
| `readme` | "README.md" | Long description source |
| `requires-python` | ">=3.7" | Minimum Python version |

#### Project URLs

URLs defined in [pyproject.toml:22-24]():
- **Homepage**: https://github.com/ClementPerroud/Gym-Trading-Env
- **Bug Tracker**: https://github.com/ClementPerroud/Gym-Trading-Env/issues

**Sources:** [pyproject.toml:1-24]()

## Version Control

### Ignored Files

The `.gitignore` configuration excludes the following from version control:

```mermaid
graph TB
    GIT[".gitignore"]
    
    subgraph "Build Artifacts"
        PYCACHE["__pycache__<br/>Compiled Python"]
        DIST["dist/<br/>Distribution packages"]
        EGG["*.egg-info<br/>Package metadata"]
    end
    
    subgraph "Development Files"
        VENV["venv/<br/>Virtual environment"]
        VSCODE[".vscode/<br/>Editor settings"]
        EXAMPLE["my_example.py<br/>Personal test files"]
    end
    
    subgraph "Runtime/Data Files"
        JUPYTER[".ipynbcheckpoints<br/>Notebook state"]
        RENDER["render_logs/<br/>Episode logs"]
        PKL["*.pkl<br/>Serialized data"]
        AI["*.ai<br/>Adobe Illustrator"]
    end
    
    subgraph "Credentials"
        PYPIRC[".pypirc<br/>PyPI credentials"]
    end
    
    GIT --> PYCACHE
    GIT --> DIST
    GIT --> EGG
    GIT --> VENV
    GIT --> VSCODE
    GIT --> EXAMPLE
    GIT --> JUPYTER
    GIT --> RENDER
    GIT --> PKL
    GIT --> AI
    GIT --> PYPIRC
```

**Important exclusions:**
- **`render_logs/`**: Directory where episode logs are saved by `env.save_for_render()`. These can be large and are environment-specific.
- **`*.pkl`**: Pickle files containing downloaded market data or episode logs. These should be generated locally.
- **`.pypirc`**: Contains PyPI credentials and should never be committed.
- **`my_example.py`**: Personal test scripts that aren't part of the project.

**Sources:** [.gitignore:1-12]()

## Contributing Guidelines

### Contribution Process

```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub
    participant M as Maintainer
    participant PYPI as PyPI
    
    C->>GH: Fork repository
    C->>C: Clone & create branch
    C->>C: Make changes
    C->>C: Test locally
    C->>C: Update docs (if needed)
    C->>GH: Push to fork
    C->>GH: Create Pull Request
    
    GH->>M: Notify of PR
    M->>GH: Review code
    
    alt Changes Needed
        M->>C: Request modifications
        C->>C: Make updates
        C->>GH: Push updates
    else Approved
        M->>GH: Merge PR
        M->>M: Update version in pyproject.toml
        M->>M: Build package
        M->>PYPI: Release new version
    end
```

**Sources:** [pyproject.toml:1-24]()

### Types of Contributions

The project welcomes several types of contributions:

1. **Bug Fixes**: Report issues at https://github.com/ClementPerroud/Gym-Trading-Env/issues
2. **Feature Enhancements**: New capabilities that align with the project's goals
3. **Documentation Improvements**: Clarifications, examples, or corrections
4. **Performance Optimizations**: Speed or memory efficiency improvements
5. **Test Coverage**: Additional test cases or testing infrastructure

### Contribution Best Practices

When contributing code:

- **Maintain Backward Compatibility**: Existing user code should continue to work unless absolutely necessary to break it
- **Follow Existing Patterns**: Match the code style and architecture of the existing codebase
- **Update Version**: If your contribution will be included in a release, the maintainer will update the version in [pyproject.toml:7]()
- **Document Changes**: Update relevant `.rst` files in the `docs/` directory
- **Test Thoroughly**: Ensure your changes work with common RL frameworks like Stable-Baselines3

**Sources:** [pyproject.toml:7](), [pyproject.toml:22-24]()

## Package Building

### Build System Architecture

```mermaid
graph TB
    subgraph "Source"
        PYPROJECT["pyproject.toml<br/>[build-system]<br/>[project]"]
        SRC["src/gym_trading_env/<br/>Source code"]
        README["README.md<br/>Long description"]
        LICENSE["LICENSE.txt<br/>License text"]
    end
    
    subgraph "Build Process"
        SETUPTOOLS["setuptools>=61.0<br/>Build backend"]
        BUILD_CMD["python -m build<br/>or pip install"]
    end
    
    subgraph "Output Artifacts"
        WHEEL["*.whl<br/>Binary distribution"]
        SDIST["*.tar.gz<br/>Source distribution"]
        EGG["*.egg-info<br/>Metadata"]
    end
    
    subgraph "Distribution"
        DIST_DIR["dist/<br/>Build output"]
        PYPI_REPO["PyPI<br/>pypi.org"]
    end
    
    PYPROJECT --> SETUPTOOLS
    SRC --> SETUPTOOLS
    README --> SETUPTOOLS
    LICENSE --> SETUPTOOLS
    
    SETUPTOOLS --> BUILD_CMD
    
    BUILD_CMD --> WHEEL
    BUILD_CMD --> SDIST
    BUILD_CMD --> EGG
    
    WHEEL --> DIST_DIR
    SDIST --> DIST_DIR
    
    DIST_DIR --> PYPI_REPO
```

The build system uses the modern `pyproject.toml`-based approach defined in [pyproject.toml:1-3]():

- **Build Backend**: `setuptools.build_meta` handles the actual package building
- **Requirements**: `setuptools>=61.0` provides PEP 517/518 support
- **Output**: Creates both wheel (`.whl`) and source distribution (`.tar.gz`) files

For detailed build and release procedures, see [Build and Release](#11.3).

**Sources:** [pyproject.toml:1-3](), [.gitignore:4](), [.gitignore:10]()

## Code Organization Principles

The codebase follows several organizational principles:

### Package Structure

The source code is organized as a proper Python package:
- Main package: `gym_trading_env` (note the underscore, while PyPI name uses hyphen)
- Located in: `src/gym_trading_env/` directory
- Follows the `src/` layout pattern for better isolation during development

### Module Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        NUMPY["numpy>=1.21.1<br/>Arrays & math"]
        PANDAS["pandas>=1.5.3<br/>DataFrames"]
    end
    
    subgraph "RL Framework"
        GYMNASIUM["gymnasium>=0.28.1<br/>Env base classes"]
    end
    
    subgraph "Data Acquisition"
        CCXT["ccxt==3.0.59<br/>Exchange APIs"]
        NEST["nest_asyncio<br/>Jupyter async"]
    end
    
    subgraph "Visualization"
        FLASK["flask>=2.2.3<br/>Web server"]
        PYECHARTS["pyecharts>=2.0.2<br/>Charts"]
    end
    
    subgraph "Gym-Trading-Env"
        TRADING_ENV["TradingEnv<br/>MultiDatasetTradingEnv"]
        DOWNLOADER["download()<br/>function"]
        RENDERER["Renderer<br/>class"]
    end
    
    GYMNASIUM --> TRADING_ENV
    NUMPY --> TRADING_ENV
    PANDAS --> TRADING_ENV
    
    CCXT --> DOWNLOADER
    NEST --> DOWNLOADER
    PANDAS --> DOWNLOADER
    
    FLASK --> RENDERER
    PYECHARTS --> RENDERER
    PANDAS --> RENDERER
```

Note the specific version pinning:
- `ccxt==3.0.59`: Pinned to specific version for API stability
- Other packages use minimum version constraints (`>=`) for flexibility

**Sources:** [pyproject.toml:20]()

## Documentation Contributions

Documentation is maintained using the Sphinx system with ReadTheDocs hosting. Key points:

- **Source Format**: reStructuredText (`.rst`) files in `docs/` directory
- **Configuration**: `docs/conf.py` contains Sphinx settings
- **Build Configuration**: `.readthedocs.yaml` specifies ReadTheDocs build process
- **Hosting**: Automatically deployed to gym-trading-env.readthedocs.io

When contributing documentation:
1. Edit the relevant `.rst` file in the `docs/` directory
2. Follow existing formatting conventions
3. Test locally by building the docs (see [Documentation System](#11.2))
4. Submit changes via pull request

**Sources:** [pyproject.toml:13]()

## Release Process Overview

The release process is handled by the maintainer and includes:

1. **Version Update**: Increment version in [pyproject.toml:7]()
2. **Documentation Update**: Ensure all changes are documented
3. **Package Build**: Generate wheel and source distributions
4. **PyPI Upload**: Publish to https://pypi.org/project/gym-trading-env/
5. **GitHub Release**: Tag the release on GitHub

The current version is `0.3.2` as specified in [pyproject.toml:7](). The project follows semantic versioning principles.

For detailed release procedures, see [Build and Release](#11.3).

**Sources:** [pyproject.toml:7](), [pyproject.toml:22-24]()

## Contact and Support

- **Maintainer**: Clement Perroud (clement.perroud.pro@gmail.com)
- **Issues**: https://github.com/ClementPerroud/Gym-Trading-Env/issues
- **Repository**: https://github.com/ClementPerroud/Gym-Trading-Env

When reporting issues or suggesting features, provide:
- Clear description of the problem or enhancement
- Minimal reproducible example (if applicable)
- Environment details (Python version, OS, dependencies)
- Expected vs actual behavior

**Sources:** [pyproject.toml:9-11](), [pyproject.toml:22-24]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page provides an overview of the Gym-Trading-Env repository structure, explaining how directories and files are organized to support the trading environment implementation. It is intended for developers who want to understand the codebase layout, contribute to the project, or modify components for their specific needs.

For information about building and releasing the package, see [Build and Release](#11.3). For details about the documentation build system, see [Documentation System](#11.2).

---

## Repository Layout

The Gym-Trading-Env repository follows a standard Python package structure with clear separation between source code, documentation, examples, and configuration.

```mermaid
graph TB
    ROOT["Repository Root<br/>Gym-Trading-Env/"]
    
    SRC["src/<br/>Source Code"]
    DOCS["docs/<br/>Documentation"]
    EXAMPLES["examples/<br/>Usage Examples"]
    
    CONFIG_PYPROJECT["pyproject.toml<br/>Package Metadata"]
    CONFIG_GIT[".gitignore<br/>Git Configuration"]
    CONFIG_README["README.md<br/>Project Overview"]
    
    SRC_PKG["src/gym_trading_env/<br/>Main Package"]
    SRC_ENV["environments.py<br/>TradingEnv Classes"]
    SRC_UTILS["utils/<br/>Support Modules"]
    SRC_DOWNLOAD["downloader/<br/>Data Acquisition"]
    SRC_RENDER["renderer/<br/>Visualization"]
    SRC_INIT["__init__.py<br/>Package Entry Point"]
    
    ROOT --> SRC
    ROOT --> DOCS
    ROOT --> EXAMPLES
    ROOT --> CONFIG_PYPROJECT
    ROOT --> CONFIG_GIT
    ROOT --> CONFIG_README
    
    SRC --> SRC_PKG
    SRC_PKG --> SRC_ENV
    SRC_PKG --> SRC_UTILS
    SRC_PKG --> SRC_DOWNLOAD
    SRC_PKG --> SRC_RENDER
    SRC_PKG --> SRC_INIT
    
    style SRC_PKG fill:#e1f5ff
    style SRC_ENV fill:#e1f5ff
```

**Sources:** [pyproject.toml:1-24](), [.gitignore:1-12]()

---

## Core Package Structure

The main package resides in `src/gym_trading_env/` and contains the following modules:

| Directory/File | Purpose | Key Components |
|----------------|---------|----------------|
| `environments.py` | Core environment implementations | `TradingEnv`, `MultiDatasetTradingEnv` |
| `utils/` | Supporting utility classes | `History`, `Portfolio`, `TargetPortfolio` |
| `downloader/` | Market data acquisition | `download()`, `EXCHANGE_LIMIT_RATES` |
| `renderer/` | Visualization system | `Renderer` class, Flask application |
| `__init__.py` | Package initialization | Environment registration with Gymnasium |

**Sources:** [src/gym_trading_env/environments.py:1-402]()

---

## Module Dependencies and Data Flow

The following diagram shows how the core modules depend on each other and how data flows through the system:

```mermaid
graph LR
    subgraph "External Dependencies"
        GYM["gymnasium"]
        PANDAS["pandas"]
        NUMPY["numpy"]
        FLASK["flask"]
        CCXT["ccxt"]
    end
    
    subgraph "Package: gym_trading_env"
        INIT["__init__.py<br/>Package Entry"]
        ENV["environments.py<br/>TradingEnv<br/>MultiDatasetTradingEnv"]
        
        subgraph "utils/"
            HISTORY["history.py<br/>History"]
            PORTFOLIO["portfolio.py<br/>Portfolio<br/>TargetPortfolio"]
        end
        
        subgraph "downloader/"
            DOWN["downloader.py<br/>download()<br/>EXCHANGE_LIMIT_RATES"]
        end
        
        subgraph "renderer/"
            RENDER["renderer.py<br/>Renderer"]
            RENDER_FLASK["Flask app"]
        end
    end
    
    GYM -.->|"gym.Env base"| ENV
    PANDAS -.->|"DataFrames"| ENV
    NUMPY -.->|"Arrays"| ENV
    
    ENV -->|"imports"| HISTORY
    ENV -->|"imports"| PORTFOLIO
    
    HISTORY -.->|"uses"| NUMPY
    PORTFOLIO -.->|"uses"| NUMPY
    
    DOWN -.->|"uses"| CCXT
    DOWN -->|"produces .pkl"| ENV
    
    ENV -->|"saves logs"| RENDER
    RENDER -.->|"uses"| FLASK
    
    INIT -->|"registers"| ENV
```

**Sources:** [src/gym_trading_env/environments.py:1-14](), [pyproject.toml:20]()

---

## environments.py Structure

The `environments.py` file is the core of the package and contains the main environment classes along with helper functions.

### Class Hierarchy

```mermaid
classDiagram
    class gym_Env {
        <<gymnasium>>
        +reset()
        +step()
        +render()
    }
    
    class TradingEnv {
        +df: DataFrame
        +positions: list
        +_idx: int
        +_step: int
        +_portfolio: TargetPortfolio
        +historical_info: History
        +reset()
        +step()
        +add_limit_order()
        +add_metric()
        +save_for_render()
    }
    
    class MultiDatasetTradingEnv {
        +dataset_dir: str
        +dataset_pathes: list
        +dataset_nb_uses: ndarray
        +preprocess: function
        +next_dataset()
        +reset()
    }
    
    gym_Env <|-- TradingEnv
    TradingEnv <|-- MultiDatasetTradingEnv
    
    TradingEnv --> History: uses
    TradingEnv --> TargetPortfolio: uses
```

### Key Functions and Classes

| Name | Type | Lines | Purpose |
|------|------|-------|---------|
| `basic_reward_function` | Function | 17-18 | Default reward calculation |
| `dynamic_feature_last_position_taken` | Function | 20-21 | Dynamic feature for last position |
| `dynamic_feature_real_position` | Function | 23-24 | Dynamic feature for real position |
| `TradingEnv` | Class | 26-308 | Single-dataset trading environment |
| `MultiDatasetTradingEnv` | Class | 309-401 | Multi-dataset trading environment |

**Sources:** [src/gym_trading_env/environments.py:17-402]()

---

## TradingEnv Internal Structure

The `TradingEnv` class organizes its functionality into distinct method groups:

```mermaid
graph TB
    subgraph "TradingEnv Class"
        INIT["__init__()<br/>Line 79"]
        
        subgraph "Setup Methods"
            SET_DF["_set_df()<br/>Line 128"]
        end
        
        subgraph "Data Access Methods"
            GET_TICKER["_get_ticker()<br/>Line 147"]
            GET_PRICE["_get_price()<br/>Line 149"]
            GET_OBS["_get_obs()<br/>Line 152"]
        end
        
        subgraph "Episode Management"
            RESET["reset()<br/>Line 163"]
            STEP["step()<br/>Line 233"]
            RENDER["render()<br/>Line 201"]
        end
        
        subgraph "Trading Operations"
            TRADE["_trade()<br/>Line 204"]
            TAKE_ACTION["_take_action()<br/>Line 213"]
            TAKE_ACTION_LIMIT["_take_action_order_limit()<br/>Line 217"]
            ADD_LIMIT["add_limit_order()<br/>Line 227"]
        end
        
        subgraph "Metrics & Logging"
            ADD_METRIC["add_metric()<br/>Line 274"]
            CALC_METRICS["calculate_metrics()<br/>Line 279"]
            GET_METRICS["get_metrics()<br/>Line 287"]
            LOG["log()<br/>Line 289"]
            SAVE_RENDER["save_for_render()<br/>Line 296"]
        end
    end
    
    INIT --> SET_DF
    RESET --> GET_OBS
    STEP --> GET_PRICE
    STEP --> TAKE_ACTION
    STEP --> TAKE_ACTION_LIMIT
    STEP --> CALC_METRICS
    CALC_METRICS --> LOG
    TAKE_ACTION --> TRADE
```

**Sources:** [src/gym_trading_env/environments.py:26-308]()

---

## Configuration Files

The repository uses several configuration files that define package metadata, dependencies, and build instructions.

### pyproject.toml

This is the primary package configuration file following PEP 621 standards:

| Section | Purpose | Key Fields |
|---------|---------|------------|
| `[build-system]` | Build configuration | `setuptools>=61.0` |
| `[project]` | Package metadata | `name`, `version`, `authors`, `description` |
| `[project.dependencies]` | Runtime dependencies | `gymnasium`, `pandas`, `numpy`, `ccxt`, etc. |
| `[project.urls]` | Project links | GitHub homepage, issue tracker |

**Dependencies specified:**
- `pandas>=1.5.3` - DataFrame manipulation
- `numpy>=1.21.1` - Numerical operations
- `gymnasium>=0.28.1` - RL environment interface
- `flask>=2.2.3` - Visualization web server
- `pyecharts>=2.0.2` - Chart rendering
- `ccxt==3.0.59` - Exchange connectivity
- `nest_asyncio` - Async support in notebooks

**Sources:** [pyproject.toml:1-24]()

### .gitignore

Defines files and directories excluded from version control:

| Pattern | Purpose |
|---------|---------|
| `__pycache__`, `*.egg-info` | Python build artifacts |
| `venv`, `.vscode` | Development environment |
| `dist` | Distribution build directory |
| `render_logs` | Generated visualization logs |
| `*.pkl` | Binary data files |

**Sources:** [.gitignore:1-12]()

---

## Directory Structure Map

This diagram provides a complete mapping of the repository structure with file purposes:

```mermaid
graph TB
    ROOT["Gym-Trading-Env/"]
    
    subgraph "Source Code"
        SRC["src/"]
        PKG["gym_trading_env/"]
        
        ENV_FILE["environments.py<br/>Core env classes"]
        INIT_FILE["__init__.py<br/>Package registration"]
        
        UTILS_DIR["utils/"]
        UTILS_HIST["history.py<br/>History class"]
        UTILS_PORT["portfolio.py<br/>Portfolio classes"]
        
        DOWN_DIR["downloader/"]
        DOWN_FILE["downloader.py<br/>Data download logic"]
        DOWN_INIT["__init__.py<br/>Module exports"]
        
        REND_DIR["renderer/"]
        REND_FILE["renderer.py<br/>Renderer class"]
        REND_INIT["__init__.py<br/>Module exports"]
    end
    
    subgraph "Documentation"
        DOCS["docs/"]
        DOCS_CONF["conf.py<br/>Sphinx config"]
        DOCS_INDEX["index.rst<br/>Main page"]
        DOCS_GETTING["getting_started.rst<br/>Tutorial"]
        DOCS_API["documentation.rst<br/>API reference"]
    end
    
    subgraph "Examples"
        EXAMPLES["examples/"]
        EX_SINGLE["single_environment.py<br/>Basic usage"]
        EX_MULTI["multi_environment.py<br/>Multi-dataset"]
        EX_DATA["data/<br/>Sample datasets"]
    end
    
    subgraph "Configuration"
        PYPROJECT["pyproject.toml<br/>Package config"]
        GITIGNORE[".gitignore<br/>Git exclusions"]
        README["README.md<br/>Project overview"]
        LICENSE["LICENSE.txt<br/>MIT license"]
        RTD_YAML[".readthedocs.yaml<br/>Doc build config"]
    end
    
    ROOT --> SRC
    ROOT --> DOCS
    ROOT --> EXAMPLES
    ROOT --> PYPROJECT
    ROOT --> GITIGNORE
    ROOT --> README
    ROOT --> LICENSE
    ROOT --> RTD_YAML
    
    SRC --> PKG
    PKG --> ENV_FILE
    PKG --> INIT_FILE
    PKG --> UTILS_DIR
    PKG --> DOWN_DIR
    PKG --> REND_DIR
    
    UTILS_DIR --> UTILS_HIST
    UTILS_DIR --> UTILS_PORT
    
    DOWN_DIR --> DOWN_FILE
    DOWN_DIR --> DOWN_INIT
    
    REND_DIR --> REND_FILE
    REND_DIR --> REND_INIT
    
    DOCS --> DOCS_CONF
    DOCS --> DOCS_INDEX
    DOCS --> DOCS_GETTING
    DOCS --> DOCS_API
    
    EXAMPLES --> EX_SINGLE
    EXAMPLES --> EX_MULTI
    EXAMPLES --> EX_DATA
```

**Sources:** [pyproject.toml:1-24](), [.gitignore:1-12](), [src/gym_trading_env/environments.py:1-402]()

---

## Import Patterns

The package uses specific import patterns that developers should follow:

### Internal Imports

Within `environments.py`, utility classes are imported using relative imports:

```python
from .utils.history import History
from .utils.portfolio import Portfolio, TargetPortfolio
```

**Sources:** [src/gym_trading_env/environments.py:10-11]()

### External Dependencies

Standard scientific Python libraries are imported at module level:

```python
import gymnasium as gym
from gymnasium import spaces
import pandas as pd
import numpy as np
```

**Sources:** [src/gym_trading_env/environments.py:1-4]()

### User-Facing API

Users interact with the package through Gymnasium's `gym.make()` interface, which requires environments to be registered in `__init__.py`. The typical import pattern is:

```python
import gymnasium as gym
import gym_trading_env
env = gym.make('TradingEnv', ...)
```

This pattern is documented throughout the codebase in docstrings.

**Sources:** [src/gym_trading_env/environments.py:30-34]()

---

## File Size and Complexity

Understanding the relative complexity of different modules helps developers prioritize their exploration:

| File/Module | Lines | Classes | Functions | Importance |
|-------------|-------|---------|-----------|-----------|
| `environments.py` | 402 | 2 | 5+ | High - Core functionality |
| `utils/history.py` | N/A | 1 | N/A | Medium - State tracking |
| `utils/portfolio.py` | N/A | 2 | N/A | Medium - Asset management |
| `downloader/` | N/A | 0 | 1+ | Medium - Data acquisition |
| `renderer/` | N/A | 1 | N/A | Low - Visualization only |
| `__init__.py` | N/A | 0 | 0 | Low - Registration only |

The `environments.py` file is the most complex module and central to understanding the system.

**Sources:** [src/gym_trading_env/environments.py:1-402]()

---

## Development Workflow Context

Understanding the file structure supports common development workflows:

### Adding a New Feature
1. Modify core logic in `src/gym_trading_env/environments.py`
2. Update utility classes in `src/gym_trading_env/utils/` if needed
3. Add documentation in `docs/`
4. Create example in `examples/`
5. Update package version in `pyproject.toml`

### Testing Changes
1. Run examples in `examples/` directory
2. Test rendering by checking `render_logs/` output (excluded by `.gitignore`)
3. Verify documentation builds correctly

### Data Pipeline
1. Download data using `downloader/` module
2. Save as `.pkl` files (excluded by `.gitignore`)
3. Load in environment via `df` parameter or `dataset_dir` glob pattern

**Sources:** [.gitignore:1-12](), [src/gym_trading_env/environments.py:309-401]()

---

## Summary

The Gym-Trading-Env repository follows a clean, modular structure with:

- **Core implementation** in a single `environments.py` file (402 lines) containing `TradingEnv` and `MultiDatasetTradingEnv` classes
- **Utility modules** in `utils/` for `History` and `Portfolio` management
- **Data acquisition** in `downloader/` with async support via ccxt
- **Visualization** in `renderer/` using Flask and pyecharts
- **Standard Python packaging** with `pyproject.toml` and setuptools
- **Comprehensive documentation** in `docs/` using Sphinx
- **Practical examples** in `examples/` directory

This structure prioritizes ease of understanding and modification, with most functionality concentrated in a small number of well-organized files.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)

</details>



## Purpose and Scope

This document describes the Sphinx-based documentation system used by Gym-Trading-Env. It covers the configuration files, build process, deployment to ReadTheDocs, and the extensions that enable features like API documentation generation, code copy buttons, and social media integration.

For information about the actual documentation content structure (tutorials, API reference, guides), see [Project Structure](#11.1).

---

## Configuration Architecture

The documentation system consists of three primary configuration files that control building and deployment:

```mermaid
graph TB
    subgraph "Documentation Source Files"
        RST["*.rst files<br/>(docs/source/)"]
        STATIC["Static Assets<br/>(docs/source/_static/)"]
        IMAGES["Images<br/>(docs/source/images/)"]
    end
    
    subgraph "Configuration Files"
        CONF["conf.py<br/>Sphinx Configuration"]
        REQ["requirements.txt<br/>Build Dependencies"]
        RTD[".readthedocs.yaml<br/>Build Instructions"]
    end
    
    subgraph "Build Process"
        SPHINX["Sphinx Builder"]
        AUTODOC["sphinx.ext.autodoc"]
        THEME["Furo Theme"]
    end
    
    subgraph "Source Code"
        PYCODE["src/gym_trading_env/<br/>Python Modules"]
    end
    
    subgraph "Output"
        HTML["HTML Documentation"]
        READTHEDOCS["ReadTheDocs Hosting<br/>gym-trading-env.rtd.io"]
    end
    
    RTD -->|"Specifies"| CONF
    RTD -->|"Installs"| REQ
    REQ -->|"Dependencies for"| SPHINX
    
    CONF -->|"Configures"| SPHINX
    CONF -->|"Loads"| AUTODOC
    CONF -->|"Applies"| THEME
    
    RST -->|"Content Source"| SPHINX
    STATIC -->|"CSS/Images"| SPHINX
    IMAGES -->|"Documentation Images"| SPHINX
    
    PYCODE -->|"Docstrings Extracted by"| AUTODOC
    AUTODOC -->|"Generates API Docs"| SPHINX
    
    SPHINX -->|"Generates"| HTML
    HTML -->|"Deployed to"| READTHEDOCS
```

**Sources:** [docs/source/conf.py](), [docs/requirements.txt](), [.readthedocs.yaml]()

---

## Sphinx Configuration (conf.py)

The core documentation configuration is defined in [docs/source/conf.py](). This file controls all aspects of documentation generation.

### Project Metadata

[docs/source/conf.py:5-12]()

| Setting | Value | Description |
|---------|-------|-------------|
| `project` | `'Gym Trading Env'` | Project name displayed in documentation |
| `copyright` | `'2023, Clement Perroud'` | Copyright notice |
| `author` | `'Clement Perroud'` | Author name |
| `release` | `'0.1'` | Short version number |
| `version` | `'0.1.0'` | Full version string |

### Python Path Configuration

[docs/source/conf.py:2-4]()

The configuration adds the source code directory to Python's path, enabling autodoc to import and extract docstrings from the actual module code:

```python
sys.path.insert(0, os.path.abspath('../../src'))
```

This allows Sphinx to import `gym_trading_env` modules during documentation generation.

**Sources:** [docs/source/conf.py:1-12]()

---

## Extensions

Sphinx extensions are configured in [docs/source/conf.py:16-22](). Each extension provides specific functionality:

```mermaid
graph LR
    subgraph "Sphinx Core"
        SPHINX["Sphinx Builder"]
    end
    
    subgraph "Extensions"
        GITHUBPAGES["sphinx.ext.githubpages<br/>GitHub Pages Support"]
        AUTODOC["sphinx.ext.autodoc<br/>API Doc Generation"]
        INTERSPHINX["sphinx.ext.intersphinx<br/>Cross-Project Links"]
        COPYBUTTON["sphinx_copybutton<br/>Code Copy Buttons"]
        OPENGRAPH["sphinxext.opengraph<br/>Social Media Meta Tags"]
    end
    
    subgraph "Functionality"
        NOJEKYLL[".nojekyll File Creation"]
        DOCSTRINGS["Extract Python Docstrings"]
        EXTERNAL_REFS["Link to Python, NumPy docs"]
        COPY_CODE["Copy Button on Code Blocks"]
        META_TAGS["OpenGraph Meta Tags"]
    end
    
    SPHINX -->|"Loads"| GITHUBPAGES
    SPHINX -->|"Loads"| AUTODOC
    SPHINX -->|"Loads"| INTERSPHINX
    SPHINX -->|"Loads"| COPYBUTTON
    SPHINX -->|"Loads"| OPENGRAPH
    
    GITHUBPAGES -->|"Generates"| NOJEKYLL
    AUTODOC -->|"Extracts"| DOCSTRINGS
    INTERSPHINX -->|"Enables"| EXTERNAL_REFS
    COPYBUTTON -->|"Adds"| COPY_CODE
    OPENGRAPH -->|"Injects"| META_TAGS
```

### Extension Details

| Extension | Purpose | Configuration |
|-----------|---------|---------------|
| `sphinx.ext.githubpages` | Creates `.nojekyll` file for GitHub Pages compatibility | None required |
| `sphinx.ext.autodoc` | Automatically generates API documentation from docstrings | Path configured via `sys.path` |
| `sphinx.ext.intersphinx` | Links to external documentation (Python, NumPy, Gymnasium) | Default configuration |
| `sphinx_copybutton` | Adds copy button to code blocks for easy copying | None required |
| `sphinxext.opengraph` | Generates OpenGraph meta tags for social media previews | Custom configuration in [docs/source/conf.py:41-50]() |

**Sources:** [docs/source/conf.py:16-22]()

---

## HTML Theme Configuration

The documentation uses the **Furo** theme, a modern, responsive Sphinx theme. Configuration is in [docs/source/conf.py:28-39]().

### Theme Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `html_theme` | `'furo'` | Specifies the Furo theme |
| `html_title` | `"Gym Trading Environment"` | Browser tab title |
| `html_static_path` | `['_static']` | Directory for custom CSS/JS |
| `html_favicon` | `'images/favicon.png'` | Browser favicon |
| `html_css_files` | `["style.css"]` | Custom CSS file |

### Logo Configuration

[docs/source/conf.py:33-37]()

The theme supports separate logos for light and dark modes:

```python
html_theme_options = {
    "light_logo": "logo_light-bg.png",
    "dark_logo": "logo_dark-bg.png",
    "sidebar_hide_name": True,
}
```

Both logos are stored in `docs/source/_static/` and automatically switch based on user's theme preference.

**Sources:** [docs/source/conf.py:28-39]()

---

## OpenGraph Configuration

Social media preview configuration is defined in [docs/source/conf.py:41-50]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `ogp_site_url` | `"https://gym-trading-env.readthedocs.io/"` | Canonical site URL |
| `ogp_image` | `".../_images/render.gif"` | Preview image for social shares |
| `ogp_enable_meta_description` | `True` | Include meta descriptions |
| `ogp_custom_meta_tags` | Google verification tag | Custom HTML meta tags |

This configuration enables rich previews when the documentation is shared on social media platforms or messaging apps.

**Sources:** [docs/source/conf.py:41-50]()

---

## Documentation Dependencies

Build dependencies are specified in [docs/requirements.txt](). The file is maintained using `pip-compile` and includes both direct and transitive dependencies.

### Core Dependencies

```mermaid
graph TB
    subgraph "Documentation Tools"
        SPHINX["sphinx==5.0.2<br/>Core doc generator"]
        FURO["furo<br/>Theme"]
        OPENGRAPH["sphinxext-opengraph<br/>Social media tags"]
        COPYBUTTON["sphinx-copybutton<br/>Code copy buttons"]
    end
    
    subgraph "Project Dependencies"
        PANDAS["pandas>=1.5.3"]
        NUMPY["numpy>=1.24.2"]
        GYMNASIUM["gymnasium>=0.28.1"]
        FLASK["flask>=2.2.3"]
        PYECHARTS["pyecharts>=2.0.2"]
        CCXT["ccxt==3.0.59"]
        NEST["nest_asyncio"]
    end
    
    subgraph "Build Process"
        BUILD["ReadTheDocs Build"]
    end
    
    BUILD -->|"Installs"| SPHINX
    BUILD -->|"Installs"| FURO
    BUILD -->|"Installs"| OPENGRAPH
    BUILD -->|"Installs"| COPYBUTTON
    
    BUILD -->|"Installs"| PANDAS
    BUILD -->|"Installs"| NUMPY
    BUILD -->|"Installs"| GYMNASIUM
    BUILD -->|"Installs"| FLASK
    BUILD -->|"Installs"| PYECHARTS
    BUILD -->|"Installs"| CCXT
    BUILD -->|"Installs"| NEST
```

### Dependency Table

| Package | Version | Purpose |
|---------|---------|---------|
| `sphinx` | 5.0.2 | Core documentation generator |
| `furo` | Latest | Modern, responsive theme |
| `sphinxext-opengraph` | Latest | OpenGraph meta tag generation |
| `sphinx-copybutton` | Latest | Code block copy buttons |
| `pandas` | ≥1.5.3 | Required to import project modules |
| `numpy` | ≥1.24.2 | Required to import project modules |
| `gymnasium` | ≥0.28.1 | Required to import project modules |
| `flask` | ≥2.2.3 | Required for renderer module imports |
| `pyecharts` | ≥2.0.2 | Required for renderer module imports |
| `ccxt` | 3.0.59 | Required for downloader module imports |
| `nest_asyncio` | Latest | Required for downloader module imports |

The project dependencies (pandas, numpy, etc.) must be included because `sphinx.ext.autodoc` needs to import the actual Python modules to extract docstrings. If these dependencies are missing, the build will fail with import errors.

**Sources:** [docs/requirements.txt]()

---

## ReadTheDocs Configuration

The `.readthedocs.yaml` file configures how ReadTheDocs builds the documentation:

### Build Configuration

[.readthedocs.yaml:1-16]()

```yaml
version: 2

build:
  os: "ubuntu-20.04"
  tools:
    python: "3.9"

sphinx:
  configuration: docs/source/conf.py

python:
  install:
    - requirements: docs/requirements.txt
```

### Configuration Breakdown

| Setting | Value | Purpose |
|---------|-------|---------|
| `version` | `2` | ReadTheDocs configuration format version |
| `build.os` | `"ubuntu-20.04"` | Build environment operating system |
| `build.tools.python` | `"3.9"` | Python version for building |
| `sphinx.configuration` | `docs/source/conf.py` | Path to Sphinx config file |
| `python.install[0].requirements` | `docs/requirements.txt` | Dependencies to install |

This configuration ensures reproducible builds with a consistent environment.

**Sources:** [.readthedocs.yaml]()

---

## Build Process

The documentation build process follows this sequence:

```mermaid
flowchart TD
    TRIGGER["Trigger<br/>(Git push to main)"]
    
    RTD_START["ReadTheDocs Webhook<br/>Detects Change"]
    
    SETUP["Setup Build Environment<br/>ubuntu-20.04, Python 3.9"]
    
    INSTALL_DEPS["Install Dependencies<br/>pip install -r docs/requirements.txt"]
    
    SPHINX_BUILD["Run Sphinx Build<br/>sphinx-build -b html docs/source/ docs/build/"]
    
    subgraph "Sphinx Build Steps"
        PARSE_RST["Parse RST Files<br/>docs/source/*.rst"]
        AUTODOC_RUN["Run Autodoc<br/>Extract docstrings from src/gym_trading_env/"]
        APPLY_THEME["Apply Furo Theme<br/>Templates + CSS"]
        GENERATE_HTML["Generate HTML Files<br/>_build/html/"]
    end
    
    DEPLOY["Deploy to CDN<br/>gym-trading-env.readthedocs.io"]
    
    COMPLETE["Build Complete<br/>Documentation Live"]
    
    TRIGGER --> RTD_START
    RTD_START --> SETUP
    SETUP --> INSTALL_DEPS
    INSTALL_DEPS --> SPHINX_BUILD
    
    SPHINX_BUILD --> PARSE_RST
    PARSE_RST --> AUTODOC_RUN
    AUTODOC_RUN --> APPLY_THEME
    APPLY_THEME --> GENERATE_HTML
    
    GENERATE_HTML --> DEPLOY
    DEPLOY --> COMPLETE
```

### Build Commands

The ReadTheDocs build effectively runs:

```bash
# 1. Setup environment
virtualenv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r docs/requirements.txt

# 3. Build documentation
cd docs/
sphinx-build -b html source/ build/html/

# 4. Deploy to CDN (automatic)
```

**Sources:** [.readthedocs.yaml](), [docs/source/conf.py]()

---

## Building Documentation Locally

To build the documentation on a local machine:

### Prerequisites

1. Python 3.9 or higher
2. pip package manager

### Build Steps

```bash
# 1. Install documentation dependencies
pip install -r docs/requirements.txt

# 2. Navigate to docs directory
cd docs/

# 3. Build HTML documentation
sphinx-build -b html source/ build/html/

# 4. Open in browser
# Open docs/build/html/index.html
```

### Build Outputs

| Output Type | Command Flag | Output Directory | Purpose |
|-------------|-------------|------------------|---------|
| HTML | `-b html` | `docs/build/html/` | Web-ready documentation |
| HTML (single page) | `-b singlehtml` | `docs/build/singlehtml/` | All content in one HTML file |
| LaTeX | `-b latex` | `docs/build/latex/` | PDF generation source |
| Man pages | `-b man` | `docs/build/man/` | Unix manual pages |
| Linkcheck | `-b linkcheck` | `docs/build/linkcheck/` | Validates all external links |

### Clean Build

To rebuild from scratch (recommended after configuration changes):

```bash
# Remove previous build artifacts
rm -rf docs/build/

# Build fresh
sphinx-build -b html docs/source/ docs/build/html/
```

**Sources:** [docs/source/conf.py](), [docs/requirements.txt]()

---

## File Structure

The documentation system files are organized as follows:

```
.
├── .readthedocs.yaml          # ReadTheDocs build configuration
├── docs/
│   ├── requirements.txt        # Build dependencies
│   └── source/
│       ├── conf.py            # Sphinx configuration
│       ├── index.rst          # Main documentation entry point
│       ├── _static/           # Custom CSS, JS, logos
│       │   ├── logo_light-bg.png
│       │   ├── logo_dark-bg.png
│       │   └── style.css
│       ├── _templates/        # Custom HTML templates (if any)
│       └── images/            # Documentation images
│           └── favicon.png
└── src/
    └── gym_trading_env/       # Source code for API docs
```

### Key File Purposes

| File | Purpose |
|------|---------|
| `.readthedocs.yaml` | Controls ReadTheDocs build environment and process |
| `docs/requirements.txt` | Specifies all dependencies needed to build docs |
| `docs/source/conf.py` | Configures Sphinx: theme, extensions, project metadata |
| `docs/source/index.rst` | Main entry point, table of contents tree |
| `docs/source/_static/` | Custom assets (CSS, images, logos) |
| `docs/build/` | Generated HTML output (not in version control) |

**Sources:** [.readthedocs.yaml](), [docs/source/conf.py]()

---

## Extension Details

### sphinx.ext.autodoc

Automatically generates API documentation from Python docstrings.

**Usage in documentation:**
```rst
.. autoclass:: gym_trading_env.TradingEnv
   :members:
   :undoc-members:
   :show-inheritance:
```

This directive extracts all docstrings from the `TradingEnv` class and generates formatted API documentation.

### sphinx.ext.intersphinx

Enables linking to external documentation.

**Example links:**
- `:class:`gymnasium.Env`` → Links to Gymnasium documentation
- `:func:`numpy.array`` → Links to NumPy documentation
- `:class:`pd.DataFrame`` → Links to Pandas documentation

### sphinx_copybutton

Adds a copy button to all code blocks, making it easy for users to copy code snippets.

**Effect:** A clickable copy icon appears on hover over code blocks.

### sphinxext.opengraph

Generates OpenGraph meta tags for rich social media previews.

**Generated tags include:**
- `og:title` - Page title
- `og:description` - Page description
- `og:image` - Preview image
- `og:url` - Canonical URL

**Sources:** [docs/source/conf.py:16-22](), [docs/source/conf.py:41-50]()

---

## Summary

The Gym-Trading-Env documentation system is built on **Sphinx 5.0.2** with the **Furo** theme and deployed via **ReadTheDocs**. Key components:

1. **Configuration:** [docs/source/conf.py]() controls all Sphinx settings
2. **Dependencies:** [docs/requirements.txt]() specifies build requirements
3. **Deployment:** [.readthedocs.yaml]() configures automated builds
4. **Extensions:** Autodoc, intersphinx, copybutton, and opengraph provide advanced features
5. **Build Process:** Automated on every push to main branch

The system follows documentation best practices: automated API generation, cross-references to external projects, responsive design, and social media integration.

---

# Page: Build and Release

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the build and release process for Gym-Trading-Env, including package configuration, local build procedures, version management, and distribution to PyPI. It covers both the Python package build system and the documentation build pipeline.

For information about the project structure and code organization, see [Project Structure](#11.1). For documentation system internals, see [Documentation System](#11.2).

---

## Build System Overview

Gym-Trading-Env uses modern Python packaging standards with `pyproject.toml` as the single source of configuration and `setuptools` as the build backend. The project follows PEP 517/518 specifications for isolated builds.

```mermaid
graph TB
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml<br/>Package metadata<br/>Dependencies<br/>Build config"]
        LICENSE["LICENSE.txt<br/>MIT License"]
        README["README.md<br/>Package description"]
    end
    
    subgraph "Build Backend"
        SETUPTOOLS["setuptools>=61.0<br/>PEP 517 build backend"]
        BUILD_META["setuptools.build_meta<br/>Build interface"]
    end
    
    subgraph "Source Code"
        SRC["src/gym_trading_env/<br/>Python package"]
    end
    
    subgraph "Build Artifacts"
        WHEEL["*.whl file<br/>Binary distribution"]
        SDIST["*.tar.gz file<br/>Source distribution"]
    end
    
    subgraph "Distribution"
        PYPI["PyPI<br/>Python Package Index"]
        TESTPYPI["TestPyPI<br/>Testing repository"]
    end
    
    PYPROJECT -->|"Specifies"| SETUPTOOLS
    PYPROJECT -->|"References"| LICENSE
    PYPROJECT -->|"References"| README
    SETUPTOOLS --> BUILD_META
    
    SRC -->|"Packaged by"| SETUPTOOLS
    PYPROJECT -->|"Configures"| SETUPTOOLS
    
    BUILD_META -->|"Produces"| WHEEL
    BUILD_META -->|"Produces"| SDIST
    
    WHEEL -->|"Upload to"| PYPI
    SDIST -->|"Upload to"| PYPI
    WHEEL -->|"Test upload to"| TESTPYPI
    SDIST -->|"Test upload to"| TESTPYPI
```

**Sources:** [pyproject.toml:1-24]()

---

## Package Configuration

The package is configured entirely through `pyproject.toml`, which defines metadata, dependencies, and build requirements.

### Build System Configuration

The build system section specifies the build backend and its dependencies:

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `requires` | `["setuptools>=61.0"]` | Build-time dependency |
| `build-backend` | `"setuptools.build_meta"` | PEP 517 build interface |

These settings enable isolated builds and ensure compatibility with modern Python packaging tools like `pip` and `build`.

**Sources:** [pyproject.toml:1-3]()

### Project Metadata

The project metadata section defines package identification and classification:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `"gym-trading-env"` | PyPI package name |
| `version` | `"0.3.2"` | Current release version |
| `license` | `{file = "LICENSE.txt"}` | MIT License reference |
| `authors` | Clement Perroud | Package author |
| `description` | Trading environment description | Short package description |
| `readme` | `"README.md"` | Long description source |
| `requires-python` | `">=3.7"` | Minimum Python version |

The `classifiers` field provides metadata for PyPI categorization:
- Programming Language: Python 3
- License: MIT
- Operating System: OS Independent

**Sources:** [pyproject.toml:5-19]()

### Dependencies

Runtime dependencies are specified in the `dependencies` array:

```toml
dependencies = [
    "pandas>=1.5.3",
    "numpy>=1.21.1", 
    "gymnasium>=0.28.1",
    "flask>=2.2.3",
    "pyecharts>=2.0.2",
    "ccxt==3.0.59",
    "nest_asyncio"
]
```

These dependencies are automatically installed when users run `pip install gym-trading-env`.

**Sources:** [pyproject.toml:20]()

### Project URLs

The package metadata includes links to the project homepage and issue tracker:

```toml
[project.urls]
"Homepage" = "https://github.com/ClementPerroud/Gym-Trading-Env"
"Bug Tracker" = "https://github.com/ClementPerroud/Gym-Trading-Env/issues"
```

These URLs appear on the PyPI package page and help users find documentation and report issues.

**Sources:** [pyproject.toml:22-24]()

---

## Local Build Process

```mermaid
flowchart LR
    subgraph "Prerequisites"
        PYTHON["Python >=3.7<br/>installed"]
        BUILD_PKG["build package<br/>pip install build"]
    end
    
    subgraph "Build Command"
        BUILD_CMD["python -m build"]
    end
    
    subgraph "Build Steps"
        PARSE["Parse pyproject.toml<br/>Extract metadata"]
        INSTALL_DEPS["Install build deps<br/>setuptools>=61.0"]
        COLLECT["Collect source files<br/>src/gym_trading_env/"]
        CREATE_WHEEL["Create wheel<br/>Binary distribution"]
        CREATE_SDIST["Create source dist<br/>Tar.gz archive"]
    end
    
    subgraph "Output"
        DIST_DIR["dist/ directory"]
        WHEEL_FILE["gym_trading_env-0.3.2-py3-none-any.whl"]
        SDIST_FILE["gym-trading-env-0.3.2.tar.gz"]
    end
    
    PYTHON --> BUILD_CMD
    BUILD_PKG --> BUILD_CMD
    
    BUILD_CMD --> PARSE
    PARSE --> INSTALL_DEPS
    INSTALL_DEPS --> COLLECT
    COLLECT --> CREATE_WHEEL
    COLLECT --> CREATE_SDIST
    
    CREATE_WHEEL --> WHEEL_FILE
    CREATE_SDIST --> SDIST_FILE
    
    WHEEL_FILE --> DIST_DIR
    SDIST_FILE --> DIST_DIR
```

### Building Distributions

To build the package locally:

1. **Install build tools:**
   ```bash
   pip install build
   ```

2. **Run the build:**
   ```bash
   python -m build
   ```

This command creates both wheel (`.whl`) and source distribution (`.tar.gz`) files in the `dist/` directory. The build process is isolated, ensuring reproducibility across different environments.

### Build Artifacts

The build produces two distribution formats:

| Artifact Type | Filename Pattern | Purpose |
|--------------|------------------|---------|
| Wheel | `gym_trading_env-{version}-py3-none-any.whl` | Binary distribution for fast installation |
| Source Distribution | `gym-trading-env-{version}.tar.gz` | Source archive for building from source |

The `py3-none-any` tag indicates the wheel is:
- Compatible with Python 3
- Not platform-specific (`none`)
- Pure Python (`any`)

**Sources:** [pyproject.toml:1-24]()

---

## Version Management

The package version is defined in a single location within `pyproject.toml`:

```toml
[project]
version = "0.3.2"
```

### Version Scheme

The project uses semantic versioning (MAJOR.MINOR.PATCH):
- **MAJOR**: Incompatible API changes
- **MINOR**: Backwards-compatible functionality additions
- **PATCH**: Backwards-compatible bug fixes

### Documentation Version Synchronization

The documentation system maintains separate version tracking in `docs/source/conf.py`:

```python
release = '0.1'
version = '0.1.0'
```

**Note:** The documentation version appears to lag behind the package version. During a release, both files should be updated to maintain consistency.

**Sources:** [pyproject.toml:7](), [docs/source/conf.py:11-12]()

---

## Release Workflow

```mermaid
flowchart TD
    START["Start Release Process"] --> UPDATE_VERSION["Update version in pyproject.toml"]
    UPDATE_VERSION --> UPDATE_DOCS_VERSION["Update version in docs/source/conf.py"]
    
    UPDATE_DOCS_VERSION --> UPDATE_CHANGELOG["Update CHANGELOG or release notes"]
    UPDATE_CHANGELOG --> COMMIT["Commit version changes"]
    
    COMMIT --> TAG["Create git tag<br/>git tag v0.3.2"]
    TAG --> PUSH_TAG["Push tag to GitHub<br/>git push origin v0.3.2"]
    
    PUSH_TAG --> BUILD["Build distributions<br/>python -m build"]
    
    BUILD --> CHECK["Check distributions<br/>twine check dist/*"]
    
    CHECK --> TEST_UPLOAD{"Test upload to TestPyPI?"}
    TEST_UPLOAD -->|"Yes"| TESTPYPI_UPLOAD["twine upload --repository testpypi dist/*"]
    TEST_UPLOAD -->|"Skip"| PYPI_UPLOAD
    
    TESTPYPI_UPLOAD --> VERIFY_TEST["Verify TestPyPI installation<br/>pip install --index-url..."]
    VERIFY_TEST --> PYPI_UPLOAD["twine upload dist/*"]
    
    PYPI_UPLOAD --> VERIFY_PYPI["Verify PyPI installation<br/>pip install gym-trading-env"]
    VERIFY_PYPI --> PUSH_COMMIT["Push version commit to GitHub"]
    
    PUSH_COMMIT --> GITHUB_RELEASE["Create GitHub Release<br/>Attach wheel and sdist"]
    GITHUB_RELEASE --> END["Release Complete"]
```

### Release Steps

1. **Version Update**
   - Update version in [pyproject.toml:7]()
   - Update version in [docs/source/conf.py:11-12]()
   - Ensure versions are synchronized

2. **Version Control**
   - Commit version changes
   - Create annotated git tag: `git tag -a v0.3.2 -m "Release v0.3.2"`
   - Push tag: `git push origin v0.3.2`

3. **Build Package**
   ```bash
   python -m build
   ```

4. **Validate Build**
   ```bash
   twine check dist/*
   ```

5. **Test Upload (Optional but Recommended)**
   ```bash
   twine upload --repository testpypi dist/*
   pip install --index-url https://test.pypi.org/simple/ gym-trading-env
   ```

6. **Production Upload**
   ```bash
   twine upload dist/*
   ```

7. **Verify Installation**
   ```bash
   pip install --upgrade gym-trading-env
   ```

8. **GitHub Release**
   - Create release on GitHub from pushed tag
   - Attach wheel and source distribution files
   - Add release notes describing changes

**Sources:** [pyproject.toml:7](), [docs/source/conf.py:11-12]()

---

## Documentation Build Pipeline

The documentation system runs independently from the package build process but should be synchronized with package releases.

```mermaid
graph TB
    subgraph "Documentation Source"
        RST_FILES["docs/source/*.rst<br/>Tutorial content"]
        CONF_PY["docs/source/conf.py<br/>Sphinx configuration"]
        STATIC["docs/source/_static/<br/>CSS, images, logos"]
    end
    
    subgraph "Source Code"
        SRC_CODE["src/gym_trading_env/<br/>Python modules<br/>Docstrings"]
    end
    
    subgraph "ReadTheDocs Configuration"
        RTD_YAML[".readthedocs.yaml<br/>Build settings"]
        RTD_REQUIREMENTS["docs/requirements.txt<br/>Doc dependencies"]
    end
    
    subgraph "Build Process"
        SPHINX["Sphinx builder<br/>sphinx-build"]
        AUTODOC["sphinx.ext.autodoc<br/>API extraction"]
        FURO["Furo theme<br/>HTML rendering"]
    end
    
    subgraph "Output"
        HTML["HTML documentation"]
        SEARCH["Search index"]
    end
    
    subgraph "Deployment"
        RTD_SERVER["ReadTheDocs<br/>gym-trading-env.rtd.io"]
    end
    
    CONF_PY -->|"Configures"| SPHINX
    RST_FILES -->|"Content for"| SPHINX
    STATIC -->|"Assets for"| SPHINX
    RTD_YAML -->|"Configures"| RTD_SERVER
    RTD_REQUIREMENTS -->|"Installs"| SPHINX
    
    SRC_CODE -->|"Docstrings for"| AUTODOC
    AUTODOC -->|"Extension of"| SPHINX
    FURO -->|"Theme for"| SPHINX
    
    SPHINX -->|"Generates"| HTML
    SPHINX -->|"Generates"| SEARCH
    
    HTML -->|"Deployed to"| RTD_SERVER
    SEARCH -->|"Deployed to"| RTD_SERVER
```

### Documentation Configuration

The Sphinx configuration is defined in [docs/source/conf.py:1-51]():

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `project` | `'Gym Trading Env'` | Documentation title |
| `release` | `'0.1'` | Short version |
| `version` | `'0.1.0'` | Full version |
| `html_theme` | `'furo'` | Modern documentation theme |

### Sphinx Extensions

The documentation uses several Sphinx extensions:

```python
extensions = [
    'sphinx.ext.githubpages',  # GitHub Pages support
    'sphinx.ext.autodoc',      # API documentation from docstrings
    'sphinx.ext.intersphinx',  # Cross-project references
    'sphinx_copybutton',       # Copy button for code blocks
    "sphinxext.opengraph"      # Open Graph meta tags
]
```

**Sources:** [docs/source/conf.py:16-22]()

### Local Documentation Build

To build documentation locally:

1. **Install documentation dependencies:**
   ```bash
   pip install sphinx furo sphinx-copybutton sphinxext-opengraph
   ```

2. **Build HTML documentation:**
   ```bash
   cd docs
   make html
   ```

3. **View documentation:**
   Open `docs/build/html/index.html` in a browser

### ReadTheDocs Deployment

Documentation is automatically built and deployed to ReadTheDocs when commits are pushed to the repository. The deployment URL is configured in the Open Graph settings:

```python
ogp_site_url = "https://gym-trading-env.readthedocs.io/"
```

**Sources:** [docs/source/conf.py:1-51]()

---

## Distribution Channels

The package is distributed through multiple channels:

| Channel | URL | Purpose |
|---------|-----|---------|
| PyPI | `https://pypi.org/project/gym-trading-env/` | Primary distribution for `pip install` |
| GitHub Releases | Repository releases page | Version archives with assets |
| GitHub Repository | `https://github.com/ClementPerroud/Gym-Trading-Env` | Source code access |

### Installation Methods

Users can install the package through:

1. **PyPI (Recommended):**
   ```bash
   pip install gym-trading-env
   ```

2. **Specific version:**
   ```bash
   pip install gym-trading-env==0.3.2
   ```

3. **Development version from GitHub:**
   ```bash
   pip install git+https://github.com/ClementPerroud/Gym-Trading-Env.git
   ```

4. **Local development installation:**
   ```bash
   git clone https://github.com/ClementPerroud/Gym-Trading-Env.git
   cd Gym-Trading-Env
   pip install -e .
   ```

**Sources:** [pyproject.toml:22-24]()

---

## Pre-Release Checklist

Before releasing a new version:

- [ ] All tests pass
- [ ] Version updated in `pyproject.toml`
- [ ] Version updated in `docs/source/conf.py`
- [ ] CHANGELOG or release notes updated
- [ ] Documentation builds without errors
- [ ] Local build produces valid distributions
- [ ] Git tag created and pushed
- [ ] TestPyPI upload tested (optional)
- [ ] PyPI upload successful
- [ ] GitHub release created with assets
- [ ] Installation verified from PyPI

**Sources:** [pyproject.toml:1-24](), [docs/source/conf.py:1-51]()

---

# Page: Integration with RL Frameworks

# Integration with RL Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document explains how to use Gym-Trading-Env with reinforcement learning frameworks. The trading environments (`TradingEnv` and `MultiDatasetTradingEnv`) implement the standard Gymnasium API, making them compatible with any RL framework that supports Gymnasium environments.

For basic environment usage patterns, see [Quick Start Tutorial](#2.2). For environment configuration details, see [Environment Configuration](#5.1). For advanced training features like multi-dataset and vectorized training, see [Advanced Features](#6).

## Gymnasium API Compliance

The trading environments fully implement the Gymnasium interface, providing standard methods and attributes that all RL frameworks expect.

### Standard Interface

```mermaid
classDiagram
    class Gymnasium_Env {
        <<interface>>
        +action_space: Space
        +observation_space: Space
        +reset() (observation, info)
        +step(action) (obs, reward, done, truncated, info)
        +render() Any
        +close() None
    }
    
    class TradingEnv {
        +action_space: Discrete
        +observation_space: Box
        +reset() tuple
        +step(position_index) tuple
        +render(mode) Any
        +close() None
    }
    
    class MultiDatasetTradingEnv {
        +action_space: Discrete
        +observation_space: Box
        +reset() tuple
        +step(position_index) tuple
    }
    
    Gymnasium_Env <|-- TradingEnv
    TradingEnv <|-- MultiDatasetTradingEnv
```

**Sources:** [pyproject.toml:20]() (gymnasium dependency), [rl_tutorial.rst:134-142]() (environment creation)

### Space Definitions

The environments define their spaces as follows:

| Attribute | Type | Description |
|-----------|------|-------------|
| `action_space` | `gymnasium.spaces.Discrete(n)` | Discrete space with `n` positions from the `positions` parameter |
| `observation_space` | `gymnasium.spaces.Box` | Continuous box space with shape `(n_features,)` based on DataFrame columns |

The action space size corresponds to the number of positions specified during environment initialization. For example, `positions=[-1, 0, 1]` creates a `Discrete(3)` action space.

**Sources:** [rl_tutorial.rst:11-44]() (action space explanation)

## Framework Compatibility

### Supported Frameworks

```mermaid
graph TB
    subgraph "Gym-Trading-Env Core"
        TE["TradingEnv<br/>MultiDatasetTradingEnv"]
    end
    
    subgraph "Popular RL Frameworks"
        SB3["Stable-Baselines3<br/>PPO, A2C, SAC, etc."]
        RLLIB["Ray RLlib<br/>Distributed Training"]
        CLEANRL["CleanRL<br/>Minimal Implementations"]
    end
    
    subgraph "Custom Implementations"
        CUSTOM["Custom Algorithms<br/>PyTorch/TensorFlow"]
        RESEARCH["Research Code<br/>Novel Methods"]
    end
    
    subgraph "Training Acceleration"
        VEC["gymnasium.vector<br/>SyncVectorEnv<br/>AsyncVectorEnv"]
    end
    
    TE -->|"gym.make()"| SB3
    TE -->|"RLlib config"| RLLIB
    TE -->|"gym.make()"| CLEANRL
    TE -->|"reset()/step()"| CUSTOM
    TE -->|"reset()/step()"| RESEARCH
    TE -->|"Wraps multiple envs"| VEC
    VEC -->|"Parallel rollouts"| SB3
    VEC -->|"Parallel rollouts"| RLLIB
```

The Gymnasium interface provides a stable contract between the environment and RL frameworks, ensuring compatibility across the ecosystem.

**Sources:** [README.md:27-28]() (environment purpose), [pyproject.toml:20]() (gymnasium dependency)

## Stable-Baselines3 Integration

Stable-Baselines3 (SB3) is a set of reliable implementations of RL algorithms based on PyTorch. Integration requires only standard Gymnasium environment creation.

### Basic Integration Pattern

The environment can be used directly with any SB3 algorithm:

```mermaid
sequenceDiagram
    participant User
    participant gym
    participant TradingEnv
    participant SB3_Algorithm
    
    User->>gym: gym.make("TradingEnv", df=df, ...)
    gym->>TradingEnv: __init__(df, positions, ...)
    TradingEnv-->>gym: env instance
    gym-->>User: env
    
    User->>SB3_Algorithm: PPO(policy, env, ...)
    SB3_Algorithm->>TradingEnv: reset()
    TradingEnv-->>SB3_Algorithm: observation, info
    
    loop Training Loop
        SB3_Algorithm->>TradingEnv: step(action)
        TradingEnv-->>SB3_Algorithm: obs, reward, done, truncated, info
    end
    
    User->>SB3_Algorithm: learn(total_timesteps)
    SB3_Algorithm-->>User: trained model
```

### Algorithm Selection

The following table shows common SB3 algorithms suitable for trading:

| Algorithm | Type | Best For | Action Space |
|-----------|------|----------|--------------|
| PPO | On-policy | General purpose, stable | Discrete |
| A2C | On-policy | Fast training | Discrete |
| DQN | Off-policy | Sample efficiency | Discrete |
| SAC | Off-policy | Continuous actions | Requires action space modification |
| TD3 | Off-policy | Continuous actions | Requires action space modification |

For position-based trading (discrete actions), `PPO`, `A2C`, and `DQN` work directly without modification.

**Sources:** [rl_tutorial.rst:17-30]() (position system explanation)

### Multi-Environment Training

SB3 benefits from vectorized environments for faster data collection:

```mermaid
graph LR
    subgraph "Vectorized Setup"
        VEC["SyncVectorEnv<br/>or AsyncVectorEnv"]
        E1["TradingEnv<br/>Instance 1"]
        E2["TradingEnv<br/>Instance 2"]
        EN["TradingEnv<br/>Instance N"]
    end
    
    subgraph "SB3 Training"
        ALG["PPO/A2C/DQN<br/>Algorithm"]
        BUF["Replay Buffer<br/>or Rollout Buffer"]
    end
    
    VEC --> E1
    VEC --> E2
    VEC --> EN
    ALG <--> VEC
    ALG --> BUF
```

Each vectorized environment instance can use the same or different datasets. For multi-dataset training to prevent overfitting, see [Multi-Dataset Training](#6.1).

**Sources:** [rl_tutorial.rst:134-142]() (environment creation)

## Ray RLlib Integration

Ray RLlib provides scalable distributed RL training with support for multiple frameworks and algorithms.

### Configuration Pattern

RLlib uses a configuration-based approach for environment setup:

```mermaid
graph TB
    subgraph "RLlib Configuration"
        CONFIG["RLlib Config Dict"]
        ENV_CONFIG["env_config<br/>Parameters"]
        ENV_CREATOR["Environment Creator<br/>Callable Function"]
    end
    
    subgraph "Environment Registration"
        REG["tune.register_env()"]
        FACTORY["Lambda or Function<br/>Returns TradingEnv"]
    end
    
    subgraph "Training Setup"
        TRAINER["Trainer/Algorithm<br/>PPO, APPO, etc."]
        WORKERS["RolloutWorkers<br/>Parallel Envs"]
    end
    
    CONFIG --> ENV_CONFIG
    ENV_CONFIG --> ENV_CREATOR
    ENV_CREATOR --> REG
    REG --> FACTORY
    FACTORY --> WORKERS
    CONFIG --> TRAINER
    TRAINER --> WORKERS
```

### Distributed Training Capabilities

RLlib enables distributed training across multiple CPU cores or machines:

| Feature | Description | Benefit |
|---------|-------------|---------|
| Remote Workers | Parallel environment rollouts on separate processes/machines | Faster data collection |
| GPU Utilization | Centralized policy training on GPU while CPU workers collect data | Efficient resource usage |
| Async Training | APPO algorithm with asynchronous updates | Maximum throughput |
| Hyperparameter Tuning | Integration with Ray Tune for parallel HPO | Automated optimization |

For environments with long episodes (common in trading), distributed rollouts significantly reduce wall-clock training time.

**Sources:** [README.md:38-42]() (key features)

### Multi-Dataset Distribution

RLlib workers can be configured to use different datasets, providing built-in multi-dataset training:

```mermaid
graph TB
    subgraph "Dataset Pool"
        DS1["Dataset 1<br/>2020 Data"]
        DS2["Dataset 2<br/>2021 Data"]
        DS3["Dataset 3<br/>2022 Data"]
    end
    
    subgraph "RLlib Workers"
        W1["Worker 1<br/>TradingEnv"]
        W2["Worker 2<br/>TradingEnv"]
        W3["Worker 3<br/>TradingEnv"]
    end
    
    subgraph "Central Trainer"
        POLICY["Policy Network<br/>Shared Parameters"]
        LEARNER["Learner<br/>Gradient Updates"]
    end
    
    DS1 -->|"env_config"| W1
    DS2 -->|"env_config"| W2
    DS3 -->|"env_config"| W3
    
    W1 -->|"Rollouts"| POLICY
    W2 -->|"Rollouts"| POLICY
    W3 -->|"Rollouts"| POLICY
    
    POLICY --> LEARNER
    LEARNER -->|"Updated Weights"| POLICY
```

This pattern naturally implements multi-dataset training without requiring `MultiDatasetTradingEnv`, though `MultiDatasetTradingEnv` can also be used with RLlib for per-episode dataset rotation.

**Sources:** [rl_tutorial.rst:134-142]() (environment initialization)

## Custom RL Algorithm Integration

For researchers implementing novel algorithms or custom trading strategies, the standard Gymnasium interface provides straightforward integration.

### Basic Training Loop Structure

```mermaid
sequenceDiagram
    participant Algorithm
    participant TradingEnv
    participant Policy
    participant ReplayBuffer
    
    Algorithm->>TradingEnv: reset()
    TradingEnv-->>Algorithm: observation, info
    
    loop Episode
        Algorithm->>Policy: select_action(observation)
        Policy-->>Algorithm: action
        Algorithm->>TradingEnv: step(action)
        TradingEnv-->>Algorithm: next_obs, reward, done, truncated, info
        Algorithm->>ReplayBuffer: store(obs, action, reward, next_obs, done)
        
        alt Training Step
            Algorithm->>ReplayBuffer: sample_batch()
            ReplayBuffer-->>Algorithm: batch
            Algorithm->>Policy: update(batch)
        end
        
        alt Episode Done
            Algorithm->>TradingEnv: reset()
            TradingEnv-->>Algorithm: observation, info
        end
    end
```

### State and Information Access

The environment provides rich information through the `info` dictionary returned by `reset()` and `step()`:

| Info Key | Description | Use Case |
|----------|-------------|----------|
| Custom metrics | User-defined performance indicators | Algorithm-specific tracking |
| Episode statistics | Returns, Sharpe ratio, etc. | Performance logging |
| Portfolio state | Current positions, value | State augmentation |

For accessing historical states within custom reward functions or metrics, see [History Object](#8.4).

**Sources:** [rl_tutorial.rst:154-160]() (basic training loop)

### PyTorch/TensorFlow Integration

The observation and action spaces work seamlessly with deep learning frameworks:

```mermaid
graph LR
    subgraph "Environment"
        OBS["Observations<br/>numpy.ndarray<br/>shape: (n_features,)"]
        ACT["Actions<br/>int<br/>range: [0, n_positions)"]
    end
    
    subgraph "PyTorch"
        TENSOR["torch.Tensor<br/>Batch Processing"]
        NET["Neural Network<br/>Policy/Q-Network"]
    end
    
    subgraph "TensorFlow"
        TF_TENSOR["tf.Tensor<br/>Batch Processing"]
        TF_NET["Keras Model<br/>Policy/Q-Network"]
    end
    
    OBS -->|"torch.from_numpy()"| TENSOR
    TENSOR --> NET
    NET -->|"argmax()/sample()"| ACT
    
    OBS -->|"tf.convert_to_tensor()"| TF_TENSOR
    TF_TENSOR --> TF_NET
    TF_NET -->|"argmax()/sample()"| ACT
```

The numpy array format of observations allows direct conversion to tensors without data copying overhead.

**Sources:** [pyproject.toml:20]() (numpy dependency)

## Vectorized Environment Support

Vectorized environments enable parallel rollout collection, significantly improving training efficiency for all frameworks.

### Gymnasium Vector API

```mermaid
graph TB
    subgraph "Vector Environment Types"
        SYNC["SyncVectorEnv<br/>Sequential Execution"]
        ASYNC["AsyncVectorEnv<br/>Parallel Execution"]
    end
    
    subgraph "Environment Instances"
        E1["TradingEnv 1"]
        E2["TradingEnv 2"]
        E3["TradingEnv 3"]
        EN["TradingEnv N"]
    end
    
    subgraph "RL Algorithm"
        ALG["Training Algorithm<br/>Any Framework"]
    end
    
    SYNC --> E1
    SYNC --> E2
    SYNC --> E3
    SYNC --> EN
    
    ASYNC --> E1
    ASYNC --> E2
    ASYNC --> E3
    ASYNC --> EN
    
    ALG <-->|"Batched reset()/step()"| SYNC
    ALG <-->|"Batched reset()/step()"| ASYNC
```

### Synchronous vs Asynchronous

| Type | Execution | Best For | Overhead |
|------|-----------|----------|----------|
| `SyncVectorEnv` | Sequential in single process | Debugging, light envs | Minimal |
| `AsyncVectorEnv` | Parallel across processes | Heavy computation, slow envs | Process communication |

For trading environments with moderate computation (feature calculation, portfolio updates), `SyncVectorEnv` often provides the best balance of performance and simplicity. Use `AsyncVectorEnv` when episode steps are computationally expensive or environments interact with external systems.

**Sources:** [README.md:38-42]() (performance features)

### Multi-Dataset Vectorization

Combining vectorized environments with multi-dataset training provides robust generalization:

```mermaid
graph TB
    subgraph "Vectorized Multi-Dataset Setup"
        VEC["Vector Environment<br/>N parallel envs"]
    end
    
    subgraph "Dataset Assignment Strategy"
        SAME["Same Dataset<br/>All envs use one dataset"]
        DIFF["Different Datasets<br/>Each env uses unique dataset"]
        MULTI["MultiDatasetTradingEnv<br/>Each env rotates datasets"]
    end
    
    subgraph "Training Benefits"
        SPEED["Faster Training<br/>Parallel rollouts"]
        ROBUST["Robust Learning<br/>Diverse experiences"]
        GENERAL["Better Generalization<br/>Multiple market conditions"]
    end
    
    VEC --> SAME
    VEC --> DIFF
    VEC --> MULTI
    
    SAME --> SPEED
    DIFF --> SPEED
    DIFF --> ROBUST
    MULTI --> SPEED
    MULTI --> ROBUST
    MULTI --> GENERAL
```

The choice depends on training objectives:
- **Same dataset**: Maximum sample efficiency, risk of overfitting
- **Different datasets**: Good generalization, requires more datasets
- **MultiDatasetTradingEnv**: Best generalization, automatic rotation per episode

**Sources:** [rl_tutorial.rst:134-142]() (environment creation)

## Common Integration Patterns

### Environment Factory Pattern

For reproducible training across different frameworks:

```mermaid
graph LR
    subgraph "Configuration"
        CFG["Config Dict<br/>df, positions,<br/>fees, etc."]
    end
    
    subgraph "Factory Function"
        FACTORY["make_env()<br/>Callable"]
        PREPROC["Data Preprocessing"]
        CREATE["gym.make()"]
    end
    
    subgraph "Usage Contexts"
        SB3_USE["SB3 Training"]
        RLLIB_USE["RLlib Training"]
        EVAL["Evaluation"]
        VEC_USE["Vectorized Envs"]
    end
    
    CFG --> FACTORY
    FACTORY --> PREPROC
    PREPROC --> CREATE
    CREATE --> SB3_USE
    CREATE --> RLLIB_USE
    CREATE --> EVAL
    CREATE --> VEC_USE
```

A factory function encapsulates data loading, preprocessing, and environment creation, ensuring consistent configuration across training runs and frameworks.

**Sources:** [rl_tutorial.rst:54-86]() (data loading and preprocessing)

### Episode Logging Pattern

All frameworks can leverage the environment's logging capabilities:

```mermaid
sequenceDiagram
    participant Framework
    participant TradingEnv
    participant LogFile
    
    Framework->>TradingEnv: reset()
    
    loop Training Episodes
        Framework->>TradingEnv: step(action)
        Note over TradingEnv: Records state,<br/>actions, rewards
    end
    
    Framework->>TradingEnv: save_for_render(path)
    TradingEnv->>LogFile: Serialize episode data
    
    Note over Framework,LogFile: Training continues...<br/>Logs accumulate
    
    Framework->>TradingEnv: Final episode
    Framework->>TradingEnv: save_for_render(path)
    TradingEnv->>LogFile: Serialize episode data
```

Episode logs can be saved periodically during training without interrupting the learning process, then visualized later using the Renderer. See [Renderer System](#7.1) for visualization details.

**Sources:** [rl_tutorial.rst:167]() (rendering reference)

### Reward Function Customization

All frameworks benefit from domain-specific reward shaping:

```mermaid
graph TB
    subgraph "Default Reward"
        DEF["Portfolio Value Change<br/>reward = portfolio_value[t] - portfolio_value[t-1]"]
    end
    
    subgraph "Custom Reward Functions"
        SHARPE["Sharpe Ratio<br/>Risk-adjusted returns"]
        DRAWDOWN["Drawdown Penalty<br/>Discourage large losses"]
        HOLDING["Holding Penalty<br/>Encourage trading"]
        MULTI["Multi-objective<br/>Weighted combination"]
    end
    
    subgraph "Implementation"
        FUNC["reward_function parameter<br/>Callable[History] -> float"]
        HIST["History object<br/>Access to all past states"]
    end
    
    DEF -.->|"Can replace with"| SHARPE
    DEF -.->|"Can replace with"| DRAWDOWN
    DEF -.->|"Can replace with"| HOLDING
    DEF -.->|"Can replace with"| MULTI
    
    SHARPE --> FUNC
    DRAWDOWN --> FUNC
    HOLDING --> FUNC
    MULTI --> FUNC
    
    FUNC --> HIST
```

Custom reward functions receive the `History` object, providing access to portfolio values, positions, actions, and custom metrics. See [Custom Reward Functions](#8.1) for implementation details.

**Sources:** [rl_tutorial.rst:165]() (customization reference)

## Framework-Specific Considerations

### Observation Normalization

Different frameworks handle observation normalization differently:

| Framework | Normalization | Notes |
|-----------|---------------|-------|
| Stable-Baselines3 | `VecNormalize` wrapper | Optional, tracks running statistics |
| RLlib | Built-in preprocessors | Configured in algorithm settings |
| Custom | Manual implementation | Full control over scaling method |

Features should be preprocessed to reasonable ranges (e.g., using percentage changes, ratios) before environment initialization. Additional normalization can be applied by the framework.

**Sources:** [rl_tutorial.rst:98-118]() (feature engineering)

### Action Space Handling

The discrete action space (position indices) works identically across frameworks:

```mermaid
graph LR
    subgraph "Environment Action Space"
        DISC["Discrete(N)<br/>positions = [-1, 0, 0.5, 1]<br/>N = 4"]
    end
    
    subgraph "Framework Action Selection"
        SB3_ACT["SB3: Categorical<br/>Distribution"]
        RLLIB_ACT["RLlib: Discrete<br/>Action Distribution"]
        CUSTOM_ACT["Custom: Softmax<br/>or Argmax"]
    end
    
    subgraph "Position Execution"
        ENV["TradingEnv.step(action_idx)<br/>Maps to positions[action_idx]"]
    end
    
    DISC --> SB3_ACT
    DISC --> RLLIB_ACT
    DISC --> CUSTOM_ACT
    
    SB3_ACT --> ENV
    RLLIB_ACT --> ENV
    CUSTOM_ACT --> ENV
```

The environment automatically maps action indices to position values, so frameworks only need to select an integer action in `[0, N)`.

**Sources:** [rl_tutorial.rst:14-30]() (position explanation)

### Hyperparameter Guidance

Framework-independent hyperparameter considerations for trading environments:

| Parameter | Recommendation | Rationale |
|-----------|----------------|-----------|
| Episode length | Match validation period | Realistic evaluation timeframe |
| Learning rate | Start conservative (1e-4) | Financial data is noisy |
| Batch size | Larger (256-2048) | More stable gradients |
| Training timesteps | Millions | Complex temporal patterns |
| Reward discount (γ) | 0.99-0.999 | Long-term planning needed |

These values should be tuned based on specific market conditions and trading strategies.

**Sources:** [rl_tutorial.rst:154-164]() (training loop example)

## Best Practices

### Training Workflow

```mermaid
flowchart TD
    START["Start"] --> DATA["Prepare Data<br/>Download, clean, engineer features"]
    DATA --> SINGLE["Single-Dataset Testing<br/>Verify environment setup"]
    SINGLE --> BASELINE["Baseline Evaluation<br/>Random or simple agent"]
    BASELINE --> MULTI{"Multi-Dataset<br/>Available?"}
    
    MULTI -->|"Yes"| MULTITRAIN["Multi-Dataset Training<br/>Better generalization"]
    MULTI -->|"No"| SINGLETRAIN["Single-Dataset Training<br/>Be aware of overfitting"]
    
    MULTITRAIN --> VEC{"Use<br/>Vectorization?"}
    SINGLETRAIN --> VEC
    
    VEC -->|"Yes"| VECTRAIN["Vectorized Training<br/>Faster iteration"]
    VEC -->|"No"| SEQTRAIN["Sequential Training<br/>Simpler debugging"]
    
    VECTRAIN --> MONITOR["Monitor Performance<br/>Custom metrics, episode logs"]
    SEQTRAIN --> MONITOR
    
    MONITOR --> EVAL["Evaluation<br/>Unseen test periods"]
    EVAL --> VIS["Visualization<br/>Renderer analysis"]
    VIS --> DECIDE{"Satisfactory?"}
    
    DECIDE -->|"No"| TUNE["Tune Hyperparameters<br/>Adjust rewards/features"]
    DECIDE -->|"Yes"| DEPLOY["Deploy/Publish Results"]
    
    TUNE --> MULTI
```

### Debugging Recommendations

When integrating with a new framework:

1. **Start Simple**: Use `TradingEnv` with minimal features and short episodes
2. **Verify Spaces**: Print `env.action_space` and `env.observation_space` to confirm framework compatibility
3. **Test Episode**: Run one complete episode manually before starting training
4. **Check Info Dict**: Inspect the `info` dictionary for custom metrics and episode statistics
5. **Save Early**: Use `save_for_render()` on early episodes to visualize behavior
6. **Compare Frameworks**: Test the same configuration across different frameworks to validate consistency

**Sources:** [rl_tutorial.rst:154-164]() (basic episode execution)

---

This document provides the foundation for integrating Gym-Trading-Env with any reinforcement learning framework. For specific implementation examples, see [Examples and Tutorials](#10). For advanced customization of the training process, see [Customization Guide](#8).

---

# Page: Stable-Baselines3

# Stable-Baselines3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page explains how to integrate Gym-Trading-Env with Stable-Baselines3 (SB3), a popular reinforcement learning library that provides implementations of state-of-the-art RL algorithms. Since Gym-Trading-Env implements the Gymnasium API standard, it is fully compatible with Stable-Baselines3 without requiring any custom adapters or wrappers.

For information about using the trading environment with other RL frameworks, see [Ray RLlib](#12.2) and [Custom RL Algorithms](#12.3). For general environment configuration and features, see [Trading Environments](#3) and [Training RL Agents](#5).

---

## Integration Architecture

Gym-Trading-Env achieves Stable-Baselines3 compatibility through strict adherence to the Gymnasium API contract. The `TradingEnv` and `MultiDatasetTradingEnv` classes implement all required Gymnasium methods (`reset()`, `step()`, `render()`, etc.), making them drop-in compatible with SB3 algorithms.

```mermaid
graph TB
    subgraph "User Code"
        USER_SCRIPT["Training Script<br/>(Python)"]
    end
    
    subgraph "Stable-Baselines3 Library"
        SB3_ALGO["Algorithm Classes<br/>PPO, A2C, SAC, TD3, DQN"]
        SB3_POLICY["Policy Networks<br/>MlpPolicy, CnnPolicy"]
        SB3_BUFFER["Replay Buffers<br/>Experience Storage"]
        SB3_CALLBACKS["Callbacks<br/>EvalCallback, CheckpointCallback"]
    end
    
    subgraph "Gym-Trading-Env"
        GYM_MAKE["gym.make()<br/>Environment Factory"]
        TRADING_ENV["TradingEnv /<br/>MultiDatasetTradingEnv"]
        HISTORY["History Object<br/>State Tracking"]
        PORTFOLIO["Portfolio Manager<br/>Asset Valuation"]
    end
    
    subgraph "Gymnasium API Contract"
        RESET["reset() -> obs, info"]
        STEP["step(action) -> obs, reward, done, truncated, info"]
        ACTION_SPACE["action_space<br/>Discrete or Box"]
        OBS_SPACE["observation_space<br/>Box"]
    end
    
    USER_SCRIPT -->|"Instantiates"| SB3_ALGO
    USER_SCRIPT -->|"Creates via"| GYM_MAKE
    GYM_MAKE -->|"Returns"| TRADING_ENV
    
    SB3_ALGO -->|"Calls"| RESET
    SB3_ALGO -->|"Calls"| STEP
    SB3_ALGO -->|"Reads"| ACTION_SPACE
    SB3_ALGO -->|"Reads"| OBS_SPACE
    
    RESET -.->|"Implemented by"| TRADING_ENV
    STEP -.->|"Implemented by"| TRADING_ENV
    ACTION_SPACE -.->|"Defined by"| TRADING_ENV
    OBS_SPACE -.->|"Defined by"| TRADING_ENV
    
    SB3_ALGO --> SB3_POLICY
    SB3_ALGO --> SB3_BUFFER
    SB3_ALGO --> SB3_CALLBACKS
    
    TRADING_ENV --> HISTORY
    TRADING_ENV --> PORTFOLIO
```

**Integration Flow Diagram**

The diagram shows that SB3 algorithms interact with `TradingEnv` exclusively through the Gymnasium API contract. The algorithm never directly accesses internal environment state (`History`, `Portfolio`), ensuring loose coupling and maintainability.

Sources: [pyproject.toml:20](), [docs/source/rl_tutorial.rst:134-142]()

---

## Installation

Stable-Baselines3 is not included as a dependency in `gym-trading-env` and must be installed separately. This keeps the core package lightweight for users who prefer alternative RL frameworks.

### Install Both Packages

```bash
# Install gym-trading-env
pip install gym-trading-env

# Install stable-baselines3
pip install stable-baselines3
```

### Verify Installation

```python
import gymnasium as gym
import gym_trading_env
from stable_baselines3 import PPO

# Test environment creation
env = gym.make('TradingEnv', df=your_dataframe, positions=[0, 1])
print(f"Action space: {env.action_space}")
print(f"Observation space: {env.observation_space}")
```

Sources: [pyproject.toml:20]()

---

## Basic Training Workflow

The following workflow demonstrates training a Proximal Policy Optimization (PPO) agent on a trading environment. This pattern applies to all SB3 algorithms with minimal modifications.

```mermaid
sequenceDiagram
    participant Script as "Training Script"
    participant SB3 as "PPO Algorithm"
    participant Env as "TradingEnv"
    participant Hist as "History"
    participant Port as "Portfolio"
    
    Script->>Env: gym.make("TradingEnv", df=data, positions=[0,1])
    Script->>SB3: PPO("MlpPolicy", env)
    Script->>SB3: model.learn(total_timesteps=10000)
    
    loop Training Loop
        SB3->>Env: reset()
        Env->>Hist: reset episode state
        Env->>Port: reset portfolio
        Env-->>SB3: observation, info
        
        loop Episode Steps
            SB3->>SB3: policy.predict(obs)
            SB3->>Env: step(action)
            Env->>Port: update_position(action)
            Env->>Hist: log_step(action, reward)
            Env-->>SB3: obs, reward, done, truncated, info
            
            alt Episode Complete
                SB3->>SB3: update_policy(collected_experience)
            end
        end
    end
    
    Script->>SB3: model.save("trading_agent")
```

**Training Sequence Diagram**

Sources: [docs/source/rl_tutorial.rst:134-159]()

### Code Example

```python
import gymnasium as gym
import gym_trading_env
from stable_baselines3 import PPO
import pandas as pd

# Load and prepare data (see section 4 for details)
df = pd.read_pickle("./data/binance-BTCUSDT-1h.pkl")
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"] / df["close"]
df["feature_high"] = df["high"] / df["close"]
df["feature_low"] = df["low"] / df["close"]
df.dropna(inplace=True)

# Create environment
env = gym.make(
    "TradingEnv",
    name="BTCUSD",
    df=df,
    positions=[-1, 0, 1],  # Short, neutral, long
    trading_fees=0.01/100,
    borrow_interest_rate=0.0003/100,
)

# Initialize PPO agent
model = PPO(
    "MlpPolicy",
    env,
    verbose=1,
    learning_rate=3e-4,
    n_steps=2048,
)

# Train the agent
model.learn(total_timesteps=100_000)

# Save the trained model
model.save("ppo_trading_agent")
```

This example creates a `TradingEnv` instance from [docs/source/rl_tutorial.rst:136-142]() and trains it using PPO's default hyperparameters. The `positions=[-1, 0, 1]` parameter creates a discrete action space with three positions: short (-1), neutral (0), and long (1).

Sources: [docs/source/rl_tutorial.rst:56-86](), [docs/source/rl_tutorial.rst:100-118](), [docs/source/rl_tutorial.rst:134-142]()

---

## Supported Algorithms

All Stable-Baselines3 algorithms are compatible with Gym-Trading-Env. The choice depends on the action space configuration and problem characteristics.

| Algorithm | Action Space | Suitable For | Key Features |
|-----------|--------------|--------------|--------------|
| **PPO** | Discrete, Box | General-purpose trading | Stable, good sample efficiency |
| **A2C** | Discrete, Box | Fast prototyping | Faster than PPO, less stable |
| **DQN** | Discrete only | Discrete positions | Off-policy, replay buffer |
| **SAC** | Box only | Continuous positions | Entropy regularization, very stable |
| **TD3** | Box only | Continuous positions | Twin Q-networks, noise reduction |

### Action Space Mapping

```mermaid
graph LR
    subgraph "Discrete Action Space"
        POSITIONS["positions=[−1, 0, 1]"]
        DISCRETE_SPACE["gym.spaces.Discrete(3)"]
        DQN_ALGO["DQN, PPO, A2C"]
    end
    
    subgraph "Continuous Action Space"
        BOX_POSITIONS["positions=None<br/>(default continuous)"]
        BOX_SPACE["gym.spaces.Box(low=−inf, high=inf)"]
        SAC_ALGO["SAC, TD3, PPO, A2C"]
    end
    
    POSITIONS --> DISCRETE_SPACE
    DISCRETE_SPACE --> DQN_ALGO
    
    BOX_POSITIONS --> BOX_SPACE
    BOX_SPACE --> SAC_ALGO
```

**Action Space Configuration Diagram**

When `positions` parameter is a list, the environment uses `gym.spaces.Discrete`. When `positions=None` or not specified, it defaults to `gym.spaces.Box` for continuous control.

Sources: [docs/source/rl_tutorial.rst:14-27](), [docs/source/rl_tutorial.rst:32-43]()

### Algorithm Selection Guidelines

- **PPO**: Default choice for most trading problems. Works with both discrete and continuous actions. Good balance of sample efficiency and stability.
- **SAC**: Best for continuous action spaces where you want smooth position transitions. Excellent for managing risk through entropy regularization.
- **DQN**: Use when you have a small discrete action space (e.g., 3-5 positions) and want off-policy learning.
- **A2C**: Faster training than PPO but less stable. Good for quick experiments.
- **TD3**: Alternative to SAC for continuous control with lower variance.

Sources: [docs/source/rl_tutorial.rst:17-30]()

---

## Vectorized Training

Stable-Baselines3 automatically parallelizes training when provided with vectorized environments. This significantly accelerates data collection by running multiple environment instances in parallel.

```mermaid
graph TB
    subgraph "Single Environment Training"
        SINGLE_ENV["TradingEnv"]
        SINGLE_AGENT["PPO Agent"]
        SINGLE_SPEED["Speed: N steps/sec"]
    end
    
    subgraph "Vectorized Training"
        VEC_ENV["gym.vector.SyncVectorEnv<br/>[TradingEnv × 8]"]
        VEC_AGENT["PPO Agent"]
        VEC_SPEED["Speed: ~8N steps/sec"]
        
        VEC_ENV_1["TradingEnv #1"]
        VEC_ENV_2["TradingEnv #2"]
        VEC_ENV_3["TradingEnv #3"]
        VEC_ENV_8["TradingEnv #8"]
        
        VEC_ENV --> VEC_ENV_1
        VEC_ENV --> VEC_ENV_2
        VEC_ENV --> VEC_ENV_3
        VEC_ENV --> VEC_ENV_8
    end
    
    SINGLE_AGENT -.->|"Collects from"| SINGLE_ENV
    VEC_AGENT -.->|"Collects from all"| VEC_ENV
```

**Vectorized Environment Architecture**

### Implementation

```python
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import SubprocVecEnv
import gymnasium as gym

def make_env():
    """Factory function for environment creation"""
    def _init():
        env = gym.make(
            "TradingEnv",
            name="BTCUSD",
            df=df.copy(),  # Each env needs its own DataFrame copy
            positions=[-1, 0, 1],
            trading_fees=0.01/100,
        )
        return env
    return _init

# Create 8 parallel environments
n_envs = 8
env = SubprocVecEnv([make_env() for _ in range(n_envs)])

# Train with parallel data collection
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=100_000)
```

### Vectorization Considerations

**Data Copying**: Each environment instance should receive a copy of the DataFrame to avoid shared state issues. Use `df.copy()` in the factory function.

**Memory Usage**: Vectorized environments multiply memory consumption by the number of parallel instances. Monitor RAM usage when using large datasets.

**Determinism**: For reproducible results, set seeds in the environment factory function.

Sources: [docs/source/rl_tutorial.rst:134-142]()

---

## Model Evaluation

After training, evaluate the agent's performance on unseen data to assess generalization. SB3 provides the `EvalCallback` for periodic evaluation during training.

### Evaluation Loop

```python
from stable_baselines3 import PPO
import gymnasium as gym

# Load trained model
model = PPO.load("ppo_trading_agent")

# Create evaluation environment with held-out data
eval_df = pd.read_pickle("./data/test_data.pkl")
# ... prepare features ...

eval_env = gym.make(
    "TradingEnv",
    name="BTCUSD_TEST",
    df=eval_df,
    positions=[-1, 0, 1],
    trading_fees=0.01/100,
)

# Run evaluation episodes
n_episodes = 10
for episode in range(n_episodes):
    obs, info = eval_env.reset()
    done, truncated = False, False
    episode_reward = 0
    
    while not done and not truncated:
        action, _states = model.predict(obs, deterministic=True)
        obs, reward, done, truncated, info = eval_env.step(action)
        episode_reward += reward
    
    print(f"Episode {episode + 1}: Reward = {episode_reward:.2f}")
```

### Evaluation Callback

```python
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import EvalCallback

# Create training and evaluation environments
train_env = gym.make("TradingEnv", df=train_df, ...)
eval_env = gym.make("TradingEnv", df=eval_df, ...)

# Setup evaluation callback
eval_callback = EvalCallback(
    eval_env,
    best_model_save_path='./logs/',
    log_path='./logs/',
    eval_freq=10_000,  # Evaluate every 10k steps
    deterministic=True,
    render=False,
)

# Train with periodic evaluation
model = PPO("MlpPolicy", train_env, verbose=1)
model.learn(total_timesteps=100_000, callback=eval_callback)
```

The `EvalCallback` automatically saves the best-performing model based on evaluation rewards, enabling easy selection of the optimal checkpoint.

Sources: [docs/source/rl_tutorial.rst:154-159]()

---

## Saving and Loading Models

SB3 provides built-in model persistence through `save()` and `load()` methods. These serialize both the policy network and algorithm state (optimizer, replay buffer, etc.).

### Model Persistence

```python
# Save trained model
model.save("models/ppo_trading_agent")

# Load model (class must match original)
from stable_baselines3 import PPO
loaded_model = PPO.load("models/ppo_trading_agent")

# Continue training from checkpoint
loaded_model.learn(total_timesteps=50_000)
```

### Model Components Mapping

```mermaid
graph TB
    subgraph "Saved Model File"
        MODEL_FILE["ppo_trading_agent.zip"]
    end
    
    subgraph "Serialized Components"
        POLICY_NET["Policy Network<br/>MLP weights & biases"]
        VALUE_NET["Value Network<br/>MLP weights & biases"]
        OPTIMIZER["Optimizer State<br/>Adam parameters"]
        HYPERPARAMS["Hyperparameters<br/>learning_rate, gamma, etc."]
    end
    
    subgraph "Not Saved"
        ENVIRONMENT["Environment Instance<br/>TradingEnv"]
        REPLAY_BUFFER["Replay Buffer<br/>(DQN/SAC only)"]
    end
    
    MODEL_FILE --> POLICY_NET
    MODEL_FILE --> VALUE_NET
    MODEL_FILE --> OPTIMIZER
    MODEL_FILE --> HYPERPARAMS
    
    MODEL_FILE -.->|"Must recreate"| ENVIRONMENT
```

**Model Serialization Components**

**Important**: The environment instance is NOT saved. When loading a model for evaluation, you must recreate the environment with the same configuration (action space, observation space dimensions).

### Replay Buffer Persistence (DQN/SAC)

```python
# Save model with replay buffer
model.save("model_with_buffer")
model.save_replay_buffer("replay_buffer")

# Load model and buffer
model = DQN.load("model_with_buffer")
model.load_replay_buffer("replay_buffer")
```

Sources: [docs/source/rl_tutorial.rst:134-142]()

---

## Callbacks and Logging

SB3 callbacks enable monitoring and custom interventions during training. Common use cases include checkpointing, early stopping, and custom metrics logging.

### Built-in Callbacks

```python
from stable_baselines3.common.callbacks import (
    CheckpointCallback,
    EvalCallback,
    StopTrainingOnRewardThreshold,
    CallbackList,
)

# Save model every 10k steps
checkpoint_callback = CheckpointCallback(
    save_freq=10_000,
    save_path='./checkpoints/',
    name_prefix='trading_model',
)

# Stop when mean reward exceeds threshold
stop_callback = StopTrainingOnRewardThreshold(
    reward_threshold=1000,
    verbose=1,
)

# Combine multiple callbacks
callback_list = CallbackList([
    checkpoint_callback,
    eval_callback,
    stop_callback,
])

# Train with callbacks
model.learn(total_timesteps=100_000, callback=callback_list)
```

### Custom Callback for Trading Metrics

```python
from stable_baselines3.common.callbacks import BaseCallback
import numpy as np

class TradingMetricsCallback(BaseCallback):
    """
    Custom callback for logging trading-specific metrics.
    Accesses the environment's History object for performance tracking.
    """
    def __init__(self, verbose=0):
        super().__init__(verbose)
        self.portfolio_values = []
        
    def _on_step(self) -> bool:
        # Access environment info (returned by step())
        if len(self.locals.get('infos', [])) > 0:
            info = self.locals['infos'][0]
            
            # Log custom metrics if available
            if 'portfolio_valuation' in info:
                self.portfolio_values.append(info['portfolio_valuation'])
                
            # Log to tensorboard
            if self.n_calls % 100 == 0:
                self.logger.record(
                    'trading/mean_portfolio_value',
                    np.mean(self.portfolio_values[-100:])
                )
        
        return True  # Continue training

# Use custom callback
model = PPO("MlpPolicy", env, verbose=1, tensorboard_log="./tb_logs/")
model.learn(
    total_timesteps=100_000,
    callback=TradingMetricsCallback(verbose=1)
)
```

The custom callback accesses `info` dictionaries returned by `env.step()` from [docs/source/rl_tutorial.rst:159](). These contain environment-specific metadata like portfolio valuation, position history, and custom metrics added via `add_metric()`.

Sources: [docs/source/rl_tutorial.rst:159](), [docs/source/rl_tutorial.rst:165]()

---

## Advanced Usage

### Multi-Dataset Training with SB3

The `MultiDatasetTradingEnv` rotates between multiple datasets to improve generalization. This is particularly effective when combined with SB3's training algorithms.

```python
import gymnasium as gym
from stable_baselines3 import PPO

# Create multi-dataset environment
env = gym.make(
    "MultiDatasetTradingEnv",
    dataset_dir="./data/",  # Directory containing multiple .pkl files
    positions=[-1, 0, 1],
    trading_fees=0.01/100,
)

# Train with automatic dataset rotation
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=500_000)  # Longer training for multiple datasets
```

The environment automatically loads a different dataset at each `reset()`, exposing the agent to diverse market conditions.

### Custom Policy Networks

SB3 allows custom policy architectures for specialized trading strategies.

```python
from stable_baselines3 import PPO
from stable_baselines3.common.torch_layers import BaseFeaturesExtractor
import torch.nn as nn
import torch

class TradingFeaturesExtractor(BaseFeaturesExtractor):
    """
    Custom feature extractor for trading observations.
    Processes technical features with specialized layers.
    """
    def __init__(self, observation_space, features_dim=256):
        super().__init__(observation_space, features_dim)
        
        n_input_features = observation_space.shape[0]
        
        # Custom architecture for financial features
        self.feature_net = nn.Sequential(
            nn.Linear(n_input_features, 128),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(128, 256),
            nn.ReLU(),
            nn.Dropout(0.1),
            nn.Linear(256, features_dim),
            nn.ReLU(),
        )
        
    def forward(self, observations):
        return self.feature_net(observations)

# Use custom policy
policy_kwargs = dict(
    features_extractor_class=TradingFeaturesExtractor,
    features_extractor_kwargs=dict(features_dim=256),
)

model = PPO(
    "MlpPolicy",
    env,
    policy_kwargs=policy_kwargs,
    verbose=1,
)
model.learn(total_timesteps=100_000)
```

### Hyperparameter Optimization

```python
from stable_baselines3 import PPO
import optuna

def optimize_ppo(trial):
    """
    Objective function for Optuna hyperparameter optimization.
    """
    # Sample hyperparameters
    learning_rate = trial.suggest_float("learning_rate", 1e-5, 1e-3, log=True)
    n_steps = trial.suggest_categorical("n_steps", [512, 1024, 2048])
    gamma = trial.suggest_float("gamma", 0.9, 0.9999)
    gae_lambda = trial.suggest_float("gae_lambda", 0.9, 0.99)
    
    # Create and train model
    env = gym.make("TradingEnv", df=train_df, positions=[-1, 0, 1])
    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=learning_rate,
        n_steps=n_steps,
        gamma=gamma,
        gae_lambda=gae_lambda,
        verbose=0,
    )
    
    model.learn(total_timesteps=50_000)
    
    # Evaluate on validation set
    eval_env = gym.make("TradingEnv", df=val_df, positions=[-1, 0, 1])
    mean_reward = evaluate_policy(model, eval_env, n_eval_episodes=10)
    
    return mean_reward

# Run optimization
study = optuna.create_study(direction="maximize")
study.optimize(optimize_ppo, n_trials=50)

print(f"Best hyperparameters: {study.best_params}")
```

Sources: [docs/source/rl_tutorial.rst:134-142]()

---

## Integration Data Flow

The following diagram maps the complete data flow from raw market data through SB3 training to model evaluation, showing how code entities interact.

```mermaid
graph TB
    subgraph "Data Preparation"
        RAW_DATA["Raw DataFrame<br/>OHLCV columns"]
        FEATURE_ENG["Feature Engineering<br/>feature_close, feature_open, etc."]
        PREPARED_DF["Prepared DataFrame<br/>with 'feature_*' columns"]
    end
    
    subgraph "Environment Creation"
        GYM_MAKE["gym.make('TradingEnv')"]
        TRADING_ENV["TradingEnv instance<br/>action_space, observation_space"]
    end
    
    subgraph "SB3 Training Components"
        MODEL_INIT["PPO('MlpPolicy', env)"]
        POLICY["policy: MlpPolicy<br/>Neural network"]
        OPTIMIZER["optimizer: Adam<br/>Gradient descent"]
        LEARN["model.learn(timesteps)"]
    end
    
    subgraph "Training Loop"
        RESET["env.reset()"]
        OBS["observation: np.ndarray<br/>shape=(n_features,)"]
        PREDICT["policy.predict(obs)"]
        ACTION["action: int or float"]
        STEP["env.step(action)"]
        REWARD["reward: float"]
        UPDATE["policy.update()"]
    end
    
    subgraph "Internal Environment State"
        HISTORY["History object<br/>_position, _portfolio_valuation"]
        PORTFOLIO["Portfolio object<br/>_assets, _borrowed"]
    end
    
    subgraph "Model Persistence"
        SAVE["model.save('path')"]
        ZIP_FILE["model.zip<br/>Serialized weights"]
        LOAD["PPO.load('path')"]
    end
    
    RAW_DATA --> FEATURE_ENG
    FEATURE_ENG --> PREPARED_DF
    PREPARED_DF --> GYM_MAKE
    GYM_MAKE --> TRADING_ENV
    
    TRADING_ENV --> MODEL_INIT
    MODEL_INIT --> POLICY
    MODEL_INIT --> OPTIMIZER
    MODEL_INIT --> LEARN
    
    LEARN --> RESET
    RESET --> OBS
    OBS --> PREDICT
    PREDICT --> ACTION
    ACTION --> STEP
    STEP --> REWARD
    STEP --> OBS
    REWARD --> UPDATE
    UPDATE --> POLICY
    
    STEP -.->|"Updates"| HISTORY
    STEP -.->|"Updates"| PORTFOLIO
    
    POLICY --> SAVE
    SAVE --> ZIP_FILE
    ZIP_FILE --> LOAD
    LOAD --> POLICY
```

**Complete SB3 Integration Data Flow**

This diagram shows the complete lifecycle from data preparation through training to model persistence. Key observations:

1. **Feature Engineering**: Raw OHLCV data is transformed into features recognized by the environment (columns with `feature_` prefix from [docs/source/rl_tutorial.rst:95]())

2. **Environment Instantiation**: `gym.make()` creates a `TradingEnv` instance that defines `action_space` and `observation_space`

3. **Model Initialization**: SB3's `PPO` class wraps the environment and initializes policy networks and optimizers

4. **Training Loop**: Standard RL loop with `reset()`, `predict()`, `step()`, and `update()` from [docs/source/rl_tutorial.rst:154-159]()

5. **Internal State**: `History` and `Portfolio` objects maintain environment state but are never directly accessed by SB3

6. **Model Persistence**: Trained policies can be saved and loaded independently of the environment

Sources: [docs/source/rl_tutorial.rst:56-86](), [docs/source/rl_tutorial.rst:100-118](), [docs/source/rl_tutorial.rst:134-159]()

---

## Common Patterns and Best Practices

### Pattern 1: Train-Validation-Test Split

```python
# Split data chronologically (no random shuffling for time series)
train_size = int(len(df) * 0.7)
val_size = int(len(df) * 0.15)

train_df = df.iloc[:train_size]
val_df = df.iloc[train_size:train_size + val_size]
test_df = df.iloc[train_size + val_size:]

# Create separate environments
train_env = gym.make("TradingEnv", df=train_df, ...)
val_env = gym.make("TradingEnv", df=val_df, ...)
test_env = gym.make("TradingEnv", df=test_df, ...)

# Train with validation callback
eval_callback = EvalCallback(val_env, eval_freq=10_000)
model.learn(total_timesteps=200_000, callback=eval_callback)

# Final evaluation on held-out test set
test_reward = evaluate_policy(model, test_env, n_eval_episodes=10)
```

### Pattern 2: Combining Multi-Dataset with SB3

```python
# Use multi-dataset during training
train_env = gym.make(
    "MultiDatasetTradingEnv",
    dataset_dir="./data/train/",  # Multiple training datasets
    positions=[-1, 0, 1],
)

# Use single dataset for validation
val_env = gym.make(
    "TradingEnv",
    df=val_df,  # Single validation dataset
    positions=[-1, 0, 1],
)

eval_callback = EvalCallback(val_env, eval_freq=10_000)
model = PPO("MlpPolicy", train_env, verbose=1)
model.learn(total_timesteps=500_000, callback=eval_callback)
```

### Pattern 3: Rendering Training Progress

```python
# Train agent
model.learn(total_timesteps=100_000)

# Run episode and save for visualization
obs, info = env.reset()
done, truncated = False, False
while not done and not truncated:
    action, _ = model.predict(obs, deterministic=True)
    obs, reward, done, truncated, info = env.step(action)

# Save episode logs for rendering (see section 7)
env.save_for_render(dir="render_logs")
```

After training, use the Renderer system (see [Renderer System](#7.1)) to visualize the agent's trading decisions.

Sources: [docs/source/rl_tutorial.rst:167]()

---

## Troubleshooting

### Action Space Mismatch

**Problem**: `ValueError: the action space does not match between the environment and the model`

**Solution**: Ensure the action space is consistent between saved model and loaded environment:

```python
# When saving, note the positions configuration
env = gym.make("TradingEnv", df=df, positions=[-1, 0, 1])
model = PPO("MlpPolicy", env)
model.save("model")

# When loading, use identical configuration
env = gym.make("TradingEnv", df=new_df, positions=[-1, 0, 1])  # Same positions!
model = PPO.load("model")
```

### Observation Space Mismatch

**Problem**: `AssertionError: the observation space does not match between the environment and the model`

**Solution**: Verify the number of features matches:

```python
# Count feature columns
feature_cols = [col for col in df.columns if 'feature' in col]
print(f"Number of features: {len(feature_cols) + 2}")  # +2 for dynamic features

# The observation space dimension must match this count
```

By default, the environment adds 2 dynamic features (current position and portfolio valuation). Ensure this is consistent across training and evaluation.

### Memory Issues with Vectorization

**Problem**: Out of memory errors when using many parallel environments

**Solution**: Reduce `n_envs` or use `DummyVecEnv` for sequential execution:

```python
from stable_baselines3.common.vec_env import DummyVecEnv

# Sequential execution (lower memory, slower)
env = DummyVecEnv([make_env() for _ in range(4)])
```

Sources: [docs/source/rl_tutorial.rst:100-118](), [docs/source/rl_tutorial.rst:122-124]()

---

## Summary

Gym-Trading-Env's Gymnasium API compliance enables seamless integration with Stable-Baselines3 without requiring any custom wrappers or adapters. Key integration points:

| Component | SB3 Interface | Trading Env Implementation |
|-----------|---------------|---------------------------|
| **Action Space** | `env.action_space` | `gym.spaces.Discrete` or `gym.spaces.Box` |
| **Observation Space** | `env.observation_space` | `gym.spaces.Box` with feature dimensions |
| **Reset** | `env.reset()` | Returns observation and info dict |
| **Step** | `env.step(action)` | Returns obs, reward, done, truncated, info |
| **Persistence** | `model.save()` / `model.load()` | Environment recreated separately |

For advanced trading scenarios, combine SB3 with multi-dataset environments (see [Multi-Dataset Training](#6.1)), custom reward functions (see [Custom Reward Functions](#8.1)), and the visualization system (see [Renderer System](#7.1)).

Sources: [docs/source/rl_tutorial.rst:1-170](), [pyproject.toml:20]()

---

# Page: Ray RLlib

# Ray RLlib

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/vectorize_env.rst](docs/source/vectorize_env.rst)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page explains how to use Gym-Trading-Env with Ray RLlib for distributed and parallel reinforcement learning training. It covers environment registration, single-agent training, parallel environment execution, and distributed training configurations.

For single-machine vectorized training without RLlib, see [Vectorized Environments](#6.2). For using other RL frameworks, see [Stable-Baselines3](#12.1) or [Custom RL Algorithms](#12.3).

## Overview

Ray RLlib is a distributed reinforcement learning framework that provides scalable implementations of popular RL algorithms. Gym-Trading-Env integrates seamlessly with RLlib due to its Gymnasium API compliance [pyproject.toml:20](), requiring no special adapters or wrappers.

**Key Integration Points:**

| Feature | Support | Description |
|---------|---------|-------------|
| Gymnasium API | Full | Native compatibility via `TradingEnv` and `MultiDatasetTradingEnv` |
| Parallel Workers | Yes | Multiple environment instances across CPU cores |
| Distributed Training | Yes | Training across multiple machines |
| GPU Acceleration | Yes | Neural network training on GPU while environments run on CPU |
| Custom Callbacks | Yes | Access to episode logs and metrics via RLlib callbacks |

### Integration Architecture

```mermaid
graph TB
    subgraph "Ray Cluster"
        HEAD["Ray Head Node<br/>(Algorithm Coordinator)"]
        
        subgraph "Worker 1"
            ROLLOUT1["RolloutWorker"]
            ENV1A["TradingEnv Instance 1"]
            ENV1B["TradingEnv Instance 2"]
        end
        
        subgraph "Worker 2"
            ROLLOUT2["RolloutWorker"]
            ENV2A["TradingEnv Instance 3"]
            ENV2B["TradingEnv Instance 4"]
        end
        
        subgraph "Worker N"
            ROLLOUTN["RolloutWorker"]
            ENVNA["TradingEnv Instance N"]
        end
    end
    
    subgraph "Gym-Trading-Env Components"
        TRADING_ENV_CLASS["TradingEnv /<br/>MultiDatasetTradingEnv"]
        HISTORY["History Object"]
        PORTFOLIO["Portfolio Object"]
        DATASET["DataFrame Data"]
    end
    
    HEAD -->|"Distributes episodes"| ROLLOUT1
    HEAD -->|"Distributes episodes"| ROLLOUT2
    HEAD -->|"Distributes episodes"| ROLLOUTN
    
    ROLLOUT1 -->|"reset() / step()"| ENV1A
    ROLLOUT1 -->|"reset() / step()"| ENV1B
    ROLLOUT2 -->|"reset() / step()"| ENV2A
    ROLLOUT2 -->|"reset() / step()"| ENV2B
    ROLLOUTN -->|"reset() / step()"| ENVNA
    
    ENV1A -.->|"Instantiates"| TRADING_ENV_CLASS
    ENV1B -.->|"Instantiates"| TRADING_ENV_CLASS
    ENV2A -.->|"Instantiates"| TRADING_ENV_CLASS
    ENV2B -.->|"Instantiates"| TRADING_ENV_CLASS
    ENVNA -.->|"Instantiates"| TRADING_ENV_CLASS
    
    TRADING_ENV_CLASS -->|"Uses"| HISTORY
    TRADING_ENV_CLASS -->|"Uses"| PORTFOLIO
    TRADING_ENV_CLASS -->|"Reads"| DATASET
    
    ROLLOUT1 -->|"Collects samples"| HEAD
    ROLLOUT2 -->|"Collects samples"| HEAD
    ROLLOUTN -->|"Collects samples"| HEAD
```

**Sources:** [pyproject.toml:20](), [docs/source/vectorize_env.rst:17-21]()

## Environment Registration

RLlib can work with Gym-Trading-Env through two registration methods: automatic Gymnasium registration or custom environment creator functions.

### Method 1: Gymnasium Registration (Recommended)

The environments are automatically registered when importing `gym_trading_env`:

```python
import gymnasium as gym
import gym_trading_env
from ray.rllib.algorithms.ppo import PPOConfig

# Environments are now registered:
# - "TradingEnv"
# - "MultiDatasetTradingEnv"

config = (
    PPOConfig()
    .environment(
        env="TradingEnv",
        env_config={
            "name": "BTC/USDT",
            "df": df,  # Your preprocessed DataFrame
            "positions": [-1, 0, 1],
            "trading_fees": 0.01/100,
            "borrow_interest_rate": 0.0003/100,
        }
    )
)
```

### Method 2: Custom Environment Creator

For more control over environment instantiation:

```python
from ray import tune
from ray.rllib.algorithms.ppo import PPOConfig
import gymnasium as gym
import gym_trading_env

def env_creator(env_config):
    """Custom environment creator for RLlib."""
    return gym.make(
        "MultiDatasetTradingEnv",
        dataset_dir=env_config["dataset_dir"],
        positions=env_config.get("positions", [-1, 0, 1]),
        trading_fees=env_config.get("trading_fees", 0.01/100),
    )

# Register with RLlib
tune.register_env("TradingEnvCustom", env_creator)

config = (
    PPOConfig()
    .environment(
        env="TradingEnvCustom",
        env_config={
            "dataset_dir": "preprocessed_data",
            "trading_fees": 0.01/100,
        }
    )
)
```

### Environment Configuration Mapping

```mermaid
graph LR
    subgraph "RLlib Config"
        ENV_CONFIG["env_config dict"]
    end
    
    subgraph "TradingEnv Parameters"
        DF["df: DataFrame"]
        NAME["name: str"]
        POSITIONS["positions: List[float]"]
        FEES["trading_fees: float"]
        BORROW["borrow_interest_rate: float"]
        REWARD["reward_function: callable"]
        WINDOWS["windows: int"]
        PORTFOLIO_INIT["portfolio_initial_value: float"]
    end
    
    ENV_CONFIG -->|"Maps to"| DF
    ENV_CONFIG -->|"Maps to"| NAME
    ENV_CONFIG -->|"Maps to"| POSITIONS
    ENV_CONFIG -->|"Maps to"| FEES
    ENV_CONFIG -->|"Maps to"| BORROW
    ENV_CONFIG -->|"Maps to"| REWARD
    ENV_CONFIG -->|"Maps to"| WINDOWS
    ENV_CONFIG -->|"Maps to"| PORTFOLIO_INIT
```

**Sources:** [docs/source/vectorize_env.rst:17-21]()

## Single-Agent Training

Basic training workflow with a single RLlib algorithm instance:

### PPO Example

```python
import gymnasium as gym
import gym_trading_env
from ray.rllib.algorithms.ppo import PPOConfig
import pandas as pd

# Load and prepare data
df = pd.read_pickle("data/BTC_USDT.pkl")

# Configure PPO algorithm
config = (
    PPOConfig()
    .environment(
        env="TradingEnv",
        env_config={
            "name": "BTC/USDT",
            "df": df,
            "positions": [-1, -0.5, 0, 0.5, 1],
            "trading_fees": 0.01/100,
            "borrow_interest_rate": 0.0003/100,
            "portfolio_initial_value": 1000,
        }
    )
    .framework("torch")
    .rollouts(
        num_rollout_workers=4,
        num_envs_per_worker=2,
    )
    .training(
        train_batch_size=4000,
        sgd_minibatch_size=128,
        num_sgd_iter=10,
    )
)

# Build and train
algo = config.build()

for i in range(100):
    result = algo.train()
    print(f"Iteration {i}: reward_mean={result['episode_reward_mean']}")
    
    if i % 10 == 0:
        checkpoint = algo.save()
        print(f"Checkpoint saved at {checkpoint}")
```

### Training Workflow

```mermaid
stateDiagram-v2
    [*] --> ConfigureAlgorithm
    ConfigureAlgorithm --> BuildAlgorithm
    BuildAlgorithm --> InitializeWorkers
    InitializeWorkers --> CreateEnvironments
    
    CreateEnvironments --> TrainingLoop
    
    state TrainingLoop {
        [*] --> CollectSamples
        CollectSamples --> UpdatePolicy
        UpdatePolicy --> LogMetrics
        LogMetrics --> CheckpointCheck
        CheckpointCheck --> CollectSamples: Continue
        CheckpointCheck --> [*]: Done
    }
    
    TrainingLoop --> [*]
    
    note right of CreateEnvironments
        Each worker creates
        num_envs_per_worker
        TradingEnv instances
    end note
    
    note right of CollectSamples
        Parallel episode collection
        across all workers and
        environments
    end note
```

**Sources:** [docs/source/vectorize_env.rst:17-21]()

## Parallel Training Configuration

RLlib supports multiple levels of parallelism for efficient training:

### Parallelism Levels

| Configuration | Parameter | Description |
|---------------|-----------|-------------|
| **Rollout Workers** | `num_rollout_workers` | Number of parallel workers collecting experiences |
| **Envs per Worker** | `num_envs_per_worker` | Number of environment instances per worker |
| **Vectorization** | `remote_worker_envs` | Use vectorized environments within workers |
| **GPU Workers** | `num_gpus_per_worker` | GPUs allocated for worker inference |
| **Learner GPUs** | `num_gpus` | GPUs for policy training |

### Parallel Configuration Example

```python
from ray.rllib.algorithms.ppo import PPOConfig

config = (
    PPOConfig()
    .environment(
        env="MultiDatasetTradingEnv",
        env_config={"dataset_dir": "preprocessed_data"}
    )
    .rollouts(
        num_rollout_workers=8,           # 8 parallel workers
        num_envs_per_worker=4,           # 4 environments per worker = 32 total
        rollout_fragment_length=200,     # Steps before returning samples
        batch_mode="truncate_episodes",  # Handle episode boundaries
    )
    .training(
        train_batch_size=6400,           # Total samples per training iteration
        sgd_minibatch_size=256,          # Minibatch size for SGD
    )
    .resources(
        num_gpus=1,                      # 1 GPU for training
        num_cpus_per_worker=1,           # 1 CPU core per worker
    )
)
```

### Multi-Environment Architecture

```mermaid
graph TB
    subgraph "RLlib Algorithm"
        ALGO["PPO Algorithm<br/>(GPU Training)"]
    end
    
    subgraph "Worker Pool"
        W1["Worker 1<br/>(CPU Core 1)"]
        W2["Worker 2<br/>(CPU Core 2)"]
        W3["Worker 3<br/>(CPU Core 3)"]
        W4["Worker 4<br/>(CPU Core 4)"]
    end
    
    subgraph "Worker 1 Environments"
        W1E1["TradingEnv<br/>Dataset A"]
        W1E2["TradingEnv<br/>Dataset B"]
    end
    
    subgraph "Worker 2 Environments"
        W2E1["TradingEnv<br/>Dataset C"]
        W2E2["TradingEnv<br/>Dataset D"]
    end
    
    subgraph "Worker 3 Environments"
        W3E1["TradingEnv<br/>Dataset E"]
        W3E2["TradingEnv<br/>Dataset F"]
    end
    
    subgraph "Worker 4 Environments"
        W4E1["TradingEnv<br/>Dataset G"]
        W4E2["TradingEnv<br/>Dataset H"]
    end
    
    ALGO -->|"Sample Collection"| W1
    ALGO -->|"Sample Collection"| W2
    ALGO -->|"Sample Collection"| W3
    ALGO -->|"Sample Collection"| W4
    
    W1 -->|"step()"| W1E1
    W1 -->|"step()"| W1E2
    W2 -->|"step()"| W2E1
    W2 -->|"step()"| W2E2
    W3 -->|"step()"| W3E1
    W3 -->|"step()"| W3E2
    W4 -->|"step()"| W4E1
    W4 -->|"step()"| W4E2
    
    W1 -->|"Experiences"| ALGO
    W2 -->|"Experiences"| ALGO
    W3 -->|"Experiences"| ALGO
    W4 -->|"Experiences"| ALGO
```

**Sources:** [docs/source/vectorize_env.rst:17-21](), [docs/source/vectorize_env.rst:42-56]()

## Multi-Dataset Training

Using `MultiDatasetTradingEnv` with RLlib provides automatic dataset rotation across episodes, improving generalization:

### Configuration

```python
from ray.rllib.algorithms.ppo import PPOConfig

config = (
    PPOConfig()
    .environment(
        env="MultiDatasetTradingEnv",
        env_config={
            "dataset_dir": "preprocessed_data",
            "positions": [-1, 0, 1],
            "trading_fees": 0.01/100,
            "borrow_interest_rate": 0.0003/100,
        }
    )
    .rollouts(
        num_rollout_workers=4,
        num_envs_per_worker=2,
        # Each environment samples different datasets
    )
)
```

### Dataset Distribution Strategy

```mermaid
graph TB
    DATASET_DIR["dataset_dir/<br/>Multiple .pkl files"]
    
    WORKER1["Worker 1"]
    WORKER2["Worker 2"]
    WORKER3["Worker 3"]
    
    ENV1["Environment 1<br/>Episode 1: Dataset A<br/>Episode 2: Dataset D"]
    ENV2["Environment 2<br/>Episode 1: Dataset B<br/>Episode 2: Dataset E"]
    ENV3["Environment 3<br/>Episode 1: Dataset C<br/>Episode 2: Dataset F"]
    ENV4["Environment 4<br/>Episode 1: Dataset D<br/>Episode 2: Dataset A"]
    ENV5["Environment 5<br/>Episode 1: Dataset E<br/>Episode 2: Dataset B"]
    ENV6["Environment 6<br/>Episode 1: Dataset F<br/>Episode 2: Dataset C"]
    
    DATASET_DIR -->|"Random sampling"| ENV1
    DATASET_DIR -->|"Random sampling"| ENV2
    DATASET_DIR -->|"Random sampling"| ENV3
    DATASET_DIR -->|"Random sampling"| ENV4
    DATASET_DIR -->|"Random sampling"| ENV5
    DATASET_DIR -->|"Random sampling"| ENV6
    
    WORKER1 --> ENV1
    WORKER1 --> ENV2
    WORKER2 --> ENV3
    WORKER2 --> ENV4
    WORKER3 --> ENV5
    WORKER3 --> ENV6
    
    ENV1 -->|"reset()"| ENV1
    ENV2 -->|"reset()"| ENV2
    ENV3 -->|"reset()"| ENV3
    ENV4 -->|"reset()"| ENV4
    ENV5 -->|"reset()"| ENV5
    ENV6 -->|"reset()"| ENV6
```

**Sources:** [docs/source/vectorize_env.rst:17-21]()

## Distributed Training

RLlib supports distributed training across multiple machines using Ray clusters:

### Ray Cluster Setup

```python
import ray
from ray.rllib.algorithms.ppo import PPOConfig

# Initialize Ray cluster
ray.init(address="auto")  # Connect to existing cluster
# OR
ray.init(
    address="ray://head-node-ip:10001",
    runtime_env={
        "pip": ["gym-trading-env", "pandas", "numpy"]
    }
)

# Configure distributed training
config = (
    PPOConfig()
    .environment(
        env="MultiDatasetTradingEnv",
        env_config={"dataset_dir": "/shared/preprocessed_data"}
    )
    .rollouts(
        num_rollout_workers=16,      # Distributed across cluster nodes
        num_envs_per_worker=4,       # 64 total parallel environments
    )
    .resources(
        num_gpus=2,                  # 2 GPUs for policy training
        num_cpus_per_worker=2,       # 2 CPUs per worker
    )
)

algo = config.build()
```

### Distributed Architecture

```mermaid
graph TB
    subgraph "Head Node"
        HEAD["Ray Head<br/>Scheduling & Coordination"]
        LEARNER["Policy Learner<br/>(2 GPUs)"]
    end
    
    subgraph "Worker Node 1"
        W1_1["RolloutWorker 1-4<br/>(8 CPUs)"]
        W1_2["16 TradingEnv instances"]
    end
    
    subgraph "Worker Node 2"
        W2_1["RolloutWorker 5-8<br/>(8 CPUs)"]
        W2_2["16 TradingEnv instances"]
    end
    
    subgraph "Worker Node 3"
        W3_1["RolloutWorker 9-12<br/>(8 CPUs)"]
        W3_2["16 TradingEnv instances"]
    end
    
    subgraph "Worker Node 4"
        W4_1["RolloutWorker 13-16<br/>(8 CPUs)"]
        W4_2["16 TradingEnv instances"]
    end
    
    subgraph "Shared Storage"
        NFS["Network File System<br/>/shared/preprocessed_data/"]
    end
    
    HEAD -->|"Assigns tasks"| W1_1
    HEAD -->|"Assigns tasks"| W2_1
    HEAD -->|"Assigns tasks"| W3_1
    HEAD -->|"Assigns tasks"| W4_1
    
    W1_1 --> W1_2
    W2_1 --> W2_2
    W3_1 --> W3_2
    W4_1 --> W4_2
    
    W1_2 -.->|"Reads data"| NFS
    W2_2 -.->|"Reads data"| NFS
    W3_2 -.->|"Reads data"| NFS
    W4_2 -.->|"Reads data"| NFS
    
    W1_1 -->|"Experiences"| LEARNER
    W2_1 -->|"Experiences"| LEARNER
    W3_1 -->|"Experiences"| LEARNER
    W4_1 -->|"Experiences"| LEARNER
    
    LEARNER -->|"Updated weights"| W1_1
    LEARNER -->|"Updated weights"| W2_1
    LEARNER -->|"Updated weights"| W3_1
    LEARNER -->|"Updated weights"| W4_1
```

**Sources:** [docs/source/vectorize_env.rst:17-21]()

## Custom Callbacks and Logging

RLlib callbacks enable access to episode-level metrics and rendering logs:

### Episode Metrics Callback

```python
from ray.rllib.algorithms.callbacks import DefaultCallbacks
from ray.rllib.env import BaseEnv
from ray.rllib.evaluation import Episode, RolloutWorker
from ray.rllib.policy import Policy
from typing import Dict

class TradingEnvCallbacks(DefaultCallbacks):
    def on_episode_end(
        self,
        *,
        worker: RolloutWorker,
        base_env: BaseEnv,
        policies: Dict[str, Policy],
        episode: Episode,
        **kwargs
    ):
        # Access custom metrics from TradingEnv
        env = base_env.get_sub_environments()[0]
        
        # Log custom metrics if they exist
        if hasattr(env, 'history'):
            portfolio_value = env.history.portfolio_valuation[-1]
            episode.custom_metrics["final_portfolio_value"] = portfolio_value
            
            # Calculate Sharpe ratio or other metrics
            returns = env.history.portfolio_valuation
            # ... calculate metrics ...

# Use callbacks in config
config = (
    PPOConfig()
    .environment(env="TradingEnv", env_config={...})
    .callbacks(TradingEnvCallbacks)
)
```

### Saving Render Logs

```python
class RenderSavingCallbacks(DefaultCallbacks):
    def on_episode_end(
        self,
        *,
        worker: RolloutWorker,
        base_env: BaseEnv,
        episode: Episode,
        **kwargs
    ):
        env = base_env.get_sub_environments()[0]
        
        # Save logs periodically for rendering
        if episode.episode_id % 100 == 0:
            filename = f"render_logs/episode_{episode.episode_id}.pkl"
            env.save_for_render(filename)
```

**Sources:** [docs/source/vectorize_env.rst:17-21]()

## Algorithm-Specific Configurations

Different RLlib algorithms may require specific configurations for trading environments:

### PPO Configuration

```python
from ray.rllib.algorithms.ppo import PPOConfig

config = (
    PPOConfig()
    .environment(env="TradingEnv", env_config={...})
    .training(
        gamma=0.99,                    # Discount factor
        lambda_=0.95,                  # GAE lambda
        lr=3e-4,                       # Learning rate
        clip_param=0.2,                # PPO clip parameter
        vf_loss_coeff=0.5,            # Value function coefficient
        entropy_coeff=0.01,           # Exploration entropy
    )
)
```

### SAC Configuration

```python
from ray.rllib.algorithms.sac import SACConfig

config = (
    SACConfig()
    .environment(env="TradingEnv", env_config={...})
    .training(
        optimization_config={
            "actor_learning_rate": 3e-4,
            "critic_learning_rate": 3e-4,
            "entropy_learning_rate": 3e-4,
        },
        target_network_update_freq=1,
        tau=0.005,                     # Soft update coefficient
    )
)
```

### DQN Configuration

```python
from ray.rllib.algorithms.dqn import DQNConfig

config = (
    DQNConfig()
    .environment(env="TradingEnv", env_config={...})
    .training(
        lr=1e-3,
        gamma=0.99,
        replay_buffer_config={
            "type": "MultiAgentPrioritizedReplayBuffer",
            "capacity": 50000,
        },
        num_steps_sampled_before_learning_starts=1000,
    )
)
```

**Sources:** [docs/source/vectorize_env.rst:17-21]()

## Hyperparameter Tuning with Ray Tune

Ray Tune integrates with RLlib for automated hyperparameter search:

```python
from ray import tune
from ray.rllib.algorithms.ppo import PPOConfig

config = (
    PPOConfig()
    .environment(env="MultiDatasetTradingEnv", env_config={
        "dataset_dir": "preprocessed_data",
    })
    .training(
        lr=tune.grid_search([1e-3, 3e-4, 1e-4]),
        gamma=tune.uniform(0.95, 0.99),
        clip_param=tune.choice([0.1, 0.2, 0.3]),
    )
)

tuner = tune.Tuner(
    "PPO",
    param_space=config.to_dict(),
    run_config=tune.RunConfig(
        stop={"training_iteration": 100},
        checkpoint_config=tune.CheckpointConfig(
            checkpoint_frequency=10,
        ),
    ),
)

results = tuner.fit()
best_result = results.get_best_result(metric="episode_reward_mean", mode="max")
```

### Tuning Parameter Space

```mermaid
graph LR
    subgraph "Search Space"
        LR["Learning Rate<br/>1e-3, 3e-4, 1e-4"]
        GAMMA["Gamma<br/>uniform(0.95, 0.99)"]
        CLIP["Clip Param<br/>0.1, 0.2, 0.3"]
        ENTROPY["Entropy Coeff<br/>0.0, 0.01, 0.05"]
    end
    
    subgraph "Trials"
        T1["Trial 1<br/>lr=1e-3, gamma=0.96"]
        T2["Trial 2<br/>lr=3e-4, gamma=0.97"]
        T3["Trial 3<br/>lr=1e-4, gamma=0.98"]
        TN["Trial N<br/>..."]
    end
    
    subgraph "Evaluation"
        METRIC["episode_reward_mean"]
        BEST["Best Configuration"]
    end
    
    LR --> T1
    LR --> T2
    LR --> T3
    GAMMA --> T1
    GAMMA --> T2
    GAMMA --> T3
    CLIP --> T1
    ENTROPY --> T2
    
    T1 --> METRIC
    T2 --> METRIC
    T3 --> METRIC
    TN --> METRIC
    
    METRIC --> BEST
```

**Sources:** [docs/source/vectorize_env.rst:17-21]()

## Common Patterns and Best Practices

### Pattern 1: Multi-Dataset with Parallel Workers

Combine `MultiDatasetTradingEnv` with parallel workers for robust training:

```python
config = (
    PPOConfig()
    .environment(
        env="MultiDatasetTradingEnv",
        env_config={
            "dataset_dir": "preprocessed_data",
            "positions": [-1, -0.5, 0, 0.5, 1],
        }
    )
    .rollouts(
        num_rollout_workers=8,
        num_envs_per_worker=2,  # 16 parallel environments
    )
)
```

**Benefit:** Each reset samples a different dataset, providing diverse training data across 16 parallel streams.

### Pattern 2: Curriculum Learning

Gradually increase environment complexity:

```python
def curriculum_env_creator(env_config):
    iteration = env_config.get("iteration", 0)
    
    # Increase position granularity over time
    if iteration < 50:
        positions = [-1, 0, 1]
    elif iteration < 100:
        positions = [-1, -0.5, 0, 0.5, 1]
    else:
        positions = [-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1]
    
    return gym.make(
        "MultiDatasetTradingEnv",
        dataset_dir=env_config["dataset_dir"],
        positions=positions,
    )
```

### Pattern 3: Episode Rendering at Checkpoints

Save render logs only at checkpoint intervals:

```python
class CheckpointRenderCallbacks(DefaultCallbacks):
    def on_train_result(self, *, algorithm, result, **kwargs):
        if result["training_iteration"] % 10 == 0:
            # Evaluate and save rendering logs
            env = algorithm.workers.local_worker().env
            obs, info = env.reset()
            done = False
            while not done:
                action = algorithm.compute_single_action(obs)
                obs, reward, done, truncated, info = env.step(action)
            
            env.save_for_render(f"renders/iter_{result['training_iteration']}.pkl")
```

**Sources:** [docs/source/vectorize_env.rst:17-21](), [docs/source/vectorize_env.rst:42-56]()

## Troubleshooting

### Issue: Pickle Errors with DataFrames

**Symptom:** `PicklingError` when using RLlib with remote workers.

**Cause:** DataFrames in `env_config` cannot be pickled for remote workers.

**Solution:** Use `MultiDatasetTradingEnv` with file paths instead:

```python
# Instead of passing df directly:
config = (
    PPOConfig()
    .environment(
        env="MultiDatasetTradingEnv",
        env_config={"dataset_dir": "preprocessed_data"}  # Path, not DataFrame
    )
)
```

### Issue: Jupyter Notebook Crashes

**Symptom:** Workers crash or hang in Jupyter notebooks.

**Cause:** Process forking issues in interactive environments.

**Solution:** Use `num_rollout_workers=0` for local testing or run from script with `if __name__ == "__main__":` [docs/source/vectorize_env.rst:35-37]():

```python
if __name__ == "__main__":
    ray.init()
    config = PPOConfig().rollouts(num_rollout_workers=0)
    algo = config.build()
    algo.train()
```

### Issue: Memory Issues with Many Workers

**Symptom:** Out of memory errors with high worker counts.

**Cause:** Each environment loads full datasets into memory.

**Solution:** Reduce `num_envs_per_worker` or optimize DataFrame memory usage:

```python
# Load data efficiently
df = pd.read_pickle("data.pkl")
df = df.astype({
    'open': 'float32',
    'close': 'float32',
    'volume': 'float32',
})

config = (
    PPOConfig()
    .rollouts(
        num_rollout_workers=8,
        num_envs_per_worker=1,  # Reduce environments per worker
    )
)
```

### Issue: Slow Training with Vectorized Environments

**Symptom:** Training is slower than expected despite parallelization.

**Cause:** GIL contention or suboptimal batch sizes.

**Solution:** Use `remote_worker_envs=True` for better parallelization:

```python
config = (
    PPOConfig()
    .rollouts(
        num_rollout_workers=4,
        num_envs_per_worker=4,
        remote_worker_envs=True,  # Each env in separate process
    )
)
```

**Sources:** [docs/source/vectorize_env.rst:35-37](), [docs/source/vectorize_env.rst:42-56]()

## Performance Optimization

### Recommended Configuration Matrix

| Training Scale | Workers | Envs/Worker | Total Envs | Batch Size | Notes |
|----------------|---------|-------------|------------|------------|-------|
| **Local Dev** | 0-2 | 1-2 | 1-4 | 1000-2000 | Quick iteration |
| **Single Machine** | 4-8 | 2-4 | 8-32 | 4000-8000 | Standard training |
| **Small Cluster** | 16-32 | 4 | 64-128 | 16000-32000 | Distributed training |
| **Large Cluster** | 64+ | 4-8 | 256+ | 64000+ | Production scale |

### Data Loading Optimization

```python
# Pre-load datasets on worker initialization
class OptimizedEnvCreator:
    _datasets_cache = {}
    
    @classmethod
    def create(cls, env_config):
        dataset_dir = env_config["dataset_dir"]
        
        # Cache datasets at worker level
        if dataset_dir not in cls._datasets_cache:
            # Load all datasets once per worker
            import glob
            files = glob.glob(f"{dataset_dir}/*.pkl")
            cls._datasets_cache[dataset_dir] = [
                pd.read_pickle(f) for f in files
            ]
        
        # Each environment gets reference to cached datasets
        return gym.make(
            "MultiDatasetTradingEnv",
            dataset_dir=dataset_dir,
        )

tune.register_env("OptimizedTradingEnv", OptimizedEnvCreator.create)
```

**Sources:** [docs/source/vectorize_env.rst:17-21](), [pyproject.toml:20]()

---

# Page: Custom RL Algorithms

# Custom RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide for implementing custom reinforcement learning algorithms with Gym-Trading-Env. While the environment is compatible with popular RL frameworks like Stable-Baselines3 (see [12.1](#12.1)) and Ray RLlib (see [12.2](#12.2)), you may want to implement your own algorithms for research purposes, experimentation, or specific trading strategies.

The environment strictly follows the Gymnasium API specification, making it compatible with any custom RL implementation. This page covers the interface details, training loop patterns, state access methods, and example implementations.

For information about environment configuration and parameters, see [5.1](#5.1). For details about the reward system, see [5.3](#5.3).

---

## Gymnasium API Compliance

Gym-Trading-Env implements the standard Gymnasium interface through the `TradingEnv` class, which inherits from `gym.Env`.

### Environment Spaces

The environment provides well-defined action and observation spaces:

```mermaid
graph TB
    subgraph "TradingEnv API"
        ENV["TradingEnv<br/>gym.Env"]
        ACTION_SPACE["action_space<br/>spaces.Discrete"]
        OBS_SPACE["observation_space<br/>spaces.Box"]
    end
    
    subgraph "Action Space"
        POSITIONS["positions list<br/>[-1, 0, 1, ...]"]
        POSITION_INDEX["position_index<br/>discrete integer"]
    end
    
    subgraph "Observation Space"
        FEATURES["Feature Vector<br/>shape: [n_features]"]
        WINDOWED["Windowed Features<br/>shape: [windows, n_features]"]
    end
    
    ENV --> ACTION_SPACE
    ENV --> OBS_SPACE
    
    ACTION_SPACE --> POSITIONS
    POSITIONS --> POSITION_INDEX
    
    OBS_SPACE --> FEATURES
    OBS_SPACE --> WINDOWED
    
    style ENV fill:#e1f5ff
```

**Sources:** [src/gym_trading_env/environments.py:26-124]()

| Space | Type | Details |
|-------|------|---------|
| **action_space** | `spaces.Discrete(len(positions))` | Discrete index into the positions list |
| **observation_space** | `spaces.Box(-np.inf, np.inf, shape=[n_features])` | Continuous feature vector |
| **observation_space (windowed)** | `spaces.Box(-np.inf, np.inf, shape=[windows, n_features])` | Temporal window of features when `windows` parameter is set |

**Sources:** [src/gym_trading_env/environments.py:112-123]()

### Core Methods

```mermaid
sequenceDiagram
    participant Agent as "Custom RL Algorithm"
    participant Env as "TradingEnv"
    participant History as "History Object"
    participant Portfolio as "Portfolio Object"
    
    Agent->>Env: reset(seed, options)
    Env->>History: Initialize episode history
    Env->>Portfolio: Initialize with initial_position
    Env-->>Agent: (observation, info)
    
    loop Training Episode
        Agent->>Env: step(position_index)
        Env->>Portfolio: Update position if changed
        Env->>Portfolio: Update interest & valuation
        Env->>History: Record step data
        Env->>Env: Calculate reward_function(history)
        Env-->>Agent: (observation, reward, done, truncated, info)
        
        alt Episode Ends
            Env->>Env: calculate_metrics()
            Env->>Env: log()
        end
    end
```

**Sources:** [src/gym_trading_env/environments.py:163-272]()

#### reset() Method

The `reset()` method initializes a new episode:

```python
observation, info = env.reset(seed=None, options=None)
```

**Returns:**
- `observation` (np.ndarray): Initial feature vector, shape `[n_features]` or `[windows, n_features]`
- `info` (dict): Initial state information from History object

**Sources:** [src/gym_trading_env/environments.py:163-199]()

#### step() Method

The `step()` method executes one timestep:

```python
observation, reward, done, truncated, info = env.step(position_index)
```

**Parameters:**
- `position_index` (int or None): Index into the `positions` list

**Returns:**
- `observation` (np.ndarray): Current feature vector
- `reward` (float): Reward signal from `reward_function`
- `done` (bool): True if portfolio value ≤ 0
- `truncated` (bool): True if episode reaches maximum duration or end of data
- `info` (dict): Current state information from History object

**Sources:** [src/gym_trading_env/environments.py:233-272]()

---

## Basic Training Loop Pattern

The fundamental training loop follows the standard Gymnasium pattern:

```mermaid
flowchart TD
    START(["Start Training"]) --> RESET["observation, info = env.reset()"]
    RESET --> INIT_EPISODE["Initialize episode<br/>storage/tracking"]
    
    INIT_EPISODE --> SELECT["position_index =<br/>algorithm.select_action(observation)"]
    SELECT --> STEP["observation, reward, done,<br/>truncated, info = env.step(position_index)"]
    STEP --> STORE["Store transition<br/>(s, a, r, s', done)"]
    STORE --> UPDATE["algorithm.update(<br/>transitions)"]
    
    UPDATE --> CHECK_DONE{"done or<br/>truncated?"}
    CHECK_DONE -->|No| SELECT
    CHECK_DONE -->|Yes| EPISODE_END["Process episode results"]
    
    EPISODE_END --> CHECK_TRAINING{"Training<br/>complete?"}
    CHECK_TRAINING -->|No| RESET
    CHECK_TRAINING -->|Yes| END(["End Training"])
    
    style RESET fill:#e1f5ff
    style STEP fill:#e1f5ff
```

**Sources:** [docs/source/rl_tutorial.rst:149-164]()

### Minimal Example

```python
import gymnasium as gym
import gym_trading_env
import numpy as np

# Create environment
env = gym.make("TradingEnv",
    df=df,
    positions=[0, 1],
    trading_fees=0.01/100
)

# Training loop
for episode in range(num_episodes):
    observation, info = env.reset()
    done, truncated = False, False
    episode_reward = 0
    
    while not done and not truncated:
        # Select action using your algorithm
        position_index = your_algorithm.select_action(observation)
        
        # Execute action
        next_observation, reward, done, truncated, info = env.step(position_index)
        
        # Update algorithm
        your_algorithm.update(observation, position_index, reward, next_observation, done)
        
        observation = next_observation
        episode_reward += reward
    
    print(f"Episode {episode}: Total Reward = {episode_reward}")
```

**Sources:** [docs/source/rl_tutorial.rst:153-163]()

---

## Implementing Custom Algorithms

### Value-Based Methods

Value-based methods (Q-Learning, DQN, etc.) estimate the value of state-action pairs:

```mermaid
graph LR
    subgraph "Q-Learning Structure"
        STATE["observation<br/>(state features)"]
        Q_VALUES["Q(s, a) for all a<br/>(one per position)"]
        ACTION["argmax Q(s, a)<br/>(select position_index)"]
        REWARD["reward from env"]
        UPDATE["Q-update:<br/>Q(s,a) += α[r + γ max Q(s',a') - Q(s,a)]"]
    end
    
    STATE --> Q_VALUES
    Q_VALUES --> ACTION
    ACTION --> REWARD
    REWARD --> UPDATE
    UPDATE --> Q_VALUES
    
    style Q_VALUES fill:#fff4e1
```

**Sources:** [src/gym_trading_env/environments.py:26-123]()

#### Example: Tabular Q-Learning Structure

```python
class TabularQLearning:
    def __init__(self, n_actions, learning_rate=0.1, gamma=0.99, epsilon=0.1):
        self.n_actions = n_actions
        self.alpha = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.q_table = {}  # Dictionary mapping discretized states to Q-values
    
    def discretize_state(self, observation):
        """Convert continuous observation to discrete state"""
        # Implementation depends on your observation space
        return tuple(np.round(observation, decimals=2))
    
    def select_action(self, observation):
        """Epsilon-greedy action selection"""
        state = self.discretize_state(observation)
        
        if np.random.random() < self.epsilon:
            return np.random.randint(self.n_actions)
        
        if state not in self.q_table:
            self.q_table[state] = np.zeros(self.n_actions)
        
        return np.argmax(self.q_table[state])
    
    def update(self, observation, action, reward, next_observation, done):
        """Q-learning update rule"""
        state = self.discretize_state(observation)
        next_state = self.discretize_state(next_observation)
        
        if state not in self.q_table:
            self.q_table[state] = np.zeros(self.n_actions)
        if next_state not in self.q_table:
            self.q_table[next_state] = np.zeros(self.n_actions)
        
        # Q-learning update
        current_q = self.q_table[state][action]
        max_next_q = np.max(self.q_table[next_state]) if not done else 0
        target = reward + self.gamma * max_next_q
        self.q_table[state][action] += self.alpha * (target - current_q)
```

**Sources:** [src/gym_trading_env/environments.py:112-123]()

### Policy-Based Methods

Policy-based methods directly parameterize and optimize the policy:

```mermaid
graph TB
    subgraph "Policy Gradient Structure"
        OBS["observation<br/>(state features)"]
        POLICY["π(a|s)<br/>(probability distribution<br/>over positions)"]
        SAMPLE["Sample action<br/>from π(a|s)"]
        TRAJECTORY["Collect trajectory<br/>{(s_t, a_t, r_t)}"]
        RETURNS["Calculate returns<br/>G_t = Σ γ^k r_{t+k}"]
        GRADIENT["∇θ J(θ) ≈<br/>Σ ∇θ log π(a_t|s_t) G_t"]
        UPDATE_POLICY["θ ← θ + α ∇θ J(θ)"]
    end
    
    OBS --> POLICY
    POLICY --> SAMPLE
    SAMPLE --> TRAJECTORY
    TRAJECTORY --> RETURNS
    RETURNS --> GRADIENT
    GRADIENT --> UPDATE_POLICY
    UPDATE_POLICY --> POLICY
    
    style POLICY fill:#fff4e1
```

**Sources:** [src/gym_trading_env/environments.py:17-18](), [src/gym_trading_env/environments.py:233-272]()

#### Example: Simple Policy Gradient Structure

```python
class PolicyGradient:
    def __init__(self, n_features, n_actions, learning_rate=0.001, gamma=0.99):
        self.n_features = n_features
        self.n_actions = n_actions
        self.alpha = learning_rate
        self.gamma = gamma
        
        # Simple linear policy (in practice, use neural network)
        self.weights = np.random.randn(n_features, n_actions) * 0.01
        
        # Storage for episode
        self.states = []
        self.actions = []
        self.rewards = []
    
    def softmax(self, logits):
        exp_logits = np.exp(logits - np.max(logits))
        return exp_logits / np.sum(exp_logits)
    
    def select_action(self, observation):
        """Sample action from policy"""
        logits = observation @ self.weights
        probs = self.softmax(logits)
        action = np.random.choice(self.n_actions, p=probs)
        
        # Store for episode
        self.states.append(observation)
        self.actions.append(action)
        
        return action
    
    def store_reward(self, reward):
        """Store reward received"""
        self.rewards.append(reward)
    
    def update_episode(self):
        """Update policy at end of episode"""
        # Calculate discounted returns
        returns = []
        G = 0
        for r in reversed(self.rewards):
            G = r + self.gamma * G
            returns.insert(0, G)
        returns = np.array(returns)
        
        # Normalize returns
        returns = (returns - np.mean(returns)) / (np.std(returns) + 1e-8)
        
        # Calculate gradients
        for t in range(len(self.states)):
            state = self.states[t]
            action = self.actions[t]
            G_t = returns[t]
            
            # Compute gradient
            logits = state @ self.weights
            probs = self.softmax(logits)
            
            # Gradient of log π(a|s)
            grad_log_pi = np.zeros((self.n_features, self.n_actions))
            grad_log_pi[:, action] = state
            for a in range(self.n_actions):
                grad_log_pi[:, a] -= probs[a] * state
            
            # Update weights
            self.weights += self.alpha * grad_log_pi * G_t
        
        # Clear episode storage
        self.states = []
        self.actions = []
        self.rewards = []
```

**Sources:** [src/gym_trading_env/environments.py:17-18](), [src/gym_trading_env/environments.py:233-272]()

### Actor-Critic Methods

Actor-critic methods combine value and policy estimation:

```mermaid
graph TB
    subgraph "Actor-Critic Architecture"
        STATE["observation"]
        ACTOR["Actor Network<br/>π(a|s)"]
        CRITIC["Critic Network<br/>V(s)"]
        ACTION["Select action"]
        ENV["Environment Step"]
        TD_ERROR["TD Error:<br/>δ = r + γV(s') - V(s)"]
        UPDATE_ACTOR["Update Actor:<br/>∇θ log π(a|s) δ"]
        UPDATE_CRITIC["Update Critic:<br/>Minimize (δ)²"]
    end
    
    STATE --> ACTOR
    STATE --> CRITIC
    ACTOR --> ACTION
    ACTION --> ENV
    ENV --> TD_ERROR
    CRITIC --> TD_ERROR
    TD_ERROR --> UPDATE_ACTOR
    TD_ERROR --> UPDATE_CRITIC
    UPDATE_ACTOR --> ACTOR
    UPDATE_CRITIC --> CRITIC
    
    style ACTOR fill:#fff4e1
    style CRITIC fill:#e1f5ff
```

**Sources:** [src/gym_trading_env/environments.py:17-18](), [src/gym_trading_env/environments.py:233-272]()

---

## Accessing Environment State

### History Object

The `History` object provides comprehensive access to the environment's historical state:

```mermaid
graph TB
    subgraph "History Object Access"
        HISTORY["History Object<br/>env.historical_info"]
        
        COLUMNS["Available Columns:<br/>• idx, step, date<br/>• position, real_position<br/>• portfolio_valuation<br/>• portfolio_distribution<br/>• reward<br/>• data_* (OHLC, etc.)"]
        
        ACCESS_LAST["Access Last Step:<br/>history['column', -1]"]
        ACCESS_SLICE["Access Slice:<br/>history['column', start:end]"]
        ACCESS_ALL["Access All:<br/>history['column']"]
        
        REWARD_FUNC["Custom Reward Function<br/>reward_function(history)"]
        METRIC_FUNC["Custom Metric Function<br/>metric_function(history)"]
    end
    
    HISTORY --> COLUMNS
    COLUMNS --> ACCESS_LAST
    COLUMNS --> ACCESS_SLICE
    COLUMNS --> ACCESS_ALL
    
    HISTORY --> REWARD_FUNC
    HISTORY --> METRIC_FUNC
    
    style HISTORY fill:#fff4e1
```

**Sources:** [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-264]()

#### Available History Data

The History object tracks all environment state variables at each timestep:

| Column | Type | Description |
|--------|------|-------------|
| `idx` | int | Index in the DataFrame |
| `step` | int | Step number in current episode |
| `date` | datetime | Timestamp of current step |
| `position_index` | int | Action taken (index into positions list) |
| `position` | float | Target position after action |
| `real_position` | float | Actual portfolio position (varies with price) |
| `portfolio_valuation` | float | Total portfolio value |
| `portfolio_distribution` | dict | Asset distribution in portfolio |
| `reward` | float | Reward received |
| `data_*` | varies | OHLC data and other DataFrame columns |

**Sources:** [src/gym_trading_env/environments.py:186-197](), [src/gym_trading_env/environments.py:253-264]()

#### Accessing History in Algorithms

```python
# Access last portfolio valuation
current_value = env.historical_info["portfolio_valuation", -1]

# Access previous portfolio valuation
previous_value = env.historical_info["portfolio_valuation", -2]

# Calculate return over last N steps
N = 10
returns = []
for i in range(-N, 0):
    ret = env.historical_info["portfolio_valuation", i] / env.historical_info["portfolio_valuation", i-1] - 1
    returns.append(ret)

# Access position history
position_history = env.historical_info["position", -20:]  # Last 20 positions

# Access price history
close_prices = env.historical_info["data_close", :]  # All close prices
```

**Sources:** [src/gym_trading_env/environments.py:10](), [src/gym_trading_env/utils/history.py]()

### Info Dictionary

Each `step()` returns an info dictionary containing the current state:

```python
observation, reward, done, truncated, info = env.step(position_index)

# Info contains current step information
current_portfolio_value = info["portfolio_valuation"]
current_position = info["position"]
real_position = info["real_position"]
current_price = info["data_close"]
current_date = info["date"]
portfolio_distribution = info["portfolio_distribution"]
```

**Sources:** [src/gym_trading_env/environments.py:272]()

---

## Custom Reward Functions

Custom reward functions allow you to define domain-specific learning objectives:

```mermaid
graph LR
    subgraph "Reward Function Flow"
        STEP["env.step()"]
        HISTORY["History Object"]
        REWARD_FUNC["reward_function(history)"]
        REWARD_VALUE["reward value"]
        AGENT["RL Algorithm"]
    end
    
    STEP --> HISTORY
    HISTORY --> REWARD_FUNC
    REWARD_FUNC --> REWARD_VALUE
    REWARD_VALUE --> AGENT
    
    style REWARD_FUNC fill:#fff4e1
```

**Sources:** [src/gym_trading_env/environments.py:17-18](), [src/gym_trading_env/environments.py:266-267]()

### Default Reward Function

The default reward is the log return of portfolio valuation:

```python
def basic_reward_function(history: History):
    return np.log(
        history["portfolio_valuation", -1] / history["portfolio_valuation", -2]
    )
```

**Sources:** [src/gym_trading_env/environments.py:17-18]()

### Custom Reward Examples

#### Simple Return-Based Reward

```python
def simple_return_reward(history):
    """Raw return as reward"""
    return (history["portfolio_valuation", -1] / 
            history["portfolio_valuation", -2] - 1)
```

#### Sharpe Ratio Reward

```python
def sharpe_ratio_reward(history):
    """Reward based on risk-adjusted returns"""
    window = 20
    if len(history) < window:
        return 0
    
    returns = []
    for i in range(-window, 0):
        ret = history["portfolio_valuation", i] / history["portfolio_valuation", i-1] - 1
        returns.append(ret)
    
    mean_return = np.mean(returns)
    std_return = np.std(returns)
    
    if std_return == 0:
        return 0
    
    return mean_return / std_return
```

#### Penalize Trading Frequency

```python
def low_frequency_reward(history):
    """Penalize excessive trading"""
    base_reward = np.log(
        history["portfolio_valuation", -1] / history["portfolio_valuation", -2]
    )
    
    # Penalize if position changed
    position_changed = (history["position", -1] != history["position", -2])
    penalty = 0.001 if position_changed else 0
    
    return base_reward - penalty
```

#### Multi-Objective Reward

```python
def multi_objective_reward(history):
    """Combine multiple objectives"""
    # Return component
    portfolio_return = np.log(
        history["portfolio_valuation", -1] / history["portfolio_valuation", -2]
    )
    
    # Drawdown penalty
    peak = np.max(history["portfolio_valuation", :])
    current = history["portfolio_valuation", -1]
    drawdown = (peak - current) / peak
    drawdown_penalty = -0.1 * drawdown
    
    # Position stability bonus
    window = 5
    if len(history) >= window:
        position_changes = 0
        for i in range(-window, 0):
            if history["position", i] != history["position", i-1]:
                position_changes += 1
        stability_bonus = 0.01 * (window - position_changes) / window
    else:
        stability_bonus = 0
    
    return portfolio_return + drawdown_penalty + stability_bonus
```

### Setting Custom Reward Function

```python
env = gym.make("TradingEnv",
    df=df,
    reward_function=your_custom_reward_function,
    # ... other parameters
)
```

**Sources:** [src/gym_trading_env/environments.py:79-101]()

---

## Custom Metrics

Custom metrics allow you to track additional performance indicators:

```mermaid
graph TB
    subgraph "Metrics System"
        EPISODE_END["Episode Ends<br/>(done or truncated)"]
        CALC_METRICS["calculate_metrics()"]
        DEFAULT_METRICS["Default Metrics:<br/>• Market Return<br/>• Portfolio Return"]
        CUSTOM_METRICS["Custom Metrics:<br/>add_metric(name, function)"]
        LOG["log() output"]
    end
    
    EPISODE_END --> CALC_METRICS
    CALC_METRICS --> DEFAULT_METRICS
    CALC_METRICS --> CUSTOM_METRICS
    DEFAULT_METRICS --> LOG
    CUSTOM_METRICS --> LOG
    
    style CUSTOM_METRICS fill:#fff4e1
```

**Sources:** [src/gym_trading_env/environments.py:274-294]()

### Adding Custom Metrics

```python
def calculate_sharpe_ratio(history):
    """Calculate Sharpe ratio for episode"""
    returns = []
    for i in range(1, len(history)):
        ret = history["portfolio_valuation", i] / history["portfolio_valuation", i-1] - 1
        returns.append(ret)
    
    if len(returns) == 0:
        return 0
    
    mean_return = np.mean(returns)
    std_return = np.std(returns)
    
    if std_return == 0:
        return 0
    
    return f"{mean_return / std_return:.4f}"

def calculate_max_drawdown(history):
    """Calculate maximum drawdown for episode"""
    peak = history["portfolio_valuation", 0]
    max_drawdown = 0
    
    for i in range(len(history)):
        value = history["portfolio_valuation", i]
        if value > peak:
            peak = value
        drawdown = (peak - value) / peak
        if drawdown > max_drawdown:
            max_drawdown = drawdown
    
    return f"{100 * max_drawdown:.2f}%"

def count_trades(history):
    """Count number of position changes"""
    trades = 0
    for i in range(1, len(history)):
        if history["position", i] != history["position", i-1]:
            trades += 1
    return trades

# Add metrics to environment
env.add_metric("Sharpe Ratio", calculate_sharpe_ratio)
env.add_metric("Max Drawdown", calculate_max_drawdown)
env.add_metric("Number of Trades", count_trades)
```

**Sources:** [src/gym_trading_env/environments.py:274-294]()

### Accessing Metrics

Metrics are automatically calculated and logged at episode end:

```python
# Metrics are logged automatically
observation, info = env.reset()
# ... run episode ...

# After episode ends, metrics are available
metrics = env.get_metrics()
print(metrics)
# Output:
# {
#     "Market Return": "10.50%",
#     "Portfolio Return": "15.30%",
#     "Sharpe Ratio": "1.2345",
#     "Max Drawdown": "5.20%",
#     "Number of Trades": 45
# }
```

**Sources:** [src/gym_trading_env/environments.py:287-288]()

---

## Advanced Features

### Vectorized Environments

For faster training, use vectorized environments with custom algorithms:

```mermaid
graph TB
    subgraph "Vectorized Training"
        ALGORITHM["Custom Algorithm"]
        SYNC_VEC["gym.vector.SyncVectorEnv([<br/>lambda: env1,<br/>lambda: env2,<br/>lambda: env3<br/>])"]
        ENV1["TradingEnv 1"]
        ENV2["TradingEnv 2"]
        ENV3["TradingEnv 3"]
        
        BATCH_OBS["Batched Observations<br/>shape: [n_envs, n_features]"]
        BATCH_ACTIONS["Batched Actions<br/>shape: [n_envs]"]
        BATCH_REWARDS["Batched Rewards<br/>shape: [n_envs]"]
    end
    
    ALGORITHM --> BATCH_ACTIONS
    BATCH_ACTIONS --> SYNC_VEC
    SYNC_VEC --> ENV1
    SYNC_VEC --> ENV2
    SYNC_VEC --> ENV3
    
    ENV1 --> BATCH_OBS
    ENV2 --> BATCH_OBS
    ENV3 --> BATCH_OBS
    
    ENV1 --> BATCH_REWARDS
    ENV2 --> BATCH_REWARDS
    ENV3 --> BATCH_REWARDS
    
    BATCH_OBS --> ALGORITHM
    BATCH_REWARDS --> ALGORITHM
    
    style SYNC_VEC fill:#e1f5ff
```

**Sources:** [src/gym_trading_env/environments.py:1-2]()

```python
import gymnasium as gym
from gymnasium.vector import SyncVectorEnv

# Create vectorized environment
num_envs = 4
envs = SyncVectorEnv([
    lambda: gym.make("TradingEnv", df=df, positions=[0, 1])
    for _ in range(num_envs)
])

# Training loop with vectorized environments
observations, infos = envs.reset()

while training:
    # Select actions for all environments
    actions = your_algorithm.select_actions(observations)  # Shape: [num_envs]
    
    # Step all environments in parallel
    next_observations, rewards, dones, truncateds, infos = envs.step(actions)
    
    # Update algorithm with batched data
    your_algorithm.update(observations, actions, rewards, next_observations, dones)
    
    observations = next_observations
```

For more details on vectorized environments, see [6.2](#6.2).

**Sources:** [src/gym_trading_env/environments.py:1-2]()

### Multi-Dataset Training

The `MultiDatasetTradingEnv` automatically rotates datasets between episodes:

```python
import gymnasium as gym

# Create multi-dataset environment
env = gym.make("MultiDatasetTradingEnv",
    dataset_dir="data/*.pkl",
    preprocess=your_preprocessing_function,
    positions=[0, 1],
    episodes_between_dataset_switch=5
)

# Training loop (dataset switches automatically)
for episode in range(num_episodes):
    observation, info = env.reset()  # May switch to new dataset
    
    done, truncated = False, False
    while not done and not truncated:
        action = your_algorithm.select_action(observation)
        observation, reward, done, truncated, info = env.step(action)
        your_algorithm.update(...)
```

The environment handles dataset switching transparently. For implementation details, see [3.2](#3.2) and [6.1](#6.1).

**Sources:** [src/gym_trading_env/environments.py:309-401]()

---

## Complete Example Implementations

### Random Agent Baseline

```python
import gymnasium as gym
import gym_trading_env
import numpy as np

class RandomAgent:
    """Baseline random agent"""
    def __init__(self, n_actions):
        self.n_actions = n_actions
    
    def select_action(self, observation):
        return np.random.randint(self.n_actions)
    
    def update(self, *args, **kwargs):
        pass  # Random agent doesn't learn

# Create environment
env = gym.make("TradingEnv", 
    df=df, 
    positions=[0, 1],
    trading_fees=0.01/100
)

# Initialize agent
agent = RandomAgent(n_actions=len(env.unwrapped.positions))

# Run episodes
for episode in range(100):
    observation, info = env.reset()
    episode_reward = 0
    
    done, truncated = False, False
    while not done and not truncated:
        action = agent.select_action(observation)
        observation, reward, done, truncated, info = env.step(action)
        episode_reward += reward
    
    print(f"Episode {episode}: Reward = {episode_reward:.4f}")
```

**Sources:** [docs/source/rl_tutorial.rst:153-163]()

### Simple Momentum Strategy

```python
class MomentumAgent:
    """Simple momentum-based strategy"""
    def __init__(self, lookback=20):
        self.lookback = lookback
    
    def select_action(self, observation, history):
        """Go long if recent returns are positive, short otherwise"""
        if len(history) < self.lookback:
            return 0  # Stay out initially
        
        # Calculate momentum
        returns = []
        for i in range(-self.lookback, 0):
            ret = history["data_close", i] / history["data_close", i-1] - 1
            returns.append(ret)
        
        avg_return = np.mean(returns)
        
        # Simple rule: long if positive momentum, short if negative
        if avg_return > 0.001:
            return 2  # Index for position 1 (long)
        elif avg_return < -0.001:
            return 0  # Index for position -1 (short)
        else:
            return 1  # Index for position 0 (neutral)
    
    def update(self, *args, **kwargs):
        pass  # Rule-based, doesn't learn

# Usage
env = gym.make("TradingEnv", df=df, positions=[-1, 0, 1])
agent = MomentumAgent(lookback=20)

observation, info = env.reset()
done, truncated = False, False

while not done and not truncated:
    action = agent.select_action(observation, env.historical_info)
    observation, reward, done, truncated, info = env.step(action)
```

**Sources:** [src/gym_trading_env/environments.py:185](), [docs/source/rl_tutorial.rst:153-163]()

### Mean Reversion Strategy with Learning

```python
class AdaptiveMeanReversion:
    """Mean reversion with adaptive parameters"""
    def __init__(self, initial_threshold=0.02, learning_rate=0.001):
        self.threshold = initial_threshold
        self.learning_rate = learning_rate
        self.episode_rewards = []
    
    def select_action(self, observation, history, positions):
        """Trade against extreme deviations"""
        if len(history) < 20:
            return positions.index(0)  # Start neutral
        
        # Calculate z-score
        window = 20
        prices = [history["data_close", i] for i in range(-window, 0)]
        mean_price = np.mean(prices)
        std_price = np.std(prices)
        
        if std_price == 0:
            return positions.index(0)
        
        current_price = history["data_close", -1]
        z_score = (current_price - mean_price) / std_price
        
        # Mean reversion logic
        if z_score > self.threshold:
            return positions.index(-1)  # Price too high, short
        elif z_score < -self.threshold:
            return positions.index(1)   # Price too low, long
        else:
            return positions.index(0)   # Neutral
    
    def update_episode(self, episode_reward):
        """Adapt threshold based on episode performance"""
        self.episode_rewards.append(episode_reward)
        
        if len(self.episode_rewards) >= 10:
            recent_avg = np.mean(self.episode_rewards[-10:])
            
            # If performing poorly, adjust threshold
            if recent_avg < 0:
                self.threshold *= (1 + self.learning_rate)  # Increase threshold
            else:
                self.threshold *= (1 - self.learning_rate)  # Decrease threshold
            
            # Keep threshold in reasonable range
            self.threshold = np.clip(self.threshold, 0.01, 0.1)

# Usage
env = gym.make("TradingEnv", df=df, positions=[-1, 0, 1])
agent = AdaptiveMeanReversion()

for episode in range(100):
    observation, info = env.reset()
    episode_reward = 0
    done, truncated = False, False
    
    while not done and not truncated:
        action = agent.select_action(
            observation, 
            env.historical_info,
            env.unwrapped.positions
        )
        observation, reward, done, truncated, info = env.step(action)
        episode_reward += reward
    
    agent.update_episode(episode_reward)
    print(f"Episode {episode}: Reward = {episode_reward:.4f}, "
          f"Threshold = {agent.threshold:.4f}")
```

**Sources:** [src/gym_trading_env/environments.py:185](), [docs/source/rl_tutorial.rst:153-163]()

---

## Best Practices

### Algorithm Design

| Practice | Rationale |
|----------|-----------|
| **Start with simple baselines** | Random agent, buy-and-hold, momentum strategies establish performance floor |
| **Use appropriate observation windows** | Set `windows` parameter for recurrent policies or temporal patterns |
| **Monitor training stability** | Track episode rewards, Sharpe ratio, drawdown to detect issues |
| **Validate on out-of-sample data** | Use `MultiDatasetTradingEnv` or separate validation sets |

**Sources:** [src/gym_trading_env/environments.py:53-54](), [src/gym_trading_env/environments.py:309-401]()

### Reward Shaping

| Practice | Rationale |
|----------|-----------|
| **Consider risk-adjusted rewards** | Log returns or Sharpe-based rewards encourage stable performance |
| **Penalize excessive trading** | Add transaction cost penalties to reward function |
| **Balance short vs. long-term objectives** | Use discount factor γ appropriately |
| **Test reward function sensitivity** | Small reward changes can dramatically affect learning |

**Sources:** [src/gym_trading_env/environments.py:17-18](), [src/gym_trading_env/environments.py:100]()

### Debugging Strategies

```python
# Add detailed logging
def debug_reward_function(history):
    current_value = history["portfolio_valuation", -1]
    previous_value = history["portfolio_valuation", -2]
    reward = np.log(current_value / previous_value)
    
    print(f"Step {len(history)-1}: "
          f"Value {current_value:.2f}, "
          f"Reward {reward:.6f}, "
          f"Position {history['position', -1]}")
    
    return reward

env = gym.make("TradingEnv", 
    df=df, 
    reward_function=debug_reward_function,
    verbose=2  # Increase verbosity
)

# Track algorithm state
class DebugWrapper:
    def __init__(self, algorithm):
        self.algorithm = algorithm
        self.action_counts = {}
    
    def select_action(self, observation):
        action = self.algorithm.select_action(observation)
        self.action_counts[action] = self.action_counts.get(action, 0) + 1
        return action
    
    def print_stats(self):
        print(f"Action distribution: {self.action_counts}")
```

**Sources:** [src/gym_trading_env/environments.py:71-72](), [src/gym_trading_env/environments.py:289-294]()

---

## Summary

This page covered implementing custom RL algorithms with Gym-Trading-Env:

1. **Gymnasium Interface**: Standard `reset()` and `step()` methods, discrete action space, continuous observation space
2. **Training Patterns**: Basic training loop, value-based methods, policy-based methods, actor-critic architectures
3. **State Access**: History object for historical data, info dictionary for current state
4. **Customization**: Custom reward functions, custom performance metrics
5. **Advanced Features**: Vectorized environments for parallel training, multi-dataset rotation
6. **Examples**: Random baseline, momentum strategy, adaptive mean reversion

The environment's strict Gymnasium compliance ensures compatibility with any custom RL implementation while providing rich state information through the History object and flexible customization through reward functions and metrics.

For integration with specific frameworks, see [12.1](#12.1) for Stable-Baselines3 and [12.2](#12.2) for Ray RLlib. For details on environment configuration, see [5.1](#5.1).

**Sources:** [src/gym_trading_env/environments.py:26-401](), [docs/source/rl_tutorial.rst:1-170]()