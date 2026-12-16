# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/img/price_performance.png](docs/img/price_performance.png)
- [docs/img/weights.png](docs/img/weights.png)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the `rl-portfolio-management` repository, a reinforcement learning system designed for cryptocurrency portfolio management. The system attempts to replicate the research presented in "A Deep Reinforcement Learning Framework for the Financial Portfolio Management Problem" by Jiang et al. (2017), implementing the EIIE (Ensemble of Identical Independent Evaluators) network architecture within a modern RL framework.

The repository provides a complete pipeline from raw cryptocurrency market data to trained RL agents capable of making portfolio allocation decisions. For detailed information about specific components, see [Core Environment System](#3), [RL Agents and Training](#4), and [Data Pipeline](#8).

## System Architecture

The system implements a modular architecture centered around an OpenAI Gym-compatible environment that simulates cryptocurrency portfolio trading. The following diagram illustrates the high-level system components and their relationships:

### Core System Components

```mermaid
graph TD
    subgraph "Data Layer"
        A["poloniex_30m.hf<br/>HDF5 Data Store"] --> B["DataSrc<br/>rl_portfolio_management/environments/portfolio.py"]
    end
    
    subgraph "Environment Layer"
        B --> C["PortfolioEnv<br/>rl_portfolio_management/environments/portfolio.py"]
        C --> D["PortfolioSim<br/>rl_portfolio_management/environments/portfolio.py"]
    end
    
    subgraph "Agent Layer"
        E["PPO + EIIE<br/>notebooks/"]
        F["VPG Agent<br/>tensorforce integration"]
    end
    
    subgraph "Wrapper Layer"
        G["ConcatStates<br/>rl_portfolio_management/wrappers.py"]
        H["SoftmaxActions<br/>rl_portfolio_management/wrappers.py"] 
        I["TransposeHistory<br/>rl_portfolio_management/wrappers.py"]
    end
    
    C --> G
    G --> H
    H --> I
    I --> E
    I --> F
    
    subgraph "Evaluation Layer"
        J["sharpe_ratio<br/>rl_portfolio_management/utils.py"]
        K["max_drawdown<br/>rl_portfolio_management/utils.py"]
        L["LivePlotNotebook<br/>rl_portfolio_management/callbacks.py"]
    end
    
    E --> J
    F --> J
    E --> K
    F --> K
    E --> L
    F --> L
```

Sources: [readme.md:1-162](), system diagrams provided, [rl_portfolio_management/environments/portfolio.py](), [rl_portfolio_management/wrappers.py](), [rl_portfolio_management/utils.py](), [rl_portfolio_management/callbacks.py]()

### Environment Registration and Usage

The system provides three registered Gym environments with different observation space configurations to support various model architectures:

```mermaid
graph LR
    subgraph "Gym Registration"
        A["gym.make()"] --> B["CryptoPortfolioEIIE-v0<br/>shape: (5,50,3)"]
        A --> C["CryptoPortfolioMLP-v0<br/>shape: (750,) flattened"]  
        A --> D["CryptoPortfolioAtari-v0<br/>shape: (50,50,3) padded"]
    end
    
    subgraph "Model Architectures"
        B --> E["EIIE CNN<br/>3 Conv2D layers"]
        C --> F["MLP Models<br/>Fully connected"]
        D --> G["Atari-style CNN<br/>Image-like input"]
    end
    
    subgraph "Training Algorithms"
        E --> H["PPO Training"]
        F --> I["VPG Training"]
        G --> J["DDPG Support"]
    end
```

Sources: [readme.md:55-76](), system diagrams provided

## Key Components

### Core Environment Classes

The system's foundation consists of three primary classes that handle the portfolio management simulation:

| Component | File Location | Primary Responsibility |
|-----------|---------------|----------------------|
| `PortfolioEnv` | `rl_portfolio_management/environments/portfolio.py` | OpenAI Gym interface, observation/action space management |
| `PortfolioSim` | `rl_portfolio_management/environments/portfolio.py` | Trading mechanics, cost calculations, reward computation |
| `DataSrc` | `rl_portfolio_management/environments/portfolio.py` | Data loading, preprocessing, windowing, augmentation |

### Agent Implementations

The repository implements multiple reinforcement learning agents:

- **PPO with EIIE Network**: Custom implementation combining Proximal Policy Optimization with the EIIE architecture for CNN-based feature extraction
- **VPG Agent**: Vanilla Policy Gradient implementation using the Tensorforce framework
- **DDPG Support**: Experimental support for Deep Deterministic Policy Gradient

### Environment Wrappers

Three key wrappers modify the environment's observation and action spaces:

- `ConcatStates`: Concatenates price history with current portfolio weights
- `SoftmaxActions`: Applies softmax normalization to ensure valid portfolio allocations
- `TransposeHistory`: Reshapes data for compatibility with different model architectures

## Research Context and Implementation Goals

### Academic Foundation

This implementation aims to replicate the methodology from Jiang et al. (2017), which introduced the EIIE network architecture for portfolio management. The original paper demonstrated significant returns in cryptocurrency trading using a combination of:

- Convolutional neural networks for feature extraction from price histories
- Policy gradient methods for portfolio weight optimization  
- Portfolio Vector Memory (PVM) for maintaining allocation context

### Current Implementation Status

Based on experimental results documented in the repository:

| Metric | Training Performance | Test Performance |
|--------|---------------------|------------------|
| Portfolio Growth (VPG) | 190% over 50 days | 100% over 50 days |
| Generalization | Limited | Poor |
| Overfitting | Significant | Present |

### Known Limitations

The current implementation has several acknowledged shortcomings compared to the original paper:

1. **Missing Portfolio Vector Memory**: The system doesn't implement PVM, instead making last portfolio weights available in observations
2. **Limited Generalization**: Models struggle to maintain performance on test data  
3. **Hyperparameter Sensitivity**: Results are highly dependent on parameter tuning
4. **Training/Test Performance Gap**: Indicates overfitting issues

## Data Pipeline and Market Data

The system processes cryptocurrency market data from Poloniex exchange with the following characteristics:

- **Temporal Resolution**: 30-minute intervals
- **Assets**: 3 cryptocurrencies (selected for longest available history)
- **Training Data**: 47,000 steps
- **Test Data**: 8,000 steps  
- **Storage Format**: HDF5 for efficient access

The data preprocessing pipeline includes resampling, scaling, windowing, and optional augmentation techniques to improve model robustness.

Sources: [readme.md:51-52](), [readme.md:24-34](), [readme.md:150-157]()

## Testing and Validation Infrastructure

The repository includes comprehensive testing infrastructure to ensure system reliability:

- **Environment Validation**: Tests for proper Gym interface compliance, action/observation space integrity
- **Financial Metrics**: Verification of Sharpe ratio, Maximum Drawdown calculations
- **Wrapper Testing**: Validation of state/action transformations
- **Integration Tests**: End-to-end testing of training pipelines

This testing framework helps maintain code quality and catch regressions during development.

Sources: Testing infrastructure diagrams, [test_env.py](), [test_utils.py](), [test_wrappers.py](), [test_callbacks.py]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/price_performance.png](docs/img/price_performance.png)
- [docs/img/weights.png](docs/img/weights.png)
- [readme.md](readme.md)
- [requirements/freeze.txt](requirements/freeze.txt)
- [requirements/requirements.txt](requirements/requirements.txt)

</details>



This document provides installation instructions, environment setup, and initial usage examples for the rl-portfolio-management system. This system implements reinforcement learning approaches for cryptocurrency portfolio management, replicating research from Jiang et al. 2017.

