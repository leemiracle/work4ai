<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 3 Core Environment System · fetched 2026-12-07 -->

# Core Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/environments/portfolio.py](rl_portfolio_management/environments/portfolio.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the core environment system architecture that implements the portfolio management reinforcement learning environment. The system follows the OpenAI Gym interface and consists of three primary components that work together to simulate cryptocurrency portfolio trading.

For detailed implementation of individual components, see [Portfolio Environment (PortfolioEnv)](#3.1), [Data Processing (DataSrc)](#3.2), and [Portfolio Simulation (PortfolioSim)](#3.3). For information about training agents with these environments, see [RL Agents and Training](#4).

## System Architecture

The core environment system implements a modular architecture with clear separation of concerns between data handling, trading simulation, and the Gym interface.

### Component Architecture

```mermaid
graph TD
    subgraph "Core Environment System"
        PortfolioEnv["PortfolioEnv<br/>(Gym Interface)"]
        DataSrc["DataSrc<br/>(Data Provider)"]
        PortfolioSim["PortfolioSim<br/>(Trading Simulator)"]
    end
    
    subgraph "External Interfaces"
        Agent["RL Agent"]
        DataFrame["pandas.DataFrame<br/>(Market Data)"]
    end
    
    subgraph "Internal Data Flow"
        History["Market History<br/>(assets, window, features)"]
        Weights["Portfolio Weights<br/>[cash, asset1, asset2, ...]"]
        Returns["Price Returns<br/>[1.0, y1, y2, ...]"]
        Reward["Log Return Reward"]
    end
    
    Agent --> PortfolioEnv
    DataFrame --> DataSrc
    DataSrc --> PortfolioEnv
    PortfolioSim --> PortfolioEnv
    PortfolioEnv --> Agent
    
    DataSrc --> History
    History --> PortfolioEnv
    Agent --> Weights
    Weights --> PortfolioSim
    DataSrc --> Returns
    Returns --> PortfolioSim
    PortfolioSim --> Reward
    Reward --> PortfolioEnv
```

Sources: [rl_portfolio_management/environments/portfolio.py:1-409]()

### Class Relationships and Responsibilities

| Component | Primary Responsibility | Key Methods | Lines |
|-----------|----------------------|-------------|-------|
| `PortfolioEnv` | Gym interface implementation | `step()`, `reset()`, `render()` | [208-409]() |
| `DataSrc` | Market data preprocessing and serving | `_step()`, `reset()` | [20-126]() |
| `PortfolioSim` | Portfolio trading simulation | `_step()`, `reset()` | [128-206]() |

## Data Flow During Environment Steps

The following diagram illustrates the complete data flow when an RL agent takes a step in the environment:

### Environment Step Flow

```mermaid
sequenceDiagram
    participant Agent
    participant PortfolioEnv
    participant DataSrc
    participant PortfolioSim
    
    Agent->>PortfolioEnv: action (portfolio weights)
    PortfolioEnv->>PortfolioEnv: normalize weights
    PortfolioEnv->>DataSrc: _step()
    DataSrc->>DataSrc: advance time window
    DataSrc->>DataSrc: apply scaling and augmentation
    DataSrc->>PortfolioEnv: history, y1 (returns), done
    PortfolioEnv->>PortfolioSim: _step(weights, y1)
    PortfolioSim->>PortfolioSim: calculate trading costs
    PortfolioSim->>PortfolioSim: update portfolio value
    PortfolioSim->>PortfolioSim: compute log return reward
    PortfolioSim->>PortfolioEnv: reward, info, done
    PortfolioEnv->>PortfolioEnv: format observation
    PortfolioEnv->>Agent: observation, reward, done, info
```

Sources: [rl_portfolio_management/environments/portfolio.py:300-342](), [rl_portfolio_management/environments/portfolio.py:72-102](), [rl_portfolio_management/environments/portfolio.py:145-200]()

## Key Interfaces and Spaces

### Action Space
The environment uses a continuous action space representing portfolio weights:

```python
# Box space with shape (num_assets + 1,) for [cash_weight, asset1_weight, asset2_weight, ...]
action_space = gym.spaces.Box(0.0, 1.0, shape=nb_assets + 1)
```

### Observation Space
The observation space is a dictionary containing market history and current portfolio weights:

```python
observation_space = gym.spaces.Dict({
    'history': gym.spaces.Box(-10, 20, obs_shape),  # Market price history
    'weights': gym.spaces.Box(0.0, 1.0, shape=nb_assets + 1)  # Current weights
})
```

### Output Modes

The environment supports three different output modes for the history observation to accommodate different neural network architectures:

| Mode | Shape | Purpose | Architecture Target |
|------|-------|---------|-------------------|
| `'EIIE'` | `(assets, window, features)` | CNN with asset-wise convolution | EIIE Networks |
| `'atari'` | `(window, window, features)` | Standard CNN with padding | Atari-style CNNs |
| `'mlp'` | `(assets × window × features,)` | Flattened input | Multi-Layer Perceptrons |

Sources: [rl_portfolio_management/environments/portfolio.py:271-288](), [rl_portfolio_management/environments/portfolio.py:333-341]()

## Configuration and Initialization

### Environment Parameters

The `PortfolioEnv` constructor accepts numerous configuration parameters that control data processing, trading simulation, and output formatting:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `df` | `pandas.DataFrame` | Required | Multi-index market data |
| `steps` | `int` | 256 | Episode length |
| `trading_cost` | `float` | 0.0025 | Transaction cost fraction |
| `window_length` | `int` | 50 | History window size |
| `output_mode` | `str` | 'EIIE' | Observation format |
| `scale` | `bool` | True | Price normalization |
| `augment` | `float` | 0.00 | Data augmentation noise |

### Data Requirements

The system expects market data in a specific pandas DataFrame format:
- **Index**: Timestamps
- **Columns**: MultiIndex with levels `[asset_names, price_features]`
- **Price Features**: `['open', 'low', 'high', 'close']` and optional additional features

Sources: [rl_portfolio_management/environments/portfolio.py:220-262](), [rl_portfolio_management/environments/portfolio.py:27-35]()

## Integration Points

### Environment Registration

The environment integrates with OpenAI Gym through proper registration and follows standard Gym conventions for method signatures and return values.

### Visualization and Monitoring

The environment includes built-in visualization capabilities through the `render()` method, supporting both text output (`'ansi'` mode) and live plotting (`'notebook'` mode) for training monitoring.

Sources: [rl_portfolio_management/environments/portfolio.py:356-409]()

This modular design enables easy experimentation with different data sources, trading parameters, and neural network architectures while maintaining a consistent interface for reinforcement learning algorithms.

---

