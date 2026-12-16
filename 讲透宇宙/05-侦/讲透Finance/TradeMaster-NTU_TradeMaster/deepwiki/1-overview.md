<!-- source: DeepWiki mcp.deepwiki.com · repo TradeMaster-NTU/TradeMaster · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tool/TradeMaster_Sandbox_whitepaper.pdf](docs/source/tool/TradeMaster_Sandbox_whitepaper.pdf)
- [docs/source/tool/example_figs/Radar_plot.png](docs/source/tool/example_figs/Radar_plot.png)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [figure/architecture.jpg](figure/architecture.jpg)
- [figure/visualization/plot1.jpg](figure/visualization/plot1.jpg)
- [figure/visualization/plot2.jpg](figure/visualization/plot2.jpg)
- [requirements.txt](requirements.txt)

</details>



TradeMaster is a comprehensive open-source platform for quantitative trading (QT) empowered by reinforcement learning (RL). It provides an end-to-end pipeline for the design, implementation, evaluation, and deployment of RL-based trading algorithms across various financial trading tasks. This page provides a high-level overview of the platform's architecture, key components, and how they interact.

## Purpose and Scope

TradeMaster aims to bridge the gap between reinforcement learning research and quantitative trading applications. It enables researchers and practitioners to:

- Access multi-modal financial market data
- Preprocess and transform raw market data into usable formats
- Implement and test various RL-based trading strategies
- Evaluate trading performance systematically
- Deploy trained models for real-world trading

The platform supports multiple trading tasks including portfolio management, algorithmic trading, order execution, and high-frequency trading.

## Core System Architecture

TradeMaster follows a modular architecture composed of six key modules: 

```mermaid
graph TD
    subgraph "TradeMaster Platform"
        A["Multi-modality Market Data"] --> B["Data Preprocessing Pipeline"]
        B --> C["Market Simulators"]
        C --> D["RL-based Trading Algorithms"]
        D --> E["Systematic Evaluation Toolkits"]
        
        F["Market Dynamics Modeling"] --- C
        F --- E
    end
    
    subgraph "External Systems"
        G["Yahoo Finance"] --> A
        H["Kaggle"] --> A
        I["Binance"] --> A
        J["Custom Data Sources"] --> A
    end
    
    subgraph "Interfaces"
        D --> K["Training Scripts"]
        E --> L["Visualization Tools"]
        M["TradeMaster Sandbox"] --> C
        M --> D
        M --> E
    end
```

Sources: [README.md:56-62](), [docs/source/introduction.md:2-8]()

## Key Components

### 1. Multi-modality Market Data

TradeMaster supports various financial data sources including:

| Dataset | Source | Type | Range and Frequency | Data Format |
|---------|--------|------|---------------------|-------------|
| S&P500 | Yahoo Finance | US Stock | 2000/01/01-2022/01/01, daily | OHLCV |
| DJ30 | Yahoo Finance | US Stock | 2012/01/01-2021/12/31, daily | OHLCV |
| BTC | Kaggle | Forex | 2000/01/01-2019/12/31, daily | OHLCV |
| Crypto | Kaggle | Crypto | 2013/04/29-2021/07/06, daily | OHLCV |
| SSE50 | Yahoo Finance | China Stock | 2009/01/02-2021/01/01, daily | OHLCV |
| Bitcoin | Binance | Crypto | 2021/04/07-2021/04/19, 1min | LOB (Limit order book) |
| Future | AKshare | Future | 2023/03/07-2023/03/28, 5min | OHLCV |
| HS30 | AKShare | HK Stock | 1988/12/30-2023/03/27, daily | OHLCV |

Sources: [README.md:99-118]()

### 2. Trading Tasks and Environments

TradeMaster supports four main trading tasks, each with its specialized environments:

```mermaid
graph LR
    subgraph "Trading Tasks"
        A["Portfolio Management"]
        B["Algorithmic Trading"]
        C["Order Execution"]
        D["High Frequency Trading"]
    end
    
    subgraph "Base Environments"
        E["PortfolioManagementEnvironment"]
        F["AlgorithmicTradingEnvironment"]
        G["OrderExecutionEnvironment"]
        H["HighFrequencyTradingEnvironment"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    subgraph "Specialized Environments"
        E1["EIIE Environment"]
        E2["SARL Environment"] 
        E3["DeepTrader Environment"]
        E4["InvestorImitator Environment"]
        G1["ETEO Environment"]
        G2["PD Environment"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    E --> E4
    G --> G1
    G --> G2
```

Sources: [docs/source/tutorial/tutorial1.md](), [docs/source/tutorial/tutorial2.md](), [docs/source/tutorial/tutorial3.md](), [docs/source/tutorial/tutorial4.md](), [docs/source/tutorial/tutorial5.md](), [docs/source/tutorial/tutorial6.md]()

### 3. Reinforcement Learning Agents

TradeMaster implements a wide range of reinforcement learning algorithms, organized as follows:

