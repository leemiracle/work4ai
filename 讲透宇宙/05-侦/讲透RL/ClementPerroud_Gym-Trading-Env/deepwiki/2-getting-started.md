<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 2 Getting Started · fetched 2026-11-13 -->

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

