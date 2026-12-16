<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 2 Getting Started · fetched 2026-12-07 -->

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

