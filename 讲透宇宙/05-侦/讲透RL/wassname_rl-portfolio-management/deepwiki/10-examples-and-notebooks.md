<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 10 Examples and Notebooks · fetched 2026-12-07 -->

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