For detailed information about the core environment architecture, see [Core Environment System](#3). For specific RL agent implementations, see [RL Agents and Training](#4). For data pipeline details, see [Data Pipeline](#8).

## System Overview

The rl-portfolio-management system consists of several key components that work together to create a reinforcement learning environment for cryptocurrency trading:

### Installation and Setup Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Verify Installation"]
    C --> D["Load Data"]
    D --> E["Initialize Environment"]
    E --> F["Run Training/Testing"]
    
    B1["requirements.txt"] --> B
    B2["Python 3.6+"] --> B
    B3["TensorFlow 1.3.0"] --> B
    B4["Gym 0.9.3"] --> B
    
    D1["poloniex_30m.hf"] --> D
    D2["47k training steps"] --> D
    D3["8k test steps"] --> D
    
    E1["CryptoPortfolioEIIE-v0"] --> E
    E2["CryptoPortfolioMLP-v0"] --> E
    E3["CryptoPortfolioAtari-v0"] --> E
```

**Sources:** [readme.md:36-44](), [requirements/requirements.txt:1-23]()

### Core System Architecture

```mermaid
flowchart LR
    subgraph "Data Layer"
        HDF["poloniex_30m.hf"]
        CSV["Raw CSV Files"]
    end
    
    subgraph "Environment Registration"
        REG["gym.envs.spec()"]
        EIIE["CryptoPortfolioEIIE-v0"]
        MLP["CryptoPortfolioMLP-v0"] 
        ATARI["CryptoPortfolioAtari-v0"]
    end
    
    subgraph "Core Classes"
        PENV["PortfolioEnv"]
        DSRC["DataSrc"]
        PSIM["PortfolioSim"]
    end
    
    subgraph "Agent Training"
        PPO["PPO Agent"]
        VPG["VPG Agent"]
        DDPG["DDPG Support"]
    end
    
    CSV --> HDF
    HDF --> DSRC
    DSRC --> PENV
    PENV --> PSIM
    
    REG --> EIIE
    REG --> MLP
    REG --> ATARI
    
    EIIE --> PENV
    MLP --> PENV
    ATARI --> PENV
    
    PENV --> PPO
    PENV --> VPG
    PENV --> DDPG
```

**Sources:** [readme.md:55-76](), [readme.md:79-92]()

## System Requirements

### Dependencies

The system requires specific versions of key libraries for compatibility:

| Component | Version | Purpose |
|-----------|---------|----------|
| Python | 3.6+ | Runtime environment |
| TensorFlow | 1.3.0 | Neural network training |
| Gym | 0.9.3 | RL environment framework |
| Pandas | 0.20.3 | Data manipulation |
| NumPy | 1.13.3 | Numerical computations |
| H5PY | 2.7.0 | HDF5 data storage |
| Tensorforce | 0.3.5.1 | Additional RL algorithms |

**Sources:** [requirements/requirements.txt:3-17]()

### Hardware Requirements

- **Memory**: Minimum 4GB RAM (8GB recommended for training)
- **Storage**: 1GB for data files and models
- **GPU**: Optional but recommended for faster training (CUDA support via TensorFlow-GPU)

## Installation Process

### Step 1: Clone Repository

```bash
git clone https://github.com/wassname/rl-portfolio-management.git
cd rl-portfolio-management
```

### Step 2: Install Dependencies

```bash
pip install -r requirements/requirements.txt
```

The main dependencies installed include:
- `gym==0.9.3` - OpenAI Gym framework
- `tensorflow-gpu==1.3.0` - Deep learning library
- `pandas==0.20.3` - Data manipulation
- `tensorforce==0.3.5.1` - Additional RL algorithms

**Sources:** [readme.md:36-40](), [requirements/requirements.txt:3-17]()

### Step 3: Verify Installation

Launch Jupyter Notebook to verify the installation:

```bash
jupyter-notebook
```

Open either `tensorforce-VPG.ipynb` or `tensorforce-PPO.ipynb` to test the system.

**Sources:** [readme.md:41-43]()

## Environment Configuration

### Available Environment Variants

The system provides three pre-configured environment variants optimized for different model architectures:

```mermaid
flowchart TD
    subgraph "Environment Variants"
        EIIE["CryptoPortfolioEIIE-v0<br/>Shape: (5,50,3)"]
        MLP["CryptoPortfolioMLP-v0<br/>Shape: (750,)"]
        ATARI["CryptoPortfolioAtari-v0<br/>Shape: (50,50,3)"]
    end
    
    subgraph "Model Types"
        CNN["CNN Models<br/>EIIE Architecture"]
        DENSE["Dense/MLP Models<br/>Fully Connected"]
        ATARI_CNN["Atari-style CNNs<br/>Image Processing"]
    end
    
    subgraph "Data Processing"
        HIST["Price History<br/>OHLC Data"]
        WEIGHTS["Portfolio Weights<br/>Cash + 3 Assets"]
        REWARD["Reward Calculation<br/>Portfolio Returns"]
    end
    
    EIIE --> CNN
    MLP --> DENSE
    ATARI --> ATARI_CNN
    
    HIST --> EIIE
    HIST --> MLP
    HIST --> ATARI
    
    WEIGHTS --> EIIE
    WEIGHTS --> MLP
    WEIGHTS --> ATARI
```

**Sources:** [readme.md:55-76]()

### Environment Registration and Usage

```python
import gym
import rl_portfolio_management.environments

# EIIE-compatible environment for CNN models
env = gym.envs.spec('CryptoPortfolioEIIE-v0').make()
observation = env.reset()
print("EIIE shape:", observation["history"].shape)  # (5, 50, 3)

# MLP-compatible environment with flattened input
env = gym.envs.spec('CryptoPortfolioMLP-v0').make()
observation = env.reset()
print("MLP shape:", observation["history"].shape)   # (750,)

# Atari-style environment for image-based models
env = gym.envs.spec('CryptoPortfolioAtari-v0').make()
observation = env.reset()
print("Atari shape:", observation["history"].shape) # (50, 50, 3)
```

**Sources:** [readme.md:55-76]()

### Custom Environment Configuration

For advanced users, create custom environments using the `PortfolioEnv` class:

```python
from rl_portfolio_management.environments import PortfolioEnv
import pandas as pd

# Load test data
df_test = pd.read_hdf('./data/poloniex_30m.hf', key='test')

# Create custom environment
env_test = PortfolioEnv(
    df=df_test,
    steps=256,
    scale=True,
    augment=0.00,
    trading_cost=0.0025,
    time_cost=0.00,
    window_length=50,
    output_mode='mlp'
)
```

**Sources:** [readme.md:79-92]()

## Basic Usage Example

### Simple Random Agent

Here's a complete example demonstrating basic environment usage:

```python
import numpy as np
import gym
import rl_portfolio_management.environments

# Initialize environment
env = gym.envs.spec('CryptoPortfolioMLP-v0').make()
steps = 150
state = env.reset()

for _ in range(steps):
    # Get current portfolio weights
    old_portfolio_weights = state["weights"]
    
    # Generate random action (new portfolio weights)
    action = old_portfolio_weights + np.random.normal(
        loc=0, scale=1/20., size=(4,)
    )
    
    # Normalize portfolio weights to sum to 1
    action = np.clip(action, 0, 1)
    action /= action.sum()
    
    # Execute action and get next state
    observation, reward, done, info = env.step(action)
    
    if done:
        break

# Visualize results
env.render('notebook')
```

### Understanding Observations and Actions

| Component | Description | Shape |
|-----------|-------------|-------|
| `state["history"]` | Price history (OHLC data) | Varies by environment |
| `state["weights"]` | Current portfolio allocation | `(4,)` |
| `action` | New portfolio weights | `(4,)` |
| `reward` | Portfolio return | Scalar |
| `info` | Additional metrics | Dict |

**Sources:** [readme.md:97-124]()

## Data Overview

### Dataset Characteristics

The system uses cryptocurrency market data with the following properties:

- **Assets**: 3 cryptocurrencies + cash (4 total assets)
- **Timeframe**: 30-minute intervals
- **Training Data**: 47,000 steps
- **Test Data**: 8,000 steps
- **Features**: OHLC (Open, High, Low, Close) prices
- **Window Length**: 50 timesteps for history

**Sources:** [readme.md:51]()

### Data Loading

The preprocessed data is stored in HDF5 format and can be accessed as follows:

```python
import pandas as pd

# Load training data
df_train = pd.read_hdf('./data/poloniex_30m.hf', key='train')

# Load test data  
df_test = pd.read_hdf('./data/poloniex_30m.hf', key='test')
```

## Testing and Validation

### Running Tests

The system includes comprehensive test coverage for environment validation:

```bash
python -m pytest
```

Tests cover:
- Environment functionality and data integrity
- Action and observation space validation
- Financial metric calculations
- Wrapper functionality

**Sources:** [readme.md:138-140]()

## Next Steps

After successful installation and basic testing:

1. **Explore Training Notebooks**: Start with `tensorforce-VPG.ipynb` or `tensorforce-PPO.ipynb`
2. **Understand Environment Details**: See [Portfolio Environment (PortfolioEnv)](#3.1)
3. **Learn About Agents**: Review [PPO Implementation with EIIE Network](#4.1) 
4. **Customize Data Processing**: See [Data Processing (DataSrc)](#3.2)
5. **Add Visualization**: Explore [Visualization and Callbacks](#7)

### Common Next Actions

- Modify hyperparameters in training notebooks
- Experiment with different environment configurations
- Implement custom reward functions
- Add new cryptocurrency assets to the dataset

**Sources:** [readme.md:22-34](), [readme.md:145-157]()

---

# Page: Core Environment System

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

# Page: Portfolio Environment (PortfolioEnv)

# Portfolio Environment (PortfolioEnv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/environments/portfolio.py](rl_portfolio_management/environments/portfolio.py)
- [test/test_env.py](test/test_env.py)

</details>



This document covers the `PortfolioEnv` class, which serves as the main OpenAI Gym environment for cryptocurrency portfolio management. The `PortfolioEnv` orchestrates data loading, portfolio simulation, and reinforcement learning agent interaction through standardized observation and action spaces.

For information about the underlying data processing mechanisms, see [Data Processing (DataSrc)](#3.2). For details about portfolio simulation mechanics and reward calculation, see [Portfolio Simulation (PortfolioSim)](#3.3).

## Architecture Overview

The `PortfolioEnv` class acts as the central coordinator between three main components: data management, portfolio simulation, and the OpenAI Gym interface.

**Portfolio Environment Architecture**
```mermaid
graph TD
    subgraph "PortfolioEnv Class"
        A[PortfolioEnv] --> B["DataSrc"]
        A --> C["PortfolioSim"] 
        A --> D["OpenAI Gym Interface"]
    end
    
    subgraph "Data Flow"
        E["Historical Market Data"] --> B
        B --> F["Processed Observations"]
        F --> G["RL Agent"]
        G --> H["Portfolio Actions"]
        H --> C
        C --> I["Rewards & Info"]
    end
    
    subgraph "Gym Integration"
        D --> J["observation_space"]
        D --> K["action_space"]
        D --> L["step()"]
        D --> M["reset()"]
        D --> N["render()"]
    end
    
    F --> J
    H --> K
    I --> L
    
    style A fill:#ffebee
    style B fill:#e3f2fd
    style C fill:#e8f5e8
```

Sources: [rl_portfolio_management/environments/portfolio.py:208-409]()

## PortfolioEnv Class Structure

The `PortfolioEnv` class inherits from `gym.Env` and implements the standard OpenAI Gym interface for reinforcement learning environments.

**Class Initialization and Dependencies**
```mermaid
graph LR
    subgraph "Constructor Parameters"
        A["df"] --> B["PortfolioEnv.__init__()"]
        C["steps"] --> B
        D["trading_cost"] --> B
        E["window_length"] --> B
        F["output_mode"] --> B
        G["scale"] --> B
    end
    
    subgraph "Component Initialization"
        B --> H["DataSrc(df, steps, window_length, scale, ...)"]
        B --> I["PortfolioSim(asset_names, trading_cost, steps)"]
        B --> J["observation_space"]
        B --> K["action_space"]
    end
    
    subgraph "Internal State"
        L["self.src"] --> H
        M["self.sim"] --> I
        N["self.infos"] --> O["Episode History"]
        P["self.output_mode"] --> Q["History Shape Control"]
    end
```

Sources: [rl_portfolio_management/environments/portfolio.py:220-298]()

### Key Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `df` | DataFrame | Required | Multi-index DataFrame with cryptocurrency OHLCV data |
| `steps` | int | 256 | Number of steps per episode |
| `trading_cost` | float | 0.0025 | Transaction cost as fraction (0.25% default) |
| `window_length` | int | 50 | Historical observation window size |
| `output_mode` | str | 'EIIE' | Observation shape format ('EIIE', 'atari', 'mlp') |
| `scale` | bool | True | Whether to scale price data by last opening price |

Sources: [rl_portfolio_management/environments/portfolio.py:220-251]()

## Observation Space

The observation space is a `gym.spaces.Dict` containing two components: market history and current portfolio weights.

**Observation Space Structure**
```mermaid
graph TD
    subgraph "observation_space"
        A["gym.spaces.Dict"] --> B["'history'"]
        A --> C["'weights'"]
    end
    
    subgraph "History Component"
        B --> D["gym.spaces.Box"]
        D --> E["Shape depends on output_mode"]
        E --> F["EIIE: (assets, window, features)"]
        E --> G["atari: (window, window, features)"]  
        E --> H["mlp: (assets*window*features,)"]
    end
    
    subgraph "Weights Component"
        C --> I["gym.spaces.Box"]
        I --> J["Shape: (num_assets + 1,)"]
        I --> K["Range: [0.0, 1.0]"]
        K --> L["Includes cash bias + asset weights"]
    end
```

Sources: [rl_portfolio_management/environments/portfolio.py:270-297]()

### Output Mode Variations

The `output_mode` parameter controls how historical market data is formatted for different neural network architectures:

- **EIIE mode**: Shape `(assets, window_length, features)` - Designed for CNN architectures from the EIIE paper
- **Atari mode**: Shape `(window_length, window_length, features)` - Padded to square format for Atari-style CNNs  
- **MLP mode**: Shape `(assets * window_length * features,)` - Flattened for fully-connected networks

Sources: [rl_portfolio_management/environments/portfolio.py:271-288](), [rl_portfolio_management/environments/portfolio.py:333-341]()

## Action Space

The action space represents portfolio weights as a continuous vector where each element corresponds to the allocation fraction for cash and each cryptocurrency asset.

**Action Space Specification**
```mermaid
graph LR
    subgraph "action_space"
        A["gym.spaces.Box"] --> B["Shape: (num_assets + 1,)"]
        B --> C["Range: [0.0, 1.0]"]
        C --> D["Must sum to 1.0"]
    end
    
    subgraph "Action Vector Components"
        E["action[0]"] --> F["Cash allocation (BTCBTC)"]
        G["action[1]"] --> H["Asset 1 allocation"]
        I["action[2]"] --> J["Asset 2 allocation"]
        K["action[...]"] --> L["Additional assets"]
    end
    
    subgraph "Action Processing"
        M["Raw action"] --> N["np.clip(action, 0.0, 1.0)"]
        N --> O["weights /= weights.sum()"]
        O --> P["Normalized portfolio weights"]
    end
```

Sources: [rl_portfolio_management/environments/portfolio.py:264-268](), [rl_portfolio_management/environments/portfolio.py:310-317]()

## Step Function Implementation

The `step()` method implements the core environment dynamics by coordinating data retrieval, portfolio simulation, and observation formatting.

**Step Function Flow**
```mermaid
graph TD
    subgraph "PortfolioEnv.step(action)"
        A["Input: action"] --> B["Validate & normalize action"]
        B --> C["self.src._step()"]
        C --> D["self.sim._step(weights, y1)"]
        D --> E["Format observation"]
        E --> F["Return obs, reward, done, info"]
    end
    
    subgraph "DataSrc._step() Output"
        C --> G["history: Market data window"]
        C --> H["y1: Price relative vector"] 
        C --> I["done1: Episode termination"]
    end
    
    subgraph "PortfolioSim._step() Output"
        D --> J["reward: Log return / steps"]
        D --> K["info: Performance metrics"]
        D --> L["done2: Portfolio bankrupt"]
    end
    
    subgraph "Observation Formatting"
        E --> M["Apply output_mode transformation"]
        E --> N["Combine history + weights"]
    end
```

Sources: [rl_portfolio_management/environments/portfolio.py:300-342]()

## Integration with Core Components

The `PortfolioEnv` delegates specialized functionality to two key components while maintaining the Gym interface.

**Component Integration Pattern**
```mermaid
graph LR
    subgraph "PortfolioEnv Coordination"
        A["PortfolioEnv"] --> B["Gym Interface"]
        A --> C["Component Management"]
    end
    
    subgraph "DataSrc Integration"
        C --> D["self.src = DataSrc(...)"]
        D --> E["self.src._step()"]
        D --> F["self.src.reset()"]
        D --> G["self.src.asset_names"]
        D --> H["self.src.features"]
    end
    
    subgraph "PortfolioSim Integration"
        C --> I["self.sim = PortfolioSim(...)"]
        I --> J["self.sim._step(weights, y1)"]
        I --> K["self.sim.reset()"]
        I --> L["self.sim.w0"]
        I --> M["self.sim.asset_names"]
    end
    
    subgraph "State Management"
        N["self.infos"] --> O["Episode performance history"]
        P["Market data"] --> Q["Price relatives y1"]
        Q --> R["Portfolio simulation input"]
    end
```

Sources: [rl_portfolio_management/environments/portfolio.py:252-261](), [rl_portfolio_management/environments/portfolio.py:344-350]()

## Rendering and Visualization

The `PortfolioEnv` provides built-in visualization capabilities through the `render()` method, supporting both text and notebook-based plotting.

### Render Modes

- **ansi mode**: Prints the latest step information using `pprint()`
- **notebook mode**: Generates live matplotlib plots showing portfolio performance, weights, and costs

Sources: [rl_portfolio_management/environments/portfolio.py:356-409]()

## Configuration and Environment Variants

The environment supports multiple configuration options to accommodate different research and training scenarios:

| Configuration | Purpose | Impact |
|---------------|---------|---------|
| `scale=True` | Price normalization | Divides prices by last close price per episode |
| `scale_extra_cols=True` | Feature scaling | Normalizes non-price columns using dataset statistics |
| `augment=0.00` | Data augmentation | Adds random noise to prevent overfitting |
| `random_reset=True` | Episode initialization | Random vs sequential episode starting points |
| `time_cost=0.00` | Holding costs | Additional cost for maintaining positions |

Sources: [rl_portfolio_management/environments/portfolio.py:229-231](), [rl_portfolio_management/environments/portfolio.py:242-251]()

## Testing and Validation

The environment includes comprehensive test coverage validating critical properties:

### Key Test Categories

- **Temporal consistency**: Ensures no future information leakage to the model
- **Action validation**: Verifies proper handling of invalid portfolio weights  
- **Cost calculations**: Validates transaction cost computations
- **Observation bounds**: Confirms observations stay within declared spaces
- **Episode termination**: Tests proper handling of bankruptcy and episode limits

Sources: [test/test_env.py:15-202]()

---

# Page: Data Processing (DataSrc)

# Data Processing (DataSrc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/0. load poliniex data 30m multindex.ipynb](data/0. load poliniex data 30m multindex.ipynb)
- [data/poloniex_30m.hf](data/poloniex_30m.hf)
- [data/poloniex_30m_vol.hf](data/poloniex_30m_vol.hf)
- [rl_portfolio_management/environments/portfolio.py](rl_portfolio_management/environments/portfolio.py)

</details>



This document covers the `DataSrc` component, which is responsible for loading, preprocessing, and serving financial time series data to the portfolio management environment. The `DataSrc` class acts as the data provider that supplies historical market data windows to each training episode, handling data scaling, augmentation, and temporal windowing.

For information about how this data is used by the portfolio simulation mechanics, see [Portfolio Simulation (PortfolioSim)](#3.3). For details on the overall environment integration, see [Portfolio Environment (PortfolioEnv)](#3.1).

## Purpose and Data Flow

The `DataSrc` component serves as the bridge between raw cryptocurrency market data and the reinforcement learning environment. It transforms historical OHLC (Open, High, Low, Close) price data into properly formatted observation windows that can be consumed by RL agents.

### High-Level Data Flow

```mermaid
graph TD
    A["Raw CSV Files"] --> B["Data Loading Notebook"]
    B --> C["poloniex_30m.hf"]
    C --> D["DataSrc.__init__()"]
    D --> E["Data Preprocessing"]
    E --> F["Episode Reset"]
    F --> G["Windowed Observations"]
    G --> H["PortfolioEnv"]
    
    E --> E1["NaN Handling"]
    E --> E2["Matrix Conversion"]
    E --> E3["Statistics Calculation"]
    
    F --> F1["Random/Sequential Indexing"]
    F --> F2["Data Augmentation"]
    
    G --> G1["Price Scaling"]
    G --> G2["Feature Normalization"]
    G --> G3["Price Relatives Calculation"]
```

Sources: [rl_portfolio_management/environments/portfolio.py:20-126](), [data/0. load poliniex data 30m multindex.ipynb:75-252]()

## Data Format and Sources

### Input Data Structure

The `DataSrc` expects a pandas DataFrame with a specific multi-index column structure:

```mermaid
graph TD
    A["DataFrame"] --> B["MultiIndex Columns"]
    B --> C["Level 0: Asset Names"]
    B --> D["Level 1: Price Features"]
    
    C --> C1["'LTCBTC'"]
    C --> C2["'DASHBTC'"]
    C --> C3["'XMRBTC'"]
    
    D --> D1["'close'"]
    D --> D2["'high'"]
    D --> D3["'low'"]
    D --> D4["'open'"]
    D --> D5["'volume'"]
    D --> D6["'quoteVolume'"]
    
    E["Index"] --> F["DatetimeIndex (30m intervals)"]
```

The data is sourced from Poloniex exchange and processed into 30-minute intervals. The current dataset includes three cryptocurrency pairs: LTCBTC, DASHBTC, and XMRBTC, each with OHLC price data plus volume information.

Sources: [rl_portfolio_management/environments/portfolio.py:27-29](), [data/0. load poliniex data 30m multindex.ipynb:185-210]()

### Data Storage

The preprocessed data is stored in HDF5 format as `poloniex_30m.hf`, which contains train/test splits and maintains the multi-index structure for efficient loading.

Sources: [data/poloniex_30m.hf:1-10](), [data/0. load poliniex data 30m multindex.ipynb:244-252]()

## DataSrc Class Architecture

### Initialization and Configuration

The `DataSrc` class accepts several key parameters that control data processing behavior:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `df` | DataFrame | Required | Multi-index DataFrame with historical data |
| `steps` | int | 252 | Total steps in episode |
| `scale` | bool | True | Scale price data by last opening price |
| `scale_extra_cols` | bool | True | Scale non-price columns using global statistics |
| `augment` | float | 0.00 | Fraction for data augmentation noise |
| `window_length` | int | 50 | Length of observation history window |
| `random_reset` | bool | True | Random vs sequential episode starting points |

Sources: [rl_portfolio_management/environments/portfolio.py:23-35]()

### Internal Data Processing Pipeline

```mermaid
graph TD
    A["Raw DataFrame"] --> B["NaN Handling"]
    B --> C["Matrix Conversion"]
    C --> D["Feature Separation"]
    D --> E["Statistics Calculation"]
    E --> F["Ready for Episodes"]
    
    B --> B1["Replace NaN with 0"]
    B --> B2["Forward Fill"]
    
    C --> C1["Reshape to (assets, time, features)"]
    C --> C2["Transpose dimensions"]
    
    D --> D1["Price Columns: [close, high, low, open]"]
    D --> D2["Non-price: [volume, quoteVolume]"]
    
    E --> E1["Global Mean/Std for Normalization"]
    
    subgraph "Episode Processing"
        F --> G["Random/Sequential Window Selection"]
        G --> H["Data Augmentation"]
        H --> I["Per-step Processing"]
    end
```

Sources: [rl_portfolio_management/environments/portfolio.py:44-70]()

## Episode Data Processing

### Window Selection and Augmentation

During episode initialization, `DataSrc.reset()` selects a data window and applies augmentation:

```mermaid
graph TD
    A["reset()"] --> B{"random_reset?"}
    B -->|Yes| C["Random Index Selection"]
    B -->|No| D["Sequential Index Selection"]
    
    C --> E["idx = random(window_length+1, data_length-steps-2)"]
    D --> F["idx += steps (with wraparound)"]
    
    E --> G["Extract Data Window"]
    F --> G
    
    G --> H["Apply Gaussian Noise Augmentation"]
    H --> I["data += normal(0, augment, shape)"]
    
    I --> J["Ready for Episode Steps"]
```

Sources: [rl_portfolio_management/environments/portfolio.py:104-126]()

### Per-Step Data Processing

The `_step()` method processes data for each environment step:

```mermaid
graph TD
    A["_step()"] --> B["Extract Window"]
    B --> C["Calculate Price Relatives (y1)"]
    C --> D["Scale Price Data"]
    D --> E["Normalize Non-Price Features"]
    E --> F["Return (history, y1, done)"]
    
    B --> B1["data_window = data[:, step:step+window_length]"]
    
    C --> C1["y1 = current_close / previous_close"]
    C --> C2["Add cash price = 1.0"]
    
    D --> D1["Divide by last_close_price"]
    D --> D2["Only for price columns"]
    
    E --> E1["Subtract global mean"]
    E --> E2["Divide by global std"]
    E --> E3["Clip to reasonable bounds"]
```

Sources: [rl_portfolio_management/environments/portfolio.py:72-102]()

## Key Processing Features

### Price Scaling

Price data is scaled relative to the last closing price in each window to normalize magnitude differences across assets and time periods. This implements equation 18 from the EIIE paper.

```python
# Scale price columns by last close price
last_close_price = data_window[:, -1, 0]
data_window[:, :, :nb_pc] /= last_close_price[:, np.newaxis, np.newaxis]
```

Sources: [rl_portfolio_management/environments/portfolio.py:84-86]()

### Feature Normalization

Non-price features (volume, quoteVolume) are normalized using global dataset statistics to maintain consistent scale across different market conditions.

Sources: [rl_portfolio_management/environments/portfolio.py:88-96]()

### Price Relatives Calculation

The price relatives vector `y1` represents the return factors for each asset, crucial for portfolio value calculations. Cash is assigned a return factor of 1.0.

```python
# Calculate price relatives (return factors)
y1 = data_window[:, -1, 0] / data_window[:, -2, 0]
y1 = np.concatenate([[1.0], y1])  # add cash price
```

Sources: [rl_portfolio_management/environments/portfolio.py:77-79]()

## Integration with PortfolioEnv

The `DataSrc` is instantiated by `PortfolioEnv` and provides the observation component of the environment state:

```mermaid
graph LR
    A["PortfolioEnv.__init__()"] --> B["DataSrc(df, **kwargs)"]
    B --> C["PortfolioEnv._step()"]
    C --> D["DataSrc._step()"]
    D --> E["history, y1, done"]
    E --> F["Observation Processing"]
    F --> G["Return to Agent"]
    
    subgraph "Data Flow"
        D --> D1["Windowed History Matrix"]
        D --> D2["Price Relatives Vector"]
        D --> D3["Episode Done Flag"]
    end
```

The history matrix shape depends on the environment's `output_mode`:
- `'EIIE'`: `(assets, window_length, features)`
- `'atari'`: `(window_length, window_length, features)` with padding
- `'mlp'`: `(assets * window_length * features,)` flattened

Sources: [rl_portfolio_management/environments/portfolio.py:252-254](), [rl_portfolio_management/environments/portfolio.py:319-340]()

---

# Page: Portfolio Simulation (PortfolioSim)

# Portfolio Simulation (PortfolioSim)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/environments/portfolio.py](rl_portfolio_management/environments/portfolio.py)
- [test/test_env.py](test/test_env.py)

</details>



## Purpose and Scope

This document covers the `PortfolioSim` component, which implements the core trading simulation mechanics for the reinforcement learning portfolio management system. `PortfolioSim` handles portfolio state transitions, transaction cost calculations, and reward computation based on the mathematical framework from Jiang et al. 2017.

For information about the broader environment system that wraps this simulation, see [Portfolio Environment (PortfolioEnv)](#3.1). For details about data processing and price history management, see [Data Processing (DataSrc)](#3.2).

## Overview

The `PortfolioSim` class serves as the core financial simulation engine that processes portfolio weight decisions and calculates resulting portfolio performance. It maintains portfolio state, computes transaction costs, and generates rewards for reinforcement learning agents.

### PortfolioSim Architecture

```mermaid
graph TD
    subgraph "PortfolioSim Core"
        A["PortfolioSim.__init__()"] --> B["Initial State"]
        B --> C["w0: Portfolio Weights"]
        B --> D["p0: Portfolio Value"]
        
        E["_step(w1, y1)"] --> F["Weight Evolution (eq7)"]
        F --> G["Cost Calculation (eq16)"]
        G --> H["Portfolio Value Update (eq11)"]
        H --> I["Reward Calculation (eq22)"]
        
        J["reset()"] --> B
    end
    
    subgraph "Input Parameters"
        K["w1: New Portfolio Weights"] --> E
        L["y1: Price Relative Vector"] --> E
    end
    
    subgraph "Output Metrics"
        I --> M["reward: Log Return Scaled"]
        I --> N["info: Performance Metrics"]
        I --> O["done: Episode Termination"]
    end
    
    style A fill:#f9f
    style E fill:#bbf
    style I fill:#bfb
```

Sources: [rl_portfolio_management/environments/portfolio.py:128-206]()

## Core Components and State Management

### Initialization Parameters

The `PortfolioSim` constructor accepts several key parameters that define the simulation environment:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `asset_names` | list | `[]` | Names of tradeable assets (excluding cash) |
| `steps` | int | `128` | Total steps in trading episode |
| `trading_cost` | float | `0.0025` | Transaction cost rate (0.25% max at Poloniex) |
| `time_cost` | float | `0.0` | Cost of holding positions over time |

### State Variables

The simulation maintains two primary state variables:

- **`w0`**: Current portfolio weights vector `[cash_weight, asset1_weight, asset2_weight, ...]`
- **`p0`**: Current portfolio value (initialized to 1.0)

Sources: [rl_portfolio_management/environments/portfolio.py:138-143](), [rl_portfolio_management/environments/portfolio.py:202-205]()

## Trading Mechanics and Mathematical Framework

### Portfolio Weight Evolution

The simulation implements the mathematical framework from Jiang et al. 2017, using numbered equations referenced in the code:

```mermaid
graph LR
    subgraph "Step t-1 State"
        A["w0: Previous Weights"]
        B["p0: Previous Portfolio Value"]
    end
    
    subgraph "Market Input"
        C["y1: Price Relatives"]
    end
    
    subgraph "Portfolio Evolution"
        D["dw1 = (y1 * w0) / dot(y1, w0)"] 
        E["Weight Evolution (eq7)"]
    end
    
    subgraph "Cost & Value Calculation"
        F["c1 = cost * sum(abs(dw1[1:] - w1[1:]))"]
        G["Transaction Cost (eq16)"]
        H["p1 = p0 * (1-c1) * dot(y1, w0)"]
        I["Portfolio Value (eq11)"]
    end
    
    subgraph "Step t State"
        J["w1: New Weights"]
        K["p1: New Portfolio Value"]
    end
    
    A --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    B --> H
    H --> I
    I --> K
    J --> K
```

Sources: [rl_portfolio_management/environments/portfolio.py:157-164]()

### Transaction Cost Model

The cost calculation excludes cash transactions to avoid double-counting, as specified in equation 16 of the referenced paper:

```python
c1 = self.cost * (np.abs(dw1[1:] - w1[1:])).sum()
```

This implementation:
- Compares evolved weights (`dw1`) with target weights (`w1`)
- Applies cost only to non-cash assets (`[1:]` indexing)
- Sums absolute differences to calculate total transaction cost

Sources: [rl_portfolio_management/environments/portfolio.py:159-162]()

## Reward Computation

### Return Calculations

The simulation computes multiple return metrics for comprehensive performance evaluation:

```mermaid
graph TD
    A["Portfolio Value Transition"] --> B["p1 = p0 * (1-c1) * dot(y1, w0) * (1-time_cost)"]
    B --> C["Rate of Return: rho1 = p1/p0 - 1"]
    B --> D["Log Return: r1 = log((p1+eps)/(p0+eps))"]
    D --> E["Scaled Reward: reward = r1/steps"]
    
    F["Episode Length Normalization"] --> E
    
    style E fill:#bfb
```

The reward calculation implements equation 22 from the paper, scaling the log return by episode length to normalize rewards across different episode durations.

Sources: [rl_portfolio_management/environments/portfolio.py:171-174]()

### Information Dictionary

Each step returns a comprehensive `info` dictionary containing:

| Metric | Key | Description |
|--------|-----|-------------|
| Immediate Reward | `reward` | Log return scaled by episode steps |
| Log Return | `log_return` | Natural logarithm of portfolio return |
| Portfolio Value | `portfolio_value` | Current portfolio value |
| Market Return | `market_return` | Average return across all assets |
| Rate of Return | `rate_of_return` | Simple percentage return |
| Weight Statistics | `weights_mean`, `weights_std` | Portfolio weight distribution |
| Transaction Cost | `cost` | Cost incurred this step |
| Individual Weights | `weight_BTCBTC`, `weight_{asset}` | Per-asset allocations |
| Individual Prices | `price_BTCBTC`, `price_{asset}` | Per-asset price relatives |

Sources: [rl_portfolio_management/environments/portfolio.py:184-198]()

## Integration with PortfolioEnv

### Data Flow Integration

```mermaid
sequenceDiagram
    participant E as "PortfolioEnv"
    participant S as "PortfolioSim"
    participant D as "DataSrc"
    
    E->>E: "Normalize action weights"
    E->>D: "src._step()"
    D-->>E: "history, y1, done1"
    E->>S: "sim._step(weights, y1)"
    S-->>E: "reward, info, done2"
    E->>E: "Combine observations and info"
    E-->>E: "Return obs, reward, done1|done2, info"
```

The `PortfolioSim` receives processed market data (`y1` price relatives) and portfolio weight decisions from `PortfolioEnv`, then returns simulation results that are combined with market observations.

Sources: [rl_portfolio_management/environments/portfolio.py:319-322]()

### Episode Termination

The simulation terminates episodes when:
- Portfolio value reaches zero: `done = bool(p1 == 0)`
- Combined with data source termination from `DataSrc`

Sources: [rl_portfolio_management/environments/portfolio.py:181]()

## Testing and Validation

### Cost Calculation Tests

The test suite validates transaction cost calculations with specific scenarios:

```mermaid
graph TD
    A["test_costs()"] --> B["100% Cash to Asset1"]
    B --> C["Expected Cost: 1 * trading_cost"]
    
    A --> D["100% Asset1 to Asset2"] 
    D --> E["Expected Cost: 2 * trading_cost"]
    
    F["Portfolio Value Tests"] --> G["test_portfolio_env_hold()"]
    G --> H["Holding Cash: Value ≈ 1.0"]
    
    I["Random Action Tests"] --> J["test_portfolio_env_random_agent()"]
    J --> K["20 Steps: Performance ≈ Market"]
```

These tests ensure:
- Accurate transaction cost calculations for different trading scenarios
- Portfolio value preservation when holding cash positions
- Reasonable performance bounds for random trading strategies

Sources: [test/test_env.py:188-201](), [test/test_env.py:98-111](), [test/test_env.py:73-95]()

### Edge Case Handling

The implementation includes several safeguards:
- Negative portfolio values are clipped to zero
- Small epsilon values prevent division by zero
- Action normalization ensures valid portfolio weights

Sources: [rl_portfolio_management/environments/portfolio.py:169](), [rl_portfolio_management/environments/portfolio.py:172]()

---

# Page: RL Agents and Training

# RL Agents and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outputs/baselines_PPO/2017-07-22/checkpoint](outputs/baselines_PPO/2017-07-22/checkpoint)
- [outputs/baselines_PPO/2017-07-22/saved.data-00000-of-00001](outputs/baselines_PPO/2017-07-22/saved.data-00000-of-00001)
- [outputs/baselines_PPO/2017-07-22/saved.index](outputs/baselines_PPO/2017-07-22/saved.index)
- [outputs/baselines_PPO/2017-07-22/saved.meta](outputs/baselines_PPO/2017-07-22/saved.meta)
- [pytorch-deeprl-DDPG-EIIE.ipynb](pytorch-deeprl-DDPG-EIIE.ipynb)
- [tensorforce-PPO-IEET.ipynb](tensorforce-PPO-IEET.ipynb)

</details>



This document covers the reinforcement learning agents implemented for cryptocurrency portfolio management and their training procedures. The system implements multiple RL algorithms including Proximal Policy Optimization (PPO), Deep Deterministic Policy Gradient (DDPG), and Vanilla Policy Gradient (VPG), with custom network architectures based on the EIIE (Ensemble of Identical Independent Evaluators) model from academic research.

For information about the portfolio environment that these agents interact with, see [Core Environment System](#3). For details about environment wrappers that adapt the environment for different frameworks, see [Environment Wrappers](#6).

## Agent Architecture Overview

The system implements three main RL algorithms, each designed to work with the portfolio management environment:

```mermaid
graph TB
    subgraph "RL Algorithms"
        PPO["PPO Agent<br/>(Tensorforce)"]
        DDPG["DDPG Agent<br/>(PyTorch)"]
        VPG["VPG Agent<br/>(Tensorforce)"]
    end
    
    subgraph "Network Architectures"
        EIIE["EIIE Network<br/>Custom CNN"]
        ActorCritic["Actor-Critic<br/>Separate Networks"]
        PolicyNet["Policy Network<br/>Standard Implementation"]
    end
    
    subgraph "Environment Interface"
        ENV["PortfolioEnv"]
        WRAP["Environment Wrappers<br/>SoftmaxActions, ConcatStates"]
    end
    
    PPO --> EIIE
    DDPG --> ActorCritic
    VPG --> PolicyNet
    
    PPO --> WRAP
    DDPG --> WRAP
    VPG --> WRAP
    
    WRAP --> ENV
```

Sources: [tensorforce-PPO-IEET.ipynb:1-50](), [pytorch-deeprl-DDPG-EIIE.ipynb:1-50]()

## PPO Implementation with EIIE Network

The primary implementation uses Proximal Policy Optimization with a custom EIIE network architecture implemented in Tensorforce. The EIIE layer replicates the convolutional architecture from the research paper "A Deep Reinforcement Learning Framework for the Financial Portfolio Management Problem".

### Custom EIIE Layer Implementation

```mermaid
graph LR
    INPUT["Input State<br/>(3,51,4)"] --> SPLIT["Split Weights<br/>w0 = x[:,:,:1,:1]"]
    INPUT --> CONV1["Conv2D Layer 1<br/>window=(1,3), size=3"]
    CONV1 --> RELU1["ReLU Activation"]
    RELU1 --> CONV2["Conv2D Layer 2<br/>window=(1,47), size=20"]
    CONV2 --> RELU2["ReLU Activation"]
    RELU2 --> CONCAT["Concatenate<br/>with w0"]
    SPLIT --> CONCAT
    CONCAT --> CONV3["Conv2D Layer 3<br/>window=(1,1), size=1"]
    CONV3 --> CASH["Add Cash Bias"]
    CASH --> OUTPUT["Portfolio Weights<br/>(batch_size, 4)"]
```

The EIIE layer is implemented as a custom Tensorforce layer with three convolutional operations:

**Sources:** [tensorforce-PPO-IEET.ipynb:390-520]()

### PPO Agent Configuration

The PPO agent uses specific hyperparameters optimized for the portfolio management task:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `batch_size` | 4096 | Large batch for stable training |
| `learning_rate` | 1e-4 | Conservative learning rate |
| `optimization_steps` | 10 | PPO update iterations |
| `likelihood_ratio_clipping` | 0.2 | Standard PPO clipping |
| `discount` | 0.0 | No future discounting for portfolio |
| `gae_lambda` | 0.97 | Generalized Advantage Estimation |

**Sources:** [tensorforce-PPO-IEET.ipynb:639-680]()

### Environment Wrappers for Tensorforce

The PPO implementation requires specific environment adaptations:

```mermaid
graph LR
    PORT["PortfolioEnv"] --> CONCAT["ConcatStates<br/>Combine observation spaces"]
    CONCAT --> SOFT["SoftmaxActions<br/>Normalize portfolio weights"]
    SOFT --> TFWRAP["TFOpenAIGymCust<br/>Tensorforce compatibility"]
```

**Sources:** [tensorforce-PPO-IEET.ipynb:188-250]()

## DDPG Implementation

The DDPG implementation uses PyTorch with the DeepRL framework, featuring separate actor and critic networks both implementing the EIIE architecture.

### Actor-Critic Architecture

```mermaid
graph TB
    subgraph "Actor Network"
        ACTOR_IN["State Input<br/>(4,51,3)"] --> ACTOR_CONV1["Conv2d(features, 2, (3,1))"]
        ACTOR_CONV1 --> ACTOR_CONV2["Conv2d(2, 30, (stride_time,1))"]
        ACTOR_CONV2 --> ACTOR_CONCAT["Concatenate w0"]
        ACTOR_CONCAT --> ACTOR_CONV3["Conv2d(31, 1, (1,1))"]
        ACTOR_CONV3 --> ACTOR_CASH["Add Cash Bias"]
        ACTOR_CASH --> ACTOR_OUT["Portfolio Actions"]
    end
    
    subgraph "Critic Network"  
        CRITIC_STATE["State Input"] --> CRITIC_CONV1["Conv2d Feature Extraction"]
        CRITIC_ACTION["Action Input"] --> CRITIC_CONV1
        CRITIC_CONV1 --> CRITIC_CONV2["Conv2d Processing"]
        CRITIC_CONV2 --> CRITIC_LINEAR["Linear(h1+2*actions, 1)"]
        CRITIC_LINEAR --> CRITIC_OUT["Q-Value"]
    end
```

### DDPG Training Loop

The DDPG agent implements experience replay and target networks:

**Sources:** [pytorch-deeprl-DDPG-EIIE.ipynb:456-570](), [pytorch-deeprl-DDPG-EIIE.ipynb:648-759]()

### Model Architecture Details

The PyTorch implementation defines the network architectures with specific layer configurations:

```python
# Actor Network Architecture
stride_time = state_dim[1] - 1 - 2  # 48 for 51-timestep input
conv1 = nn.Conv2d(features, 2, (3, 1))
conv2 = nn.Conv2d(2, 30, (stride_time, 1), stride=(stride_time, 1))
conv3 = nn.Conv2d(31, 1, (1, 1))  # 31 = 30 + 1 for concatenated weights

# Critic Network Architecture  
conv1 = nn.Conv2d(features, 2, (3, 1))
conv2 = nn.Conv2d(2, 20, (stride_time, 1), stride=(stride_time, 1))
linear = nn.Linear((20+2)*actions, 1)  # Include action inputs
```

**Sources:** [pytorch-deeprl-DDPG-EIIE.ipynb:648-759]()

## VPG Implementation

The Vanilla Policy Gradient implementation provides a baseline comparison and is built using Tensorforce's standard policy gradient algorithms.

### Saved Models

The system maintains saved VPG models with their training artifacts:

```mermaid
graph LR
    TRAIN["Training Process"] --> SAVE["Model Checkpoints"]
    SAVE --> META["saved.meta<br/>Graph Structure"]
    SAVE --> INDEX["saved.index<br/>Variable Index"]  
    SAVE --> DATA["saved.data<br/>Weight Values"]
    SAVE --> CHECKPOINT["checkpoint<br/>Latest Model Path"]
```

**Sources:** [outputs/baselines_PPO/2017-07-22/saved.meta:1-10](), [outputs/baselines_PPO/2017-07-22/checkpoint:1-3]()

## Training Infrastructure

### Tensorboard Integration

Both PPO and DDPG implementations include comprehensive logging for training visualization:

| Metric Category | Logged Values |
|-----------------|---------------|
| **Performance** | `reward`, `portfolio_value`, `sharpe_ratio` |
| **Training** | `critic_loss`, `actor_loss`, `gradient_norms` |
| **Environment** | `memory_size`, `exploration_rate` |
| **Portfolio** | Individual asset weights, trading costs |

**Sources:** [tensorforce-PPO-IEET.ipynb:627-638](), [pytorch-deeprl-DDPG-EIIE.ipynb:508-566]()

### Training Configuration

The training process uses specific configurations for each algorithm:

```mermaid
graph TB
    subgraph "PPO Training"
        PPO_CONFIG["batch_size: 4096<br/>steps: 300k<br/>exploration: epsilon_anneal"]
        PPO_SAVE["Save every 2M steps<br/>Tensorboard logging"]
    end
    
    subgraph "DDPG Training"
        DDPG_CONFIG["memory_size: 600<br/>batch_size: 64<br/>noise: OrnsteinUhlenbeck"]
        DDPG_SAVE["Save every 40 episodes<br/>Test every 10 episodes"]
    end
    
    subgraph "Common Elements"
        ENV_SETUP["Environment Wrappers<br/>Data Scaling<br/>State Normalization"]
        METRICS["Performance Tracking<br/>Financial Metrics<br/>Live Visualization"]
    end
    
    PPO_CONFIG --> ENV_SETUP
    DDPG_CONFIG --> ENV_SETUP
    ENV_SETUP --> METRICS
```

**Sources:** [tensorforce-PPO-IEET.ipynb:608-680](), [pytorch-deeprl-DDPG-EIIE.ipynb:814-850]()

## Network Architecture Implementation

### EIIE Network Components

The EIIE architecture implements the following computational flow:

1. **Input Processing**: Separates portfolio weights from price history
2. **Feature Extraction**: Three convolutional layers with increasing receptive fields  
3. **Portfolio Integration**: Concatenates extracted features with previous weights
4. **Output Generation**: Produces normalized portfolio weights

### Regularization and Training Stability

Both implementations include regularization techniques:

- **L1/L2 Regularization**: Applied to convolutional layers
- **Gradient Clipping**: Prevents exploding gradients
- **Reward Scaling**: Normalizes small portfolio returns for stable training
- **Experience Replay**: (DDPG only) Breaks correlation in training samples

**Sources:** [tensorforce-PPO-IEET.ipynb:516-518](), [pytorch-deeprl-DDPG-EIIE.ipynb:471-473]()

## Model Persistence and Evaluation

### Checkpoint Management

The system implements comprehensive model saving and loading:

```mermaid
graph LR
    TRAINING["Training Process"] --> AUTO_SAVE["Automatic Checkpoints<br/>Every N steps/episodes"]
    AUTO_SAVE --> MODEL_FILES["Model Files<br/>.ckpt, .meta, .index"]
    MODEL_FILES --> EVAL["Evaluation Pipeline<br/>Test Environment"]
    EVAL --> METRICS_OUT["Performance Metrics<br/>Sharpe, MDD, Returns"]
```

### Performance Tracking

Training progress is monitored through multiple metrics:

- **Financial Performance**: Sharpe ratio, Maximum Drawdown, total returns
- **Training Stability**: Loss convergence, gradient norms, exploration rates
- **Portfolio Behavior**: Asset allocation patterns, turnover rates

**Sources:** [tensorforce-PPO-IEET.ipynb:715-717](), [pytorch-deeprl-DDPG-EIIE.ipynb:355-394]()

---

# Page: PPO Implementation with EIIE Network

# PPO Implementation with EIIE Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outputs/baselines_PPO/2017-07-22/checkpoint](outputs/baselines_PPO/2017-07-22/checkpoint)
- [outputs/baselines_PPO/2017-07-22/saved.data-00000-of-00001](outputs/baselines_PPO/2017-07-22/saved.data-00000-of-00001)
- [outputs/baselines_PPO/2017-07-22/saved.index](outputs/baselines_PPO/2017-07-22/saved.index)
- [outputs/baselines_PPO/2017-07-22/saved.meta](outputs/baselines_PPO/2017-07-22/saved.meta)
- [pytorch-deeprl-DDPG-EIIE.ipynb](pytorch-deeprl-DDPG-EIIE.ipynb)
- [tensorforce-PPO-IEET.ipynb](tensorforce-PPO-IEET.ipynb)

</details>



This document covers the Proximal Policy Optimization (PPO) agent implementation using the EIIE (Ensemble of Identical Independent Evaluators) network architecture for cryptocurrency portfolio management. The implementation leverages TensorForce framework to create a custom deep reinforcement learning solution.

For information about the VPG implementation, see [VPG Implementation](#4.2). For details about the core environment system, see [Core Environment System](#3).

## Architecture Overview

The PPO implementation integrates several key components to create an end-to-end reinforcement learning system for portfolio management:

### PPO-EIIE System Architecture

```mermaid
graph TD
    subgraph "Data Pipeline"
        A["`poloniex_30m.hf`"] --> B["`PortfolioEnv`"]
    end
    
    subgraph "Environment Wrappers"
        B --> C["`ConcatStates`"]
        C --> D["`SoftmaxActions`"]
    end
    
    subgraph "TensorForce Integration"
        D --> E["`TFOpenAIGymCust`"]
    end
    
    subgraph "PPO Agent"
        F["`PPOAgent`"]
        G["`EIIE Layer`"]
        H["`EIIEBaseline`"]
        
        F --> G
        F --> H
    end
    
    subgraph "Training Loop"
        I["`Runner`"]
        J["`EpisodeFinishedTQDM`"]
    end
    
    E --> F
    F --> I
    I --> J
    
    style F fill:#e8f5e8
    style G fill:#ffebee
    style H fill:#fff3e0
```

**Sources:** [tensorforce-PPO-IEET.ipynb:1-250]()

## EIIE Network Implementation

The core innovation of this implementation is the custom EIIE layer that processes cryptocurrency market data through convolutional operations designed specifically for financial time series.

### EIIE Layer Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        A["`x0 (3,51,4)`"] --> B["`w0 = x0[:,:,:1,:1]`"]
        A --> C["`x = x0[:,:,1:,:]`"]
    end
    
    subgraph "Convolution Layers"
        C --> D["`conv1 (3x1 kernel)`"]
        D --> E["`relu activation`"]
        E --> F["`conv2 (47x1 kernel)`"]
        F --> G["`relu activation`"]
    end
    
    subgraph "Feature Concatenation"
        G --> H["`concat with w0`"]
        B --> H
        H --> I["`conv3 (1x1 kernel)`"]
    end
    
    subgraph "Output Processing"
        I --> J["`cash_bias concat`"]
        J --> K["`final output (4,)`"]
    end
    
    style D fill:#e3f2fd
    style F fill:#e3f2fd
    style I fill:#e3f2fd
```

The EIIE layer implementation uses three convolutional layers with specific architectural choices:

| Layer | Kernel Size | Stride | Purpose |
|-------|-------------|--------|---------|
| `conv1` | (1,3) | (1,1) | Feature extraction across price dimensions |
| `conv2` | (1,47) | (1,47) | Temporal aggregation |
| `conv3` | (1,1) | (1,1) | Final policy logits generation |

**Sources:** [tensorforce-PPO-IEET.ipynb:390-521]()

### EIIE Layer Code Structure

The `EIIE` class extends TensorForce's `Layer` base class and implements the forward pass through three main operations:

```mermaid
graph TB
    subgraph "EIIE Class Methods"
        A["`__init__`"] --> B["`tf_apply`"]
        A --> C["`tf_regularization_loss`"]
        A --> D["`get_variables`"]
    end
    
    subgraph "Internal Components"
        E["`conv1: Conv2d`"]
        F["`conv2: Conv2d`"] 
        G["`conv3: Conv2d`"]
        H["`nonlinearity: Nonlinearity`"]
        I["`nonlinearity2: Nonlinearity`"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
```

The layer processes portfolio weights from the previous timestep (`w0`) separately from price history (`x`), concatenating them before the final convolution to incorporate portfolio memory.

**Sources:** [tensorforce-PPO-IEET.ipynb:391-520]()

## PPO Agent Configuration

The PPO agent configuration integrates the custom EIIE network with TensorForce's policy optimization framework:

### Agent Configuration Parameters

```mermaid
graph TD
    subgraph "Network Configuration"
        A["`network_spec`"] --> B["`EIIE layer`"]
        A --> C["`flatten layer`"]
    end
    
    subgraph "Training Parameters"
        D["`batch_size: 4096`"]
        E["`optimization_steps: 10`"]
        F["`learning_rate: 1e-4`"]
        G["`likelihood_ratio_clipping: 0.2`"]
    end
    
    subgraph "Baseline Configuration"
        H["`baseline_mode: states`"]
        I["`EIIEBaseline`"]
        J["`baseline_optimizer: adam 3e-4`"]
    end
    
    subgraph "Exploration"
        K["`epsilon_anneal`"]
        L["`initial_epsilon: 1.0`"]
        M["`final_epsilon: 0.005`"]
    end
    
    style B fill:#ffebee
    style I fill:#fff3e0
```

The agent uses several key hyperparameters optimized for financial portfolio management:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `batch_size` | 4096 | Large batch for stable policy updates |
| `discount` | 0.0 | No temporal discounting for portfolio returns |
| `gae_lambda` | 0.97 | Generalized Advantage Estimation parameter |
| `entropy_regularization` | 0.00 | No entropy bonus |

**Sources:** [tensorforce-PPO-IEET.ipynb:607-680]()

## Environment Setup and Wrappers

The environment setup involves multiple wrapper layers that transform the base `PortfolioEnv` for compatibility with TensorForce:

### Environment Wrapper Chain

```mermaid
graph LR
    A["`PortfolioEnv`"] --> B["`ConcatStates`"]
    B --> C["`SoftmaxActions`"] 
    C --> D["`TFOpenAIGymCust`"]
    
    subgraph "Configuration"
        E["`steps: 40`"]
        F["`window_length: 50`"]
        G["`output_mode: EIIE`"]
        H["`trading_cost: 0.0025`"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    style B fill:#f3e5f5
    style C fill:#f3e5f5
    style D fill:#e1f5fe
```

The wrapper transformations serve specific purposes:

- **`ConcatStates`**: Combines portfolio history and current weights into single observation
- **`SoftmaxActions`**: Ensures portfolio weights sum to 1.0 through softmax normalization  
- **`TFOpenAIGymCust`**: Custom adapter for TensorForce framework compatibility

**Sources:** [tensorforce-PPO-IEET.ipynb:178-252]()

## Custom Baseline Implementation

The PPO implementation includes a custom value function baseline that mirrors the EIIE architecture:

### EIIEBaseline Architecture

```mermaid
graph TD
    subgraph "EIIEBaseline Class"
        A["`EIIEBaseline`"] --> B["`NetworkBaseline`"]
    end
    
    subgraph "Configuration"
        C["`layers_spec: network_spec`"]
        D["`scope: eiie-baseline`"]
        E["`update mechanism`"]
    end
    
    A --> C
    A --> D
    A --> E
    
    subgraph "Integration"
        F["`baseline_optimizer: adam`"]
        G["`baseline_mode: states`"]
    end
    
    style A fill:#fff3e0
    style B fill:#e3f2fd
```

The baseline uses the same EIIE layer specification as the policy network, ensuring consistent feature processing for value estimation.

**Sources:** [tensorforce-PPO-IEET.ipynb:534-555]()

## Training Process and Callbacks

The training process integrates custom callbacks for monitoring portfolio performance metrics:

### Training Loop Components

```mermaid
graph LR
    subgraph "Training Infrastructure"
        A["`Runner`"] --> B["`agent`"]
        A --> C["`environment`"]
    end
    
    subgraph "Monitoring"
        D["`EpisodeFinishedTQDM`"]
        E["`TensorBoard logging`"]
        F["`portfolio metrics`"]
    end
    
    subgraph "Checkpointing"
        G["`saver_spec`"]
        H["`model.ckpt files`"]
    end
    
    A --> D
    A --> E
    D --> F
    G --> H
    
    style D fill:#e8f5e8
    style E fill:#fff3e0
```

The training configuration includes:

- **Checkpoint saving**: Every 2M steps to `save_path` directory
- **TensorBoard logging**: Portfolio metrics, losses, and gradients
- **Custom callbacks**: Financial performance metrics via `EpisodeFinishedTQDM`

**Sources:** [tensorforce-PPO-IEET.ipynb:708-743]()

## Key Implementation Details

### Network Registration

The custom EIIE layer is registered with TensorForce's layer registry:

```python
layers['EIIE'] = EIIE
baselines['EIIE'] = EIIEBaseline
```

This enables declarative network specification through `network_spec` configuration.

### Cash Bias Handling

The EIIE layer includes cash bias logic to handle the risk-free asset:

- Portfolio weights extracted from first timestep: `w0 = x0[:,:,:1,:1]`
- Cash bias initialized to zero: `cash_bias_int = 0`
- Final output includes cash position: `tf.concat([cash_bias, x], 1)`

### Regularization

Both L1 and L2 regularization are applied with weight `1e-8` to prevent overfitting on the limited cryptocurrency dataset.

**Sources:** [tensorforce-PPO-IEET.ipynb:511-520](), [tensorforce-PPO-IEET.ipynb:462-467](), [tensorforce-PPO-IEET.ipynb:516-518]()

---

# Page: VPG Implementation

# VPG Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/price_performance.png](docs/img/price_performance.png)
- [docs/img/weights.png](docs/img/weights.png)
- [outputs/tensorforce-VPG/checkpoint](outputs/tensorforce-VPG/checkpoint)
- [outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.data-00000-of-00001](outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.data-00000-of-00001)
- [outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.index](outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.index)
- [outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.meta](outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.meta)
- [readme.md](readme.md)

</details>



This page documents the Vanilla Policy Gradient (VPG) agent implementation used for cryptocurrency portfolio management. The VPG implementation serves as a baseline reinforcement learning algorithm for comparison with the primary PPO+EIIE approach.

For information about the PPO implementation with EIIE network architecture, see [PPO Implementation with EIIE Network](#4.1). For details about the environment that VPG operates on, see [Portfolio Environment (PortfolioEnv)](#3.1).

## Algorithm Overview

The VPG implementation uses the Tensorforce framework to provide a vanilla policy gradient algorithm with generalized advantage estimation. This serves as a simpler baseline compared to the more sophisticated PPO implementation with custom EIIE network architecture.

```mermaid
graph TD
    A[PortfolioEnv] --> B[VPG_Agent]
    B --> C[Tensorforce_Framework]
    C --> D[Policy_Network]
    C --> E[Value_Function] 
    D --> F[Action_Probabilities]
    E --> G[State_Value_Estimates]
    F --> H[Portfolio_Weights]
    G --> I[Advantage_Estimation]
    I --> J[Policy_Gradient_Updates]
    
    subgraph "VPG Components"
        D
        E
        I
        J
    end
```

**VPG System Integration**
Sources: [readme.md:154-155]()

## Tensorforce Integration

The VPG agent integrates with the portfolio environment through the Tensorforce framework, which provides the policy gradient implementation and training infrastructure.

```mermaid
graph LR
    A["CryptoPortfolioEIIE-v0"] --> B["TensorforceAgent"]
    B --> C["VPG_Algorithm"]
    C --> D["PolicyNetwork"]
    C --> E["ValueFunction"]
    
    F["tensorforce-VPG.ipynb"] --> B
    G["VPG_Config"] --> C
    
    D --> H["conv2d_layers"]
    D --> I["linear_layers"] 
    E --> J["conv2d_value"]
    E --> K["dense_value"]
    
    subgraph "Saved_Artifacts"
        L["tensorforce-VPG_20170717_04-42-55.model"]
        M["checkpoint"]
        N["model.meta"]
        O["model.data"]
        P["model.index"]
    end
    
    C --> L
```

**VPG Implementation Architecture with Tensorforce**
Sources: [readme.md:42-43](), [outputs/tensorforce-VPG/checkpoint:1-2]()

## Model Architecture

The VPG implementation uses a neural network architecture with both convolutional and dense layers to process the portfolio environment's observation space.

| Component | Description | Purpose |
|-----------|-------------|---------|
| `conv2d` layers | Convolutional layers for processing price history | Feature extraction from temporal data |
| `linear` layers | Dense layers for policy output | Action probability distribution |
| `value_function/conv2d` | Value network convolutions | State value estimation |
| `value_function/dense` | Value network dense layers | Value function approximation |

The network processes observations with shape `(5, 50, 3)` corresponding to 5 assets, 50 timesteps, and 3 features (price data).

Sources: [outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.meta:383-390]()

## Saved Model Artifacts

The VPG training produces several model checkpoint files that can be used for inference or continued training.

```mermaid
graph TD
    A["checkpoint"] --> B["tensorforce-VPG_20170717_04-42-55.model"]
    B --> C["model.data-00000-of-00001"]
    B --> D["model.index"] 
    B --> E["model.meta"]
    
    C --> F["Model_Parameters<br/>Weights & Biases"]
    D --> G["Variable_Index<br/>Parameter Locations"]
    E --> H["Graph_Definition<br/>Network Architecture"]
    
    subgraph "TensorFlow_Checkpoint_Format"
        C
        D  
        E
    end
```

**VPG Model Checkpoint Structure**
Sources: [outputs/tensorforce-VPG/checkpoint:1-2](), [outputs/tensorforce-VPG/]()

### Checkpoint Files

- **`checkpoint`**: Points to the latest model checkpoint file
- **`tensorforce-VPG_20170717_04-42-55.model.data-00000-of-00001`**: Contains the actual model parameters (weights and biases)
- **`tensorforce-VPG_20170717_04-42-55.model.index`**: Variable index mapping parameter names to file locations
- **`tensorforce-VPG_20170717_04-42-55.model.meta`**: TensorFlow graph definition and network architecture

The timestamp `20170717_04-42-55` indicates this model was saved on July 17, 2017 at 04:42:55.

Sources: [outputs/tensorforce-VPG/checkpoint:1-2](), [outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.index:1-10]()

## Training Results

The VPG implementation achieved the following performance metrics:

| Dataset | Portfolio Growth | Duration | Performance |
|---------|------------------|----------|-------------|
| Training | 190% | 50 days | Strong overfitting to training data |
| Testing | 100% | 50 days | Moderate generalization |

```mermaid
graph LR
    A["Training_Period"] --> B["190%_Growth"]
    C["Testing_Period"] --> D["100%_Growth"]
    
    B --> E["Overfitting_Observed"]
    D --> F["Limited_Generalization"]
    
    E --> G["Performance_Decay"]
    F --> G
    G --> H["Model_Usefulness_Degrades<br/>Over_Time"]
```

**VPG Performance Characteristics**
Sources: [readme.md:26-32]()

The results indicate that while the VPG model can learn profitable trading strategies on the training data, it suffers from overfitting and limited generalization to new market conditions. The performance decay suggests the model's learned strategies become less effective as market conditions diverge from the training period.

## Network Parameters

The saved model contains several key parameter groups:

- **Policy Network**: `distribution/linear_*` parameters for action probability outputs
- **Value Function**: `value_function/conv2d_*` and `value_function/dense_*` parameters
- **Optimizer State**: `Adam` and `Adam_1` parameters for training state persistence

Sources: [outputs/tensorforce-VPG/tensorforce-VPG_20170717_04-42-55.model.index:1-10]()

## Usage Context

The VPG implementation serves as a baseline for comparison with the primary PPO+EIIE approach. While it demonstrates the feasibility of using policy gradient methods for portfolio management, the results highlight the challenges of generalization in financial markets and the need for more sophisticated architectures like the EIIE network.

The model artifacts can be loaded for inference or used as initialization for continued training with different hyperparameters or market data.

Sources: [readme.md:154-155](), [readme.md:26-32]()

---

# Page: Utilities and Financial Metrics

# Utilities and Financial Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/util.py](rl_portfolio_management/util.py)
- [test/test_callbacks.py](test/test_callbacks.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This document covers the utility functions and financial performance metrics used throughout the rl-portfolio-management system. These utilities provide essential mathematical operations for portfolio evaluation, performance measurement, and data normalization. The module includes standard financial metrics such as Sharpe ratio and Maximum Drawdown, as well as mathematical utilities like softmax normalization that support the reinforcement learning pipeline.

For information about data preprocessing utilities, see [Data Pipeline](#8). For details about the core portfolio simulation and reward calculations, see [Portfolio Simulation (PortfolioSim)](#3.3).

## Core Financial Metrics

The system implements two fundamental financial performance metrics that are commonly used in portfolio management and algorithmic trading evaluation.

### Sharpe Ratio Calculation

The `sharpe` function calculates the risk-adjusted return metric, providing a standardized way to evaluate portfolio performance relative to volatility. The implementation follows the naive Sharpe ratio formula (equation 28 from the referenced research) with configurable frequency scaling and risk-free rate.

```python
def sharpe(returns, freq=30, rfr=0.0):
    """Given a set of returns, calculates naive (rfr=0) sharpe (eq 28) """
    return (np.sqrt(freq) * np.mean(returns - rfr)) / (np.std(returns - rfr) + eps)
```

The function accepts returns data, a frequency parameter for annualization (defaulting to 30 for 30-minute intervals), and an optional risk-free rate. The `eps` constant from the config module prevents division by zero in edge cases.

**Sources:** [rl_portfolio_management/util.py:4-6]()

### Maximum Drawdown (MDD)

The `MDD` function calculates the maximum observed loss from a peak to a trough during a specific period, providing insight into the worst-case scenario for portfolio performance. This metric is crucial for understanding downside risk.

```python
def MDD(X):
    """By nicktids, see issue 15."""
    mdd = 0
    peak = X[0]
    for x in X:
        if x > peak: 
            peak = x
        dd = (peak - x) / peak
        if dd > mdd:
            mdd = dd
    return mdd
```

The algorithm tracks the running maximum (peak) and calculates the relative drawdown at each point, maintaining the maximum drawdown encountered throughout the series.

**Sources:** [rl_portfolio_management/util.py:9-19]()

## Mathematical Utilities

### Softmax Normalization

The `softmax` function implements probability distribution normalization, essential for converting raw neural network outputs into valid portfolio weight allocations. This function includes numerical stability measures and temperature scaling.

```python
def softmax(w, t=1.0):
    """softmax implemented in numpy."""
    log_eps = np.log(eps)
    w = np.clip(w, log_eps, -log_eps)  # avoid inf/nan
    e = np.exp(np.array(w) / t)
    dist = e / np.sum(e)
    return dist
```

The implementation includes clipping to prevent numerical overflow and uses a temperature parameter `t` for controlling the sharpness of the distribution. When `t=1.0`, it produces the standard softmax; lower values create sharper distributions.

**Sources:** [rl_portfolio_management/util.py:22-28]()

## System Integration Flow

**Utility Functions in Portfolio Management Pipeline**

```mermaid
graph TD
    subgraph "RL Training Loop"
        A[Agent] --> B["Portfolio Actions"]
        B --> C["PortfolioSim"]
        C --> D["Portfolio Returns"]
    end
    
    subgraph "Action Processing"
        B --> E["softmax()"]
        E --> F["Normalized Weights"]
        F --> C
    end
    
    subgraph "Performance Evaluation"
        D --> G["sharpe()"]
        D --> H["MDD()"]
        G --> I["Risk-Adjusted Performance"]
        H --> J["Downside Risk Metrics"]
    end
    
    subgraph "Outputs"
        I --> K["Training Metrics"]
        J --> K
        K --> L["Model Evaluation"]
        K --> M["Performance Visualization"]
    end
```

**Sources:** [rl_portfolio_management/util.py:1-29]()

## Function Specifications and Testing

The utility functions are comprehensively tested to ensure mathematical correctness and numerical stability across various input conditions.

| Function | Purpose | Key Parameters | Return Type | Test Coverage |
|----------|---------|----------------|-------------|---------------|
| `sharpe` | Risk-adjusted return | `returns`, `freq=30`, `rfr=0.0` | float | Normal distribution validation |
| `MDD` | Maximum drawdown | `X` (array-like) | float | Edge cases and monotonic sequences |
| `softmax` | Probability normalization | `w`, `t=1.0` | numpy.ndarray | Sum validation and ordering |

### Sharpe Ratio Testing

The Sharpe ratio implementation is validated using statistical properties of normal distributions:

```python
def test_sharpe():
    x = np.random.normal(loc=1, scale=1, size=1000000)
    np.testing.assert_almost_equal(sharpe(x, freq=1), 1, decimal=2)
    
    x = np.random.normal(loc=1/np.sqrt(30), scale=1, size=1000000)
    np.testing.assert_almost_equal(sharpe(x, freq=30), 1, decimal=2)
```

**Sources:** [test/test_utils.py:27-34]()

### Maximum Drawdown Testing

The MDD function is tested with carefully constructed sequences to verify correct peak tracking and drawdown calculation:

```python
def test_maxdrawdown():
    assert MDD(np.array([0, 0, 0, 0, 1, 2, 3])) == 0  # No drawdown
    assert MDD(np.array([0, 0, 0, 0, 1, 2, 1])) == -1  # 50% drawdown
    assert MDD(np.array([0, 0, 0, 3, 1, 2, 1])) == -2  # 67% drawdown
```

**Sources:** [test/test_utils.py:20-24]()

### Softmax Testing

The softmax function validation ensures proper probability distribution properties:

```python
def test_softmax():
    x = np.random.random((20, 20))
    y = softmax(x)
    np.testing.assert_almost_equal(y.sum(), 1)  # Sums to 1
    assert (y > 0).all() and (y < 1).all()     # Valid probabilities
```

**Sources:** [test/test_utils.py:8-17]()

## Usage Patterns in the Codebase

**Integration Points for Utility Functions**

```mermaid
graph LR
    subgraph "RL Agents"
        A["PPO Agent"] --> B["Action Output"]
        C["VPG Agent"] --> B
    end
    
    subgraph "Action Processing"
        B --> D["softmax()"]
        D --> E["Portfolio Weights"]
    end
    
    subgraph "Environment"
        E --> F["PortfolioEnv"]
        F --> G["PortfolioSim"]
        G --> H["Episode Returns"]
    end
    
    subgraph "Evaluation"
        H --> I["sharpe()"]
        H --> J["MDD()"]
        I --> K["Performance Metrics"]
        J --> K
    end
    
    subgraph "Callbacks & Visualization"
        K --> L["LivePlotNotebook"]
        K --> M["Training Logs"]
    end
```

**Sources:** [rl_portfolio_management/util.py:1-29](), [test/test_utils.py:1-60]()

## Configuration and Constants

The utility functions rely on the `eps` constant from the configuration module to handle numerical edge cases:

- **Purpose**: Prevents division by zero and numerical instability
- **Usage**: Added to standard deviation in Sharpe ratio calculation and used for clipping in softmax
- **Import**: `from .config import eps`

This epsilon value ensures robust behavior when dealing with zero-variance returns or extreme weight values that could cause numerical overflow in the softmax function.

**Sources:** [rl_portfolio_management/util.py:2]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/wrappers/__init__.py](rl_portfolio_management/wrappers/__init__.py)
- [rl_portfolio_management/wrappers/concat_states.py](rl_portfolio_management/wrappers/concat_states.py)
- [rl_portfolio_management/wrappers/softmax_actions.py](rl_portfolio_management/wrappers/softmax_actions.py)
- [rl_portfolio_management/wrappers/transpose_history.py](rl_portfolio_management/wrappers/transpose_history.py)
- [test/test_wrappers.py](test/test_wrappers.py)

</details>



Environment wrappers modify the Portfolio Environment's observation and action spaces to support different model architectures and training requirements. These wrappers implement the OpenAI Gym wrapper interface and can be chained together to transform the base environment.

For information about the core Portfolio Environment that these wrappers modify, see [Core Environment System](#3). For details about specific RL agents that use these wrappers, see [RL Agents and Training](#4).

## Overview

The wrapper system transforms the base `PortfolioEnv` observations and actions through a series of composable modifications. The base environment provides observations as a dictionary containing `history` (market data) and `weights` (current portfolio allocation), while actions represent target portfolio weights that must sum to 1.

### Wrapper Architecture

```mermaid
graph TD
    BaseEnv["PortfolioEnv<br/>obs: {history, weights}<br/>action: portfolio_weights"]
    
    ConcatStates["ConcatStates<br/>Combines history + weights<br/>→ single 3D array"]
    
    SoftmaxActions["SoftmaxActions<br/>Normalizes actions<br/>→ valid probabilities"]
    
    TransposeHistory["TransposeHistory<br/>Reshapes history dimensions<br/>→ (features, time, assets)"]
    
    ModelInput["Model Input<br/>Compatible with CNN/MLP<br/>architectures"]
    
    BaseEnv --> ConcatStates
    BaseEnv --> SoftmaxActions
    BaseEnv --> TransposeHistory
    
    ConcatStates --> ModelInput
    SoftmaxActions --> ModelInput
    TransposeHistory --> ModelInput
    
    subgraph "Wrapper Chain Example"
        Chain1["gym.make('CryptoPortfolioEIIE-v0')"]
        Chain2["SoftmaxActions(env)"]
        Chain3["TransposeHistory(env)"]
        Chain4["ConcatStates(env)"]
        
        Chain1 --> Chain2
        Chain2 --> Chain3
        Chain3 --> Chain4
    end
```

Sources: [rl_portfolio_management/wrappers/__init__.py:1-4](), [test/test_wrappers.py:1-43]()

## ConcatStates Wrapper

The `ConcatStates` wrapper combines the separate `history` and `weights` observations into a single 3D array suitable for models that accept only one input tensor.

### Implementation Details

```mermaid
graph LR
    Input["Dict Observation<br/>history: (assets, time, features)<br/>weights: (assets+1,)"]
    
    Process["concat_states()<br/>• Extract weights[1:]<br/>• Reshape to match history<br/>• Concatenate along time axis"]
    
    Output["Single 3D Array<br/>(assets, time+1, features)<br/>weights in first timestep"]
    
    Input --> Process
    Process --> Output
    
    subgraph "Shape Transformation"
        Before["history: (5, 50, 3)<br/>weights: (6,)"]
        After["output: (5, 51, 3)<br/>weights inserted at time=0"]
        Before --> After
    end
```

The wrapper modifies the observation space from a `Dict` to a `Box` space and handles three different weight array orientations based on the dimensions that match between `weights` and `history`.

**Key Functions:**
- `concat_states()` at [rl_portfolio_management/wrappers/concat_states.py:6-21]() performs the concatenation logic
- `ConcatStates.__init__()` at [rl_portfolio_management/wrappers/concat_states.py:33-38]() updates the observation space
- `step()` and `reset()` methods apply the transformation to observations

Sources: [rl_portfolio_management/wrappers/concat_states.py:1-52](), [test/test_wrappers.py:8-17]()

## SoftmaxActions Wrapper

The `SoftmaxActions` wrapper applies softmax normalization to action vectors, ensuring they represent valid probability distributions that sum to 1. This eliminates the need for agents to learn proper action constraints.

### Action Transformation

```mermaid
graph LR
    RawAction["Raw Agent Output<br/>any real values<br/>may not sum to 1"]
    
    Softmax["softmax() function<br/>temperature t=1<br/>normalize to probabilities"]
    
    ValidAction["Valid Portfolio Weights<br/>sum to 1.0<br/>all values ≥ 0"]
    
    RawAction --> Softmax
    Softmax --> ValidAction
    
    subgraph "Example"
        Ex1["[2.0, -1.0, 0.5]"]
        Ex2["[0.731, 0.090, 0.179]"]
        Ex1 --> Ex2
    end
```

The wrapper handles various input formats including lists, dictionaries, and nested structures, automatically extracting and normalizing the action values.

**Key Features:**
- Uses `softmax()` utility function from [rl_portfolio_management/util]()
- Handles list and dictionary action formats at [rl_portfolio_management/wrappers/softmax_actions.py:18-28]()
- Temperature parameter set to 1 for standard softmax behavior

Sources: [rl_portfolio_management/wrappers/softmax_actions.py:1-29](), [test/test_wrappers.py:19-26]()

## TransposeHistory Wrapper

The `TransposeHistory` wrapper reorders the dimensions of the `history` array to match different model architecture requirements, particularly for CNN models that expect specific input layouts.

### Dimension Reordering

```mermaid
graph TD
    OriginalHistory["Original History<br/>(assets, time, features)<br/>Default: (5, 50, 3)"]
    
    Transpose["np.transpose()<br/>axes=(2, 1, 0)<br/>Configurable ordering"]
    
    TransposedHistory["Transposed History<br/>(features, time, assets)<br/>Result: (3, 50, 5)"]
    
    OriginalHistory --> Transpose
    Transpose --> TransposedHistory
    
    subgraph "Observation Space Update"
        DictSpace["Dict Space<br/>history: Box(5,50,3)<br/>weights: Box(6,)"]
        UpdatedSpace["Dict Space<br/>history: Box(3,50,5)<br/>weights: Box(6,)"]
        DictSpace --> UpdatedSpace
    end
```

The wrapper preserves the dictionary structure of observations while only modifying the `history` component. The transpose axes are configurable through the constructor parameter.

**Configuration:**
- Default axes `(2, 1, 0)` at [rl_portfolio_management/wrappers/transpose_history.py:8]()
- Observation space updated to reflect new shape at [rl_portfolio_management/wrappers/transpose_history.py:14-21]()
- Applies transpose in both `step()` and `reset()` methods

Sources: [rl_portfolio_management/wrappers/transpose_history.py:1-32](), [test/test_wrappers.py:28-43]()

## Usage Patterns

### Model Architecture Compatibility

| Model Type | Required Wrappers | Input Shape | Notes |
|------------|------------------|-------------|-------|
| EIIE CNN | `TransposeHistory` | `(features, time, assets)` | Original paper format |
| MLP | `ConcatStates` | `(flattened_size,)` | Single input vector |
| Atari CNN | `ConcatStates` + padding | `(height, width, channels)` | Image-like format |
| Policy Gradient | `SoftmaxActions` | Any | Ensures valid actions |

### Common Wrapper Chains

```mermaid
graph TD
    BaseEnv["gym.make('CryptoPortfolioEIIE-v0')"]
    
    subgraph "Chain 1: EIIE Compatible"
        EIIE1["SoftmaxActions"]
        EIIE2["TransposeHistory"]
        BaseEnv --> EIIE1
        EIIE1 --> EIIE2
    end
    
    subgraph "Chain 2: MLP Compatible"  
        MLP1["SoftmaxActions"]
        MLP2["ConcatStates"]
        BaseEnv --> MLP1
        MLP1 --> MLP2
    end
    
    subgraph "Chain 3: Robust Training"
        Robust1["SoftmaxActions"]
        Robust2["TransposeHistory"] 
        Robust3["ConcatStates"]
        BaseEnv --> Robust1
        Robust1 --> Robust2
        Robust2 --> Robust3
    end
```

**Typical Usage:**
```python
env = gym.make("CryptoPortfolioEIIE-v0")
env = SoftmaxActions(env)  # Normalize actions
env = TransposeHistory(env)  # Reorder for CNN
```

Sources: [test/test_wrappers.py:9-10](), [test/test_wrappers.py:20-21](), [test/test_wrappers.py:33-34]()

## Testing and Validation

The wrapper test suite verifies correct transformation of observations and actions while maintaining environment interface compatibility.

### Test Coverage

| Test Function | Purpose | Validation |
|---------------|---------|------------|
| `test_concat()` | ConcatStates wrapper | 3D output shape, step/reset compatibility |
| `test_softmax()` | SoftmaxActions wrapper | Handles unnormalized actions |
| `test_transpose()` | TransposeHistory wrapper | Correct dimension reordering |

**Test Methodology:**
- Creates base environment with `gym.make("CryptoPortfolioEIIE-v0")`
- Applies wrapper and calls `reset()` and `step()` 
- Validates observation shapes and action handling
- Ensures `observation_space.contains(obs)` for wrapped observations

Sources: [test/test_wrappers.py:8-43]()

---

# Page: Visualization and Callbacks

# Visualization and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/callbacks/notebook_plot.py](rl_portfolio_management/callbacks/notebook_plot.py)
- [rl_portfolio_management/util.py](rl_portfolio_management/util.py)
- [test/test_callbacks.py](test/test_callbacks.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

This page documents the visualization tools and training callbacks used for real-time monitoring of reinforcement learning training in the portfolio management system. The primary focus is on the `LivePlotNotebook` class which provides interactive plotting capabilities for Jupyter notebook environments during RL agent training sessions.

For information about the underlying financial metrics being visualized, see [Utilities and Financial Metrics](#5). For training procedures and agent implementations, see [RL Agents and Training](#4). For complete usage examples, see [Examples and Notebooks](#10).

## LivePlotNotebook Class

The `LivePlotNotebook` class provides real-time visualization capabilities specifically designed for Jupyter notebook environments using the `nbAgg` matplotlib backend.

### Core Architecture

**LivePlotNotebook System Overview**
```mermaid
graph TD
    subgraph "Jupyter Environment"
        A["%matplotlib notebook"] --> B["LivePlotNotebook"]
    end
    
    subgraph "Training Loop"
        C["RL Agent Training"] --> D["Episode Metrics"]
        D --> E["Financial Calculations"]
        E --> F["sharpe()"]
        E --> G["MDD()"]
    end
    
    subgraph "Visualization Pipeline"
        B --> H["update() Method"]
        F --> H
        G --> H
        H --> I["matplotlib Figure"]
        I --> J["Interactive Plot Display"]
    end
    
    subgraph "Optional Persistence"
        H --> K["Log Directory"]
        K --> L["PNG Files"]
    end
    
    style B fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [rl_portfolio_management/callbacks/notebook_plot.py:1-83]()

### Class Implementation Details

The `LivePlotNotebook` class supports multiple data series visualization with customizable styling options:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `log_dir` | str | Optional directory for saving plot images |
| `episode` | int | Starting episode number for file naming |
| `labels` | list | Series labels for legend |
| `title` | str | Plot title |
| `ylabel` | str | Y-axis label (default: 'returns') |
| `colors` | list | Custom colors for each series |
| `linestyles` | list | Custom line styles for each series |
| `legend_outside` | bool | Whether to place legend outside plot area |

**LivePlotNotebook Data Flow**
```mermaid
graph LR
    subgraph "Initialization"
        A["LivePlotNotebook()"] --> B["matplotlib Figure"]
        B --> C["Axis Configuration"]
        C --> D["Legend Setup"]
    end
    
    subgraph "Runtime Updates"
        E["update(x, ys)"] --> F["line.set_xdata()"]
        E --> G["line.set_ydata()"]
        F --> H["Auto-scale Limits"]
        G --> H
        H --> I["fig.canvas.draw()"]
    end
    
    subgraph "Optional Persistence"
        I --> J["fig.savefig()"]
        J --> K["PNG Export"]
    end
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [rl_portfolio_management/callbacks/notebook_plot.py:20-82]()

### Backend Requirements

The `LivePlotNotebook` class requires the `nbAgg` matplotlib backend for interactive functionality. The class includes validation to warn users when the incorrect backend is detected:

```python
if not matplotlib.rcParams['backend'] == 'nbAgg':
    logging.warn("The liveplot callback only work when matplotlib is using the nbAgg backend...")
```

Sources: [rl_portfolio_management/callbacks/notebook_plot.py:21-22]()

## Integration with Training Systems

The visualization callbacks integrate with the RL training process to provide real-time monitoring of key performance metrics during agent training.

**Training Integration Pattern**
```mermaid
graph TD
    subgraph "RL Training Loop"
        A["Agent.train()"] --> B["Episode Completion"]
        B --> C["Portfolio Returns"]
        C --> D["Calculate Metrics"]
    end
    
    subgraph "Metric Calculations"
        D --> E["sharpe(returns)"]
        D --> F["MDD(portfolio_values)"]
        D --> G["softmax(actions)"]
    end
    
    subgraph "Visualization Update"
        E --> H["liveplot.update()"]
        F --> H
        G --> H
        H --> I["Real-time Plot"]
    end
    
    subgraph "Data Storage"
        H --> J["Optional PNG Save"]
        C --> K["Training Logs"]
    end
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [rl_portfolio_management/callbacks/notebook_plot.py:61-82](), [rl_portfolio_management/util.py:4-28]()

## Supporting Utility Functions

The visualization system leverages financial utility functions to calculate meaningful metrics for display:

### Financial Metrics

| Function | Purpose | Formula/Implementation |
|----------|---------|------------------------|
| `sharpe(returns, freq=30, rfr=0.0)` | Calculate Sharpe ratio | `(√freq × mean(returns - rfr)) / std(returns - rfr)` |
| `MDD(X)` | Maximum Drawdown calculation | Peak-to-trough percentage decline |
| `softmax(w, t=1.0)` | Action probability normalization | `exp(w/t) / sum(exp(w/t))` |

**Utility Function Dependencies**
```mermaid
graph LR
    subgraph "Training Data"
        A["Portfolio Returns"] --> B["sharpe()"]
        C["Portfolio Values"] --> D["MDD()"]
        E["Raw Actions"] --> F["softmax()"]
    end
    
    subgraph "Visualization Ready"
        B --> G["LivePlotNotebook"]
        D --> G
        F --> G
    end
    
    subgraph "Config Dependencies"
        H["config.eps"] --> B
        H --> F
    end
    
    style G fill:#f9f9f9
    style B fill:#f9f9f9
    style D fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [rl_portfolio_management/util.py:4-28]()

### Numerical Stability

The utility functions include numerical stability measures:

- `sharpe()` adds `eps` to standard deviation to prevent division by zero
- `softmax()` clips input values using `log(eps)` to avoid infinity/NaN values
- `MDD()` uses robust peak tracking algorithm

Sources: [rl_portfolio_management/util.py:6](), [rl_portfolio_management/util.py:25](), [rl_portfolio_management/util.py:9-19]()

## Testing Framework

The visualization and callback system includes comprehensive test coverage to ensure reliability during training:

### Test Coverage

| Test Module | Coverage Area | Key Validations |
|-------------|---------------|-----------------|
| `test_callbacks.py` | `LivePlotNotebook` functionality | Interactive plotting with random data |
| `test_utils.py` | Financial metric calculations | Sharpe ratio, MDD, softmax correctness |

**Testing Architecture**
```mermaid
graph TD
    subgraph "LivePlotNotebook Tests"
        A["test_live_plot_notebook()"] --> B["Random Data Generation"]
        B --> C["Multiple Series Update"]
        C --> D["Time-based Animation"]
    end
    
    subgraph "Utility Function Tests"
        E["test_sharpe()"] --> F["Normal Distribution Validation"]
        G["test_MDD()"] --> H["Known Value Verification"]
        I["test_softmax()"] --> J["Probability Sum = 1"]
    end
    
    subgraph "Integration Validation"
        D --> K["Visual Rendering Check"]
        F --> L["Statistical Accuracy"]
        H --> M["Financial Logic Correctness"]
        J --> N["Action Normalization"]
    end
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [test/test_callbacks.py:8-18](), [test/test_utils.py:27-35](), [test/test_utils.py:20-25](), [test/test_utils.py:8-18]()

### Test Implementation Details

The callback tests use time-based animation to validate real-time updating capabilities:

```python
for i in range(10):
    time.sleep(0.1)
    liveplot.update(
        x=x + np.random.random(x.shape),
        ys=[np.random.randint(0, 3, size=(10,)), np.random.randint(0, 3, size=(10,))]
    )
```

This ensures the visualization system can handle continuous updates during actual training sessions.

Sources: [test/test_callbacks.py:12-18]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/0. load poliniex data 30m multindex.ipynb](data/0. load poliniex data 30m multindex.ipynb)
- [data/poloniex_30m.hf](data/poloniex_30m.hf)
- [data/poloniex_30m_vol.hf](data/poloniex_30m_vol.hf)
- [rl_portfolio_management/environments/portfolio.py](rl_portfolio_management/environments/portfolio.py)

</details>



This document covers the cryptocurrency data pipeline used in the reinforcement learning portfolio management system, from raw Poloniex market data to processed datasets ready for training. The pipeline handles data ingestion, preprocessing, storage, and runtime serving to the RL environment.

For information about how this processed data is consumed by the RL environment, see [Core Environment System](#3). For details about the specific portfolio simulation mechanics, see [Portfolio Simulation (PortfolioSim)](#3.3).

## Overview

The data pipeline transforms raw cryptocurrency trading data from Poloniex exchange into a structured, multi-asset dataset suitable for reinforcement learning training. The pipeline supports 30-minute OHLCV (Open, High, Low, Close, Volume) data for multiple cryptocurrency pairs trading against Bitcoin.

```mermaid
graph TD
    A["Raw CSV Files\n(Poloniex Exchange Data)"] --> B["Data Preprocessing\n(0. load poliniex data 30m multindex.ipynb)"]
    B --> C["HDF5 Storage\n(poloniex_30m.hf)"]
    C --> D["DataSrc Class\n(portfolio.py:20-126)"]
    D --> E["PortfolioEnv\n(Training Episodes)"]
    
    F["Data Augmentation\n(Noise Injection)"] --> D
    G["Scaling & Normalization\n(Price Relatives)"] --> D
    H["Windowing\n(Historical Context)"] --> D
```

**Data Pipeline Flow**
Sources: [rl_portfolio_management/environments/portfolio.py:20-126](), [data/0. load poliniex data 30m multindex.ipynb:1-440]()

## Raw Data Format

The pipeline begins with raw CSV files containing Poloniex exchange data. Each file represents a single cryptocurrency pair (e.g., LTCBTC, DASHBTC, XMRBTC) and contains the following columns:

| Column | Description |
|--------|-------------|
| `date` | Unix timestamp |
| `close` | Closing price |
| `high` | Highest price in period |
| `low` | Lowest price in period |
| `open` | Opening price |
| `volume` | Trading volume in base currency |
| `quoteVolume` | Trading volume in quote currency |

The raw data is resampled to 30-minute intervals using pandas' `resample('30T').first()` method to ensure consistent temporal granularity across all assets.

Sources: [data/0. load poliniex data 30m multindex.ipynb:74-92]()

## Data Preprocessing Pipeline

```mermaid
graph LR
    A["CSV Files\n(Multiple Assets)"] --> B["Load & Parse\n(pd.read_csv)"]
    B --> C["Timestamp Conversion\n(pd.to_datetime)"]
    C --> D["30min Resampling\n(resample('30T'))"]
    D --> E["Asset Filtering\n(BTC pairs only)"]
    E --> F["Blacklist Removal\n(DOGEBTC, XRPBTC)"]
    F --> G["Multi-Index Creation\n(Pair, Price)"]
    G --> H["HDF5 Export\n(poloniex_30m.hf)"]
```

**Data Preprocessing Steps**
Sources: [data/0. load poliniex data 30m multindex.ipynb:74-252]()

### Asset Selection and Filtering

The preprocessing pipeline applies several filters to ensure data quality:

1. **Temporal Filter**: Only assets with data starting before July 1, 2014 are included to ensure sufficient historical depth
2. **Currency Filter**: Only BTC-denominated pairs are retained (assets ending with 'BTC')
3. **Quality Filter**: Assets with known data quality issues are blacklisted

The current dataset includes three primary assets: `LTCBTC`, `DASHBTC`, and `XMRBTC`.

Sources: [data/0. load poliniex data 30m multindex.ipynb:185-210]()

### Multi-Index DataFrame Structure

The processed data uses a pandas multi-index structure with two levels:

```python
# Level 0: Asset pairs ['LTCBTC', 'DASHBTC', 'XMRBTC']
# Level 1: Price features ['close', 'high', 'low', 'open', 'volume', 'quoteVolume']
```

This structure enables efficient vectorized operations across multiple assets and features simultaneously.

Sources: [data/0. load poliniex data 30m multindex.ipynb:243-252](), [rl_portfolio_management/environments/portfolio.py:49-55]()

## DataSrc Class Architecture

The `DataSrc` class serves as the runtime data provider for training episodes, implementing sophisticated data augmentation and normalization techniques.

```mermaid
graph TB
    A["DataSrc.__init__\n(portfolio.py:23-70)"] --> B["Data Loading\n(df processing)"]
    B --> C["NaN Handling\n(fillna, replace)"]
    C --> D["Matrix Conversion\n(reshape to 3D array)"]
    D --> E["Statistics Calculation\n(mean, std for scaling)"]
    
    F["DataSrc._step\n(portfolio.py:72-102)"] --> G["Window Extraction\n(historical context)"]
    G --> H["Price Relatives\n(y1 calculation)"]
    H --> I["Feature Scaling\n(price normalization)"]
    I --> J["Return Data\n(history, y1, done)"]
    
    K["DataSrc.reset\n(portfolio.py:104-126)"] --> L["Random Reset\n(episode start point)"]
    L --> M["Data Augmentation\n(Gaussian noise)"]
    M --> N["Episode Data\n(windowed subset)"]
```

**DataSrc Method Flow**
Sources: [rl_portfolio_management/environments/portfolio.py:20-126]()

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `steps` | int | Total steps in episode (default: 252) |
| `scale` | bool | Apply price scaling per episode |
| `scale_extra_cols` | bool | Scale non-price columns globally |
| `augment` | float | Noise augmentation factor (default: 0.00) |
| `window_length` | int | Historical context window (default: 50) |
| `random_reset` | bool | Randomize episode start points |

Sources: [rl_portfolio_management/environments/portfolio.py:23-42]()

### Data Augmentation Strategy

The `DataSrc` class implements episode-level data augmentation to prevent overfitting:

1. **Gaussian Noise Injection**: Random noise proportional to `augment` parameter is added to all price data
2. **Random Episode Starts**: Training episodes begin at random time points within the dataset
3. **Price Scaling**: Prices are normalized by the last closing price in each episode window

```python
# Augmentation implementation (line 123)
data += np.random.normal(loc=0, scale=self.augment, size=data.shape)
```

Sources: [rl_portfolio_management/environments/portfolio.py:108-123]()

### Price Relative Calculation

The pipeline calculates price relatives (returns) according to equation (1) from the Jiang et al. 2017 paper:

```python
# Price relatives calculation (lines 77-79)
y1 = data_window[:, -1, 0] / data_window[:, -2, 0]
y1 = np.concatenate([[1.0], y1])  # add cash price
```

This represents the relative price change between consecutive time steps, with cash (Bitcoin) always having a relative price of 1.0.

Sources: [rl_portfolio_management/environments/portfolio.py:77-79]()

### Feature Scaling Implementation

The class applies two types of scaling:

1. **Price Column Scaling**: Divides all price features by the last closing price (equation 18 from paper)
2. **Non-Price Column Scaling**: Normalizes volume features using global dataset statistics with clipping

```python
# Price scaling (lines 82-86)
if self.scale:
    last_close_price = data_window[:, -1, 0]
    data_window[:, :, :nb_pc] /= last_close_price[:, np.newaxis, np.newaxis]

# Non-price scaling with clipping (lines 88-96)
data_window[:, :, nb_pc:] -= self.stats["mean"][None, None, nb_pc:]
data_window[:, :, nb_pc:] /= self.stats["std"][None, None, nb_pc:]
data_window[:, :, nb_pc:] = np.clip(...)
```

Sources: [rl_portfolio_management/environments/portfolio.py:82-96]()

## Storage Format

The processed data is stored in HDF5 format (`poloniex_30m.hf`) with separate train/test splits. HDF5 provides:

- **Efficient Storage**: Compressed binary format
- **Fast Random Access**: Optimized for time series queries
- **Cross-Platform**: Compatible across different systems
- **Metadata Support**: Preserves DataFrame structure and indexing

The file contains hierarchical datasets with preserved pandas multi-index structure, enabling direct loading without additional preprocessing.

Sources: [data/poloniex_30m.hf:1-3]()

## Integration with RL Environment

The `DataSrc` instance is integrated into the `PortfolioEnv` through composition, providing episode-based data serving:

```mermaid
graph LR
    A["PortfolioEnv.__init__\n(portfolio.py:252-254)"] --> B["DataSrc Instance\n(self.src)"]
    B --> C["PortfolioEnv._step\n(portfolio.py:319)"]
    C --> D["DataSrc._step\n(history, y1, done)"]
    D --> E["Portfolio Simulation\n(PortfolioSim._step)"]
    
    F["PortfolioEnv._reset\n(portfolio.py:346)"] --> G["DataSrc.reset\n(new episode data)"]
```

**Environment Integration**
Sources: [rl_portfolio_management/environments/portfolio.py:252-254](), [rl_portfolio_management/environments/portfolio.py:319](), [rl_portfolio_management/environments/portfolio.py:346]()

The data pipeline ensures consistent, high-quality financial data delivery to the reinforcement learning training process, with built-in augmentation and normalization strategies to improve model generalization.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements/requirements.test.txt](requirements/requirements.test.txt)
- [rl_portfolio_management/util.py](rl_portfolio_management/util.py)
- [rl_portfolio_management/wrappers/transpose_history.py](rl_portfolio_management/wrappers/transpose_history.py)
- [test/test_callbacks.py](test/test_callbacks.py)
- [test/test_env.py](test/test_env.py)
- [test/test_utils.py](test/test_utils.py)
- [test/test_wrappers.py](test/test_wrappers.py)

</details>



This document covers the comprehensive testing infrastructure for the rl-portfolio-management system. The testing framework validates core environment functionality, financial calculations, data integrity, and system integration through automated test suites.

For information about the core environment being tested, see [Core Environment System](#3). For details about the specific utility functions being validated, see [Utilities and Financial Metrics](#5).

## Test Organization and Structure

The testing framework is organized into four main test modules, each targeting specific system components:

```mermaid
graph TD
    subgraph "Test Organization"
        A["test_env.py"] --> B["PortfolioEnv Validation"]
        A --> C["Data Integrity Checks"] 
        A --> D["Gym Compliance Testing"]
        
        E["test_utils.py"] --> F["Financial Metrics Testing"]
        E --> G["Data Processing Validation"]
        
        H["test_wrappers.py"] --> I["Environment Wrapper Testing"]
        
        J["test_callbacks.py"] --> K["Visualization Component Testing"]
    end
    
    subgraph "Core Validations"
        B --> L["Action/Observation Spaces"]
        C --> M["No Future Data Leakage"]
        D --> N["OpenAI Gym Standards"]
        F --> O["Sharpe Ratio, MDD Calculations"]
        G --> P["Normalization, Scaling Functions"]
        I --> Q["ConcatStates, SoftmaxActions, TransposeHistory"]
        K --> R["LivePlotNotebook Functionality"]
    end
```

**Sources:** [test/test_env.py:1-202](), [test/test_utils.py:1-60](), [test/test_wrappers.py:1-43](), [test/test_callbacks.py:1-19]()

## Core Environment Testing

The `test_env.py` module implements comprehensive validation of the portfolio environment system through parametrized tests across all registered environment specifications.

### Data Integrity and Temporal Validation

The most critical test ensures no future information leakage, which would invalidate the reinforcement learning setup:

| Test Function | Purpose | Key Validation |
|---------------|---------|----------------|
| `test_src_outputs` | Prevent data leakage | Verifies `y(t) = v(t)/v(t-1)` relationship |
| `test_scaled` | Data normalization | Confirms last prices normalized to 1.0 |
| `test_scaled_non_price_cols` | Feature scaling | Validates mean=0, std=1 for non-price features |

```mermaid
graph LR
    subgraph "Data Leak Prevention"
        A["X0_data_t_minus_1"] --> B["y0_returns_t"]
        A --> C["y1_returns_t_plus_1"]
        B --> D["test: 1/X0[:,-2,0] == y0[1:]"]
        C --> E["test: 1/X0[:,-2,0] != y1[1:]"]
        D --> F["PASS: No Future Data"]
        E --> F
    end
    
    subgraph "Price Normalization Test"
        G["obs_history"] --> H["X[:,-1,0] == 1"]
        H --> I["PASS: Last Price Scaled"]
    end
```

**Sources:** [test/test_env.py:16-38](), [test/test_env.py:135-154](), [test/test_env.py:113-133]()

### Environment Compliance and Behavior Testing

The framework validates that environments conform to OpenAI Gym standards and exhibit expected portfolio management behaviors:

```mermaid
graph TD
    subgraph "Gym Compliance Testing"
        A["test_gym_env"] --> B["gym.envs.tests.test_env"]
        B --> C["Repeatability Validation"]
        B --> D["Observation Space Compliance"] 
        B --> E["Action Space Validation"]
    end
    
    subgraph "Portfolio Behavior Testing"
        F["test_portfolio_env_random_agent"] --> G["20 Random Steps"]
        G --> H["Portfolio vs Market Value Check"]
        
        I["test_portfolio_env_hold"] --> J["Hold Cash Strategy"]
        J --> K["Value Retention Validation"]
        
        L["test_invalid_actions"] --> M["Action Validation"]
        M --> N["Invalid Sum, Shape, Values"]
        
        O["test_costs"] --> P["Transaction Cost Verification"]
        P --> Q["Trading Cost Calculations"]
    end
```

**Sources:** [test/test_env.py:42-45](), [test/test_env.py:73-95](), [test/test_env.py:98-111](), [test/test_env.py:157-184](), [test/test_env.py:188-202]()

## Financial Metrics and Utilities Testing

The `test_utils.py` module validates critical financial calculations and data processing utilities used throughout the system.

### Financial Metric Validation

```mermaid
graph LR
    subgraph "Financial Metrics Testing"
        A["test_sharpe"] --> B["Normal Distribution Input"]
        B --> C["Expected Sharpe Ratio ~1.0"]
        
        D["test_maxdrawdown"] --> E["MDD Function Validation"]
        E --> F["Peak-to-Trough Calculations"]
        
        G["test_softmax"] --> H["Probability Distribution"]
        H --> I["Sum to 1.0 Validation"]
    end
    
    subgraph "Data Processing Testing"
        J["test_random_shift"] --> K["Price Augmentation"]
        K --> L["Mean=1.0, Max=1.05 Bounds"]
        
        M["test_normalize"] --> N["Standard Normalization"]
        N --> O["Mean=0, Std=1 Validation"]
        
        P["test_scale_to_start"] --> Q["Price Series Scaling"]
        Q --> R["First Value = 1.0"]
    end
```

| Function Under Test | Test Validation | Expected Behavior |
|-------------------|-----------------|-------------------|
| `sharpe(returns, freq=30)` | Normal distribution with mean=1, std=1 | Sharpe ratio ≈ 1.0 |
| `MDD(portfolio_values)` | Peak-to-trough drawdown scenarios | Correct maximum drawdown calculation |
| `softmax(weights)` | Weight normalization | Sum equals 1.0, all positive values |

**Sources:** [test/test_utils.py:27-35](), [test/test_utils.py:20-25](), [test/test_utils.py:8-18](), [rl_portfolio_management/util.py:4-28]()

## Environment Wrapper Testing

The `test_wrappers.py` module validates the environment wrappers that transform observation and action spaces for different model architectures.

```mermaid
graph TD
    subgraph "Wrapper Testing Architecture"
        A["CryptoPortfolioEIIE-v0"] --> B["Base Environment"]
        
        B --> C["ConcatStates Wrapper"]
        C --> D["test_concat"]
        D --> E["3D Observation Shape"]
        
        B --> F["SoftmaxActions Wrapper"] 
        F --> G["test_softmax"]
        G --> H["Action Normalization"]
        
        B --> I["TransposeHistory Wrapper"]
        I --> J["test_transpose"] 
        J --> K["Transposed History Shape"]
    end
    
    subgraph "Wrapper Validations"
        E --> L["obs.shape validation"]
        H --> M["Invalid action handling"]
        K --> N["Axes permutation check"]
    end
```

### Wrapper Functionality Matrix

| Wrapper Class | Input Transformation | Test Validation | Output Verification |
|---------------|---------------------|-----------------|-------------------|
| `ConcatStates` | Dict → 3D Array | `test_concat` | `len(obs.shape) == 3` |
| `SoftmaxActions` | Raw Actions → Normalized | `test_softmax` | Actions don't need to sum to 1 |
| `TransposeHistory` | History axis permutation | `test_transpose` | `obs["history"].shape == transposed_shape` |

**Sources:** [test/test_wrappers.py:8-16](), [test/test_wrappers.py:19-26](), [test/test_wrappers.py:28-42](), [rl_portfolio_management/wrappers/transpose_history.py:5-31]()

## Visualization and Callback Testing

The testing framework includes validation for visualization components used during training and evaluation.

```mermaid
graph LR
    subgraph "Visualization Testing"
        A["test_live_plot_notebook"] --> B["LivePlotNotebook Instantiation"]
        B --> C["Update Loop Testing"]
        C --> D["Real-time Plot Updates"]
        D --> E["Multi-series Data Handling"]
    end
    
    subgraph "Test Data Flow"
        F["Random X Data"] --> G["Random Y Series"]
        G --> H["liveplot.update()"]
        H --> I["10 Update Iterations"]
        I --> J["Visualization Stability"]
    end
```

**Sources:** [test/test_callbacks.py:8-18](), [rl_portfolio_management/callbacks/notebook_plot.py]()

## Test Execution Framework

The testing system uses `pytest` with parametrized testing to validate multiple environment configurations simultaneously:

### Parametrized Environment Testing

All environment-specific tests use the `@pytest.mark.parametrize("spec_id", env_specs)` decorator to test across registered environment specifications:

- `CryptoPortfolioEIIE-v0`
- `CryptoPortfolioMLP-v0` 
- `CryptoPortfolioAtari-v0`

This ensures consistent behavior across different observation space configurations optimized for various model architectures (CNNs, MLPs, etc.).

### Critical Test Categories

| Test Category | Purpose | Failure Impact |
|---------------|---------|----------------|
| Data Leakage Prevention | Temporal integrity | Invalid RL results |
| Gym Compliance | Standard interface | Integration failures |
| Financial Calculations | Metric accuracy | Incorrect performance evaluation |
| Wrapper Functionality | Model compatibility | Architecture-specific failures |

**Sources:** [test/test_env.py:15](), [requirements/requirements.test.txt:1](), [rl_portfolio_management/environments/__init__.py]()

---

# Page: Examples and Notebooks

# Examples and Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/0. load poliniex data 30m multindex.ipynb](data/0. load poliniex data 30m multindex.ipynb)
- [data/poloniex_30m.hf](data/poloniex_30m.hf)
- [data/poloniex_30m_vol.hf](data/poloniex_30m_vol.hf)
- [docs/img/price_performance.png](docs/img/price_performance.png)
- [docs/img/weights.png](docs/img/weights.png)
- [outputs/baselines_PPO/2017-07-22/checkpoint](outputs/baselines_PPO/2017-07-22/checkpoint)
- [outputs/baselines_PPO/2017-07-22/saved.data-00000-of-00001](outputs/baselines_PPO/2017-07-22/saved.data-00000-of-00001)
- [outputs/baselines_PPO/2017-07-22/saved.index](outputs/baselines_PPO/2017-07-22/saved.index)
- [outputs/baselines_PPO/2017-07-22/saved.meta](outputs/baselines_PPO/2017-07-22/saved.meta)
- [pytorch-deeprl-DDPG-EIIE.ipynb](pytorch-deeprl-DDPG-EIIE.ipynb)
- [readme.md](readme.md)
- [tensorforce-PPO-IEET.ipynb](tensorforce-PPO-IEET.ipynb)

</details>



This page provides a comprehensive guide to the Jupyter notebooks and example code that demonstrate how to use the RL portfolio management system. The notebooks serve as both tutorials and working implementations for training agents, processing data, and evaluating performance.

For information about the core environment architecture, see [Core Environment System](#3). For details about specific RL agent implementations, see [RL Agents and Training](#4).

## Purpose and Scope

The examples and notebooks in this repository demonstrate:

- **Environment Usage**: How to instantiate and interact with different portfolio environment variants
- **Agent Training**: Complete training pipelines using PPO, VPG, and DDPG algorithms  
- **Data Processing**: Preprocessing cryptocurrency data from CSV to HDF5 format
- **Performance Evaluation**: Analyzing training results and portfolio performance metrics
- **Model Persistence**: Saving and loading trained models for continued training or evaluation

## Quick Start Examples

The repository provides three pre-configured environment variants that can be used immediately:

```python
import gym
import rl_portfolio_management.environments

# EIIE-compatible environment for CNN models
env = gym.envs.spec('CryptoPortfolioEIIE-v0').make()
# shape = (5, 50, 3)

# MLP-compatible environment with flattened observations  
env = gym.envs.spec('CryptoPortfolioMLP-v0').make()
# shape = (750,)

# Atari-style padded environment for CNN reuse
env = gym.envs.spec('CryptoPortfolioAtari-v0').make()
# shape = (50, 50, 3)
```

### Training Workflow Overview

```mermaid
graph TD
    A["Raw Data"] --> B["data/0. load poliniex data 30m multindex.ipynb"]
    B --> C["poloniex_30m.hf"]
    C --> D["tensorforce-PPO-IEET.ipynb"]
    C --> E["pytorch-deeprl-DDPG-EIIE.ipynb"]
    D --> F["PPO Training Results"]
    E --> G["DDPG Training Results"]
    F --> H["outputs/tensorforce-PPO/"]
    G --> I["outputs/pytorch-DDPG/"]
    
    J["Environment Wrappers"] --> D
    J --> E
    K["Custom Networks"] --> D
    K --> E
```

Sources: [readme.md:55-93](), [tensorforce-PPO-IEET.ipynb:1-50](), [pytorch-deeprl-DDPG-EIIE.ipynb:1-50]()

## Core Training Notebooks

### PPO with EIIE Network (`tensorforce-PPO-IEET.ipynb`)

This notebook demonstrates the complete implementation of Proximal Policy Optimization using the EIIE (Ensemble of Identical Independent Evaluators) network architecture from the Jiang et al. 2017 paper.

**Key Components:**
- Custom `EIIE` layer implementation extending tensorforce layers
- `EIIEBaseline` for value function estimation  
- Environment wrapper chain: `ConcatStates` → `SoftmaxActions`
- Tensorboard integration for training monitoring
- Hyperparameter configuration and model persistence

**Training Configuration:**
- Batch size: 4096
- Learning rates: 1e-4 (actor), 3e-4 (critic)
- Optimization steps: 10 per update
- Discount factor: 0.0 (focusing on immediate rewards)

```mermaid
graph LR
    A["PortfolioEnv"] --> B["ConcatStates"]
    B --> C["SoftmaxActions"] 
    C --> D["TFOpenAIGymCust"]
    D --> E["PPOAgent"]
    E --> F["EIIE Network"]
    F --> G["Policy Output"]
    E --> H["EIIEBaseline"]
    H --> I["Value Estimation"]
```

Sources: [tensorforce-PPO-IEET.ipynb:187-250](), [tensorforce-PPO-IEET.ipynb:390-520](), [tensorforce-PPO-IEET.ipynb:607-680]()

### DDPG with PyTorch (`pytorch-deeprl-DDPG-EIIE.ipynb`)

This notebook implements Deep Deterministic Policy Gradient using PyTorch with custom actor-critic networks based on the EIIE architecture.

**Key Components:**
- `DeterministicActorNet` with EIIE-style convolutions
- `DeterministicCriticNet` for Q-value estimation
- Custom `DDPGAgent` with tensorboard logging
- Ornstein-Uhlenbeck noise process for exploration
- Environment wrapper: `TransposeHistory` → `ConcatStates` → `SoftmaxActions`

**Network Architecture:**
- Conv2d layers: (3,1) → (stride_time,1) → (1,1)
- Feature integration with portfolio weights from previous step
- Cash bias handling for realistic portfolio constraints

```mermaid
graph TD
    A["Historical Data (4,51,3)"] --> B["DeterministicActorNet"]
    A --> C["DeterministicCriticNet"]
    B --> D["Portfolio Weights"]
    C --> E["Q-Values"]
    D --> F["Environment Step"]
    E --> G["Policy Update"]
    F --> H["Next State"]
    H --> A
```

Sources: [pytorch-deeprl-DDPG-EIIE.ipynb:647-759](), [pytorch-deeprl-DDPG-EIIE.ipynb:457-569](), [pytorch-deeprl-DDPG-EIIE.ipynb:814-849]()

## Data Processing Pipeline

### Data Loading Notebook (`data/0. load poliniex data 30m multindex.ipynb`)

This notebook handles the conversion of raw Poloniex CSV data into the HDF5 format used by the training environments.

**Processing Steps:**
1. Load individual CSV files for each cryptocurrency pair
2. Resample data to 30-minute intervals using `df.resample('30T').first()`
3. Create MultiIndex DataFrame with (Pair, OHLCV) structure  
4. Split into train/test sets (85%/15% split)
5. Save to HDF5 format as `poloniex_30m.hf`

**Data Structure:**
```python
# MultiIndex structure: (Pair, Columns)
pairs = ['DASHBTC', 'LTCBTC', 'XMRBTC']  
columns = ['close', 'high', 'low', 'open']
```

The resulting dataset contains approximately 47k training steps and 8k test steps, with each step representing 30 minutes of market data.

Sources: [data/0. load poliniex data 30m multindex.ipynb:75-92](), [readme.md:51]()

## Experimental Results and Model Persistence

### Training Performance

Based on the experimental results documented in the repository:

| Model | Training Performance | Test Performance | Notes |
|-------|---------------------|------------------|--------|
| VPG | 190% portfolio growth (50 days) | 100% portfolio growth (50 days) | Overfitting observed |
| PPO | 8% growth on training data | Poor generalization | Hyperparameter sensitivity |

### Model Storage Structure

```mermaid
graph TD
    A["outputs/"] --> B["tensorforce-PPO/"]
    A --> C["pytorch-DDPG/"]
    A --> D["baselines_PPO/"]
    
    B --> E["tensorforce_PPO_crypto-TIMESTAMP/"]
    E --> F["model.ckpt.*"]
    E --> G["logs/"]
    
    C --> H["pytorch-DDPG-EIIE-action-crypto-TIMESTAMP.model"]
    
    D --> I["saved.index"]
    D --> J["checkpoint"]
```

### Tensorboard Integration

Both notebooks include comprehensive tensorboard logging:

**PPO Notebook Metrics:**
- Training losses and gradients
- Portfolio performance metrics  
- Action distributions
- Memory buffer statistics

**DDPG Notebook Metrics:**
- Critic loss and actor loss
- Q-value distributions
- Exploration noise decay
- Portfolio value progression

Sources: [tensorforce-PPO-IEET.ipynb:627-638](), [pytorch-deeprl-DDPG-EIIE.ipynb:508-566](), [readme.md:22-34]()

## Environment Usage Patterns

### Custom Environment Configuration

For advanced usage, environments can be configured directly:

```python
from rl_portfolio_management.environments.portfolio import PortfolioEnv

df_test = pd.read_hdf('./data/poloniex_30m.hf', key='test')
env = PortfolioEnv(
    df=df_test,
    steps=256,
    scale=True,
    augment=0.00,
    trading_cost=0.0025,
    time_cost=0.00,
    window_length=50,
    output_mode='mlp'
)
```

### Wrapper Chain Examples

The notebooks demonstrate different wrapper combinations for various algorithms:

**For Tensorforce (PPO/VPG):**
```python
env = ConcatStates(env)      # Combine history and weights
env = SoftmaxActions(env)    # Normalize action outputs
```

**For PyTorch DDPG:**
```python
env = TransposeHistory(env)  # Reshape for PyTorch conventions
env = ConcatStates(env)      # Flatten state space
env = SoftmaxActions(env)    # Action normalization
```

### Visualization and Monitoring

Both training notebooks include live plotting capabilities through the `LivePlotNotebook` callback system and matplotlib integration for real-time training progress visualization.

Sources: [readme.md:78-92](), [tensorforce-PPO-IEET.ipynb:188-250](), [pytorch-deeprl-DDPG-EIIE.ipynb:312-331]()