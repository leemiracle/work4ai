<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 1 Overview · fetched 2026-12-07 -->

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