```mermaid
graph TD
    subgraph "RL Agents"
        A["Base Agent"]
        
        B["Portfolio Management Agents"]
        C["Algorithmic Trading Agents"]
        D["Order Execution Agents"]
        E["High Frequency Trading Agents"]
        
        A --> B
        A --> C
        A --> D
        A --> E
        
        B1["EIIE"]
        B2["SARL"]
        B3["DeepTrader"]
        B4["InvestorImitator"]
        
        C1["DeepScalper"]
        C2["DQN"]
        
        D1["ETEO"]
        D2["PD"]
        
        E1["Double DQN"]
        
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        
        C --> C1
        C --> C2
        
        D --> D1
        D --> D2
        
        E --> E1
    end
    
    subgraph "Classic RL Algorithms"
        F["PPO"]
        G["A2C"]
        H["Rainbow"]
        I["SAC"]
        J["DDPG"]
        K["DQN"]
        L["PG"]
        M["TD3"]
    end
    
    F --- B
    G --- B
    H --- C
    I --- B
    J --- B
    K --- C
    K --- E
    L --- B
    M --- B
```

Sources: [README.md:118-137](), [docs/source/introduction.md:10-26]() 

### 4. Training System

The training system in TradeMaster follows a builder pattern, where different components are created and configured based on configuration files.

```mermaid
graph TD
    subgraph "Configuration"
        A["Config Files"]
    end
    
    subgraph "Builder Components"
        B["Dataset Builder"]
        C["Environment Builder"]
        D["Agent Builder"]
        E["Trainer Builder"]
        F["Network Builder"]
        G["Optimizer Builder"]
        H["Loss Builder"]
    end
    
    subgraph "Execution Process"
        I["Training Process"]
        J["Validation Process"]
        K["Testing Process"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> C
    C --> D
    D --> E
    F --> D
    G --> D
    H --> D
    
    E --> I
    I --> J
    J --> K
```

Sources: [README.md:84-91]()

### 5. Market Dynamics Modeling

A unique feature of TradeMaster is its market dynamics modeling system, which helps identify and classify different market states:

```mermaid
graph TD
    subgraph "Market Dynamics Modeling"
        A["Raw Market Data"] --> B["Worker"]
        B --> C["Data Preprocessing"]
        C --> D["Dynamic Labeler"]
        D --> E["Labeled Market Data"]
        
        B -- "Parameters" --> F["Market Dynamics Model"]
        F --> G["Market Dynamics Analysis"]
        F --> H["Visualization"]
        
        subgraph "Labeling Methods"
            I["Slope-based Labeling"]
            J["Quantile-based Labeling"]
            K["DTW-based Labeling"]
        end
        
        D --> I
        D --> J
        D --> K
    end
    
    subgraph "Evaluation"
        L["Performance Metrics"]
        M["Radar Plots"]
        N["Dynamics Visualization"]
    end
    
    E --> L
    L --> M
    G --> N
```

Sources: [README.md:90-97](), [docs/source/tool/TradeMaster_Sandbox_whitepaper.pdf]()

### 6. Evaluation and Visualization

TradeMaster provides comprehensive visualization tools for evaluating trading strategies:

- **PRIDE-Star**: Star plots showing normalized scores of key financial metrics
- **Performance Charts**: Time series visualizations of portfolio value, returns, and drawdowns
- **Market Dynamics Visualizations**: Tools to visualize different market states and how strategies perform in each

Sources: [README.md:139-161](), [figure/visualization/plot1.jpg](), [figure/visualization/plot2.jpg]()

## Workflow

The typical workflow for using TradeMaster involves:

1. **Data Preparation**: Select and preprocess market data from available sources
2. **Environment Selection**: Choose a trading environment suitable for your task
3. **Agent Configuration**: Select or customize a reinforcement learning agent
4. **Training**: Train the agent using the selected environment and data
5. **Evaluation**: Assess the performance of the trained agent
6. **Deployment**: Deploy the agent for live trading or further testing

## File Structure

The TradeMaster repository is organized with the following structure:

```
├── configs         # Configuration files for different experiments
├── data            # Market data for different trading tasks
├── deploy          # Deployment-related scripts
├── docs            # Documentation
├── figure          # Visualization figures
├── installation    # Installation guides
├── tools           # Tools for different aspects of trading
├── trademaster     # Core implementation
│   ├── agents      # RL agent implementations
│   ├── datasets    # Dataset implementations
│   ├── environments # Trading environment implementations
│   ├── evaluation  # Evaluation metrics and tools
│   ├── imputation  # Missing value imputation methods
│   ├── losses      # Loss function implementations
│   ├── nets        # Neural network architectures
│   ├── preprocessor # Data preprocessing tools
│   ├── optimizers  # Optimization algorithms
│   ├── pretrained  # Pretrained models
│   ├── trainers    # Training orchestrators
│   ├── transition  # State transition implementations
│   └── utils       # Utility functions
└── unit_testing    # Unit tests
```

Sources: [README.md:163-213]()

## Getting Started

For installation instructions and tutorials on how to use TradeMaster, refer to:

- [Installation Guide](#1.2)
- [Tutorials and Examples](#7)

For more detailed information about specific components, see:

- [Market Dynamics Modeling System](#2)
- [Trading Environments](#3)
- [Trainer Implementations](#4)
- [Data Processing Pipeline](#5)
- [Training and Evaluation Workflow](#6)

Sources: [README.md:65-69](), [README.md:70-82]()

---

