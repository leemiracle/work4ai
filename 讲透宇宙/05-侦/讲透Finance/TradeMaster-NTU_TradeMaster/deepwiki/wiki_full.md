# Page: Overview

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

# Page: Key Features and Components

# Key Features and Components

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



This page documents the key features and components of the TradeMaster platform, a comprehensive framework for quantitative trading powered by reinforcement learning. TradeMaster integrates multiple modules that form an end-to-end pipeline for designing, implementing, evaluating, and deploying RL-based trading algorithms. For installation instructions, see [Installation Guide](#1.2).

## Core Architecture

TradeMaster follows a modular design with six key components that work together to form a complete pipeline for reinforcement learning in trading:

```mermaid
graph TD
    subgraph "TradeMaster Core Architecture"
        A["Multi-modality Market Data"] --> B["Data Preprocessing Pipeline"]
        B --> C["Market Simulators/Environments"]
        C --> D["RL-based Trading Algorithms"]
        D --> E["Systematic Evaluation Toolkits"]
        
        F["Market Dynamics Modeling"] --- C
        F --- E
    end
    
    subgraph "Data Sources"
        G["Yahoo Finance"] --> A
        H["Kaggle"] --> A
        I["Binance"] --> A
        J["Custom Data Sources"] --> A
    end
    
    subgraph "User Interfaces"
        K["Training Scripts"] --- D
        L["Visualization Tools"] --- E
        M["TradeMaster Sandbox"] --- C
        M --- D
        M --- E
    end
```

The platform's architecture consists of:

1. **Multi-modality market data**: Collection of financial data from various sources (Yahoo Finance, Binance, etc.) at different granularities (daily, minute-level)
2. **Data preprocessing pipeline**: Tools for cleaning, normalizing, and generating features from raw market data
3. **Market simulators**: High-fidelity environments that simulate different trading scenarios (portfolio management, algorithmic trading, etc.)
4. **RL-based trading algorithms**: Implementation of over 13 trading algorithms based on reinforcement learning
5. **Systematic evaluation toolkits**: Comprehensive evaluation metrics across multiple dimensions
6. **User interfaces**: Various interfaces for different types of users, including the TradeMaster Sandbox

Sources: [README.md:56-62](), [README.md:11-18]()

## Trading Tasks and Environments

TradeMaster supports four main trading tasks, each with its corresponding environment implementation:

```mermaid
graph TD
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
        F1["DeepScalper Environment"]
        G1["ETEO Environment"]
        G2["PD Environment"]
        H1["DDQN Environment"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    E --> E4
    F --> F1
    G --> G1
    G --> G2
    H --> H1
```

### Portfolio Management
Portfolio management involves continuous reallocation of capital among multiple financial assets to maximize returns. Environments like EIIE, SARL, and others provide simulation for this task.

### Algorithmic Trading
Intraday or algorithmic trading focuses on actively buying and selling a single asset within trading sessions. The primary environment is the AlgorithmicTradingEnvironment, with specialized implementations like DeepScalper.

### Order Execution
Order execution involves optimizing the execution of large orders to minimize market impact. The OrderExecutionEnvironment with implementations like ETEO supports this task.

### High Frequency Trading
High-frequency trading operates at very short time intervals (seconds or milliseconds). The HighFrequencyTradingEnvironment with DDQN provides tools for this task.

Sources: [README.md:71-81](), [docs/source/tutorial/tutorial1.md:1-18](), [docs/source/tutorial/tutorial2.md:1-15](), [docs/source/tutorial/tutorial3.md:1-17](), [docs/source/tutorial/tutorial5.md:1-10](), [docs/source/tutorial/tutorial6.md:1-14]()

## Training System Architecture

TradeMaster implements a configuration-driven training system using the builder pattern:

```mermaid
graph TD
    subgraph "Configuration"
        A["Config Files"]
    end
    
    subgraph "Builder Components"
        B["DatasetBuilder"]
        C["EnvironmentBuilder"]
        D["AgentBuilder"]
        E["TrainerBuilder"]
        F["NetworkBuilder"]
        G["OptimizerBuilder"]
        H["LossBuilder"]
    end
    
    subgraph "Training Process"
        I["Training"]
        J["Validation"]
        K["Testing"]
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

The training system follows these steps:

1. **Configuration**: Config files define parameters for dataset, environment, agent, and training
2. **Builders**: Builder classes create component instances based on configuration
3. **Training Process**: Trainer orchestrates the training, validation, and testing phases

The system supports hyperparameter tuning through integration with Optuna, allowing automated search for optimal parameters.

Sources: [docs/source/tutorial/tutorial7.md:1-15](), [README.md:84-87]()

## Market Dynamics Modeling

TradeMaster includes a unique market dynamics modeling system for analyzing and labeling different market conditions:

```mermaid
graph TD
    subgraph "Market Dynamics Modeling"
        A["Raw Market Data"] --> B["Worker"]
        B --> C["Data Preprocessing"]
        C --> D["Dynamic_labeler"]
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

The market dynamics modeling system:

1. Processes raw market data through the Worker class
2. Labels different market states using the Dynamic_labeler
3. Provides analysis and visualization of market conditions
4. Supports multiple labeling methods (slope-based, quantile-based, DTW-based)

This system helps in understanding how trading strategies perform under different market conditions, enabling more targeted evaluation and optimization.

Sources: [README.md:90-93](), [README.md:140-154]()

## RL Agent Implementations

TradeMaster implements a hierarchy of reinforcement learning agents for different trading tasks:

```mermaid
graph TD
    subgraph "RL Agents"
        A["BaseAgent"]
        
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
        
        E1["DDQN"]
        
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

The agent system includes:

1. **Specialized trading agents**: Task-specific implementations like EIIE, DeepScalper, etc.
2. **Integration with classic RL algorithms**: PPO, A2C, DQN, etc. through Ray RLlib
3. **Base agent architecture**: Common components shared across different agent types

This approach allows researchers to leverage specialized trading algorithms while also experimenting with general-purpose RL algorithms.

Sources: [README.md:118-137](), [docs/source/introduction.md:10-26]()

## Data Processing Pipeline

The data processing pipeline handles data collection, preprocessing, and feature engineering:

```mermaid
graph LR
    subgraph "Data Sources"
        A["Yahoo Finance"] 
        B["Kaggle"]
        C["Binance"]
        D["AKShare"]
    end
    
    subgraph "Data Types"
        E["Price Data (OHLCV)"]
        F["Limit Order Book (LOB)"]
        G["Technical Indicators"]
    end
    
    subgraph "Processing Pipeline"
        H["Data Collection"]
        I["Missing Value Imputation (CSDI)"]
        J["Feature Engineering"]
        K["Alpha158 Technical Indicators"]
        L["Automatic Feature Generation"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    
    H --> E
    H --> F
    
    E --> I
    F --> I
    
    I --> J
    J --> G
    J --> K
    J --> L
```

The data processing capabilities include:

1. **Data collection** from multiple sources (Yahoo Finance, Binance, etc.)
2. **Missing value imputation** using diffusion models (CSDI)
3. **Feature engineering** including Alpha158 technical indicators
4. **Automatic feature generation** through machine learning

This pipeline ensures high-quality data for training and evaluating trading algorithms.

Sources: [README.md:99-117](), [README.md:84-88]()

## Evaluation Framework

TradeMaster provides a comprehensive evaluation framework for assessing trading algorithms:

```mermaid
graph TD
    subgraph "Evaluation Metrics"
        A["Profitability Metrics (TR, SR, etc.)"]
        B["Risk Control Metrics (MDD, CR, etc.)"]
        C["Diversity Metrics"]
        D["Transaction Cost Metrics"]
    end
    
    subgraph "Visualization Tools"
        E["PRIDE-Star Radar Plot"]
        F["Return Curves"]
        G["Drawdown Analysis"]
        H["Market Dynamics Comparison"]
    end
    
    subgraph "Evaluation Process"
        I["Backtesting"]
        J["Cross-Validation"]
        K["Market Dynamics Analysis"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    I --> A
    I --> B
    I --> C
    I --> D
    
    J --> I
    K --> I
```

The evaluation framework features:

1. **Multiple metrics** across different dimensions (profitability, risk control, diversity, etc.)
2. **Visualization tools** like PRIDE-Star for comparing algorithm performance
3. **Market dynamics analysis** for understanding performance under different market conditions
4. **Backtesting and cross-validation** for robust evaluation

This framework provides a systematic approach to evaluating and comparing different trading algorithms.

Sources: [README.md:140-160](), [figure/visualization/plot1.jpg](), [figure/visualization/plot2.jpg](), [docs/source/tool/example_figs/Radar_plot.png]()

## TradeMaster Sandbox

The TradeMaster Sandbox serves as an interactive interface for experimenting with the platform:

```mermaid
graph TD
    subgraph "TradeMaster Sandbox"
        A["Market Dynamics Modeling Tool"]
        B["Agent Training Demo"]
        C["Market Simulator Web Service"]
    end
    
    subgraph "Functionality"
        D["Market Condition Identification"]
        E["Strategy Evaluation"]
        F["Interactive Training"]
        G["High-Fidelity Market Simulation"]
    end
    
    A --> D
    A --> E
    B --> F
    C --> G
    
    subgraph "Interface"
        H["Web API"]
        I["Visual Analytics"]
    end
    
    A --> H
    A --> I
    B --> H
    C --> H
```

The TradeMaster Sandbox provides:

1. **Market dynamics modeling tool** for analyzing different market conditions
2. **Agent training demo** for interactive experimentation
3. **Market simulator web service** for realistic simulation
4. **Web API and visual analytics** for accessibility

This component makes the TradeMaster platform more accessible to users with different technical backgrounds.

Sources: [README.md:90-97](), [docs/source/tool/TradeMaster_Sandbox_whitepaper.pdf]()

## Model Zoo

TradeMaster includes implementations of various trading algorithms:

| Algorithm | Type | Description | Reference |
|-----------|------|-------------|-----------|
| EIIE | Portfolio Management | Ensemble of Identical Independent Evaluators with Portfolio-Vector Memory | Jiang et al, 2017 |
| SARL | Portfolio Management | State Augmented Reinforcement Learning with financial news | Yunan Ye et al, AAAI 2020 |
| DeepTrader | Portfolio Management | Hierarchical reinforcement learning for portfolio management | Wang et al, AAAI 2021 |
| Investor-Imitator | Portfolio Management | Framework for trading knowledge extraction | Yi Ding et al, KDD 2018 |
| DeepScalper | Algorithmic Trading | Risk-aware RL for intraday trading | Shuo Sun et al, CIKM 2022 |
| OPD | Order Execution | Optimal Policy for trading | Fang et al, AAAI 2021 |
| ETEO | Order Execution | End-to-end adaptive order execution | Lin et al, 2020 |
| Classic RL | Various | PPO, A2C, Rainbow, SAC, DDPG, DQN, PG, TD3 | Ray RLlib implementations |

The platform also supports custom algorithm development through its modular architecture.

Sources: [README.md:118-137](), [docs/source/introduction.md:10-26]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/source/tool/TradeMaster_Sandbox_whitepaper.pdf](docs/source/tool/TradeMaster_Sandbox_whitepaper.pdf)
- [docs/source/tool/example_figs/Radar_plot.png](docs/source/tool/example_figs/Radar_plot.png)
- [figure/architecture.jpg](figure/architecture.jpg)
- [figure/visualization/plot1.jpg](figure/visualization/plot1.jpg)
- [figure/visualization/plot2.jpg](figure/visualization/plot2.jpg)
- [installation/docker.md](installation/docker.md)
- [installation/prerequisite.md](installation/prerequisite.md)
- [installation/requirements.md](installation/requirements.md)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing TradeMaster, a reinforcement learning platform for quantitative trading. It covers both direct installation on different operating systems and installation using Docker. For information about the platform's features and components, see [Key Features and Components](#1.1).

## Prerequisites

Before installing TradeMaster, ensure you have the following prerequisites:

- Python 3.9+
- CUDA 11.3+ (for GPU support, optional but recommended)
- PyTorch 1.12+
- Git

### Installing Prerequisites

#### Python and Conda

The recommended approach is to use Anaconda or Miniconda to manage your Python environment:

1. Download and install Miniconda from the [official website](https://docs.conda.io/en/latest/miniconda.html)
2. Update conda:
```bash
conda update -n base -c defaults conda
```

#### CUDA (Optional, for GPU support)

If you plan to use GPU acceleration, download and install CUDA from the [NVIDIA website](https://developer.nvidia.com/cuda-11.3.0-download-archive).

Sources: [installation/requirements.md:1-4](), [installation/prerequisite.md:1-5]()

## Installation Methods

TradeMaster can be installed using two methods:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Choose Installation Method"]
        A --> B["Direct Installation"]
        A --> C["Docker Installation"]
        
        B --> D["CPU Installation"]
        B --> E["GPU Installation"]
        
        D --> F["Create Conda Environment"]
        E --> F
        F --> G["Install PyTorch"]
        G --> H["Install Apex"]
        H --> I["Clone & Install TradeMaster"]
        I --> J["Verify Installation"]
        
        C --> K["Install Docker"]
        K --> L["Build Docker Image"]
        L --> M["Run Docker Container"]
        M --> N["Verify Installation"]
    end
```

Sources: [README.md:65-68](), [installation/requirements.md](), [installation/docker.md]()

## Direct Installation (Linux/Windows/MacOS)

The direct installation method involves creating a conda environment, installing PyTorch, the Apex optimization library, and TradeMaster.

### Step 1: Create and Activate Conda Environment

```bash
conda create --name TradeMaster python=3.9
conda activate TradeMaster
```

### Step 2: Install PyTorch

For CPU-only platforms:
```bash
conda install pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cpuonly -c pytorch
```

For GPU platforms:
```bash
conda install pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cudatoolkit=11.3 -c pytorch
```

### Step 3: Install Apex

Apex is an optimization library for PyTorch:

```bash
pip install packaging mkl
git clone https://github.com/NVIDIA/apex
cd apex
pip install -v --no-cache-dir .
cd ..
```

### Step 4: Clone and Install TradeMaster

```bash
git clone https://github.com/TradeMaster-NTU/TradeMaster.git
cd TradeMaster
pip install -r requirements.txt
```

### Step 5: Verify Installation

To verify the installation was successful, run a sample training script:

```bash
python tools/algorithmic_trading/train.py
```

If the script executes without errors, your installation is successful.

Sources: [installation/requirements.md:5-45]()

## Docker Installation

Docker provides a containerized environment for running TradeMaster, which can help avoid dependency conflicts.

### Step 1: Install Docker

Download and install Docker from the [official website](https://docs.docker.com/engine/install/).

### Step 2: Build Docker Image

Clone the TradeMaster repository and build the Docker image:

```bash
git clone https://github.com/TradeMaster-NTU/TradeMaster.git
cd TradeMaster
docker build -t trademaster:1.0.0 .
```

### Step 3: Run Docker Container

Create a container and run a test script to verify the installation:

```bash
docker images
docker run -it --name trademaster trademaster:1.0.0 /bin/bash
python tools/algorithmic_trading/train.py
```

Sources: [installation/docker.md:1-27](), [Dockerfile:1-45]()

## TradeMaster Architecture Overview

Below is an overview of the TradeMaster system architecture to help you understand what you're installing:

```mermaid
graph TD
    subgraph "TradeMaster Platform Components"
        A["Data Processing Pipeline"] --> B["Market Simulators"]
        B --> C["RL-based Trading Algorithms"]
        C --> D["Evaluation Toolkits"]
        
        E["Market Dynamics Modeling"] --- B
        E --- D
    end
    
    subgraph "Module Relationships"
        F["trademaster/datasets"] --> A
        G["trademaster/environments"] --> B
        H["trademaster/agents"] --> C
        I["trademaster/evaluation"] --> D
        J["trademaster/utils"] --> A
        J --> B
        J --> C
        J --> D
        K["trademaster/imputation"] --> A
        L["trademaster/nets"] --> C
        M["trademaster/optimizers"] --> C
        N["trademaster/trainers"] --> C
    end
```

Sources: [README.md:56-64]()

## Installation Requirements

Here's a detailed table of key dependencies that TradeMaster requires:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.9+ | Base programming language |
| PyTorch | 1.12.1 | Deep learning framework |
| Ray | 1.13.0 | Distributed computing framework for RL |
| TensorFlow | 2.11.0 | Used by some components |
| Pandas | Latest | Data manipulation |
| Matplotlib | Latest | Visualization |
| Gymnasium | Latest | Reinforcement learning environments |
| Scikit-learn | Latest | Machine learning utilities |
| Optuna | Latest | Hyperparameter optimization |
| Flask | Latest | Web API support |

Sources: [requirements.txt:1-33]()

## Trading Tasks and Environments

After installation, TradeMaster provides the following trading tasks and environments:

```mermaid
graph LR
    subgraph "Trading Tasks"
        A["Portfolio Management"]
        B["Algorithmic Trading"]
        C["Order Execution"]
        D["High Frequency Trading"]
    end
    
    subgraph "Environments"
        E["PortfolioManagementEnvironment"]
        F["AlgorithmicTradingEnvironment"]
        G["OrderExecutionEnvironment"]
        H["HighFrequencyTradingEnvironment"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    subgraph "Specialized Implementations"
        E --> E1["EIIE"]
        E --> E2["SARL"]
        E --> E3["DeepTrader"]
        E --> E4["InvestorImitator"]
        F --> F1["DeepScalper"]
        G --> G1["ETEO"]
        G --> G2["PD"]
        H --> H1["DDQN"]
    end
```

Sources: [README.md:119-137]()

## File Structure

TradeMaster has the following key file structure. Understanding this will help you navigate the codebase after installation:

```mermaid
graph TD
    Root["TradeMaster Repository"] --> A["configs"]
    Root --> B["data"]
    Root --> C["docs"]
    Root --> D["tools"]
    Root --> E["trademaster"]
    
    B --> B1["algorithmic_trading"]
    B --> B2["high_frequency_trading"]
    B --> B3["order_execution"]
    B --> B4["portfolio_management"]
    
    D --> D1["algorithmic_trading"]
    D --> D2["data_preprocessor"]
    D --> D3["high_frequency_trading"]
    D --> D4["market_dynamics_labeling"]
    D --> D5["missing_value_imputation"]
    D --> D6["order_execution"]
    D --> D7["portfolio_management"]
    
    E --> E1["agents"]
    E --> E2["datasets"]
    E --> E3["environments"]
    E --> E4["evaluation"]
    E --> E5["imputation"]
    E --> E6["losses"]
    E --> E7["nets"]
    E --> E8["preprocessor"]
    E --> E9["optimizers"]
    E --> E10["trainers"]
    E --> E11["utils"]
```

Sources: [README.md:165-213]()

## Troubleshooting

Here are common issues that may arise during installation and their solutions:

### CUDA Version Mismatch

If you encounter CUDA version mismatch errors, ensure you have the correct CUDA version (11.3) installed and that PyTorch was installed with the correct CUDA version.

### Dependency Conflicts

If you encounter dependency conflicts during installation, consider the following:
- Use a clean conda environment
- Ensure you're using Python 3.9
- Check for package version conflicts in requirements.txt

### Out of Memory Errors

If you encounter OOM (Out of Memory) errors when running models:
- Use a smaller batch size
- Free up system memory by closing other applications
- Consider using a machine with more RAM or a GPU with more VRAM

## Next Steps

After successfully installing TradeMaster, you can:

1. Follow the tutorials in the `tutorial` directory
2. Explore the example configuration files in the `configs` directory
3. Learn about different trading algorithms implemented in the platform
4. Try out the market dynamics modeling tools

For information about training workflows and specific trading tasks, see [Training and Evaluation Workflow](#6).

Sources: [README.md:70-88]()

---

# Page: Market Dynamics Modeling System

# Market Dynamics Modeling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py](configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py)
- [configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py](configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py)
- [configs/_base_/market_dynamics_model/custom/custom/mdm.py](configs/_base_/market_dynamics_model/custom/custom/mdm.py)
- [configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py](configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py)
- [configs/_base_/market_dynamics_model/order_execution/PD_BTC/mdm.py](configs/_base_/market_dynamics_model/order_execution/PD_BTC/mdm.py)
- [configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py](configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py)
- [configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py](configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py)
- [configs/market_dynamics_modeling/djia.py](configs/market_dynamics_modeling/djia.py)
- [configs/market_dynamics_modeling/market_dynamics_modeling.py](configs/market_dynamics_modeling/market_dynamics_modeling.py)
- [deploy/backend_service.py](deploy/backend_service.py)
- [docs/source/tool/EvaluationSandbox_MDM.md](docs/source/tool/EvaluationSandbox_MDM.md)
- [tools/market_dynamics_labeling/run.py](tools/market_dynamics_labeling/run.py)
- [tools/market_dynamics_labeling/run_PM.py](tools/market_dynamics_labeling/run_PM.py)
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py](trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py)
- [trademaster/utils/__init__.py](trademaster/utils/__init__.py)
- [trademaster/utils/labeling_util.py](trademaster/utils/labeling_util.py)
- [trademaster/utils/market_dynamics_modeling_analysis.py](trademaster/utils/market_dynamics_modeling_analysis.py)
- [trademaster/utils/utils.py](trademaster/utils/utils.py)

</details>



The Market Dynamics Modeling System is a specialized component of TradeMaster that analyzes and labels financial time-series data to identify and categorize different market regimes or "dynamics." This system enables users to segment market data based on underlying patterns, which can then be used to train and evaluate trading strategies under specific market conditions. For broader information about the overall TradeMaster platform, see [Overview](#1).

## System Architecture

```mermaid
graph TD
    subgraph "Market Dynamics Modeling System"
        A["Raw Market Data"] --> B["Worker Class"]
        B --> C["Data Preprocessing"]
        C --> D["Segment Identification"]
        D --> E["Segment Merging"]
        E --> F["Dynamic_labeler Class"]
        F --> G["Labeled Market Data"]
        
        H["Configuration Parameters"] --> B
        
        subgraph "Labeling Methods"
            I["Slope-based"]
            J["Quantile-based"]
            K["DTW-based"]
        end
        
        F --- I
        F --- J
        F --- K
        
        G --> L["MarketDynamicsModelingAnalysis"]
        L --> M["Metrics & Visualization"]
    end
    
    subgraph "Integration Points"
        G --> N["Trading Environment"]
        M --> O["Performance Evaluation"]
        G --> P["Market Sandbox"]
    end
```

Sources: [trademaster/utils/labeling_util.py](), [trademaster/utils/market_dynamics_modeling_analysis.py](), [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py]()

## Core Components

### Worker Class

The `Worker` class is the primary engine for processing market data and identifying distinct market patterns. It handles the entire pipeline from data loading to segment identification.

Key functionalities:
- Data preprocessing and filtering
- Turning point detection
- Segment merging based on similarity metrics
- Linear regression for slope calculation
- Visualization of market dynamics

```mermaid
classDiagram
    class Worker {
        +data_dict
        +key_indicator
        +timestamp
        +tic
        +labeling_method
        +merging_metric
        +merging_threshold
        +filter_parameters_calculation()
        +preprocess()
        +fit()
        +label()
        +get_turning_points()
        +plot()
    }
```

Sources: [trademaster/utils/labeling_util.py:68-669]()

### Dynamic_labeler Class

The `Dynamic_labeler` class assigns labels to market segments identified by the `Worker` class. It supports multiple labeling strategies to categorize market dynamics.

```mermaid
classDiagram
    class Dynamic_labeler {
        +labeling_method
        +dynamic_num
        +segments
        +DTW_clustering()
        +get()
    }
```

Sources: [trademaster/utils/labeling_util.py:21-66]()

### Market Dynamics Analysis

The `MarketDynamicsModelingAnalysis` class performs statistical analysis on labeled market segments, calculating key metrics for each market dynamic type.

```mermaid
classDiagram
    class MarketDynamicsModelingAnalysis {
        +data_path
        +key_indicator
        +calculate_mdd_k()
        +calculate_mpp_k()
        +calculate_average_k()
        +save_data_by_dynamics()
        +calculate_metrics()
        +run_analysis()
    }
```

Sources: [trademaster/utils/market_dynamics_modeling_analysis.py:7-319]()

## Labeling Methods

The system supports three distinct labeling methods:

| Method | Description | Best Use Case |
|--------|-------------|---------------|
| Slope-based | Labels segments based on the slope of linear regression lines, categorizing them by rate of change | When direction and magnitude of price movement is most important |
| Quantile-based | Divides segments into quantiles based on their normalized coefficients | When relative performance across all segments matters |
| DTW-based | Uses Dynamic Time Warping to cluster similar patterns regardless of their specific timing | When the shape of price movements matters more than specific rates |

Sources: [trademaster/utils/labeling_util.py:25-46](), [trademaster/utils/labeling_util.py:178-201]()

## Configuration Parameters

The Market Dynamics Modeling System is highly configurable, with numerous parameters to customize the labeling process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data_path` | Path to the raw market data | Required input |
| `method` | Method for segmentation (currently only 'slice_and_merge' is supported) | 'slice_and_merge' |
| `filter_strength` | Strength of the low-pass Butterworth filter for noise reduction | 1 |
| `key_indicator` | Column name of the main price indicator | 'adjcp' |
| `dynamic_number` | Number of distinct market dynamics to identify | 3-5 |
| `min_length_limit` | Minimum allowed length for a market segment | 12-24 ticks |
| `max_length_expectation` | Expected maximum length for a segment | 100-150 ticks |
| `labeling_method` | Method to categorize segments | 'quantile' |
| `merging_threshold` | Threshold for merging similar segments | 0.005-0.03 |
| `merging_dynamic_constraint` | Prevents merging segments from different dynamics if their labels differ by this value | 1 |

Sources: [tools/market_dynamics_labeling/run.py:24-48](), [configs/market_dynamics_modeling/market_dynamics_modeling.py](), [configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py]()

## Workflow Process

The Market Dynamics Modeling workflow follows these steps:

```mermaid
sequenceDiagram
    participant U as User
    participant M as Linear_Market_Dynamics_Model
    participant W as Worker
    participant D as Dynamic_labeler
    participant A as MarketDynamicsModelingAnalysis
    
    U->>M: Configure parameters
    M->>W: Initialize
    W->>W: Preprocess data
    W->>W: Apply filters
    
    W->>W: Find turning points
    Note over W: Points where trend changes direction
    
    W->>W: Calculate segment slopes
    W->>W: Merge short segments
    
    M->>W: Fit
    W->>D: Create labeler
    M->>W: Label
    W->>D: Get dynamic labels
    D-->>W: Return labels
    W-->>M: Return labeled data
    
    M->>W: Generate visualizations
    M->>A: Analyze dynamics
    A->>A: Calculate metrics
    A->>A: Generate statistical plots
    A-->>M: Return analysis results
    
    M-->>U: Return labeled data & visualizations
```

Sources: [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:54-150](), [trademaster/utils/labeling_util.py:398-631]()

## Segment Identification and Merging

The system identifies market segments through these key steps:

1. **Turning point detection**: Identifies points where the price trend changes direction (pct_return crosses zero)
2. **Linear fitting**: Fits a linear regression line to each segment to calculate its slope
3. **Segment merging**: Merges segments that are too short or too similar based on DTW distance

The merging process uses a threshold-based approach with these criteria:
- Segments shorter than `min_length_limit` must be merged
- Segments with DTW distance less than `merging_threshold` may be merged if it improves overall segmentation
- Segments with dynamic label difference greater than `merging_dynamic_constraint` will not be merged

Sources: [trademaster/utils/labeling_util.py:340-401](), [trademaster/utils/labeling_util.py:398-631]()

## Market Dynamics Analysis

After labeling, the system calculates metrics for each market dynamic:

1. **Average slope**: Mean rate of price change within segments
2. **Maximum uptrend characteristics**: 
   - Maximum percentage profit
   - Length of maximum uptrend
   - Percentage of segment in uptrend
3. **Maximum downtrend characteristics**:
   - Maximum drawdown
   - Length of maximum drawdown
   - Percentage of segment in downtrend
4. **Length distribution**: Statistical distribution of segment lengths by dynamic type

The system visualizes these metrics to provide insights into the characteristics of each market dynamic.

Sources: [trademaster/utils/market_dynamics_modeling_analysis.py:19-296]()

## Integration with Trading Environment

Labeled market dynamics can be used to:

1. **Train specialized agents**: Develop agents optimized for specific market conditions
2. **Evaluate performance across dynamics**: Test how strategies perform in different market regimes
3. **Create targeted trading strategies**: Design strategies that adapt to detected market dynamics

The labeled data includes a `label` column that identifies the market dynamic at each timestamp, allowing for dynamic-specific analysis and strategy development.

Sources: [docs/source/tool/EvaluationSandbox_MDM.md:1-54](), [deploy/backend_service.py:63-189]()

## Visualization Examples

The system generates several types of visualizations:

1. **Labeled time series**: Shows original price data with colored segments indicating different market dynamics
2. **Dynamic metrics boxplots**: Displays statistical distributions of key metrics for each dynamic
3. **Radar plots**: Compares strategy performance across different dynamics

These visualizations help users understand the characteristics of identified market dynamics and evaluate how trading strategies perform under different market conditions.

Sources: [trademaster/utils/market_dynamics_modeling_analysis.py:215-277](), [trademaster/utils/utils.py:352-419]()

## Usage Example

To use the Market Dynamics Modeling system:

1. Configure parameters in a configuration file or through command-line arguments
2. Run the `run.py` script in the `tools/market_dynamics_labeling` directory
3. Review the generated visualizations and metrics
4. Use the labeled data for training or evaluating trading strategies

```
python tools/market_dynamics_labeling/run.py --data_path data/your_data.csv --dynamic_number 5 --labeling_method quantile
```

For evaluation on specific market dynamics:

```
python tools/algorithmic_trading/train.py --task_name dynamics_test --test_dynamic 0
```

Sources: [tools/market_dynamics_labeling/run.py:63-113](), [docs/source/tool/EvaluationSandbox_MDM.md:12-24]()

## Performance Evaluation

The system includes tools to evaluate trading strategy performance across different market dynamics:

1. **Dynamic-specific testing**: Test strategies on data with specific dynamic labels
2. **Radar plot visualization**: Compare strategy performance across metrics like Sharpe ratio, max drawdown, and volatility
3. **Baseline comparison**: Compare against baseline strategies (Do Nothing, Blind Buy, Buy and Hold)

This allows users to understand how their strategies perform in specific market conditions and identify areas for improvement.

Sources: [trademaster/utils/utils.py:222-351](), [docs/source/tool/EvaluationSandbox_MDM.md:30-40]()

---

# Page: Market Dynamics Labeling

# Market Dynamics Labeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py](configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py)
- [configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py](configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py)
- [configs/_base_/market_dynamics_model/custom/custom/mdm.py](configs/_base_/market_dynamics_model/custom/custom/mdm.py)
- [configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py](configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py)
- [configs/_base_/market_dynamics_model/order_execution/PD_BTC/mdm.py](configs/_base_/market_dynamics_model/order_execution/PD_BTC/mdm.py)
- [configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py](configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py)
- [configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py](configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py)
- [trademaster/utils/labeling_util.py](trademaster/utils/labeling_util.py)

</details>



## Purpose and Overview

This page documents the Market Dynamics Labeling system in TradeMaster, which is responsible for identifying and categorizing different market states from financial time series data. This component is critical for characterizing market behaviors and is used by both market simulators and evaluation toolkits. For information about the overall Market Dynamics Modeling System, see [Market Dynamics Modeling System](#2).

The Market Dynamics Labeling system provides methods to segment financial time series data and classify each segment into distinct market dynamics states, enabling strategy evaluation under different market conditions.

Sources: [trademaster/utils/labeling_util.py:1-21]()

## System Architecture

The Market Dynamics Labeling system consists of two primary classes that work together to process, segment, and label financial time series data:

```mermaid
flowchart TD
    A["Financial Data"] --> B["Worker"]
    B --> C["Preprocessing"]
    C --> D["Segmentation"]
    D --> E["Dynamic_labeler"]
    E --> F["Labeled Market Data"]
    
    subgraph "Worker Class"
        C
        D
        G["Filtering"]
        H["Turning Point Detection"]
        I["Segment Merging"]
        J["Linear Regression"]
    end
    
    subgraph "Dynamic_labeler Class"
        K["Slope-based Labeling"]
        L["Quantile-based Labeling"]
        M["DTW-based Labeling"]
    end
    
    C --> G
    G --> H
    H --> I
    I --> J
    E --> K
    E --> L
    E --> M
```

Sources: [trademaster/utils/labeling_util.py:21-66](), [trademaster/utils/labeling_util.py:68-202]()

## Worker Class

The `Worker` class is responsible for data processing, segmentation, and preparation for labeling. It is the primary interface for the Market Dynamics Labeling system.

### Initialization and Configuration

The `Worker` class is initialized with parameters that control the data processing and segmentation behavior:

```mermaid
classDiagram
    class Worker {
        +__init__(data_path, method, filter_strength, key_indicator, timestamp, tic, labeling_method, min_length_limit, merging_threshold, merging_metric, merging_dynamic_constraint)
        +filter_parameters_calculation(filter_strength)
        +preprocess(data_path)
        +fit(dynamic_number, max_length_expectation, min_length_limit)
        +label(parameters, work_dir)
        +get_turning_points(data_ori, tic, max_length_expectation)
        +get_label(data, turning_points, low, high, normalized_coef_list, tic, dynamic_num, labeling_method)
    }
```

Key parameters include:
- `data_path`: Path to the financial data file
- `method`: Method for segmentation (currently only 'slice_and_merge' is supported)
- `filter_strength`: Strength of the low-pass filter applied to the data
- `labeling_method`: Method for labeling segments ('slope', 'quantile', or 'DTW')
- `min_length_limit`: Minimum length of a segment
- `merging_threshold`: Threshold for merging segments
- `merging_dynamic_constraint`: Constraint on merging segments with different dynamics

Sources: [trademaster/utils/labeling_util.py:68-95]()

### Data Preprocessing

The preprocessing phase involves:

1. Loading the financial data
2. Computing percentage returns
3. Applying a Butterworth low-pass filter to reduce noise
4. Computing filtered percentage returns

```mermaid
flowchart LR
    A["Raw Financial Data"] --> B["Load Data"]
    B --> C["Calculate Percentage Returns"]
    C --> D["Apply Butterworth Filter"]
    D --> E["Calculate Filtered Returns"]
    E --> F["Processed Data"]
```

Sources: [trademaster/utils/labeling_util.py:203-225](), [trademaster/utils/labeling_util.py:304-321]()

### Segmentation Process

The segmentation process involves:

1. Identifying turning points in the filtered data
2. Merging small segments if they don't meet the minimum length constraint
3. Computing linear regression coefficients for each segment
4. Further merging segments based on similarity metrics and thresholds

```mermaid
flowchart TD
    A["Processed Data"] --> B["Find Turning Points"]
    B --> C["Merge Small Segments"]
    C --> D["Calculate Linear Regression Coefficients"]
    D --> E["Calculate Normalized Coefficients"]
    E --> F["Further Segment Merging"]
    F --> G["Final Segments with Coefficients"]
    
    subgraph "Merging Decision Process"
        H["Calculate Distance Between Segments"]
        I["Check Distance < Threshold"]
        J["Check Dynamic Constraint"]
        K["Merge Segments"]
    end
    
    F --> H
    H --> I
    I --> J
    J --> K
    K --> F
```

Sources: [trademaster/utils/labeling_util.py:340-631]()

## Dynamic_labeler Class

The `Dynamic_labeler` class is responsible for assigning market state labels to the segments produced by the `Worker` class.

```mermaid
classDiagram
    class Dynamic_labeler {
        +__init__(labeling_method, dynamic_num, low, high, normalized_coef_list, data, turning_points)
        +DTW_clustering(data)
        +get(coef)
    }
```

The class supports three labeling methods:

1. **Slope-based Labeling**:
   - Labels segments based on the slope of linear regression
   - Uses thresholds `low` and `high` to categorize slopes into `dynamic_num` categories

2. **Quantile-based Labeling**:
   - Divides segments into `dynamic_num` categories based on quantiles of normalized coefficients
   - No explicit thresholds needed as they are derived from the data

3. **DTW-based Labeling**:
   - Uses Time Series K-Means clustering with Dynamic Time Warping distance
   - Groups similar segments into `dynamic_num` clusters

Sources: [trademaster/utils/labeling_util.py:21-66]()

## Labeling Workflow

The complete labeling workflow combines the `Worker` and `Dynamic_labeler` classes:

```mermaid
flowchart TD
    A["Input Financial Data"] --> B["Worker.preprocess()"]
    B --> C["Worker.fit()"]
    C --> D["Worker.label()"]
    D --> E["Labeled Market Data"]
    
    subgraph "Worker.fit()"
        F["Find Turning Points"]
        G["Calculate Coefficients"]
        H["Segment Merging"]
    end
    
    subgraph "Worker.label()"
        I["Create Dynamic_labeler"]
        J["Apply Labeling Method"]
        K["Generate Labels"]
    end
    
    C --> F
    F --> G
    G --> H
    
    D --> I
    I --> J
    J --> K
```

Sources: [trademaster/utils/labeling_util.py:108-177](), [trademaster/utils/labeling_util.py:178-202]()

## Configuration Options

The Market Dynamics Labeling system is highly configurable through configuration files. Here's a table of key configuration parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `data_path` | Path to the financial data file | Path string |
| `filter_strength` | Strength of the low-pass filter | 1 |
| `slope_interval` | Range of slopes for slope-based labeling | [-0.05, 0.05] |
| `dynamic_number` | Number of distinct market states | 3-5 |
| `max_length_expectation` | Expected maximum segment length | 24-150 |
| `labeling_method` | Method for labeling segments | 'slope', 'quantile', 'DTW' |
| `min_length_limit` | Minimum length of a segment | 12 |
| `merging_metric` | Metric for segment similarity | 'DTW_distance' |
| `merging_threshold` | Threshold for merging segments | 0.001-0.005 |
| `merging_dynamic_constraint` | Constraint on merging segments with different dynamics | 1 |

Different trading scenarios have specific configurations:

- Portfolio Management: Uses a quantile-based approach with 5 dynamic states
- Algorithmic Trading: Similar to portfolio management but with adjusted slope intervals
- Order Execution: Has stricter merging thresholds for more precise segmentation

Sources: [configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py:1-19](), [configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py:1-19](), [configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py:1-19]()

## Implementation Details

### Turning Point Detection

Turning points are identified where the sign of filtered percentage returns changes:

```python
def find_index_of_turning(self, data):
    turning_points = [0]
    data = data.reset_index(drop=True)
    for i in range(data['pct_return_filtered'].size - 1):
        if data['pct_return_filtered'][i] * data['pct_return_filtered'][i + 1] < 0:
            turning_points.append(i + 1)
    if turning_points[-1] != data['pct_return_filtered'].size:
        turning_points.append(data['pct_return_filtered'].size)
    return turning_points
```

Sources: [trademaster/utils/labeling_util.py:340-349]()

### Segment Distance Calculation

For merging decisions, the system calculates the distance between segments using Dynamic Time Warping:

```python
def calculate_dtw_distance(self, seg1, seg2, max_sample_number=3):
    # Determine which segment is longer
    if len(seg1) > len(seg2):
        longer = seg1
        shorter = seg2
    else:
        longer = seg2
        shorter = seg1
    
    # Calculate step size and slice length
    step_size = max(1, math.floor((len(longer) - len(shorter)) / max_sample_number))
    slice_length = len(shorter)
    
    # Calculate DTW distances by sliding the shorter segment over the longer one
    distances = []
    for i in range(0, len(longer) - len(shorter), step_size):
        distance, paths = fastdtw(shorter, longer[i:i + slice_length])
        distances.append(distance)
    
    # Normalize the distance
    return np.mean(distances) / (slice_length * np.mean(shorter))
```

Sources: [trademaster/utils/labeling_util.py:372-396]()

## Usage in TradeMaster

The Market Dynamics Labeling system is primarily used for:

1. **Market State Identification**: Identifying different market regimes such as bullish, bearish, or sideways markets
2. **Strategy Evaluation**: Evaluating trading strategies under different market conditions
3. **Market Dynamics Visualization**: Visualizing market dynamics for analysis

The labeled market data provides a foundation for the evaluation sandbox (see [Evaluation Sandbox](#2.2)) and performance visualization tools (see [Performance Visualization](#2.3)).

Sources: [trademaster/utils/labeling_util.py:633-671]()

## Common Configurations for Different Trading Tasks

Different trading tasks require specific labeling configurations:

### Portfolio Management

```python
market_dynamics_model = dict(
    data_path="data/portfolio_management/exchange/data.csv",
    filter_strength=1,
    slope_interval=[-0.05,0.05],
    dynamic_number=5,
    max_length_expectation=100,
    labeling_method='quantile',
    min_length_limit=12,
    merging_metric='DTW_distance',
    merging_threshold=0.005,
    merging_dynamic_constraint=1
)
```

### Algorithmic Trading

```python
market_dynamics_model = dict(
    data_path="data/algorithmic_trading/FX/data.csv",
    filter_strength=1,
    slope_interval=[-0.05,0.05],
    dynamic_number=5,
    max_length_expectation=100,
    labeling_method='quantile',
    min_length_limit=12,
    merging_metric='DTW_distance',
    merging_threshold=0.005,
    merging_dynamic_constraint=1
)
```

### Order Execution

```python
market_dynamics_model = dict(
    data_path="data/order_execution/BTC/data.csv",
    filter_strength=1,
    slope_interval=[-0.01,0.01],
    dynamic_number=5,
    max_length_expectation=150,
    labeling_method='quantile',
    min_length_limit=12,
    merging_metric='DTW_distance',
    merging_threshold=0.001,
    merging_dynamic_constraint=1
)
```

Sources: [configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py:1-19](), [configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py:1-19](), [configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py:1-19]()

---

# Page: Evaluation Sandbox

# Evaluation Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/market_dynamics_modeling/djia.py](configs/market_dynamics_modeling/djia.py)
- [configs/market_dynamics_modeling/market_dynamics_modeling.py](configs/market_dynamics_modeling/market_dynamics_modeling.py)
- [deploy/backend_service.py](deploy/backend_service.py)
- [docs/source/tool/EvaluationSandbox_MDM.md](docs/source/tool/EvaluationSandbox_MDM.md)
- [docs/source/tool/TradeMaster_Sandbox_whitepaper.pdf](docs/source/tool/TradeMaster_Sandbox_whitepaper.pdf)
- [docs/source/tool/example_figs/Radar_plot.png](docs/source/tool/example_figs/Radar_plot.png)
- [figure/architecture.jpg](figure/architecture.jpg)
- [figure/visualization/plot1.jpg](figure/visualization/plot1.jpg)
- [figure/visualization/plot2.jpg](figure/visualization/plot2.jpg)
- [requirements.txt](requirements.txt)
- [tools/market_dynamics_labeling/run.py](tools/market_dynamics_labeling/run.py)
- [tools/market_dynamics_labeling/run_PM.py](tools/market_dynamics_labeling/run_PM.py)
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py](trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py)
- [trademaster/utils/__init__.py](trademaster/utils/__init__.py)
- [trademaster/utils/market_dynamics_modeling_analysis.py](trademaster/utils/market_dynamics_modeling_analysis.py)
- [trademaster/utils/utils.py](trademaster/utils/utils.py)

</details>



The TradeMaster Evaluation Sandbox is a comprehensive tool for modeling market dynamics, evaluating trading strategies under specific market conditions, and visualizing performance results. It provides a controlled environment where researchers and traders can test how their trading algorithms perform under different market dynamics. For detailed information about performance visualization specifically, see [Performance Visualization](#2.3).

## Architecture Overview

The Evaluation Sandbox is integrated with the broader TradeMaster platform as shown in the following diagram:

```mermaid
graph TD
    subgraph "TradeMaster Platform"
        MDM["Market Dynamics Modeling System"]
        ES["Evaluation Sandbox"]
        TS["Trading Strategies/Agents"]
        VP["Visualization Pipeline"]
        
        MDM --> ES
        TS --> ES
        ES --> VP
    end
    
    subgraph "User Interaction"
        CFG["Configuration Files"]
        RSLT["Evaluation Results"]
        
        CFG --> ES
        ES --> RSLT
    end
    
    subgraph "Data Flow"
        RD["Raw Market Data"]
        LD["Labeled Market Data"]
        PM["Performance Metrics"]
        
        RD --> MDM
        MDM --> LD
        LD --> ES
        ES --> PM
        PM --> VP
    end
```

Sources: [README.md:91-97](), [docs/source/tool/EvaluationSandbox_MDM.md:1-10]()

## Market Dynamics Modeling

The Evaluation Sandbox includes a Market Dynamics Modeling (MDM) component that labels raw market data with interpretable and controllable dynamics. This enables users to evaluate how trading strategies perform under specific market conditions.

### Modeling Process

The modeling process follows these steps:

```mermaid
flowchart TD
    A["Raw Market Data"] --> B["Worker"]
    B --> C["Data Preprocessing"]
    C --> D["Dynamic_labeler"]
    D --> E["Labeled Market Data"]
    
    F["Configuration Parameters"] --> B
    
    subgraph "Labeling Methods"
        G["slope-based Labeling"]
        H["quantile-based Labeling"]
        I["DTW-based Labeling"]
    end
    
    D --> G
    D --> H
    D --> I
    
    E --> J["Market Segments Categorization"]
    J --> K["Dynamics Analysis"]
```

Sources: [tools/market_dynamics_labeling/run.py:62-100](), [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:14-151]()

### Slice and Merge Model

The Evaluation Sandbox implements a "Slice and Merge" approach for market dynamics modeling:

1. **Slicing**: Time series data is sliced based on market trends and indicators
2. **Labeling**: Each slice is labeled using the configured method (quantile, slope, or DTW)
3. **Merging**: Similar segments are merged according to metric thresholds
4. **Analysis**: Statistical characteristics of each dynamics category are calculated

This process is implemented in the `Linear_Market_Dynamics_Model` class, which provides methods for data processing, labeling, and analysis.

Sources: [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:54-150]()

## Configuration Parameters

The Evaluation Sandbox can be configured through various parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `data_path` | Path to market data file | Depends on dataset |
| `dynamic_number` | Number of market dynamics to model | 5 |
| `min_length_limit` | Minimum length of each slice | 60 |
| `filter_strength` | Strength of low-pass filter | 1 |
| `max_length_expectation` | Maximum length for slice merging | 3600 |
| `key_indicator` | Key feature for dynamics modeling | 'bid1_price' |
| `timestamp` | Column name for timestamp | 'timestamp' |
| `tic` | Column name for asset identifier | Depends on dataset |
| `labeling_method` | Method for dynamics labeling | 'quantile' |
| `merging_metric` | Metric for slice merging | 'DTW_distance' |
| `merging_threshold` | Threshold for slice merging | 0.0003 |
| `merging_dynamic_constraint` | Constraint on merging segments | 1 |

Sources: [configs/market_dynamics_modeling/market_dynamics_modeling.py:1-24](), [docs/source/tool/EvaluationSandbox_MDM.md:29-31]()

## Evaluation Process

### Testing Strategies Under Specific Dynamics

Once market data is labeled with dynamics, the Evaluation Sandbox allows testing trading strategies under specific market dynamics:

```mermaid
flowchart LR
    A["Labeled Market Data"] --> B["Dynamics Selection"]
    C["Trading Agent"] --> D["Environment Builder"]
    B --> D
    D --> E["Simulation Environment"]
    C --> E
    E --> F["Performance Evaluation"]
    F --> G["Metrics Calculation"]
    G --> H["Score Normalization"]
    H --> I["Visualization"]
    
    subgraph "Baselines"
        J["Do Nothing"]
        K["Blind Buy"]
        L["Buy and Hold"]
    end
    
    J --> F
    K --> F
    L --> F
```

Sources: [docs/source/tool/EvaluationSandbox_MDM.md:19-23](), [trademaster/utils/utils.py:222-351]()

### Scoring System

The Evaluation Sandbox uses a normalized scoring system to compare trading strategies:

1. **Baseline Strategies**: 
   - "Do Nothing" policy is assigned a score of 0
   - "Blind Buy" policy is assigned a score of 50 (or -50 if worse than "Do Nothing")

2. **Metrics Evaluated**:
   - Profitability metrics: Excess Profit, Sharpe Ratio, Calmar Ratio, Sortino Ratio
   - Risk control metrics: Volatility, Maximum Drawdown

3. **Score Calculation**:
   - Scores are normalized based on a normal distribution
   - Final scores range from -100 to 100

Sources: [trademaster/utils/utils.py:272-351](), [docs/source/tool/EvaluationSandbox_MDM.md:32-38]()

## Visualization Tools

The Evaluation Sandbox provides visualization tools for analyzing trading strategy performance across different market dynamics.

### Radar Plot Visualization

A key visualization is the radar plot that displays different performance metrics:

```mermaid
flowchart TD
    subgraph "Performance Metrics"
        A["Excess Profit"]
        B["Sharpe Ratio"]
        C["Calmar Ratio"]
        D["Sortino Ratio"]
        E["Volatility"]
        F["Max Drawdown"]
    end
    
    subgraph "Composite Metrics"
        G["Profitability Score"]
        H["Risk Control Score"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    
    E --> H
    F --> H
    
    G --> I["PRIDE-Star Visualization"]
    H --> I
    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
```

The visualization is implemented using Plotly and represents performance metrics on a radar chart. Each metric is scored between -100 and 100, with the Profitability and Risk Control scores displayed as separate sections.

Sources: [trademaster/utils/utils.py:353-419](), [docs/source/tool/EvaluationSandbox_MDM.md:25-29]()

### Market Dynamics Analysis Visualization

The Evaluation Sandbox also provides visualizations for analyzing the characteristics of different market dynamics:

```mermaid
flowchart TD
    A["Labeled Market Data"] --> B["MarketDynamicsModelingAnalysis"]
    B --> C["Metrics Calculation"]
    C --> D["Visualization Generation"]
    
    subgraph "Metrics"
        E["Average Slope"]
        F["Average Length"]
        G["Max Uptrend Length"]
        H["Max Downtrend Length"]
        I["Max Uptrend"]
        J["Max Downtrend"]
    end
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    
    E --> D
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
    
    D --> K["Box Plots"]
    D --> L["CSV Reports"]
```

Sources: [trademaster/utils/market_dynamics_modeling_analysis.py:7-317]()

## Usage Guide

### Basic Workflow

1. **Configure Market Dynamics Modeling**:
   - Edit parameters in `market_dynamics_modeling.py` configuration file
   - Adjust parameters to get the desired dynamics labeling

2. **Run Market Dynamics Modeling**:
   - Execute the `run.py` script to label market data with dynamics
   - Review visualization outputs to validate dynamics

3. **Test Strategies Under Specific Dynamics**:
   - Update the `test_style_path` in configuration files to point to labeled dataset
   - Run trainer with specific dynamics: `python tools/algorithmic_trading/train.py --task_name dynamics_test --test_dynamic 0`

4. **Analyze Results**:
   - Review radar plots and performance metrics
   - Compare strategy performance across different market dynamics

Sources: [docs/source/tool/EvaluationSandbox_MDM.md:12-23](), [tools/market_dynamics_labeling/run.py:63-114]()

### Backend Service Integration

The Evaluation Sandbox is integrated with TradeMaster's backend service, which provides a web interface for configuring and running market dynamics modeling and evaluation.

The backend service handles:
- Configuration parameter management
- Data processing and execution
- Result visualization and reporting
- Session management for different experiments

Sources: [deploy/backend_service.py:598-636]()

## Example Output

When running an evaluation, the Evaluation Sandbox generates several outputs:

1. Labeled dataset with market dynamics
2. Visualization of market dynamics characteristics
3. Radar plots for strategy performance
4. CSV reports with detailed metrics
5. Trading logs with decision analysis

These outputs help users understand both the market dynamics and how their trading strategies perform under different conditions.

Sources: [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:138-148](), [trademaster/utils/utils.py:419-450]()

---

# Page: Performance Visualization

# Performance Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/market_dynamics_modeling/djia.py](configs/market_dynamics_modeling/djia.py)
- [configs/market_dynamics_modeling/market_dynamics_modeling.py](configs/market_dynamics_modeling/market_dynamics_modeling.py)
- [deploy/backend_service.py](deploy/backend_service.py)
- [docs/source/tool/EvaluationSandbox_MDM.md](docs/source/tool/EvaluationSandbox_MDM.md)
- [figure/visualization/diversity_heatmap.jpg](figure/visualization/diversity_heatmap.jpg)
- [figure/visualization/net_value_curve.jpg](figure/visualization/net_value_curve.jpg)
- [figure/visualization/performance_profile.jpg](figure/visualization/performance_profile.jpg)
- [figure/visualization/rank_distribution.jpg](figure/visualization/rank_distribution.jpg)
- [figure/visualization/tsne.jpg](figure/visualization/tsne.jpg)
- [tools/market_dynamics_labeling/run.py](tools/market_dynamics_labeling/run.py)
- [tools/market_dynamics_labeling/run_PM.py](tools/market_dynamics_labeling/run_PM.py)
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py](trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py)
- [trademaster/utils/__init__.py](trademaster/utils/__init__.py)
- [trademaster/utils/market_dynamics_modeling_analysis.py](trademaster/utils/market_dynamics_modeling_analysis.py)
- [trademaster/utils/utils.py](trademaster/utils/utils.py)

</details>



This page describes the performance visualization tools available in TradeMaster for analyzing and comparing trading strategy performance. These visualization utilities help users understand how trading strategies perform across different metrics and market conditions, with a particular focus on performance within different market dynamics.

For information about the Market Dynamics Modeling system that classifies market conditions, see [Market Dynamics Modeling System](#2).

## Overview

The TradeMaster platform provides powerful visualization tools to help users evaluate trading strategies through various metrics and comparative analysis. These visualizations bridge quantitative performance metrics with intuitive graphical representations, allowing for quick analysis of strategy behavior across different market conditions.

Key visualization capabilities include:
- Performance metric radar charts
- Strategy performance comparison against baselines
- Trading decision logs and visualizations
- Market dynamics performance breakdown

Sources: [trademaster/utils/utils.py:350-420](). [docs/source/tool/EvaluationSandbox_MDM.md:26-29]().

## Performance Metrics Visualization Architecture

The performance visualization system interacts with multiple components of the TradeMaster platform to collect, process, and visualize performance data.

```mermaid
flowchart TD
    subgraph "Performance Data Sources"
        A["Trading Strategy Results"] --> D
        B["Market Dynamics Labels"] --> D
        C["Baseline Strategies"] --> D
    end
    
    subgraph "Performance Processing"
        D["evaluate_metrics()"] --> E["Metric Calculation"]
        E --> F["calculate_radar_score()"]
        E --> G["create_radar_score_baseline()"]
    end
    
    subgraph "Visualization Outputs"
        F --> H["plot_radar_chart()"]
        E --> I["plot_metric_against_baseline()"]
        A --> J["plot_log_trading_decision_on_market()"]
    end
    
    subgraph "Analysis Tools"
        H --> K["Strategy Radar Profile"]
        I --> L["Comparative Performance Curves"]
        J --> M["Trading Decision Analysis"]
    end
```

Sources: [trademaster/utils/utils.py:222-351](). [trademaster/utils/utils.py:453-599]().

## Core Metrics Calculation

TradeMaster calculates several key performance metrics to evaluate trading strategies:

| Metric | Description | Calculation |
|--------|-------------|-------------|
| Excess Profit | Additional profit above benchmark | Calculated as difference between strategy returns and benchmark |
| Total Return (TR) | Overall return on investment | `(final_assets / initial_assets) - 1` |
| Sharpe Ratio | Risk-adjusted return | `mean(daily_returns) * sqrt(time_scale_factor) / std(daily_returns)` |
| Volatility | Price fluctuation measure | Standard deviation of daily returns |
| Max Drawdown (MDD) | Largest peak-to-trough decline | `max((max(total_assets) - total_assets) / max(total_assets))` |
| Calmar Ratio (CR) | Return relative to drawdown | `sum(daily_returns) / max_drawdown` |
| Sortino Ratio | Return adjusted for downside risk | `sum(daily_returns) / std(negative_returns) / sqrt(len(daily_returns))` |

These metrics are calculated by the `evaluate_metrics()` function, which processes the performance data from trading strategies.

Sources: [trademaster/utils/utils.py:222-272]().

## Radar Chart Visualization

The radar chart is one of the primary visualization tools for comparing strategy performance across multiple metrics simultaneously.

```mermaid
flowchart LR
    subgraph "Radar Chart Generation"
        A["Strategy Performance Data"] --> B["evaluate_metrics()"]
        C["Baseline Strategies"] --> D["create_radar_score_baseline()"]
        B --> E["calculate_radar_score()"]
        D --> E
        E --> F["plot_radar_chart()"]
        F --> G["Radar Visualization"]
    end
    
    subgraph "Radar Chart Components" 
        G --> H["Profitability Metrics"]
        G --> I["Risk Control Metrics"]
        H --- J["Excess Profit"]
        H --- K["Sharp Ratio"]
        H --- L["Calmar Ratio"]
        H --- M["Sortino Ratio"]
        I --- N["Volatility"]
        I --- O["Max Drawdown"]
    end
```

The radar chart displays metrics on a normalized scale (typically -100 to 100), where:
- 0 represents the performance of a "Do Nothing" strategy
- 50 represents the performance of a "Blind Buy" strategy (or -50 if worse than "Do Nothing")
- Other scores are calculated based on a normal distribution assumption

This visualization allows for quick identification of a strategy's strengths and weaknesses across multiple performance dimensions.

Sources: [trademaster/utils/utils.py:353-420](). [docs/source/tool/EvaluationSandbox_MDM.md:26-29]().

## Scoring System

TradeMaster uses a unique scoring system to normalize performance metrics across different strategies and market conditions.

```mermaid
flowchart TD
    A["Raw Performance Metrics"] --> B["create_radar_score_baseline()"]
    B -- "Reference Metrics" --> C["calculate_radar_score()"]
    D["Test Strategy Metrics"] --> C
    C -- "Normalized Scores" --> E["plot_radar_chart()"]

    subgraph "Baseline Strategies"
        F["Do_Nothing Strategy\n(Score 0)"]
        G["Blind_Bid Strategy\n(Score 50)"]
    end
    
    subgraph "Metrics Distribution"
        H["Normal Distribution\nModel"]
        I["Sigma Calculation"]
    end
    
    F --> B
    G --> B
    H --> C
    I --> C
```

The scoring system works as follows:

1. The `create_radar_score_baseline()` function processes two baseline strategies:
   - "Do Nothing" strategy (score 0)
   - "Blind Buy" strategy (score 50, or -50 if worse than "Do Nothing")

2. The system calculates sigma values for metrics distribution based on these baselines

3. The `calculate_radar_score()` function then normalizes the strategy's metrics using these sigma values and a normal distribution model

4. For profit metrics (Excess Profit, Sharpe Ratio, Calmar Ratio, Sortino Ratio): higher is better
5. For risk metrics (Volatility, Max Drawdown): lower is better

This normalized scoring allows for fair comparison between strategies across different metrics and market conditions.

Sources: [trademaster/utils/utils.py:274-351](). [docs/source/tool/EvaluationSandbox_MDM.md:30-36]().

## Strategy Performance Comparison

TradeMaster provides tools to compare strategy performance against benchmarks using time-series visualization.

```mermaid
flowchart LR
    subgraph "Strategy Comparison"
        A["Strategy\nTotal Assets"] --> C
        B["Buy-and-Hold\nBaseline"] --> C
        C["plot_metric_against_baseline()"] --> D["Performance Curve"]
    end
    
    subgraph "Performance Analysis"
        D --> E["Relative Performance"]
        D --> F["Volatility Analysis"]
        D --> G["Trend Analysis"]
    end
```

The `plot_metric_against_baseline()` function visualizes a strategy's performance alongside a "Buy and Hold" baseline, normalizing both to start from the same initial value. This allows for clear visual comparison of performance trajectories, highlighting:

- Periods of outperformance/underperformance
- Volatility differences
- Strategy behavior during different market phases

Sources: [trademaster/utils/utils.py:453-482]().

## Trading Decision Analysis

For deeper analysis of strategy behavior, TradeMaster provides tools to visualize actual trading decisions alongside market data.

```mermaid
flowchart TD
    subgraph "Trading Decision Analysis"
        A["Market Data"] --> D
        B["Buy Trade Points"] --> D
        C["Sell Trade Points"] --> D
        D["plot_log_trading_decision_on_market()"] --> E["Trading Decision Visualization"]
    end
    
    subgraph "Analysis Capabilities"
        E --> F["Decision Timing Analysis"]
        E --> G["Market Context Analysis"]
        E --> H["Strategy Behavior Patterns"]
        E --> I["Trading Log CSV Export"]
    end
```

The `plot_log_trading_decision_on_market()` function creates visualizations that overlay trading decisions on market data, enabling analysis of:

- Trading decision timing relative to market movements
- Strategy responsiveness to market changes
- Patterns in buying/selling behavior
- Potential overfitting or timing issues

The function can also export a complete trading log CSV for further analysis.

Sources: [trademaster/utils/utils.py:483-599]().

## Market Dynamics Performance Analysis

A key feature of TradeMaster is the ability to analyze strategy performance across different market dynamics identified by the Market Dynamics Modeling system.

```mermaid
flowchart TD
    subgraph "Market Dynamics Analysis"
        A["Labeled Market Data"] --> B["MarketDynamicsModelingAnalysis"]
        B -- "Segmented Data" --> C["calculate_metrics()"]
        C --> D["Statistical Analysis"]
        D --> E["Market Dynamics Visualization"]
    end
    
    subgraph "Dynamics Metrics"
        E --> F["Average Slope"]
        E --> G["Average Length"]
        E --> H["Max Uptrend Length"]
        E --> I["Max Downtrend Length"]
        E --> J["Average Max Uptrend"]
        E --> K["Average Max Downtrend"]
    end
```

The `MarketDynamicsModelingAnalysis` class provides tools to:

1. Segment market data by identified dynamics
2. Calculate statistical properties for each dynamic
3. Visualize the characteristics of different market dynamics
4. Evaluate strategy performance within each market dynamic

This enables traders to understand how their strategies perform under specific market conditions, identify weaknesses, and optimize for particular market dynamics.

Sources: [trademaster/utils/market_dynamics_modeling_analysis.py:7-216](). [trademaster/utils/market_dynamics_modeling_analysis.py:215-277]().

## Evaluation Sandbox Integration

The performance visualization tools are integrated with the TradeMaster Evaluation Sandbox, allowing for systematic evaluation of trading strategies.

```mermaid
flowchart TD
    subgraph "Evaluation Sandbox Workflow"
        A["Market Dynamics\nModeling"] --> B["Labeled Dataset"]
        B --> C["Strategy Testing\nOn Specific Dynamics"]
        C --> D["Performance Metrics\nCalculation"]
        D --> E["Radar Chart\nVisualization"]
        D --> F["Comparative\nPerformance Analysis"]
    end
    
    subgraph "Test Command"
        G["python tools/algorithmic_trading/train.py\n--task_name dynamics_test\n--test_dynamic 0"]
    end
    
    G --> C
```

The Evaluation Sandbox workflow allows users to:

1. Model market dynamics on datasets
2. Test trading policies on specific market dynamics
3. Generate performance visualizations and reports
4. Compare policy performance across different market conditions

This workflow enables systematic evaluation and refinement of trading strategies for different market scenarios.

Sources: [docs/source/tool/EvaluationSandbox_MDM.md:11-29](). [deploy/backend_service.py:598-693]().

## Usage Examples

### Creating Radar Charts for Strategy Evaluation

To create a radar chart visualization of a trading strategy's performance:

1. First obtain baseline scores using `create_radar_score_baseline()`
2. Calculate radar scores for your strategy using `calculate_radar_score()`
3. Visualize the scores using `plot_radar_chart()`

The radar chart will display both profitability metrics (Excess Profit, Sharp Ratio, Calmar Ratio, Sortino Ratio) and risk control metrics (Volatility, Max Drawdown) in a normalized format.

### Analyzing Trading Decisions

To analyze specific trading decisions:

1. Collect market feature data and trading decision points
2. Use `plot_log_trading_decision_on_market()` to visualize trading decisions overlaid on market data
3. Export the trading log for detailed analysis

### Evaluating Performance Across Market Dynamics

To evaluate how a strategy performs across different market dynamics:

1. Use the Market Dynamics Modeling system to label your dataset
2. Run your strategy specifically on data with a certain dynamic label
3. Use performance visualization tools to analyze results
4. Compare performance across different dynamics

Sources: [docs/source/tool/EvaluationSandbox_MDM.md:19-29](). [tools/market_dynamics_labeling/run.py:62-110]().

## Integration with Other TradeMaster Components

The Performance Visualization system integrates with multiple components of the TradeMaster platform:

```mermaid
flowchart TD
    subgraph "TradeMaster Platform"
        A["Performance\nVisualization"] <--> B["Market Dynamics\nModeling"]
        A <--> C["Trading Environments"]
        A <--> D["RL-based Trading\nAlgorithms"]
        A <--> E["Evaluation Sandbox"]
        B <--> E
    end
    
    subgraph "Workflow Integration"
        F["Model Market\nDynamics"] --> G["Train Trading\nStrategies"]
        G --> H["Test Strategies on\nSpecific Dynamics"]
        H --> I["Visualize\nPerformance"]
        I --> J["Refine\nStrategies"]
        J --> G
    end
```

The Performance Visualization component works closely with:

1. **Market Dynamics Modeling**: To understand performance in different market conditions
2. **Trading Environments**: To collect performance data from simulations
3. **RL-based Trading Algorithms**: To analyze agent behavior and decisions
4. **Evaluation Sandbox**: To provide systematic evaluation tools

This integration facilitates a complete workflow from market analysis to strategy refinement.

Sources: [deploy/backend_service.py:58-693](). [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:13-151]().

## Conclusion

TradeMaster's Performance Visualization tools provide a comprehensive suite for analyzing trading strategy performance across multiple dimensions. From high-level radar charts to detailed trading decision logs, these visualizations help users understand strategy behavior, identify strengths and weaknesses, and optimize for specific market conditions.

Key benefits include:
- Normalized comparison across different strategies
- Detailed analysis of trading decisions
- Performance breakdown by market dynamics
- Integration with the broader TradeMaster evaluation framework

By leveraging these visualization tools, users can develop more robust trading strategies that perform well across diverse market conditions.

---

# Page: Trading Environments

# Trading Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/backend_service_test.py](deploy/backend_service_test.py)
- [tools/algorithmic_trading/auto_train.py](tools/algorithmic_trading/auto_train.py)
- [tools/missing_value_imputation/run.py](tools/missing_value_imputation/run.py)
- [tools/portfolio_management/train_investor_imitator.py](tools/portfolio_management/train_investor_imitator.py)
- [trademaster/environments/algorithmic_trading/environment.py](trademaster/environments/algorithmic_trading/environment.py)
- [trademaster/environments/high_frequency_trading/environment.py](trademaster/environments/high_frequency_trading/environment.py)
- [trademaster/environments/order_execution/eteo_environment.py](trademaster/environments/order_execution/eteo_environment.py)
- [trademaster/environments/portfolio_management/deeptrader_environment.py](trademaster/environments/portfolio_management/deeptrader_environment.py)
- [trademaster/environments/portfolio_management/eiie_environment.py](trademaster/environments/portfolio_management/eiie_environment.py)
- [trademaster/environments/portfolio_management/environment.py](trademaster/environments/portfolio_management/environment.py)
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py](trademaster/environments/portfolio_management/inverstor_imitator_environment.py)
- [trademaster/environments/portfolio_management/sarl_environment.py](trademaster/environments/portfolio_management/sarl_environment.py)

</details>



## Purpose and Scope

This page documents the trading environments implemented in TradeMaster, which provide standardized interfaces for reinforcement learning agents to interact with simulated financial markets. Trading environments simulate various market scenarios where agents can learn to execute trades and develop profitable strategies. For information about the market dynamics modeling system that labels market conditions, see [Market Dynamics Modeling System](#2).

## Environment Architecture

The trading environments in TradeMaster follow the OpenAI Gym interface pattern, making them compatible with standard reinforcement learning algorithms. All environments inherit from a base `Environments` class and implement key methods like `reset()`, `step()`, and maintain properties like `observation_space` and `action_space`.

```mermaid
graph TD
    subgraph "Environment Base"
        E["Environments"] --> RM["reset() method"]
        E --> SM["step(action) method"]
        E --> EM["evaluation methods"]
    end
    
    subgraph "Registration System"
        BR["ENVIRONMENTS Registry"]
        DEC["@ENVIRONMENTS.register_module() Decorator"]
        BB["build_environment() Builder"]
    end
    
    E --> AT["AlgorithmicTradingEnvironment"]
    E --> OE["Order Execution Environments"]
    E --> PM["Portfolio Management Environments"]
    E --> HF["HighFrequencyTradingEnvironment"]
    
    OE --> OE1["OrderExecutionETEOEnvironment"]
    OE --> OE2["OrderExecutionPDEnvironment"]
    
    PM --> PM1["PortfolioManagementEIIEEnvironment"]
    PM --> PM2["PortfolioManagementSARLEnvironment"]
    PM --> PM3["PortfolioManagementDeepTraderEnvironment"]
    PM --> PM4["PortfolioManagementInvestorImitatorEnvironment"]
    
    DEC --> AT
    DEC --> OE1
    DEC --> OE2
    DEC --> PM1
    DEC --> PM2
    DEC --> PM3
    DEC --> PM4
    DEC --> HF
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:19-20](). [trademaster/environments/order_execution/eteo_environment.py:17-18](). [trademaster/environments/portfolio_management/environment.py:24-25](). [trademaster/environments/high_frequency_trading/environment.py:21-22]().

## Environment Workflow

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant E as "Environment"
    participant D as "Market Data"
    
    E->>D: Initialize with dataset
    Note over E: Set up action_space and observation_space
    Note over E: Initialize portfolio, assets, etc.
    
    A->>E: reset()
    E->>E: Reset trading day/episode
    E->>A: Initial state
    
    loop Trading Episode
        A->>A: Determine action
        A->>E: step(action)
        E->>E: Update portfolio based on action
        E->>D: Advance to next time step
        E->>E: Calculate reward
        E->>E: Update state
        E->>A: Return (state, reward, terminal, info)
        
        alt Terminal state reached
            E->>E: Calculate performance metrics
            Note over E,A: Total Return, Sharpe Ratio, Volatility, Max Drawdown
            E->>A: Return performance metrics
        end
    end
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:87-114](). [trademaster/environments/algorithmic_trading/environment.py:116-185](). [trademaster/environments/portfolio_management/eiie_environment.py:88-115](). [trademaster/environments/portfolio_management/eiie_environment.py:109-193]().

## Trading Task Environments

TradeMaster implements four main types of trading environments, each corresponding to different trading tasks:

| Trading Task | Environment Classes | Description | Action Space | Observation Space |
|--------------|---------------------|-------------|--------------|-------------------|
| Algorithmic Trading | `AlgorithmicTradingEnvironment` | Focuses on buying and selling a single asset over time | Discrete (buy/sell volume) | Technical indicators and current holdings |
| Order Execution | `OrderExecutionETEOEnvironment` | Optimizes execution of large orders with minimal market impact | Continuous (order volume and price) | Order book data and market microstructure |
| Portfolio Management | `PortfolioManagementEnvironment` and variants | Manages allocation across multiple assets | Continuous (portfolio weights) | Technical indicators across multiple assets |
| High Frequency Trading | `HighFrequencyTradingEnvironment` | Trading at very short time intervals | Discrete (position adjustments) | Tick data and order book features |

Sources: [trademaster/environments/algorithmic_trading/environment.py:20](). [trademaster/environments/order_execution/eteo_environment.py:18](). [trademaster/environments/portfolio_management/environment.py:24](). [trademaster/environments/high_frequency_trading/environment.py:22]().

### Algorithmic Trading Environment

```mermaid
graph TD
    subgraph "AlgorithmicTradingEnvironment"
        AS["Action Space: Discrete(2 * max_volume + 1)"]
        OS["Observation Space: Technical indicators + cash + holdings"]
        ST["State: Market data + portfolio position"]
        RW["Reward: Position * price change + future prediction"]
        MT["Metrics: Total Return, Sharpe, Volatility, MDD"]
    end
```

The Algorithmic Trading Environment simulates trading a single asset (like Bitcoin) over time. It supports buying and selling with transaction costs.

Key features:
- **Dataset**: Single asset price and technical indicators
- **Actions**: Buy or sell a specified volume (-max_volume to +max_volume)
- **State**: Technical indicators and current holdings
- **Reward**: Portfolio value change including a prediction component
- **Evaluation**: Total Return, Sharpe Ratio, Volatility, Maximum Drawdown

Example usage:
```python
environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
state = environment.reset()
action = 5  # Buy with volume corresponding to value 5
next_state, reward, done, info = environment.step(action)
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:20-336]().

### Order Execution Environment

```mermaid
graph TD
    subgraph "OrderExecutionETEOEnvironment"
        AS["Action Space: Box(low=-inf, high=inf, shape=(2,))"]
        OS["Observation Space: Market features + order status"]
        ST["State: Order book + remaining quantity"]
        RW["Reward: Execution quality vs TWAP benchmark"]
        MT["Metrics: Cash Left, Cash Left Ratio"]
    end
```

The Order Execution Environment focuses on optimizing how large orders are executed. It simulates a limit order book where agents must decide on order placement to achieve best execution.

Key features:
- **Dataset**: Order book data with bid/ask prices and volumes
- **Actions**: Order volume and price (2D continuous action)
- **State**: Order book features and remaining order to execute
- **Reward**: Binary reward based on execution quality compared to TWAP benchmark
- **Evaluation**: Cash left after execution, comparison to TWAP benchmark

The agent aims to execute a target order quantity over a fixed time period while minimizing market impact and maximizing execution quality.

Sources: [trademaster/environments/order_execution/eteo_environment.py:18-437]().

### Portfolio Management Environments

```mermaid
graph TD
    subgraph "Portfolio Management Environments"
        BASE["PortfolioManagementEnvironment"]
        EIIE["PortfolioManagementEIIEEnvironment"]
        SARL["PortfolioManagementSARLEnvironment"]
        DT["PortfolioManagementDeepTraderEnvironment"]
        II["PortfolioManagementInvestorImitatorEnvironment"]
        
        BASE --> EIIE
        BASE --> SARL
        BASE --> DT
        BASE --> II
        
        AS["Action Space: Box(-5, 5, shape=(assets+1,))"]
        OS["Observation Space: Technical indicators across assets"]
        ST["State: Multi-asset market data"]
        RW["Reward: Portfolio returns with transaction costs"]
        MT["Metrics: Total Return, Sharpe, Volatility, MDD"]
        
        EIIE --- AS
        EIIE --- OS
        EIIE --- ST
        EIIE --- RW
        EIIE --- MT
    end
```

Portfolio Management Environments handle the allocation of capital across multiple assets to maximize risk-adjusted returns. TradeMaster implements several variants:

1. **EIIE (Ensemble of Identical Independent Evaluators)**:
   - Uses a 3D observation space (indicators × assets × time)
   - Actions represent portfolio weights including cash position

2. **SARL (State-Aware Reinforcement Learning)**:
   - Incorporates a pre-trained encoder to extract market state features
   - Actions determine allocation across assets and cash

3. **DeepTrader**:
   - Temporal convolutional approach for portfolio management
   - Focuses on time-series patterns in multi-asset data

4. **Investor Imitator**:
   - Uses pre-trained networks to predict performance metrics
   - Agent selects which metric to optimize (AR, SR, WR, MDD, ER)

All portfolio management environments share:
- **Dataset**: Multi-asset price and technical indicators
- **Actions**: Portfolio weights (continuous)
- **State**: Technical indicators across multiple assets
- **Reward**: Portfolio returns with transaction costs
- **Evaluation**: Total Return, Sharpe Ratio, Volatility, Maximum Drawdown

Sources: [trademaster/environments/portfolio_management/environment.py:24-252](). [trademaster/environments/portfolio_management/eiie_environment.py:20-267](). [trademaster/environments/portfolio_management/sarl_environment.py:19-321](). [trademaster/environments/portfolio_management/deeptrader_environment.py:17-235](). [trademaster/environments/portfolio_management/inverstor_imitator_environment.py:26-456]().

### High Frequency Trading Environment

```mermaid
graph TD
    subgraph "HighFrequencyTradingEnvironment"
        AS["Action Space: Discrete(num_action)"]
        OS["Observation Space: Tick-level features"]
        ST["State: Order book and recent ticks"]
        RW["Reward: Position-adjusted price changes"]
        MT["Metrics: Return, Sharpe, Volatility, Commission Fee"]
        
        TRE["HighFrequencyTradingTrainingEnvironment"]
        
        AS --- TRE
        OS --- TRE
        ST --- TRE
        RW --- TRE
        MT --- TRE
    end
```

The High Frequency Trading Environment simulates trading at very short time intervals using tick-level data. It has two variants:
- `HighFrequencyTradingEnvironment`: For testing and evaluation
- `HighFrequencyTradingTrainingEnvironment`: Specialized for training

Key features:
- **Dataset**: Tick-level data with order book information
- **Actions**: Discrete position adjustments
- **State**: Order book features and recent tick history
- **Reward**: Trading profits at short time scales
- **Evaluation**: Return, Sharpe ratio, volatility, commission fees paid

The environment includes a built-in optimal policy generator (`making_multi_level_dp_demonstration`) that can serve as a benchmark or for imitation learning.

Sources: [trademaster/environments/high_frequency_trading/environment.py:22-564]().

## Environment Evaluation Metrics

All TradeMaster environments include standardized evaluation methods that calculate performance metrics when an episode terminates:

```python
# Common evaluation workflow in all environments
def analysis_result(self):
    df_return = self.save_portfolio_return_memory()
    daily_return = df_return.daily_return.values
    df_value = self.save_asset_memory()
    assets = df_value["total assets"].values
    df = pd.DataFrame()
    df["daily_return"] = daily_return
    df["total assets"] = assets
    return self.evaualte(df)

def evaualte(self, df):
    daily_return = df["daily_return"]
    neg_ret_lst = df[df["daily_return"] < 0]["daily_return"]
    tr = df["total assets"].values[-1] / (df["total assets"].values[0] + 1e-10) - 1
    return_rate_list = self.get_daily_return_rate(df["total assets"].values)
    
    sharpe_ratio = np.mean(return_rate_list)*(252)** 0.5 / (np.std(return_rate_list) + 1e-10)
    vol = np.std(return_rate_list)
    mdd = 0
    peak = df["total assets"][0]
    for value in df["total assets"]:
        if value > peak:
            peak = value
        dd = (peak - value) / peak
        if dd > mdd:
            mdd = dd
    cr = np.sum(daily_return) / (mdd + 1e-10)
    sor = np.sum(daily_return) / (np.nan_to_num(np.std(neg_ret_lst),0) + 1e-10) / (np.sqrt(len(daily_return))+1e-10)
    return tr, sharpe_ratio, vol, mdd, cr, sor
```

Common metrics calculated include:
- **Total Return (TR)**: Percentage gain/loss over the episode
- **Sharpe Ratio**: Risk-adjusted return (annualized)
- **Volatility (Vol)**: Standard deviation of returns
- **Maximum Drawdown (MDD)**: Largest peak-to-trough decline
- **Calmar Ratio (CR)**: Return relative to maximum drawdown
- **Sortino Ratio (SOR)**: Return relative to downside risk

Sources: [trademaster/environments/algorithmic_trading/environment.py:280-335](). [trademaster/environments/portfolio_management/eiie_environment.py:229-267](). [trademaster/environments/high_frequency_trading/environment.py:388-406]().

## Dynamic Testing

A unique feature of TradeMaster is the ability to test trading environments under different market dynamics (e.g., bull market, bear market, oscillation market). This is accomplished by setting the `test_dynamic` parameter when building environments:

```python
test_dynamic_environments = []
for i, path in enumerate(dataset.test_dynamic_paths):
    test_dynamic_environments.append(
        build_environment(cfg, default_args=dict(
            dataset=dataset, 
            task="test_dynamic",
            dynamics_test_path=path,
            task_index=i,
            work_dir=cfg.work_dir
        ))
    )
```

When an environment is run in dynamic testing mode, it saves detailed metrics to allow comparison of performance across different market conditions.

Sources: [tools/portfolio_management/train_investor_imitator.py:59-62](). [tools/portfolio_management/train_investor_imitator.py:119-136]().

## Environment Implementation Details

All trading environments follow a similar implementation pattern:

1. **Registration**: Each environment class is registered with `@ENVIRONMENTS.register_module()`
2. **Initialization**: Environment is initialized with dataset and configuration parameters
3. **Reset**: `reset()` method initializes the state, portfolio, etc.
4. **Step**: `step(action)` method processes actions, updates the environment state, and returns rewards
5. **Evaluation**: Methods for recording and calculating performance metrics

Common implementation features across environments:
- Transaction costs modeling
- Portfolio value and return tracking
- Performance metrics calculation
- Market data processing and feature engineering

Sources: [trademaster/environments/algorithmic_trading/environment.py:20-336](). [trademaster/environments/order_execution/eteo_environment.py:18-437](). [trademaster/environments/portfolio_management/eiie_environment.py:20-267](). [trademaster/environments/high_frequency_trading/environment.py:22-564]().

## Extending Trading Environments

To implement a new trading environment in TradeMaster:

1. Create a new environment class that inherits from `Environments`
2. Register it with `@ENVIRONMENTS.register_module()`
3. Implement required methods: `__init__`, `reset`, `step`, and evaluation methods
4. Define appropriate observation and action spaces
5. Implement reward calculation logic

The environment builder will then be able to instantiate your environment based on configuration:

```python
environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:19-20](). [trademaster/environments/high_frequency_trading/environment.py:566-567]().

---

# Page: Algorithmic Trading Environment

# Algorithmic Trading Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py](configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py)
- [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py](configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py)
- [configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py](configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py)
- [data/algorithmic_trading/BTC/test.csv](data/algorithmic_trading/BTC/test.csv)
- [data/algorithmic_trading/BTC/train.csv](data/algorithmic_trading/BTC/train.csv)
- [data/algorithmic_trading/BTC/valid.csv](data/algorithmic_trading/BTC/valid.csv)
- [data/high_frequency_trading/small_BTC/test.csv](data/high_frequency_trading/small_BTC/test.csv)
- [data/high_frequency_trading/small_BTC/test_labeled_3_300_-0.01_0.01.csv](data/high_frequency_trading/small_BTC/test_labeled_3_300_-0.01_0.01.csv)
- [data/order_execution/BTC/test.csv](data/order_execution/BTC/test.csv)
- [deploy/backend_service_test.py](deploy/backend_service_test.py)
- [tools/algorithmic_trading/auto_train.py](tools/algorithmic_trading/auto_train.py)
- [tools/missing_value_imputation/run.py](tools/missing_value_imputation/run.py)
- [tools/portfolio_management/train_investor_imitator.py](tools/portfolio_management/train_investor_imitator.py)
- [trademaster/agents/high_frequency_trading/ddqn.py](trademaster/agents/high_frequency_trading/ddqn.py)
- [trademaster/environments/algorithmic_trading/environment.py](trademaster/environments/algorithmic_trading/environment.py)
- [trademaster/environments/high_frequency_trading/environment.py](trademaster/environments/high_frequency_trading/environment.py)
- [trademaster/environments/order_execution/eteo_environment.py](trademaster/environments/order_execution/eteo_environment.py)
- [trademaster/environments/portfolio_management/deeptrader_environment.py](trademaster/environments/portfolio_management/deeptrader_environment.py)
- [trademaster/environments/portfolio_management/eiie_environment.py](trademaster/environments/portfolio_management/eiie_environment.py)
- [trademaster/environments/portfolio_management/environment.py](trademaster/environments/portfolio_management/environment.py)
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py](trademaster/environments/portfolio_management/inverstor_imitator_environment.py)
- [trademaster/environments/portfolio_management/sarl_environment.py](trademaster/environments/portfolio_management/sarl_environment.py)

</details>



The Algorithmic Trading Environment in TradeMaster provides a simulation framework for training and evaluating reinforcement learning agents on single-asset trading tasks. Unlike other environments in the system like [Portfolio Management Environment](#3.2) which handles multiple assets or [Order Execution Environment](#3.3) which focuses on optimizing execution, this environment concentrates specifically on algorithmic trading of a single asset (typically a cryptocurrency like Bitcoin).

## Environment Overview

The Algorithmic Trading Environment simulates a market where an agent can buy or sell a single asset with the goal of maximizing profit. It implements the OpenAI Gym interface and tracks portfolio performance over time, considering factors such as transaction costs, portfolio value, and asset prices.

```mermaid
graph TD
    subgraph "Algorithmic Trading Environment Structure"
        A["Initialize Environment"] --> B["Reset Environment"]
        B --> C["Agent makes trading decision"]
        C --> D["Environment executes trade"]
        D --> E["Update portfolio and state"]
        E --> F["Calculate reward"]
        F --> G["Terminal?"]
        G -->|"No"| C
        G -->|"Yes"| H["Evaluate performance"]
        
        I["Technical Indicators"] --> B
        J["Market Data"] --> B
        K["Transaction Costs"] --> D
        L["Portfolio Status"] --> E
    end
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:19-87](). [trademaster/environments/algorithmic_trading/environment.py:87-115]()

## Key Components and Configuration

The environment is defined by the `AlgorithmicTradingEnvironment` class which inherits from the base `Environments` class. It requires several key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `initial_amount` | Starting portfolio value | 100,000 |
| `transaction_cost_pct` | Trading fee as percentage | 0.001 (0.1%) |
| `tech_indicator_list` | Technical indicators used in the state | [] |
| `forward_num_day` | Number of days to look forward for reward calculation | - |
| `backward_num_day` | Number of days to look backward for state construction | - |
| `max_volume` | Maximum trading volume | 1 |
| `future_weights` | Weight factor for future price information in reward | 0.2 |

The environment can be instantiated for different tasks including training, validation, testing, and dynamic testing with specific market conditions.

```mermaid
classDiagram
    class AlgorithmicTradingEnvironment {
        +df_path: str
        +initial_amount: float
        +transaction_cost_pct: float
        +tech_indicator_list: list
        +forward_num_day: int
        +backward_num_day: int
        +max_volume: int
        +future_weights: float
        +action_space: Discrete
        +observation_space: Box
        +reset()
        +step(action)
        +save_portfolio_return_memory()
        +save_asset_memory()
        +analysis_result()
        +evaualte(df)
    }
    
    AlgorithmicTradingEnvironment --|> Environments
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:19-87](). [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:19-70]()

## State and Action Spaces

### Observation Space

The observation space combines:
1. Historical technical indicators (e.g., price, volume, moving averages) for the past `backward_num_day` days
2. Current portfolio composition (cash and number of assets held)

The state is represented as a multi-dimensional vector with shape `(len(tech_indicator_list) * backward_num_day + 2,)`, where the +2 accounts for the cash and asset holdings.

### Action Space

The action space is a discrete space with `2 * max_volume + 1` possible actions, representing:
- Buy decisions (0 to `max_volume`)
- Hold decision (middle value)
- Sell decisions (0 to `max_volume`)

For example, with `max_volume = 1`, there are 3 possible actions: sell 1 unit (0), hold (1), or buy 1 unit (2).

```mermaid
graph LR
    subgraph "State Construction"
        A["Technical Indicators"] --> D["State Vector"]
        B["Historical Data"] --> D
        C["Portfolio Status"] --> D
    end
    
    subgraph "Action Space"
        E["Sell max_volume"] --> F["Discrete Actions"]
        G["Hold"] --> F
        H["Buy max_volume"] --> F
    end
    
    D --> I["Agent Policy"]
    F --> I
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:56-65](). [trademaster/environments/algorithmic_trading/environment.py:73-84]()

## Trading Simulation Process

The environment simulates trading through the `step` method, which processes an agent's action and returns the new state, reward, terminal flag, and additional information.

### Trading Execution Flow

1. **Action Interpretation**: The agent provides an action, which is interpreted as a buy/sell decision of specific volume.
2. **Position Adjustment**: The environment adjusts the position based on the action, considering available cash and assets.
3. **Transaction Cost Calculation**: Trading incurs a transaction cost proportional to the trade value.
4. **Portfolio Update**: The portfolio (cash and asset holdings) is updated after the trade.
5. **State Update**: The new state is calculated based on the updated portfolio and next day's market data.
6. **Reward Calculation**: The reward is calculated based on the immediate profit/loss and future price movement.

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Market

    Agent->>Environment: step(action)
    Note over Environment: Interpret action as buy/sell volume
    Environment->>Environment: Calculate cash variation
    alt Buy Action
        Environment->>Environment: Check if enough cash
        Environment->>Environment: Calculate transaction cost
        Environment->>Environment: Update portfolio
    else Sell Action
        Environment->>Environment: Calculate sell value
        Environment->>Environment: Calculate transaction cost
        Environment->>Environment: Update portfolio
    end
    Environment->>Market: Get next day's data
    Market->>Environment: Return price information
    Environment->>Environment: Calculate reward
    Environment->>Environment: Update state
    Environment->>Agent: Return (state, reward, terminal, info)
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:116-263]()

## Position and Cash Management

The environment maintains a compound memory that tracks:
1. Available cash
2. Current asset holdings

For buy actions:
- The environment checks if there's enough cash to make the purchase
- If insufficient cash, it adjusts the buy volume to the maximum affordable amount
- Transaction costs are applied as a percentage of the transaction value

For sell actions:
- The selling price includes a transaction cost deduction
- Cash increases by the sell value
- Asset holdings decrease accordingly

### Position Calculation and Cash Constraints Logic

The code implementing position constraints and cash management can be found in the `step` method:

```python
# For buy actions when cash is insufficient
max_trading = int(self.compound_memory[-1][0] / (self.data.iloc[-1, :].close / (1 - self.transaction_cost_pct)))
buy_volume = (np.abs(buy_volume) / buy_volume) * max_trading
hold_volume = self.compound_memory[-1][1] + buy_volume
cash = self.compound_memory[-1][0] - np.abs(buy_volume) * self.data.iloc[-1, :].close / (1 - self.transaction_cost_pct)
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:187-223]()

## Reward Calculation

The reward in this environment is a combination of:
1. Immediate profit/loss from price changes
2. Future price movement weighted by the `future_weights` parameter

This "hindsight reward" is calculated as:

```
reward = compound[1] * ((new_price - old_price) + future_weights * (newer_price - old_price))
```

Where:
- `compound[1]` is the current asset holdings
- `new_price` is the current day's closing price
- `old_price` is the previous day's closing price
- `newer_price` is the price `forward_num_day` days in the future

This reward structure encourages the agent to anticipate future price movements rather than solely focusing on immediate gains.

Sources: [trademaster/environments/algorithmic_trading/environment.py:230-238]()

## Performance Evaluation

When the environment reaches a terminal state (end of data), it calculates various performance metrics to evaluate the trading strategy:

| Metric | Description |
|--------|-------------|
| Total Return | Percentage return on initial investment |
| Sharpe Ratio | Risk-adjusted return measure |
| Volatility | Standard deviation of returns |
| Maximum Drawdown | Largest percentage drop from peak to trough |
| Calmar Ratio | Return relative to maximum drawdown |
| Sortino Ratio | Return adjusted for downside risk |

The environment also calculates a comparison to a buy-and-hold strategy to evaluate the agent's relative performance.

```mermaid
graph TD
    A["Terminal State"] --> B["Calculate Metrics"]
    B --> C["Total Return"]
    B --> D["Sharpe Ratio"]
    B --> E["Volatility"]
    B --> F["Maximum Drawdown"]
    B --> G["Buy & Hold Comparison"]
    
    C --> H["Performance Evaluation"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [trademaster/environments/algorithmic_trading/environment.py:264-335]()

## Integration with TradeMaster Framework

The Algorithmic Trading Environment is designed to work with the broader TradeMaster system:

1. **Dataset Integration**: Loads market data from configured paths
2. **Agent Compatibility**: Works with algorithmic trading agents like DQN and DeepScalper
3. **Trainer Support**: Compatible with the TradeMaster trainer system for running experiments
4. **Market Dynamics Support**: Can be used for dynamic testing under different market conditions (bull, bear, oscillation)

```mermaid
graph TD
    subgraph "TradeMaster Framework"
        A["Configuration"] --> B["Dataset Builder"]
        B --> C["AlgorithmicTradingEnvironment"]
        A --> C
        A --> D["Agent Builder"]
        D --> E["Trading Agent"]
        E --> F["Action"]
        C --> G["State, Reward"]
        G --> E
        C --> H["Metrics"]
        H --> I["Trainer"]
        I --> J["Model Checkpoint"]
        
        K["Market Dynamics Model"] --> L["Dynamic Testing"]
        L --> C
    end
```

Sources: [tools/algorithmic_trading/auto_train.py:29-106](). [deploy/backend_service_test.py:130-140]()

## Example Usage

To use the Algorithmic Trading Environment, you typically:

1. Define a configuration file specifying dataset, environment, agent, and trainer parameters
2. Create dataset, environment, agent, and trainer instances using the TradeMaster builders
3. Train the agent using the trainer
4. Evaluate the trained agent on test data

Here's an example configuration for Bitcoin algorithmic trading with DeepScalper:

```python
# Configuration for Algorithmic Trading Environment
environment = dict(type='AlgorithmicTradingEnvironment')
data = dict(
    type='AlgorithmicTradingDataset',
    data_path='data/algorithmic_trading/BTC',
    train_path='data/algorithmic_trading/BTC/train.csv',
    valid_path='data/algorithmic_trading/BTC/valid.csv',
    test_path='data/algorithmic_trading/BTC/test.csv',
    tech_indicator_list=[
        'high', 'low', 'open', 'close', 'adjcp', 'zopen', 'zhigh', 'zlow',
        'zadjcp', 'zclose', 'zd_5', 'zd_10', 'zd_15', 'zd_20', 'zd_25', 'zd_30'
    ],
    backward_num_day=5,
    forward_num_day=5,
    transaction_cost_pct=0.001,
    initial_amount=100000
)
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:19-70]()

## Comparison with Other Trading Environments

The Algorithmic Trading Environment differs from other environments in TradeMaster in several key ways:

| Environment | Focus | Assets | Decision Space | Key Features |
|-------------|-------|--------|----------------|--------------|
| **Algorithmic Trading** | Single asset trading | 1 | Buy/sell volume | Hindsight rewards with future price information |
| **Portfolio Management** | Asset allocation | Multiple | Weight distribution | Portfolio rebalancing, diversification |
| **Order Execution** | Trade execution | 1 | Order type, price, size | Limit order book modeling, slippage |
| **High Frequency Trading** | Ultra-short timeframes | 1 | Position amount | Tick-level data, order book depth |

Sources: [trademaster/environments/algorithmic_trading/environment.py:19-21](). [trademaster/environments/portfolio_management/environment.py:15-26](). [trademaster/environments/order_execution/eteo_environment.py:17-19](). [trademaster/environments/high_frequency_trading/environment.py:19-22]()

## Limitations and Considerations

When using the Algorithmic Trading Environment, consider these limitations:

1. **Single Asset Focus**: Only supports trading of a single asset
2. **Simplified Execution Model**: Doesn't model order book dynamics or slippage
3. **Perfect Execution Assumption**: Assumes trades execute at close price
4. **Lookforward Bias**: The hindsight reward calculation uses future price information that wouldn't be available in real trading
5. **Transaction Cost Model**: Uses a simple percentage-based transaction cost model

For more sophisticated trading scenarios requiring multiple assets, consider the [Portfolio Management Environment](#3.2). For detailed order execution modeling, consider the [Order Execution Environment](#3.3).

Sources: [trademaster/environments/algorithmic_trading/environment.py:230-238](). [trademaster/environments/algorithmic_trading/environment.py:199-223]()

---

# Page: Portfolio Management Environment

# Portfolio Management Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/backend_service_test.py](deploy/backend_service_test.py)
- [tools/algorithmic_trading/auto_train.py](tools/algorithmic_trading/auto_train.py)
- [tools/missing_value_imputation/run.py](tools/missing_value_imputation/run.py)
- [tools/portfolio_management/train_investor_imitator.py](tools/portfolio_management/train_investor_imitator.py)
- [trademaster/environments/algorithmic_trading/environment.py](trademaster/environments/algorithmic_trading/environment.py)
- [trademaster/environments/high_frequency_trading/environment.py](trademaster/environments/high_frequency_trading/environment.py)
- [trademaster/environments/order_execution/eteo_environment.py](trademaster/environments/order_execution/eteo_environment.py)
- [trademaster/environments/portfolio_management/deeptrader_environment.py](trademaster/environments/portfolio_management/deeptrader_environment.py)
- [trademaster/environments/portfolio_management/eiie_environment.py](trademaster/environments/portfolio_management/eiie_environment.py)
- [trademaster/environments/portfolio_management/environment.py](trademaster/environments/portfolio_management/environment.py)
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py](trademaster/environments/portfolio_management/inverstor_imitator_environment.py)
- [trademaster/environments/portfolio_management/sarl_environment.py](trademaster/environments/portfolio_management/sarl_environment.py)

</details>



This page provides detailed documentation on the Portfolio Management Environment in TradeMaster, a specialized reinforcement learning environment designed for training agents to optimize asset allocation strategies across multiple financial instruments. For information about other trading environments, see [Trading Environments](#3), [Algorithmic Trading Environment](#3.1), [Order Execution Environment](#3.3), and [High Frequency Trading Environment](#3.4).

## Purpose and Functionality

The Portfolio Management Environment simulates the process of dynamically allocating capital across multiple assets while accounting for:

- Price movements across multiple assets
- Transaction costs and market impact
- Risk management through cash allocation
- Portfolio rebalancing effects
- Performance evaluation using financial metrics

As noted in the base environment implementation:

```
This environment considers the weights difference due to price variation and calculates the commission fee based on this weights difference.
It also considers the cash term which allows the agents to keep assets safe when the market is risky.
```

Sources: [trademaster/environments/portfolio_management/environment.py:15-22]()

## Architecture

The Portfolio Management Environment consists of a base environment class and four specialized variants, each inheriting from the `Environments` base class and registered with the `ENVIRONMENTS` registry.

Portfolio Management Environment Class Hierarchy:

```mermaid
classDiagram
    class Environments {
        +__init__()
    }
    class PortfolioManagementEnvironment {
        +dataset
        +task
        +initial_amount
        +transaction_cost_pct
        +tech_indicator_list
        +stock_dim
        +state_space_shape
        +action_space_shape
        +__init__(config)
        +reset()
        +step(actions)
        +normalization(actions)
        +softmax(actions)
        +save_portfolio_return_memory()
        +save_asset_memory()
        +analysis_result()
        +evaluate(df)
    }
    class PortfolioManagementEIIEEnvironment {
        +time_steps
        +__init__(**kwargs)
        +reset()
        +step(weights)
    }
    class PortfolioManagementSARLEnvironment {
        +length_day
        +network_dict
        +net
        +__init__(config)
        +reset()
        +step(actions)
    }
    class PortfolioManagementDeepTraderEnvironment {
        +timesteps
        +__init__(**kwargs)
        +reset()
        +step(weights)
    }
    class PortfolioManagementInvestorImitatorEnvironment {
        +nets_2_dict
        +length_day
        +__init__(**kwargs)
        +reset()
        +step(actions, given_weights)
        +generate_portfolio_weights(actions)
    }
    
    Environments <|-- PortfolioManagementEnvironment
    Environments <|-- PortfolioManagementEIIEEnvironment
    Environments <|-- PortfolioManagementSARLEnvironment
    Environments <|-- PortfolioManagementDeepTraderEnvironment
    Environments <|-- PortfolioManagementInvestorImitatorEnvironment
```

Sources: 
- [trademaster/environments/portfolio_management/environment.py]()
- [trademaster/environments/portfolio_management/eiie_environment.py]()
- [trademaster/environments/portfolio_management/sarl_environment.py]()
- [trademaster/environments/portfolio_management/deeptrader_environment.py]()
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py]()

## Environment Core Components

Portfolio Management Environment Integration:

```mermaid
graph TD
    subgraph "TradeMaster Platform"
        Config["Configuration File"] --> Builder["Environment Builder"]
        Dataset["Dataset"] --> Builder
        Builder --> PortfolioEnv["Portfolio Management Environment"]
        PortfolioEnv --> Trainer["Trainer"]
        Agent["RL Agent"] --> Trainer
        PortfolioEnv --> Agent
        
        subgraph "Portfolio Environments"
            PortfolioEnv --> BaseEnv["Base Environment"]
            PortfolioEnv --> EIIE["EIIE Environment"]
            PortfolioEnv --> SARL["SARL Environment"] 
            PortfolioEnv --> DeepTrader["DeepTrader Environment"]
            PortfolioEnv --> InvestorImitator["InvestorImitator Environment"]
        end
        
        subgraph "Evaluation"
            PortfolioEnv --> Metrics["Performance Metrics"]
            Metrics --> TR["Total Return"]
            Metrics --> SR["Sharpe Ratio"]
            Metrics --> Vol["Volatility"]
            Metrics --> MDD["Maximum Drawdown"]
            Metrics --> CR["Calmar Ratio"]
            Metrics --> SoR["Sortino Ratio"]
        end
    end
```

Sources:
- [tools/portfolio_management/train_investor_imitator.py:49-70]()
- [trademaster/environments/portfolio_management/environment.py:213-252]()

## Common Environment Interface

All Portfolio Management Environment variants implement the standard Gym interface with common methods:

| Method | Description |
|--------|-------------|
| `__init__()` | Initializes environment with dataset, configuration |
| `reset()` | Resets environment to initial state |
| `step(action)` | Processes agent action, updates environment state |
| `save_portfolio_return_memory()` | Records portfolio returns |
| `save_asset_memory()` | Records asset values |
| `analysis_result()` | Calculates performance metrics |
| `evaluate(df)` | Evaluates trading performance |

Sources:
- [trademaster/environments/portfolio_management/environment.py:77-252]()

## Base Portfolio Management Environment

The base `PortfolioManagementEnvironment` class implements core functionality for portfolio optimization tasks:

### State and Action Spaces

```python
# State space: technical indicators for each asset
self.observation_space = spaces.Box(
    low=-np.inf,
    high=np.inf,
    shape=(len(self.tech_indicator_list),
           self.state_space_shape))

# Action space: portfolio weights (including cash)
self.action_space = spaces.Box(low=-5,
                               high=5,
                               shape=(self.action_space_shape,))
```

The raw actions from the agent are transformed into portfolio weights using a softmax function to ensure they sum to 1:

```python
def softmax(self, actions):
    numerator = np.exp(actions)
    denominator = np.sum(np.exp(actions))
    softmax_output = numerator / denominator
    return softmax_output
```

Sources:
- [trademaster/environments/portfolio_management/environment.py:52-59]()
- [trademaster/environments/portfolio_management/environment.py:182-186]()

### Portfolio Update Process

The `step()` method of the base environment handles the core portfolio management logic:

1. Takes portfolio weight allocations from the agent
2. Updates portfolio based on market price movements
3. Calculates new portfolio weights after price changes using `normalization()`
4. Computes transaction costs based on weight differences
5. Updates portfolio value and calculates rewards
6. Advances to the next market state

```python
# Key portfolio update calculation
portfolio_weights = weights[1:]
portfolio_return = sum(
    ((self.data.close.values / last_day_memory.close.values) - 1) *
    portfolio_weights)
weights_brandnew = self.normalization([weights[0]] + list(
    np.array(weights[1:]) * np.array(
        (self.data.close.values / last_day_memory.close.values))))
```

Sources:
- [trademaster/environments/portfolio_management/environment.py:96-172]()
- [trademaster/environments/portfolio_management/environment.py:142-147]()

### Performance Evaluation

The environment provides comprehensive performance metrics through the `evaluate()` method:

```python
def evaluate(self, df):
    daily_return = df["daily_return"]
    neg_ret_lst = df[df["daily_return"] < 0]["daily_return"]
    tr = df["total assets"].values[-1] / (df["total assets"].values[0] + 1e-10) - 1
    return_rate_list = self.get_daily_return_rate(df["total assets"].values)

    sharpe_ratio = np.mean(return_rate_list)*(252)** 0.5 / (np.std(return_rate_list) + 1e-10)
    vol = np.std(return_rate_list)
    mdd = 0
    peak = df["total assets"][0]
    for value in df["total assets"]:
        if value > peak:
            peak = value
        dd = (peak - value) / peak
        if dd > mdd:
            mdd = dd
    cr = np.sum(daily_return) / (mdd + 1e-10)
    sor = np.sum(daily_return) / (np.nan_to_num(np.std(neg_ret_lst),0) + 1e-10) / (np.sqrt(len(daily_return))+1e-10)
    return tr, sharpe_ratio, vol, mdd, cr, sor
```

Sources:
- [trademaster/environments/portfolio_management/environment.py:233-252]()

## Specialized Portfolio Management Environments

### EIIE Environment

The Ensemble of Identical Independent Evaluators (EIIE) environment specializes in processing time-series data with a specific 3D state structure:

```python
self.state = np.array([[
    self.data[self.data.tic == tic][tech].values.tolist()
    for tech in self.tech_indicator_list
] for tic in self.data.tic.unique()])
self.state = np.transpose(self.state, (0, 2, 1))
```

This representation formats the state as (assets × time steps × features), designed for CNN and RNN-based portfolio optimization approaches.

Sources:
- [trademaster/environments/portfolio_management/eiie_environment.py:72-78]()
- [trademaster/environments/portfolio_management/eiie_environment.py:89-97]()

### SARL Environment

The State-Aware Reinforcement Learning (SARL) environment incorporates a pre-trained LSTM network to enhance state representation:

```python
# Load pre-trained neural network
self.network_dict = torch.load(get_attr(pretrained, "sarl_encoder", None))
self.net = mLSTMClf(n_features=len(self.tech_indicator_list), 
                    layer_num=1, 
                    n_hidden=128, 
                    tic_number=len(self.tic_list)).cuda()
self.net.load_state_dict(self.network_dict)

# Use network to process state data
X = torch.cat(X, dim=0).unsqueeze(0).cuda()
y = self.net(X)
y = y.cpu().detach().squeeze().numpy().tolist()
self.state = np.array(s_market + y)
```

The pre-trained network processes historical data to extract meaningful features that supplement the raw technical indicators.

Sources:
- [trademaster/environments/portfolio_management/sarl_environment.py:56-60]()
- [trademaster/environments/portfolio_management/sarl_environment.py:121-123]()

### DeepTrader Environment

The DeepTrader environment is optimized for the DeepTrader algorithm with a 3D state representation similar to EIIE but with its own specific implementation:

```python
self.state = np.array([[
    self.data[self.data.tic == tic][tech].values.tolist()
    for tech in self.tech_indicator_list
] for tic in self.data.tic.unique()])
```

Unlike EIIE, DeepTrader's portfolio weights do not include an explicit cash component in the action representation.

Sources:
- [trademaster/environments/portfolio_management/deeptrader_environment.py:65-68]()
- [trademaster/environments/portfolio_management/deeptrader_environment.py:97-101]()

### Investor Imitator Environment

The Investor Imitator environment incorporates multiple pre-trained neural networks that model different investment styles:

```python
# Load multiple pre-trained networks for different investment metrics
for sub_file in os.listdir(self.network_dict_path):
    # ...load pre-trained networks
    all_dict.update({sub_file: net})
self.nets_2_dict = all_dict
```

The environment uses these networks to generate portfolio weights based on discrete action selections:

```python
def generate_portfolio_weights(self, actions):
    scores = []
    for i in range(len(self.tic_list)):
        tic_information = self.data[self.data.tic == self.tic_list[i]][
            self.tech_indicator_list]
        tic_information = torch.from_numpy(np.array(tic_information.values))
        # Select model based on action
        models = [AR_model, SR_model, WR_model, MDD_model, ER_model]
        model = models[actions]
        score = model(tic_information)
        scores.append(float(score.detach().numpy()))
    portfolio_weights = self.softmax(scores)
    return portfolio_weights
```

This allows the environment to translate discrete actions into sophisticated portfolio weight allocations by imitating different investment strategies.

Sources:
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py:61-74]()
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py:212-233]()

## Environment Workflow

The typical workflow when using a Portfolio Management Environment:

```mermaid
sequenceDiagram
    participant Trainer
    participant Environment
    participant Agent
    
    Trainer->>Environment: reset()
    Environment->>Trainer: initial state
    loop Training Episodes
        Trainer->>Agent: get_action(state)
        Agent->>Trainer: action (portfolio weights)
        Trainer->>Environment: step(action)
        Environment->>Environment: Calculate returns based on price changes
        Environment->>Environment: Update portfolio weights after price movements
        Environment->>Environment: Calculate transaction costs
        Environment->>Environment: Update portfolio value and compute reward
        Environment->>Trainer: next state, reward, done, info
        alt if done (episode end)
            Environment->>Environment: analysis_result()
            Environment->>Trainer: performance metrics (TR, Sharpe, MDD, etc)
        end
    end
```

Sources:
- [tools/portfolio_management/train_investor_imitator.py:104-126]()

## Market Dynamics Testing

The Portfolio Management Environment supports testing against different market dynamics (e.g., bull, bear, oscillating markets) to evaluate strategy robustness:

```python
# Create environment for specific market dynamics
test_dynamic_environments = []
for i, path in enumerate(dataset.test_dynamic_paths):
    test_dynamic_environments.append(build_environment(
        cfg, 
        default_args=dict(
            dataset=dataset, 
            task="test_dynamic",
            dynamics_test_path=path,
            task_index=i,
            work_dir=cfg.work_dir
        )
    ))
```

When testing in dynamic market conditions, the environment prints the date range and market condition being tested:

```python
if self.task.startswith("test_dynamic"):
    print(f'Date from {self.start_date} to {self.end_date}')
```

Sources:
- [tools/portfolio_management/train_investor_imitator.py:58-62]()
- [trademaster/environments/portfolio_management/eiie_environment.py:116]()

## Usage Example

Creating and using a Portfolio Management Environment:

```python
# Build dataset and environment
dataset = build_dataset(cfg)
environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))

# Initialize
state = environment.reset()

# Training loop
done = False
while not done:
    # Get action from agent
    action = agent.get_action(state)
    
    # Execute action in environment
    next_state, reward, done, info = environment.step(action)
    
    # Use for agent training
    agent.update(state, action, reward, next_state, done)
    
    state = next_state
    
# Evaluate performance
tr, sharpe_ratio, vol, mdd, cr, sor = environment.analysis_result()
```

Sources:
- [tools/portfolio_management/train_investor_imitator.py:49-70]()
- [tools/portfolio_management/train_investor_imitator.py:124-126]()

## Performance Metrics

All Portfolio Management environments calculate the following key performance metrics:

| Metric | Description |
|--------|-------------|
| Total Return (TR) | Percentage return over the entire period |
| Sharpe Ratio | Risk-adjusted return (annualized) |
| Volatility | Standard deviation of returns |
| Maximum Drawdown (MDD) | Largest peak-to-trough decline |
| Calmar Ratio (CR) | Return relative to maximum drawdown |
| Sortino Ratio (SOR) | Return relative to downside risk |

Sources:
- [trademaster/environments/portfolio_management/environment.py:233-252]()
- [trademaster/environments/portfolio_management/eiie_environment.py:248-267]()

---

# Page: Order Execution Environment

# Order Execution Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/backend_service_test.py](deploy/backend_service_test.py)
- [tools/algorithmic_trading/auto_train.py](tools/algorithmic_trading/auto_train.py)
- [tools/missing_value_imputation/run.py](tools/missing_value_imputation/run.py)
- [tools/portfolio_management/train_investor_imitator.py](tools/portfolio_management/train_investor_imitator.py)
- [trademaster/environments/algorithmic_trading/environment.py](trademaster/environments/algorithmic_trading/environment.py)
- [trademaster/environments/high_frequency_trading/environment.py](trademaster/environments/high_frequency_trading/environment.py)
- [trademaster/environments/order_execution/eteo_environment.py](trademaster/environments/order_execution/eteo_environment.py)
- [trademaster/environments/portfolio_management/deeptrader_environment.py](trademaster/environments/portfolio_management/deeptrader_environment.py)
- [trademaster/environments/portfolio_management/eiie_environment.py](trademaster/environments/portfolio_management/eiie_environment.py)
- [trademaster/environments/portfolio_management/environment.py](trademaster/environments/portfolio_management/environment.py)
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py](trademaster/environments/portfolio_management/inverstor_imitator_environment.py)
- [trademaster/environments/portfolio_management/sarl_environment.py](trademaster/environments/portfolio_management/sarl_environment.py)

</details>



The Order Execution Environment in TradeMaster simulates how trading orders are executed in a market with a limit order book (LOB). This environment is designed for developing and testing algorithms that optimize trade execution to minimize market impact and transaction costs. Unlike Portfolio Management or Algorithmic Trading environments which focus on asset allocation or trading signal generation, this environment specifically focuses on the mechanics of order execution - how orders are filled against a limit order book.

## Architecture Overview

The Order Execution Environment is one of several trading environments in the TradeMaster framework, each specialized for different trading tasks.

```mermaid
graph TD
    subgraph "TradeMaster Trading Environments"
        A["AlgorithmicTradingEnvironment"] 
        B["PortfolioManagementEnvironment"]
        C["OrderExecutionEnvironment"]
        D["HighFrequencyTradingEnvironment"]
    end
    
    subgraph "Order Execution Implementations"
        C --> E["OrderExecutionETEOEnvironment"]
        C --> F["OrderExecutionPDEnvironment"]
    end
    
    G["Reinforcement Learning Agent"] --> C
    C --> H["Market Data & Order Book"]
```

The Order Execution Environment follows the OpenAI Gym interface pattern, providing standardized methods for agent interaction while implementing specialized order book dynamics.

Sources: [trademaster/environments/order_execution/eteo_environment.py:17-18](trademaster/environments/order_execution/eteo_environment.py:17-18), [deploy/backend_service_test.py:53-55](deploy/backend_service_test.py:53-55)

## Implementation Details

### Environment Class Structure

The primary implementation is the `OrderExecutionETEOEnvironment` class which registers itself with the environment builder registry:

```mermaid
classDiagram
    class Environments {
        +reset(): state
        +step(action): state, reward, done, info
    }
    
    class OrderExecutionETEOEnvironment {
        -dataset: Dataset
        -tech_indicator_list: List
        -portfolio: List
        -order_history: List
        -action_history: List
        -initial_amount: float
        -target_order: float
        -order_length: int
        +reset(): state
        +step(action): state, reward, done, info
    }
    
    Environments <|-- OrderExecutionETEOEnvironment
```

Sources: [trademaster/environments/order_execution/eteo_environment.py:18-436](trademaster/environments/order_execution/eteo_environment.py:18-436)

### State and Action Space

The environment defines precise action and observation spaces:

| Space Type | Shape | Description |
|------------|-------|-------------|
| Action Space | `(2,)` | 2D vector: [volume, price]<br>• volume > 0: Buy orders<br>• volume < 0: Sell orders<br>• price: Limit price |
| Observation Space | `(len(tech_indicator_list) + 2,)` | Includes:<br>• Technical indicators<br>• Time remaining<br>• Target order remaining |

The portfolio state is represented by a 4-element vector:
1. Free cash
2. Cash committed to buy orders
3. Free assets (e.g., cryptocurrency)
4. Assets committed to sell orders

Sources: [trademaster/environments/order_execution/eteo_environment.py:54-59](trademaster/environments/order_execution/eteo_environment.py:54-59), [trademaster/environments/order_execution/eteo_environment.py:91-116](trademaster/environments/order_execution/eteo_environment.py:91-116)

## Order Execution Workflow

The environment simulates market interaction through a complex order execution process:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as OrderExecutionETEOEnvironment
    participant OrderBook
    
    Agent->>Environment: reset()
    Environment->>Agent: initial_state
    
    loop until terminal state
        Agent->>Environment: step([volume, price])
        Note over Environment: Validate order parameters
        Note over Environment: Adjust order based on available funds/assets
        Environment->>OrderBook: Place order
        Note over Environment: Update order book state
        Environment->>Environment: Process order matching
        Environment->>Environment: Update portfolio
        Environment->>Agent: next_state, reward, terminal, info
    end
    
    Environment->>Agent: final_metrics (Cash Left, TWAP, Ratio)
```

During the `step` method, the environment processes orders with these key steps:

1. **Order Validation**: Checks if the action dimensions are correct and if there are sufficient funds/assets
2. **Order Adjustment**: If insufficient funds/assets, adjusts order size accordingly
3. **Order Placement**: Records the order in order history
4. **Order Simulation**: Simulates market dynamics, processes order execution against the limit order book
5. **Portfolio Update**: Updates portfolio state based on execution results
6. **State Update**: Calculates new observation state

Sources: [trademaster/environments/order_execution/eteo_environment.py:119-189](trademaster/environments/order_execution/eteo_environment.py:119-189), [trademaster/environments/order_execution/eteo_environment.py:190-337](trademaster/environments/order_execution/eteo_environment.py:190-337)

## Order Matching Mechanism

The environment simulates a limit order book with bid/ask prices and volumes at multiple levels. When processing orders:

1. For **sell orders**: The environment checks if the order price is below the best bid price or matches existing bid levels
2. For **buy orders**: The environment checks if the order price is above the best ask price or matches existing ask levels

Orders can be partially filled based on available liquidity at each price level.

```mermaid
graph TD
    subgraph "Limit Order Book"
        A["Ask Level 5 (Highest)"]
        B["Ask Level 4"]
        C["Ask Level 3"]
        D["Ask Level 2"]
        E["Ask Level 1 (Best Ask)"]
        F["Spread"]
        G["Bid Level 1 (Best Bid)"]
        H["Bid Level 2"]
        I["Bid Level 3"]
        J["Bid Level 4"]
        K["Bid Level 5 (Lowest)"]
    end
    
    L["Sell Order"] --> |"Price <= Best Bid"| M["Immediate Execution"]
    L --> |"Price = Specific Bid Level"| N["Partial Execution based on volume"]
    
    O["Buy Order"] --> |"Price >= Best Ask"| P["Immediate Execution"]
    O --> |"Price = Specific Ask Level"| Q["Partial Execution based on volume"]
```

Sources: [trademaster/environments/order_execution/eteo_environment.py:269-332](trademaster/environments/order_execution/eteo_environment.py:269-332)

## Reward and Evaluation Mechanism

The environment evaluates execution quality against a Time-Weighted Average Price (TWAP) benchmark:

1. **TWAP Strategy**: Divides total order size by the number of time steps and executes evenly
2. **Terminal Reward**: 
   - If `cash_left >= TWAP_value`: reward = 1
   - Otherwise: reward = 0

Performance metrics include:
- Cash Left: Remaining cash after execution
- TWAP Value: Expected cash based on TWAP strategy
- Cash Left Ratio: Percentage improvement over TWAP

```python
if cash_left >= TWAP_value:
    self.reward = 1
else:
    self.reward = 0
```

Sources: [trademaster/environments/order_execution/eteo_environment.py:359-383](trademaster/environments/order_execution/eteo_environment.py:359-383)

## Visualization and Analytics

At the terminal state, the environment provides visualization data including:

1. **Trading Points**: Timestamps of buys and sells
2. **Market Features**: Bid/ask distances quantized into levels
3. **Performance Metrics**: Cash Left, TWAP comparison, Cash Left Ratio

This data is used to generate visualizations for analyzing execution performance.

Sources: [trademaster/environments/order_execution/eteo_environment.py:384-436](trademaster/environments/order_execution/eteo_environment.py:384-436)

## Configuration and Usage

The environment accepts configuration parameters including:

- `initial_amount`: Starting capital
- `tech_indicator_list`: List of technical indicators
- `target_order`: Target order size to execute
- `length_keeping`: Maximum order history length

Example usage with a reinforcement learning agent:

```python
# Build environment from configuration
env = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))

# Initialize
state = env.reset()
done = False

# Training loop
while not done:
    action = agent.select_action(state)  # [volume, price]
    next_state, reward, done, info = env.step(action)
    agent.store_transition(state, action, reward, next_state, done)
    agent.learn()
    state = next_state
```

Sources: [trademaster/environments/order_execution/eteo_environment.py:19-87](trademaster/environments/order_execution/eteo_environment.py:19-87)

## PD Environment Variant

While the ETEO environment is the primary implementation, there is also an OrderExecutionPDEnvironment mentioned in the codebase. This variant may implement different order execution dynamics or reward mechanisms, but its specific details are not covered in the provided code sections.

Sources: [deploy/backend_service_test.py:53-55](deploy/backend_service_test.py:53-55)

---

# Page: High Frequency Trading Environment

# High Frequency Trading Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py](configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py)
- [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py](configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py)
- [configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py](configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py)
- [data/algorithmic_trading/BTC/test.csv](data/algorithmic_trading/BTC/test.csv)
- [data/algorithmic_trading/BTC/train.csv](data/algorithmic_trading/BTC/train.csv)
- [data/algorithmic_trading/BTC/valid.csv](data/algorithmic_trading/BTC/valid.csv)
- [data/high_frequency_trading/small_BTC/test.csv](data/high_frequency_trading/small_BTC/test.csv)
- [data/high_frequency_trading/small_BTC/test_labeled_3_300_-0.01_0.01.csv](data/high_frequency_trading/small_BTC/test_labeled_3_300_-0.01_0.01.csv)
- [data/order_execution/BTC/test.csv](data/order_execution/BTC/test.csv)
- [deploy/backend_service_test.py](deploy/backend_service_test.py)
- [tools/algorithmic_trading/auto_train.py](tools/algorithmic_trading/auto_train.py)
- [tools/missing_value_imputation/run.py](tools/missing_value_imputation/run.py)
- [tools/portfolio_management/train_investor_imitator.py](tools/portfolio_management/train_investor_imitator.py)
- [trademaster/agents/high_frequency_trading/ddqn.py](trademaster/agents/high_frequency_trading/ddqn.py)
- [trademaster/environments/algorithmic_trading/environment.py](trademaster/environments/algorithmic_trading/environment.py)
- [trademaster/environments/high_frequency_trading/environment.py](trademaster/environments/high_frequency_trading/environment.py)
- [trademaster/environments/order_execution/eteo_environment.py](trademaster/environments/order_execution/eteo_environment.py)
- [trademaster/environments/portfolio_management/deeptrader_environment.py](trademaster/environments/portfolio_management/deeptrader_environment.py)
- [trademaster/environments/portfolio_management/eiie_environment.py](trademaster/environments/portfolio_management/eiie_environment.py)
- [trademaster/environments/portfolio_management/environment.py](trademaster/environments/portfolio_management/environment.py)
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py](trademaster/environments/portfolio_management/inverstor_imitator_environment.py)
- [trademaster/environments/portfolio_management/sarl_environment.py](trademaster/environments/portfolio_management/sarl_environment.py)

</details>



This document provides detailed information about the High Frequency Trading (HFT) Environment in TradeMaster. HFT environments simulate ultra-fast trading scenarios where actions occur at frequencies measured in seconds or less, using order book data with multiple price levels. For information about other trading environments like Portfolio Management or Order Execution, see [Trading Environments Overview](#3).

## 1. Overview and Purpose

The High Frequency Trading Environment simulates a market where trading strategies can be executed at high frequencies based on detailed order book data. It is specialized for testing reinforcement learning algorithms in scenarios where trading decisions need to be made rapidly based on order book dynamics, with tight control over position sizing and transaction costs.

Key features of the HFT environment include:
- Order book-based price information with multiple levels
- Position-based action representation
- Transaction cost modeling
- Dynamic position constraints based on market liquidity
- Built-in demonstration generation using dynamic programming

Sources: [trademaster/environments/high_frequency_trading/environment.py:19-26](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:1-8]()

## 2. Environment Architecture

The HFT environment is structured as two specialized classes:

```mermaid
classDiagram
    class "Environments" {
        Base environment class
    }
    class "HighFrequencyTradingEnvironment" {
        +init(dataset, task, etc.)
        +reset()
        +step(action)
        +sell_value()
        +buy_value()
        +calculate_value()
        +get_final_return_rate()
        +evaualte()
        +making_multi_level_dp_demonstration()
    }
    class "HighFrequencyTradingTrainingEnvironment" {
        +init(dataset, task, etc.)
        +reset(i)
        +step(action)
    }
    
    Environments <|-- "HighFrequencyTradingEnvironment"
    "HighFrequencyTradingEnvironment" <|-- "HighFrequencyTradingTrainingEnvironment"
```

- **HighFrequencyTradingEnvironment**: The main environment class used for testing and validation
- **HighFrequencyTradingTrainingEnvironment**: A specialized variant used during training that provides episode-specific behaviors

Sources: [trademaster/environments/high_frequency_trading/environment.py:19-430](), [trademaster/environments/high_frequency_trading/environment.py:566-652]()

## 3. State and Action Space

### 3.1 State Space

The state space in HFT Environment consists of a vector of technical indicators from order book data:

```mermaid
flowchart LR
    A["Raw Order Book Data"] --> B["Feature Engineering"]
    B --> C["Technical Indicators"]
    C --> D["State Vector"]
    
    subgraph "State Components"
        E["Order Book Levels"]
        F["Price Metrics"]
        G["Volume Metrics"]
        H["Statistical Indicators"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
```

The state space is defined as a continuous Box space with shape determined by:
- Number of technical indicators
- Historical context (stack_length parameter)

Example indicators include:
- Bid/ask prices and sizes at multiple levels
- Price spreads and imbalances
- Moving averages and other technical indicators
- Volume metrics

Sources: [trademaster/environments/high_frequency_trading/environment.py:58-66](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:28-96]()

### 3.2 Action Space

The action space is discrete, representing different position sizes:

```mermaid
flowchart LR
    A["Discrete Actions (0 to N-1)"] --> B["Normalization"]
    B --> C["Position Sizes (0 to max_holding_number)"]
    
    subgraph "Action Examples"
        D["0 = No Position"]
        E["N/2 = 50% of max_holding_number"]
        F["N-1 = max_holding_number"]
    end
    
    C --> D
    C --> E
    C --> F
```

Actions are normalized between 0 and action_dim-1, mapping to positions between 0 and max_holding_number. The action space is constrained by available liquidity in the order book.

Sources: [trademaster/environments/high_frequency_trading/environment.py:58-59](), [trademaster/environments/high_frequency_trading/environment.py:207-210]()

## 4. Trading Mechanics

### 4.1 Position Management

The environment tracks position size and portfolio value through the following mechanisms:

```mermaid
flowchart TD
    A["Current Position"] --> B["Action Selection"]
    B --> C{"Position Change?"}
    C -->|"Increase"| D["Buy Operation"]
    C -->|"Decrease"| E["Sell Operation"]
    C -->|"None"| F["Hold Position"]
    
    D --> G["Calculate Buy Value"]
    E --> H["Calculate Sell Value"]
    
    G --> I["Apply Transaction Costs"]
    H --> I
    
    I --> J["Update Position"]
    J --> K["Calculate New Portfolio Value"]
    K --> L["Calculate Reward"]
```

When executing trades, the environment:
1. Calculates the target position based on the selected action
2. Determines if buying or selling is needed to reach the target position
3. Calculates the execution value based on the order book liquidity
4. Applies transaction costs
5. Updates the position and portfolio value

Sources: [trademaster/environments/high_frequency_trading/environment.py:86-133](), [trademaster/environments/high_frequency_trading/environment.py:211-267]()

### 4.2 Transaction Cost Modeling

Transaction costs are calculated as a percentage of the transaction value:

```
transaction_cost = transaction_value * transaction_cost_pct
```

These costs are applied to all buy and sell operations, reducing the amount of cryptocurrency received when selling and increasing the cost when buying.

Sources: [trademaster/environments/high_frequency_trading/environment.py:43-44](), [trademaster/environments/high_frequency_trading/environment.py:107-132]()

### 4.3 Liquidity Constraints

The environment models market liquidity constraints by checking available volume at each price level:

```
available_volume = sum(price_information[f"bid{i}_size"] for i in range(1, 5))
```

If a requested trade size exceeds available liquidity, the trade is constrained to the available amount. This prevents unrealistic trading volumes and makes the simulation more realistic.

Sources: [trademaster/environments/high_frequency_trading/environment.py:139-172](), [trademaster/environments/high_frequency_trading/environment.py:86-106]()

## 5. Reward Function and Terminal Conditions

### 5.1 Reward Calculation

The reward is calculated based on the change in portfolio value resulting from:
1. Price changes affecting held positions
2. Realized profits/losses from selling
3. Costs incurred from buying

```python
# For selling
reward = current_value + cash - previous_value

# For buying
reward = current_value - needed_cash - previous_value
```

Sources: [trademaster/environments/high_frequency_trading/environment.py:235-242](), [trademaster/environments/high_frequency_trading/environment.py:260-266]()

### 5.2 Terminal Conditions

An episode terminates when one of these conditions is met:
1. The end of the dataset is reached
2. In training mode, when the maximum episode length is reached

```python
self.terminal = (self.day >= len(self.df.index.unique()) - 1) or (
    self.day >= self.i + self.episode_length - 1
)
```

Sources: [trademaster/environments/high_frequency_trading/environment.py:210-211](), [trademaster/environments/high_frequency_trading/environment.py:660-662]()

## 6. Dynamic Programming Demonstration

A unique feature of the HFT environment is its built-in dynamic programming (DP) demonstration strategy:

```mermaid
flowchart TD
    A["Initialize DP Table"] --> B["Calculate Optimal Values for First Timestamp"]
    B --> C["Iterate Through Remaining Timestamps"]
    C --> D["For Each Possible Action"]
    D --> E["Calculate Value for Each Previous Action"]
    E --> F["Select Best Previous Action"]
    F --> G["Update DP Table"]
    
    G --> H{Next Timestamp?}
    H -->|Yes| C
    H -->|No| I["Backtrack to Find Optimal Action Sequence"]
    I --> J["Return Demonstration Actions"]
```

This demonstrates how to:
1. Use dynamic programming to find an optimal trading policy
2. Handle liquidity constraints and transaction costs in policy optimization
3. Create a baseline strategy for comparison with learning agents

Sources: [trademaster/environments/high_frequency_trading/environment.py:450-563]()

## 7. Performance Evaluation

At the end of each episode, the environment evaluates the trading performance with metrics including:

| Metric | Description |
|--------|-------------|
| Total Return | Percentage change in portfolio value |
| Volatility | Standard deviation of returns |
| Max Drawdown | Maximum observed decline in portfolio value |
| Required Money | Capital needed for the trading strategy |
| Commission Fees | Total transaction costs incurred |

The evaluation results are formatted and displayed as a table, providing a comprehensive assessment of the trading strategy's performance.

Sources: [trademaster/environments/high_frequency_trading/environment.py:297-316](), [trademaster/environments/high_frequency_trading/environment.py:388-407]()

## 8. Configuration and Customization

The HFT environment can be customized through various parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| transaction_cost_pct | Transaction cost as percentage | 0.00005 |
| tech_indicator_list | List of technical indicators | Various indicators |
| backward_num_timestamp | Number of historical timestamps for state | 1 |
| max_holding_number | Maximum position size | 0.01 |
| num_action | Number of discrete actions | 11 |
| max_punish | Penalty for exceeding liquidity | 1e12 |
| episode_length | Maximum steps per episode (training) | 14400 |

Sources: [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:20-133]()

## 9. Integration with Agents

```mermaid
flowchart LR
    A["HFT Environment"] --> B["State Observation"]
    B --> C["Agent (DDQN)"]
    C --> D["Action Selection"]
    D --> E["Position Change"]
    E --> F["Trade Execution"]
    F --> G["Reward Calculation"]
    G --> H["Agent Learning"]
    H --> C
```

The HFT environment is designed to work with reinforcement learning agents, particularly the DDQN (Double Deep Q-Network) agent. The key integration points include:

1. The environment provides states formatted for the agent's input
2. The agent selects discrete actions representing position changes
3. The environment provides rewards based on trading performance
4. The environment helps evaluate the agent's trading strategy

Sources: [trademaster/agents/high_frequency_trading/ddqn.py:19-36](), [trademaster/environments/high_frequency_trading/environment.py:340-349]()

## 10. Usage Example

The HFT environment is typically instantiated and used as follows:

1. Configure the dataset and environment parameters
2. Create the environment instance with the appropriate configuration
3. Create an agent that interfaces with the environment
4. Train the agent using the training environment
5. Evaluate the agent using the testing environment

The environment supports both training and testing modes, with specialized behaviors for each.

Sources: [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:1-137](), [tools/algorithmic_trading/auto_train.py:41-63]()

---

# Page: Trainer Implementations

# Trainer Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/algorithmic_trading/train.py](tools/algorithmic_trading/train.py)
- [tools/high_frequency_trading/train.py](tools/high_frequency_trading/train.py)
- [tools/order_execution/train_eteo.py](tools/order_execution/train_eteo.py)
- [tools/order_execution/train_pd.py](tools/order_execution/train_pd.py)
- [tools/portfolio_management/train.py](tools/portfolio_management/train.py)
- [tools/portfolio_management/train_deeptrader.py](tools/portfolio_management/train_deeptrader.py)
- [tools/portfolio_management/train_eiie.py](tools/portfolio_management/train_eiie.py)
- [tools/portfolio_management/train_sarl.py](tools/portfolio_management/train_sarl.py)
- [trademaster/datasets/portfolio_management/dataset.py](trademaster/datasets/portfolio_management/dataset.py)
- [trademaster/environments/order_execution/pd_environment.py](trademaster/environments/order_execution/pd_environment.py)
- [trademaster/trainers/algorithmic_trading/trainer.py](trademaster/trainers/algorithmic_trading/trainer.py)
- [trademaster/trainers/high_frequency_trading/trainer.py](trademaster/trainers/high_frequency_trading/trainer.py)
- [trademaster/trainers/order_execution/eteo_trainer.py](trademaster/trainers/order_execution/eteo_trainer.py)
- [trademaster/trainers/order_execution/pd_trainer.py](trademaster/trainers/order_execution/pd_trainer.py)
- [trademaster/trainers/portfolio_management/deeptrader_trainer.py](trademaster/trainers/portfolio_management/deeptrader_trainer.py)
- [trademaster/trainers/portfolio_management/eiie_trainer.py](trademaster/trainers/portfolio_management/eiie_trainer.py)
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py](trademaster/trainers/portfolio_management/investor_imitator_trainer.py)
- [trademaster/trainers/portfolio_management/sarl_trainer.py](trademaster/trainers/portfolio_management/sarl_trainer.py)
- [trademaster/trainers/portfolio_management/trainer.py](trademaster/trainers/portfolio_management/trainer.py)

</details>



This document provides a comprehensive overview of the trainer implementations in the TradeMaster framework. Trainers are core components that orchestrate the training, validation, and testing processes for different trading algorithms. They bridge environments, agents, and datasets, managing the complete reinforcement learning workflow.

For information about the environments these trainers operate on, see [Trading Environments](#3).

## Trainer Architecture Overview

The TradeMaster framework implements a modular trainer architecture with specialized implementations for different trading tasks.

```mermaid
classDiagram
    class Trainer {
        <<abstract>>
        +train_and_valid()
        +test()
        +init_before_training()
    }
    
    class PortfolioManagementTrainer {
        +train_and_valid()
        +test()
    }
    
    class AlgorithmicTradingTrainer {
        +train_and_valid()
        +test()
        +test_with_customize_policy()
        +test_with_customize_actions()
    }
    
    class OrderExecutionTrainer {
        +train_and_valid()
        +test()
    }
    
    class HighFrequencyTradingTrainer {
        +train_and_valid()
        +test()
        +test_with_customize_policy()
    }
    
    Trainer <|-- PortfolioManagementTrainer
    Trainer <|-- AlgorithmicTradingTrainer
    Trainer <|-- OrderExecutionTrainer
    Trainer <|-- HighFrequencyTradingTrainer
    
    PortfolioManagementTrainer <|-- PortfolioManagementEIIETrainer
    PortfolioManagementTrainer <|-- PortfolioManagementSARLTrainer
    PortfolioManagementTrainer <|-- PortfolioManagementDeepTraderTrainer
    PortfolioManagementTrainer <|-- PortfolioManagementInvestorImitatorTrainer
    
    OrderExecutionTrainer <|-- OrderExecutionETEOTrainer
    OrderExecutionTrainer <|-- OrderExecutionPDTrainer
```

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:1-256](). 
- [trademaster/trainers/portfolio_management/sarl_trainer.py:1-267]()
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:1-186]()
- [trademaster/trainers/algorithmic_trading/trainer.py:1-373]()
- [trademaster/trainers/order_execution/eteo_trainer.py:1-237]()
- [trademaster/trainers/order_execution/pd_trainer.py:1-269]()
- [trademaster/trainers/high_frequency_trading/trainer.py:1-213]()

## Trainer Registration and Builder Pattern

TradeMaster uses a registration mechanism to allow trainers to be created dynamically based on configuration files.

```mermaid
flowchart TD
    subgraph "Registration Phase"
        A["Trainer Class Definition"] --> B["@TRAINERS.register_module() Decorator"]
        B --> C["Class registered in TRAINERS registry"]
    end
    
    subgraph "Build Phase"
        D["Configuration File"] --> E["build_trainer() function"]
        E --> F["TRAINERS.build() called"]
        F --> G["Appropriate trainer instantiated"]
    end
    
    C -.-> F
```

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:18-19]()
- [trademaster/trainers/portfolio_management/sarl_trainer.py:58-59]()
- [trademaster/trainers/algorithmic_trading/trainer.py:17-18]()
- [tools/algorithmic_trading/train.py:104-108]()

## Common Trainer Lifecycle

All trainers implement a similar lifecycle, regardless of the specific trading task:

```mermaid
flowchart TD
    subgraph "Initialization"
        A["__init__()"] --> B["Initialize parameters"]
        B --> C["init_before_training()"]
        C --> D["Setup seeds, directories, device"]
    end
    
    subgraph "Training Process"
        E["train_and_valid()"] --> F["Initialize environment & buffer"]
        F --> G["Explore environment & collect data"]
        G --> H["Update agent networks"]
        H --> I["Periodic validation"]
        I --> J{{"More epochs?"}}
        J -->|"Yes"| G
        J -->|"No"| K["Save best model"]
    end
    
    subgraph "Testing Process"
        L["test()"] --> M["Load best model"]
        M --> N["Run test environment"]
        N --> O["Calculate metrics & save results"]
    end
    
    D --> E
    K --> L
```

Sources:
- [trademaster/trainers/algorithmic_trading/trainer.py:67-371]()
- [trademaster/trainers/portfolio_management/eiie_trainer.py:74-222]()

## Training and Validation Flow

The diagram below illustrates the detailed training and validation flow implemented by most trainers:

```mermaid
sequenceDiagram
    participant Trainer
    participant Agent
    participant TrainEnv as Training Environment
    participant ValidEnv as Validation Environment
    participant Buffer
    
    Trainer->>TrainEnv: reset()
    TrainEnv-->>Trainer: initial state
    Trainer->>Agent: Initialize with state
    
    loop For each epoch
        Trainer->>Agent: explore_env(TrainEnv, horizon_len)
        Agent->>TrainEnv: Multiple step() calls
        TrainEnv-->>Agent: states, rewards, done
        Agent-->>Trainer: buffer_items
        
        Trainer->>Buffer: update(buffer_items)
        
        Trainer->>Agent: update_net(buffer)
        Agent-->>Trainer: logging info
        
        alt Episode ended
            Trainer->>ValidEnv: reset()
            ValidEnv-->>Trainer: initial state
            
            loop Until done
                Trainer->>Agent: get_action(state)
                Agent-->>Trainer: action
                Trainer->>ValidEnv: step(action)
                ValidEnv-->>Trainer: new_state, reward, done, info
            end
            
            Trainer->>Trainer: Save model checkpoint
        end
    end
    
    Trainer->>Trainer: Find best validation performance
    Trainer->>Trainer: Save best model
```

Sources:
- [trademaster/trainers/algorithmic_trading/trainer.py:97-186]()
- [trademaster/trainers/portfolio_management/eiie_trainer.py:104-189]()
- [trademaster/trainers/order_execution/pd_trainer.py:115-234]()

## Testing and Evaluation Flow

```mermaid
sequenceDiagram
    participant Trainer
    participant Agent
    participant TestEnv as Test Environment
    participant Metrics
    
    Trainer->>Agent: load_best_model()
    Trainer->>TestEnv: reset()
    TestEnv-->>Trainer: initial state
    
    loop Until done
        Trainer->>Agent: get_action(state)
        Agent-->>Trainer: action
        Trainer->>TestEnv: step(action)
        TestEnv-->>Trainer: new_state, reward, done, info
    end
    
    Trainer->>TestEnv: save_asset_memory(), save_portfolio_return_memory(), etc.
    TestEnv-->>Trainer: performance data
    
    Trainer->>Metrics: Plot and calculate metrics
    Trainer->>Trainer: Save results to CSV
```

Sources:
- [trademaster/trainers/algorithmic_trading/trainer.py:272-304]()
- [trademaster/trainers/portfolio_management/eiie_trainer.py:191-222]()
- [trademaster/trainers/order_execution/eteo_trainer.py:198-236]()

## Portfolio Management Trainers

Portfolio management trainers orchestrate the training of agents that learn to allocate assets across multiple instruments.

### EIIE Trainer

The PortfolioManagementEIIETrainer implements training for the Ensemble of Identical Independent Evaluators algorithm, specialized for portfolio management tasks.

Key characteristics:
- Works with state representations of shape `(num_envs, action_dim, time_steps, state_dim)`
- Uses a replay buffer for storing transitions
- Implements off-policy learning (typically DQN-based)
- Provides comparison with baseline strategies in validation and testing

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:19-222]()
- [tools/portfolio_management/train_eiie.py:108-112]()

### SARL Trainer

The PortfolioManagementSARLTrainer leverages Ray for distributed training of portfolio management agents. It supports multiple RL algorithms like PPO, A2C, DDPG, and SAC.

Key characteristics:
- Uses Ray for distributed training
- Dynamically selects the appropriate algorithm based on configuration
- Implements both training and "dynamics test" for different market conditions
- Generates radar charts for performance visualization

Sources:
- [trademaster/trainers/portfolio_management/sarl_trainer.py:59-267]()
- [tools/portfolio_management/train_sarl.py:54-64]()

### DeepTrader Trainer

The PortfolioManagementDeepTraderTrainer implements the DeepTrader approach which incorporates market conditions embedding.

Key characteristics:
- Uses correlation matrices for representing relationships between assets
- Has separate networks for asset-level and market-level information
- Specialized state handling for both market and asset information
- Implements a combined training approach for both networks

Sources:
- [trademaster/trainers/portfolio_management/deeptrader_trainer.py:59-307]()
- [tools/portfolio_management/train_deeptrader.py:110-115]()

### Investor Imitator Trainer

The PortfolioManagementInvestorImitatorTrainer implements imitation learning for portfolio management.

Key characteristics:
- Simpler exploration process compared to other trainers
- Direct usage of agent's action without additional processing
- Focuses on imitating expert investment strategies
- Implements custom test functions for benchmarking

Sources:
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:15-185]()

## Algorithmic Trading Trainer

The AlgorithmicTradingTrainer is designed for training agents that make discrete trading decisions (buy, sell, hold).

Key characteristics:
- Works with discrete action spaces
- Supports both random and policy-based exploration
- Implements additional testing methods for comparing with baseline strategies
- Provides custom policy evaluation through `test_with_customize_policy` and `test_with_customize_actions`

Sources:
- [trademaster/trainers/algorithmic_trading/trainer.py:18-372]()
- [tools/algorithmic_trading/train.py:104-108]()

## Order Execution Trainers

Order execution trainers focus on optimizing the execution of large orders to minimize market impact and maximize returns.

### ETEO Trainer

The OrderExecutionETEOTrainer implements the End-to-End Optimal approach for order execution.

Key characteristics:
- Specialized state initialization through `init_states`
- Works with states representing time-series data
- Supports visualization of trading decisions through market plots
- Implements both on-policy and off-policy learning

Sources:
- [trademaster/trainers/order_execution/eteo_trainer.py:16-236]()
- [tools/order_execution/train_eteo.py:103-108]()

### PD Trainer

The OrderExecutionPDTrainer implements Oracle Policy Distillation for order execution, using a teacher-student framework.

Key characteristics:
- Implements a two-phase training process (teacher then student)
- Uses separate buffers for teacher and student
- Works with both public (imperfect) and private (perfect) state information
- Specialized transition structure for the teacher-student framework

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:18-268]()
- [tools/order_execution/train_pd.py:108-113]()
- [trademaster/environments/order_execution/pd_environment.py:18-239]()

## High Frequency Trading Trainer

The HighFrequencyTradingTrainer is specialized for high-frequency trading using DDQN.

Key characteristics:
- Uses n-step returns for more efficient learning
- Specialized replay buffer for high-frequency data
- Fixed episode length based on environment configuration
- Random start points for training episodes to improve generalization

Sources:
- [trademaster/trainers/high_frequency_trading/trainer.py:13-213]()
- [tools/high_frequency_trading/train.py:120-129]()

## Integration with Other Components

Trainers integrate with other TradeMaster components as shown below:

```mermaid
flowchart TD
    subgraph "Configuration System"
        A["Config Files"]
        B["MMCV Config"]
    end
    
    subgraph "Core Components"
        C["Dataset Builder"]
        D["Environment Builder"]
        E["Agent Builder"]
        F["Trainer Builder"]
        G["Network Builder"]
        H["Optimizer Builder"]
        I["Loss Builder"]
    end
    
    subgraph "Training Components"
        J["Training Environment"]
        K["Validation Environment"]
        L["Test Environment"]
        M["Agent"]
        N["Trainer"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    
    C --> J
    C --> K 
    C --> L
    
    D --> J
    D --> K
    D --> L
    
    G --> M
    H --> M
    I --> M
    
    E --> M
    
    F --> N
    
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources:
- [tools/algorithmic_trading/train.py:27-141]()
- [tools/portfolio_management/train_eiie.py:25-147]()
- [tools/order_execution/train_pd.py:27-138]()

## Training Script Flow

The diagram below illustrates how training scripts use trainers:

```mermaid
sequenceDiagram
    participant Script
    participant Config
    participant Dataset
    participant Environment
    participant Agent
    participant Trainer
    
    Script->>Config: Load configuration
    Script->>Dataset: build_dataset(cfg)
    
    Script->>Environment: build_environment(cfg, dataset, "train")
    Script->>Environment: build_environment(cfg, dataset, "valid")
    Script->>Environment: build_environment(cfg, dataset, "test")
    
    Script->>Agent: build_agent(cfg, action_dim, state_dim, ...)
    
    Script->>Trainer: build_trainer(cfg, train_env, valid_env, test_env, agent)
    
    alt task == "train"
        Script->>Trainer: train_and_valid()
    else task == "test"
        Script->>Trainer: test()
    else task == "dynamics_test"
        Script->>Trainer: test with custom policies
    end
```

Sources:
- [tools/algorithmic_trading/train.py:37-139]()
- [tools/portfolio_management/train_eiie.py:38-147]()
- [tools/order_execution/train_pd.py:39-139]()

## Conclusion

The trainer implementations in TradeMaster provide a comprehensive framework for training, validating, and testing reinforcement learning agents for various trading tasks. Their modular design allows for easy extension and customization, while maintaining a consistent interface across different trading domains.

The next sections will explore each type of trainer in more detail, covering their specific training approaches, hyperparameters, and evaluation methods. See [Portfolio Management Trainers](#4.1), [Algorithmic Trading Trainers](#4.2), [Order Execution Trainers](#4.3), and [High Frequency Trading Trainers](#4.4) for more details.

---

# Page: Portfolio Management Trainers

# Portfolio Management Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trademaster/datasets/portfolio_management/dataset.py](trademaster/datasets/portfolio_management/dataset.py)
- [trademaster/environments/order_execution/pd_environment.py](trademaster/environments/order_execution/pd_environment.py)
- [trademaster/trainers/algorithmic_trading/trainer.py](trademaster/trainers/algorithmic_trading/trainer.py)
- [trademaster/trainers/high_frequency_trading/trainer.py](trademaster/trainers/high_frequency_trading/trainer.py)
- [trademaster/trainers/order_execution/eteo_trainer.py](trademaster/trainers/order_execution/eteo_trainer.py)
- [trademaster/trainers/order_execution/pd_trainer.py](trademaster/trainers/order_execution/pd_trainer.py)
- [trademaster/trainers/portfolio_management/deeptrader_trainer.py](trademaster/trainers/portfolio_management/deeptrader_trainer.py)
- [trademaster/trainers/portfolio_management/eiie_trainer.py](trademaster/trainers/portfolio_management/eiie_trainer.py)
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py](trademaster/trainers/portfolio_management/investor_imitator_trainer.py)
- [trademaster/trainers/portfolio_management/sarl_trainer.py](trademaster/trainers/portfolio_management/sarl_trainer.py)
- [trademaster/trainers/portfolio_management/trainer.py](trademaster/trainers/portfolio_management/trainer.py)

</details>



## Purpose and Scope

This document details the Portfolio Management Trainers in the TradeMaster framework, which are responsible for training, validating, and testing portfolio management agents. These trainers orchestrate the learning process for different portfolio management algorithms including EIIE, SARL, DeepTrader, and Investor Imitator. For information about training environments, see [Trading Environments](#3) and specifically [Portfolio Management Environment](#3.2).

## Trainer Architecture

Portfolio Management Trainers in TradeMaster follow a common architectural pattern while implementing algorithm-specific training methods.

```mermaid
classDiagram
    class "Trainer" {
        +train_and_valid()
        +test()
        +init_before_training()
    }
    
    class "PortfolioManagementEIIETrainer" {
        +train_and_valid()
        +test()
        +test_with_customize_policy()
    }
    
    class "PortfolioManagementSARLTrainer" {
        +train_and_valid()
        +test()
        +dynamics_test()
    }
    
    class "PortfolioManagementInvestorImitatorTrainer" {
        +train_and_valid()
        +test()
        +test_with_customize_policy()
    }
    
    class "PortfolioManagementDeepTraderTrainer" {
        +train_and_valid()
        +test()
    }
    
    class "PortfolioManagementTrainer" {
        +train_and_valid()
        +test()
    }
    
    Trainer <|-- PortfolioManagementEIIETrainer
    Trainer <|-- PortfolioManagementSARLTrainer
    Trainer <|-- PortfolioManagementInvestorImitatorTrainer
    Trainer <|-- PortfolioManagementDeepTraderTrainer
    Trainer <|-- PortfolioManagementTrainer
```

**Diagram: Portfolio Management Trainer Class Hierarchy**

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:18-19](), [trademaster/trainers/portfolio_management/sarl_trainer.py:58-59](), [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:15-16](), [trademaster/trainers/portfolio_management/deeptrader_trainer.py:59-60](), [trademaster/trainers/portfolio_management/trainer.py:76-77]()

### Core Components and Workflow

All Portfolio Management Trainers share a common workflow but implement algorithm-specific training methods:

```mermaid
graph TD
    subgraph "Training Process"
        A["Initialize Environment & Agent"] --> B["Setup Replay Buffer"]
        B --> C["Training Loop"]
        C --> D["Exploration"]
        D --> E["Update Network"]
        E --> F["Validation"]
        F --> G["Save Checkpoint"]
        G --> |Next Epoch| C
        G --> |Final Epoch| H["Save Best Model"]
    end
    
    subgraph "Testing Process"
        I["Load Best Model"] --> J["Reset Test Environment"]
        J --> K["Execute Policy"]
        K --> L["Record Performance"]
        L --> M["Visualize Results"]
    end
```

**Diagram: Portfolio Management Trainer Workflow**

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:104-186](), [trademaster/trainers/portfolio_management/sarl_trainer.py:110-146](), [trademaster/trainers/portfolio_management/deeptrader_trainer.py:148-271]()

## Trainer Implementations

TradeMaster provides several specialized trainers for portfolio management tasks:

### EIIE Trainer

The Ensemble of Identical Independent Evaluators (EIIE) Trainer implements a deep reinforcement learning approach for portfolio management.

```mermaid
graph TD
    subgraph "PortfolioManagementEIIETrainer Components"
        A["Agent"] --> |"explore_env()"| B["Train Environment"]
        A --> |"update_net()"| C["Buffer"]
        A --> |"act()"| D["Valid/Test Environment"]
        E["ReplayBuffer"] --> C
    end
    
    subgraph "Core Methods"
        F["train_and_valid()"] --> G["explore_env()"]
        G --> H["update_net()"]
        H --> I["Validation Loop"]
        I --> J["Save Checkpoint"]
        
        K["test()"] --> L["Load Best Model"]
        L --> M["Test Loop"]
        M --> N["Record Results"]
    end
```

**Diagram: EIIE Trainer Architecture**

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:104-222]()

Key features:
- Uses a general replay buffer for experience collection
- Supports both off-policy and on-policy training
- Handles multi-dimensional state representations for portfolio assets
- Implements custom policy testing capabilities

### SARL Trainer

The State-Aware Reinforcement Learning (SARL) Trainer leverages Ray for distributed training of portfolio management agents.

```mermaid
graph TD
    subgraph "PortfolioManagementSARLTrainer Components"
        A["RLlib Trainer"] --> |"train()"| B["SARL Environment"]
        A --> |"compute_single_action()"| C["Valid/Test Environment"]
        D["Ray Framework"] --> A
    end
    
    subgraph "Algorithm Selection"
        E["select_algorithms()"] --> F["A2C"]
        E --> G["DDPG"]
        E --> H["PG"]
        E --> I["PPO"] 
        E --> J["SAC"]
        E --> K["TD3"]
    end
    
    subgraph "Dynamic Testing"
        L["dynamics_test()"] --> M["Test Dynamic Environments"]
        M --> N["Calculate Radar Scores"]
        N --> O["Plot Radar Chart"]
    end
```

**Diagram: SARL Trainer Architecture**

Sources: [trademaster/trainers/portfolio_management/sarl_trainer.py:26-46](), [trademaster/trainers/portfolio_management/sarl_trainer.py:110-146](), [trademaster/trainers/portfolio_management/sarl_trainer.py:180-266]()

Key features:
- Integrates with Ray RLlib for distributed training
- Supports multiple RL algorithms (A2C, DDPG, PG, PPO, SAC, TD3)
- Implements market dynamics testing capabilities
- Uses radar charts for performance visualization

### Investor Imitator Trainer

The Investor Imitator Trainer implements an imitation learning approach for portfolio management.

```mermaid
graph TD
    subgraph "PortfolioManagementInvestorImitatorTrainer Components"
        A["Agent"] --> |"get_action()"| B["Environment"]
        A --> |"update_net()"| C["Update Network"]
    end
    
    subgraph "Training Process"
        D["train_and_valid()"] --> E["Environment Reset"]
        E --> F["Get Action"]
        F --> G["Environment Step"]
        G --> H["Collect Reward"]
        H --> I["Update Network"]
        I --> J["Validation"]
        J --> K["Save Model"]
    end
    
    subgraph "Custom Testing"
        L["test_with_customize_policy()"] --> M["Apply Custom Policy"]
        M --> N["Record Results"]
    end
```

**Diagram: Investor Imitator Trainer Architecture**

Sources: [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:74-125](), [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:155-185]()

Key features:
- Simpler architecture focused on imitation learning
- Uses direct action retrieval instead of exploration
- Supports custom policy testing

### DeepTrader Trainer

The DeepTrader Trainer implements a deep reinforcement learning approach with market conditions embedding.

```mermaid
graph TD
    subgraph "PortfolioManagementDeepTraderTrainer Components"
        A["Agent"] --> |"explore_env()"| B["Environment"]
        C["Market Information"] --> D["make_market_information()"]
        E["Asset Correlation"] --> F["make_correlation_information()"]
    end
    
    subgraph "Network Components"
        G["act_net"] --> H["Asset Network"]
        I["market_net"] --> J["Market Network"]
    end
    
    subgraph "Training Process"
        K["train_and_valid()"] --> L["Compute Weights"]
        L --> M["Environment Step"]
        M --> N["Store Transition"]
        N --> O["Learn"]
    end
```

**Diagram: DeepTrader Trainer Architecture**

Sources: [trademaster/trainers/portfolio_management/deeptrader_trainer.py:23-57](), [trademaster/trainers/portfolio_management/deeptrader_trainer.py:148-307]()

Key features:
- Incorporates market information and asset correlation
- Uses separate networks for asset and market modeling
- Focuses on risk-return balanced portfolio management

### Generic Portfolio Management Trainer

TradeMaster also provides a generic Portfolio Management Trainer that integrates with various RL algorithms.

```mermaid
graph TD
    subgraph "PortfolioManagementTrainer Components"
        A["Ray RLlib Trainer"] --> |"train()"| B["Environment"]
        A --> |"compute_single_action()"| C["Action Selection"]
        C --> D["Environment Step"]
    end
    
    subgraph "Algorithm Integration"
        E["select_algorithms()"] --> F["A2C/DDPG/PG/PPO/SAC/TD3"]
        F --> A
    end
    
    subgraph "Training Process"
        G["train_and_valid()"] --> H["Training Loop"]
        H --> I["Validation Loop"]
        I --> J["Save Checkpoint"]
        J --> K["Find Best Model"]
    end
```

**Diagram: Generic Portfolio Management Trainer Architecture**

Sources: [trademaster/trainers/portfolio_management/trainer.py:28-47](), [trademaster/trainers/portfolio_management/trainer.py:129-171]()

Key features:
- Integrates with Ray for distributed training
- Supports multiple RL algorithms through a common interface
- Uses object-based model saving and loading

## Training Process and Configuration

### Initialization and Configuration

All portfolio management trainers have similar initialization patterns:

```python
# Common initialization parameters
self.device = get_attr(kwargs, "device", None)
self.train_environment = get_attr(kwargs, "train_environment", None)
self.valid_environment = get_attr(kwargs, "valid_environment", None)
self.test_environment = get_attr(kwargs, "test_environment", None)
self.agent = get_attr(kwargs, "agent", None)
self.work_dir = get_attr(kwargs, "work_dir", None)
self.epochs = get_attr(kwargs, "epochs", 20)
```

Key configuration components include:

| Parameter | Description |
|-----------|-------------|
| `device` | Computation device (CPU/GPU) |
| `train_environment` | Training environment instance |
| `valid_environment` | Validation environment instance |
| `test_environment` | Testing environment instance |
| `agent` | RL agent or policy network |
| `work_dir` | Directory for saving checkpoints and results |
| `epochs` | Number of training epochs |
| `batch_size` | Batch size for training |
| `buffer_size` | Replay buffer size for off-policy methods |
| `num_envs` | Number of parallel environments |

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:20-43](), [trademaster/trainers/portfolio_management/sarl_trainer.py:60-71](), [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:20-31]()

### Training and Validation

The training process follows a common pattern across trainers:

1. Initialize environments and agent
2. Set up replay buffer (for off-policy methods)
3. For each epoch:
   - Explore environment and collect experiences
   - Update network based on collected experiences
   - Validate on validation environment
   - Save checkpoint
4. Identify best model based on validation performance
5. Save best model

```mermaid
sequenceDiagram
    participant T as Trainer
    participant E as Environment
    participant A as Agent
    participant B as Buffer
    
    T->>E: reset()
    E-->>T: initial_state
    T->>A: set last_state
    
    loop For each epoch
        T->>A: explore_env(environment, horizon_len)
        A->>E: step(action)
        E-->>A: next_state, reward, done
        A-->>T: buffer_items
        T->>B: update(buffer_items)
        T->>A: update_net(buffer)
        
        T->>E: reset() (validation env)
        E-->>T: initial_state
        
        loop Until done
            T->>A: get_action(state)
            A-->>T: action
            T->>E: step(action)
            E-->>T: next_state, reward, done
        end
        
        T->>T: save_model(checkpoint)
    end
    
    T->>T: find_best_model()
    T->>T: save_best_model()
```

**Diagram: Training and Validation Sequence**

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:104-186](), [trademaster/trainers/portfolio_management/sarl_trainer.py:110-146]()

### Testing

The testing process is consistent across trainers:

1. Load best model
2. Reset test environment
3. Execute policy until done
4. Record and visualize results

```mermaid
graph TD
    A["load_best_model()"] --> B["test_environment.reset()"]
    B --> C["Agent Policy Loop"]
    C --> D["Save Results"]
    D --> E["Plot Performance"]
    
    subgraph "Agent Policy Loop"
        F["Get State"] --> G["Compute Action"]
        G --> H["Environment Step"]
        H --> I["Check Done"]
        I -->|"Not Done"| F
        I -->|"Done"| J["Exit Loop"]
    end
```

**Diagram: Testing Process Flow**

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:191-222](), [trademaster/trainers/portfolio_management/sarl_trainer.py:173-179](), [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:127-153]()

## Performance Evaluation and Visualization

All portfolio management trainers include capabilities for performance evaluation and visualization:

1. Portfolio return tracking
2. Asset value recording
3. Visualization against baselines
4. Market dynamics evaluation (for SARL)

```mermaid
graph TD
    A["Test Environment"] --> B["Asset Memory"]
    A --> C["Portfolio Return Memory"]
    
    B --> D["Total Assets"]
    C --> E["Daily Returns"]
    
    D --> F["plot_metric_against_baseline()"]
    E --> G["Performance Metrics"]
    
    subgraph "SARL Specific"
        H["dynamics_test()"] --> I["Test Dynamic Environments"]
        I --> J["Calculate Radar Scores"]
        J --> K["plot_radar_chart()"]
    end
```

**Diagram: Performance Evaluation Components**

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:213-222](), [trademaster/trainers/portfolio_management/sarl_trainer.py:180-266]()

## Custom Policy Testing

Several trainers (EIIE, Investor Imitator) provide capabilities for testing with custom policies:

```python
def test_with_customize_policy(self, policy, customize_policy_id, extra_parameters=None):
    # Reset test environment
    state = self.test_environment.reset()
    self.test_environment.test_id = customize_policy_id
    
    # Run policy until done
    while True:
        action = policy(state, self.test_environment)
        state, reward, done, _ = self.test_environment.step(action)
        if done:
            break
    
    # Save and return results
    return daily_return
```

This allows for comparison of learned policies against custom strategies like:
- Average holding (equal weights)
- Do-nothing (hold cash only)
- Other baseline strategies

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:224-256](), [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:155-185]()

## Usage and Integration

Portfolio Management Trainers are integrated into the TradeMaster framework through a builder pattern. They are registered using the `@TRAINERS.register_module()` decorator and can be instantiated from configuration files.

```python
@TRAINERS.register_module()
class PortfolioManagementEIIETrainer(Trainer):
    def __init__(self, **kwargs):
        super(PortfolioManagementEIIETrainer, self).__init__()
        # Initialization code
```

To use a trainer, you would typically:
1. Define a configuration file
2. Build environment, agent, and trainer components
3. Execute training, validation, and testing

Sources: [trademaster/trainers/portfolio_management/eiie_trainer.py:18-19](), [trademaster/trainers/portfolio_management/sarl_trainer.py:58-59]()

---

# Page: Algorithmic Trading Trainers

# Algorithmic Trading Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/algorithmic_trading/train.py](tools/algorithmic_trading/train.py)
- [tools/high_frequency_trading/train.py](tools/high_frequency_trading/train.py)
- [tools/order_execution/train_eteo.py](tools/order_execution/train_eteo.py)
- [tools/order_execution/train_pd.py](tools/order_execution/train_pd.py)
- [tools/portfolio_management/train.py](tools/portfolio_management/train.py)
- [tools/portfolio_management/train_deeptrader.py](tools/portfolio_management/train_deeptrader.py)
- [tools/portfolio_management/train_eiie.py](tools/portfolio_management/train_eiie.py)
- [tools/portfolio_management/train_sarl.py](tools/portfolio_management/train_sarl.py)
- [trademaster/datasets/portfolio_management/dataset.py](trademaster/datasets/portfolio_management/dataset.py)
- [trademaster/environments/order_execution/pd_environment.py](trademaster/environments/order_execution/pd_environment.py)
- [trademaster/trainers/algorithmic_trading/trainer.py](trademaster/trainers/algorithmic_trading/trainer.py)
- [trademaster/trainers/high_frequency_trading/trainer.py](trademaster/trainers/high_frequency_trading/trainer.py)
- [trademaster/trainers/order_execution/eteo_trainer.py](trademaster/trainers/order_execution/eteo_trainer.py)
- [trademaster/trainers/order_execution/pd_trainer.py](trademaster/trainers/order_execution/pd_trainer.py)
- [trademaster/trainers/portfolio_management/deeptrader_trainer.py](trademaster/trainers/portfolio_management/deeptrader_trainer.py)
- [trademaster/trainers/portfolio_management/eiie_trainer.py](trademaster/trainers/portfolio_management/eiie_trainer.py)
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py](trademaster/trainers/portfolio_management/investor_imitator_trainer.py)
- [trademaster/trainers/portfolio_management/sarl_trainer.py](trademaster/trainers/portfolio_management/sarl_trainer.py)
- [trademaster/trainers/portfolio_management/trainer.py](trademaster/trainers/portfolio_management/trainer.py)

</details>



This document provides detailed information about algorithmic trading trainers in the TradeMaster framework. These trainers orchestrate the training, validation, and testing of reinforcement learning agents for algorithmic trading tasks. For trainers related to other trading tasks such as portfolio management, order execution, or high-frequency trading, see [Portfolio Management Trainers](#4.1), [Order Execution Trainers](#4.3), and [High Frequency Trading Trainers](#4.4).

## Architecture Overview

Algorithmic trading trainers in TradeMaster follow a modular architecture that facilitates the training and evaluation of reinforcement learning agents for executing trades. The core component is the `AlgorithmicTradingTrainer` class, which inherits from a base `Trainer` class and is registered in the trainers registry.

```mermaid
classDiagram
    class Trainer {
        <<abstract>>
        +train_and_valid()
        +test()
    }
    
    class AlgorithmicTradingTrainer {
        -num_envs
        -device
        -train_environment
        -valid_environment
        -test_environment
        -agent
        -work_dir
        -random_seed
        -epochs
        -buffer
        +init_before_training()
        +train_and_valid()
        +test()
        +test_with_customize_policy(policy, customize_policy_id)
        +test_with_customize_actions(customize_actions, customize_actions_id)
    }
    
    Trainer <|-- AlgorithmicTradingTrainer
```

The trainer orchestrates interactions between reinforcement learning agents and trading environments:

```mermaid
flowchart LR
    subgraph "Algorithmic Trading Training System"
        A["AlgorithmicTradingTrainer"] --- B["AlgorithmicTradingAgent"]
        A --- C["AlgorithmicTradingEnvironment"]
        A --- D["ReplayBuffer"]
        B --- E["Neural Networks (act, cri)"]
        B --- F["Optimizers"]
        B --- G["Loss Functions"]
    end
```

Sources: [trademaster/trainers/algorithmic_trading/trainer.py:18-22](trademaster/trainers/algorithmic_trading/trainer.py:18-22), [tools/algorithmic_trading/train.py:104-108](tools/algorithmic_trading/train.py:104-108)

## Key Components

### Trainer Class

The `AlgorithmicTradingTrainer` class manages the entire training process. It holds references to:

1. **Environments:**
   - `train_environment`: For collecting training data
   - `valid_environment`: For validating model performance
   - `test_environment`: For final performance evaluation

2. **Agent:** Contains the policy network, value network, and methods for selecting actions and updating networks

3. **Replay Buffer:** Stores transitions (state, action, reward, next_state) for off-policy training

4. **Training parameters:**
   - `if_off_policy`: Whether to use off-policy (e.g., DQN) or on-policy (e.g., PPO) algorithms
   - `batch_size`: Number of transitions sampled from buffer for each update
   - `horizon_len`: Number of steps to collect before updating networks
   - `buffer_size`: Maximum size of replay buffer

```mermaid
flowchart TD
    subgraph "AlgorithmicTradingTrainer"
        A["init_before_training()"] --> B["train_and_valid()"]
        B --> C["test()"]
        
        subgraph "train_and_valid()"
            D["Initialize agent state"] --> E["Initialize buffer"]
            E --> F["Explore environment"] --> G["Update networks"]
            G --> H["Validate"] --> I["Save model"]
            I --> J["Repeat for epochs"]
        end
        
        subgraph "test()"
            K["Load best model"] --> L["Test performance"]
            L --> M["Save results"]
        end
    end
```

Sources: [trademaster/trainers/algorithmic_trading/trainer.py:18-69](trademaster/trainers/algorithmic_trading/trainer.py:18-69), [trademaster/trainers/algorithmic_trading/trainer.py:97-186](trademaster/trainers/algorithmic_trading/trainer.py:97-186), [trademaster/trainers/algorithmic_trading/trainer.py:272-304](trademaster/trainers/algorithmic_trading/trainer.py:272-304)

### Configuration and Initialization

The trainer is configured with various parameters that control the training process:

```
- num_envs: Number of parallel environments
- device: CPU or GPU for computation
- seeds_list: Random seeds for reproducibility
- if_discrete: Whether the action space is discrete or continuous
- if_off_policy: Whether to use off-policy learning algorithms
- batch_size: Size of batches sampled from replay buffer
- horizon_len: Number of steps to explore before updating
- buffer_size: Maximum size of replay buffer
- epochs: Number of training epochs
```

During initialization, the trainer sets up the work directory, creates necessary folders, configures random seeds, and prepares for training.

Sources: [trademaster/trainers/algorithmic_trading/trainer.py:18-69](trademaster/trainers/algorithmic_trading/trainer.py:18-69), [trademaster/trainers/algorithmic_trading/trainer.py:69-96](trademaster/trainers/algorithmic_trading/trainer.py:69-96)

## Training Workflow

The training process in algorithmic trading trainers follows a structured workflow:

```mermaid
sequenceDiagram
    participant Trainer as AlgorithmicTradingTrainer
    participant Agent as Agent
    participant TrainEnv as TrainingEnvironment
    participant ValidEnv as ValidationEnvironment
    participant Buffer as ReplayBuffer
    
    Trainer->>Trainer: init_before_training()
    Trainer->>TrainEnv: reset()
    TrainEnv-->>Trainer: initial_state
    Trainer->>Agent: set last_state
    
    loop For each epoch
        Trainer->>Agent: explore_env(train_environment, horizon_len)
        Agent->>TrainEnv: step(action)
        TrainEnv-->>Agent: next_state, reward, done, info
        Agent-->>Trainer: buffer_items
        
        Trainer->>Buffer: update(buffer_items)
        Trainer->>Agent: update_net(buffer)
        
        alt If episode is complete
            Trainer->>ValidEnv: reset()
            ValidEnv-->>Trainer: initial_state
            
            loop Until done
                Trainer->>Agent: get_action(state)
                Agent-->>Trainer: action
                Trainer->>ValidEnv: step(action)
                ValidEnv-->>Trainer: next_state, reward, done, info
            end
            
            Trainer->>Trainer: save_model(checkpoints_path, epoch)
        end
    end
    
    Trainer->>Trainer: Find best model
    Trainer->>Trainer: Save best model
```

The key steps in the training workflow are:

1. **Initialization**: Set up the environment, agent, and replay buffer
2. **Data Collection**: Explore the environment to collect transitions
3. **Network Update**: Update the agent's networks using data from the buffer
4. **Validation**: Periodically evaluate the agent on the validation environment
5. **Saving**: Save models after each validation
6. **Selection**: After training, select and save the best model based on validation performance

Sources: [trademaster/trainers/algorithmic_trading/trainer.py:97-186](trademaster/trainers/algorithmic_trading/trainer.py:97-186)

## Testing and Evaluation

The testing process evaluates the trained agent on unseen data:

```mermaid
sequenceDiagram
    participant Trainer as AlgorithmicTradingTrainer
    participant Agent as Agent
    participant TestEnv as TestEnvironment
    
    Trainer->>Agent: load_best_model()
    Trainer->>TestEnv: reset()
    TestEnv-->>Trainer: initial_state
    
    loop Until done
        Trainer->>Agent: act(state)
        Agent-->>Trainer: action
        Trainer->>TestEnv: step(action)
        TestEnv-->>Trainer: next_state, reward, done, info
    end
    
    Trainer->>TestEnv: save_asset_memory()
    Trainer->>TestEnv: save_portfolio_return_memory()
    Trainer->>Trainer: Save test results
```

The trainer provides specialized testing methods:

1. **Standard Testing**: `test()` - Evaluates the trained model on the test environment
2. **Custom Policy Testing**: `test_with_customize_policy()` - Tests with a custom policy function
3. **Custom Actions Testing**: `test_with_customize_actions()` - Tests with a predetermined sequence of actions

Testing produces performance metrics and visualizations, including:
- Daily returns
- Total assets over time
- Comparisons against baseline strategies (e.g., buy-and-hold)

Sources: [trademaster/trainers/algorithmic_trading/trainer.py:272-304](trademaster/trainers/algorithmic_trading/trainer.py:272-304), [trademaster/trainers/algorithmic_trading/trainer.py:306-337](trademaster/trainers/algorithmic_trading/trainer.py:306-337), [trademaster/trainers/algorithmic_trading/trainer.py:336-370](trademaster/trainers/algorithmic_trading/trainer.py:336-370)

## Integration with TradeMaster Framework

The algorithmic trading trainer integrates with the wider TradeMaster framework through a builder pattern:

```mermaid
flowchart TD
    A["Config"] --> B["build_dataset"]
    B --> C["build_environment"]
    A --> D["build_net (act, cri)"]
    A --> E["build_optimizer"]
    A --> F["build_loss"]
    A --> G["build_transition"]
    
    B --> H["build_agent"]
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["build_trainer"]
    C --> I
    
    I --> J["train_and_valid()"]
    I --> K["test()"]
```

The training script (`tools/algorithmic_trading/train.py`) showcases this integration:

1. Load configuration from a config file
2. Build dataset, environments, networks, etc.
3. Create the agent with these components
4. Build the trainer with the agent and environments
5. Execute training or testing based on the command-line arguments

Sources: [tools/algorithmic_trading/train.py:37-139](tools/algorithmic_trading/train.py:37-139)

## Customization and Extension

The trainer supports various customization options:

### Dynamics Testing

One notable feature is dynamics testing, which evaluates the agent's performance across different market conditions:

```python
# Test against different baselines
daily_return_list = []
daily_return_list_Blind_Bid = []
daily_return_list_Do_Nothing = []

# Test agent and baseline strategies
for trainer in trainers:
    daily_return_list.extend(trainer.test())
    daily_return_list_Blind_Bid.extend(
        trainer.test_with_customize_policy(Blind_Bid, 'Blind_Bid')
    )
    daily_return_list_Do_Nothing.extend(
        trainer.test_with_customize_policy(Do_Nothing, 'Do_Nothing')
    )
```

This allows comparison between the trained agent and simple baseline strategies like "always bid" or "do nothing".

### Custom Policies

The trainer allows testing with custom policies:

```python
def test_with_customize_policy(self, policy, customize_policy_id):
    # Reset environment
    state = self.test_environment.reset()
    self.test_environment.test_id = customize_policy_id
    
    # Run custom policy
    while True:
        action = policy(tensor_state, self.test_environment)
        action = np.int64(action)
        state, reward, done, _ = self.test_environment.step(action)
        if done:
            break
            
    # Save results
    rewards = self.test_environment.save_asset_memory()
    # ...
```

This facilitates comparative analysis between learned policies and hand-crafted strategies.

Sources: [trademaster/trainers/algorithmic_trading/trainer.py:306-337](trademaster/trainers/algorithmic_trading/trainer.py:306-337), [tools/algorithmic_trading/train.py:119-139](tools/algorithmic_trading/train.py:119-139)

## Configuration Examples

A typical configuration for an algorithmic trading trainer includes:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `num_envs` | Number of parallel environments | 1 |
| `if_discrete` | Whether action space is discrete | True for algorithmic trading |
| `if_off_policy` | Whether to use off-policy learning | True for DQN-family algorithms |
| `batch_size` | Size of training batches | 64 |
| `horizon_len` | Steps to collect before updating | 512 |
| `buffer_size` | Maximum replay buffer size | 1e6 |
| `epochs` | Number of training epochs | 20 |

In the configuration file, these parameters are specified along with environment, agent, network, and optimizer settings.

Sources: [trademaster/trainers/algorithmic_trading/trainer.py:22-68](trademaster/trainers/algorithmic_trading/trainer.py:22-68)

## Conclusion

The Algorithmic Trading Trainers in TradeMaster provide a comprehensive framework for training, validating, and testing reinforcement learning agents for algorithmic trading tasks. They handle the complex interaction between agents and environments, manage the training loop, and offer flexible evaluation options. The modular design allows for easy extension and customization to accommodate different trading strategies and market conditions.

---

# Page: Order Execution Trainers

# Order Execution Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trademaster/datasets/portfolio_management/dataset.py](trademaster/datasets/portfolio_management/dataset.py)
- [trademaster/environments/order_execution/pd_environment.py](trademaster/environments/order_execution/pd_environment.py)
- [trademaster/trainers/algorithmic_trading/trainer.py](trademaster/trainers/algorithmic_trading/trainer.py)
- [trademaster/trainers/high_frequency_trading/trainer.py](trademaster/trainers/high_frequency_trading/trainer.py)
- [trademaster/trainers/order_execution/eteo_trainer.py](trademaster/trainers/order_execution/eteo_trainer.py)
- [trademaster/trainers/order_execution/pd_trainer.py](trademaster/trainers/order_execution/pd_trainer.py)
- [trademaster/trainers/portfolio_management/deeptrader_trainer.py](trademaster/trainers/portfolio_management/deeptrader_trainer.py)
- [trademaster/trainers/portfolio_management/eiie_trainer.py](trademaster/trainers/portfolio_management/eiie_trainer.py)
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py](trademaster/trainers/portfolio_management/investor_imitator_trainer.py)
- [trademaster/trainers/portfolio_management/sarl_trainer.py](trademaster/trainers/portfolio_management/sarl_trainer.py)
- [trademaster/trainers/portfolio_management/trainer.py](trademaster/trainers/portfolio_management/trainer.py)

</details>



## Purpose and Scope

This document provides detailed information about the Order Execution Trainers in the TradeMaster framework. Order execution trainers are responsible for training reinforcement learning agents to execute orders optimally in financial markets - deciding when and how to execute trades to achieve the best possible prices while minimizing market impact. 

The document covers the different trainer implementations available for order execution tasks, their architectures, and how they integrate with other components of the TradeMaster system. For information about the order execution environments that these trainers work with, see [Order Execution Environment](#3.3).

## Overview of Order Execution Trainers

TradeMaster implements two primary trainer types for order execution tasks:

1. **Policy Distillation (PD) Trainer**: Uses a teacher-student architecture where a teacher agent with perfect information is trained first, then knowledge is distilled to a student agent with imperfect information.

2. **End-to-End Optimal (ETEO) Trainer**: Employs a single-agent architecture that directly learns an optimal policy for order execution from market data.

### Trainer Architecture in TradeMaster

#### Order Execution Trainers in the TradeMaster Ecosystem

```mermaid
flowchart TD
    subgraph "TradeMaster Framework"
        Dataset["Order Execution Dataset"]
        Environment["Order Execution Environment"]
        Trainer["Order Execution Trainers"]
        Agent["RL Agents"]
        
        Dataset --> Environment
        Environment --> Trainer
        Trainer --> Agent
        Agent --> Evaluation["Performance Evaluation"]
        
        subgraph "Order Execution Trainers"
            PD["OrderExecutionPDTrainer"]
            ETEO["OrderExecutionETEOTrainer"]
        end
        
        Trainer --> PD
        Trainer --> ETEO
    end
```

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:17-240]()
- [trademaster/trainers/order_execution/eteo_trainer.py:16-237]()
- [trademaster/environments/order_execution/pd_environment.py:17-240]()

## Policy Distillation (PD) Trainer

The Policy Distillation trainer implements a teacher-student architecture for learning optimal order execution strategies. The key insight is that the teacher has access to perfect market state information (including future price movements), while the student must operate with only the information available at decision time.

### Architecture of the PD Trainer

```mermaid
flowchart TD
    subgraph "OrderExecutionPDTrainer"
        LastState["Agent Last State"]
        Buffer["Buffer Management"]
        Training["Training Process"]
        
        subgraph "Teacher Training"
            TeacherExplore["Teacher Exploration"]
            TeacherUpdate["Teacher Network Update"]
        end
        
        subgraph "Student Training"
            StudentExplore["Student Exploration"]
            StudentUpdate["Student Network Update"]
        end
        
        subgraph "Evaluation"
            ValidEval["Validation Evaluation"]
            ModelSave["Model Saving"]
            TestEval["Test Evaluation"]
        end
        
        LastState --> Buffer
        Buffer --> Training
        
        Training --> TeacherExplore
        TeacherExplore --> TeacherUpdate
        TeacherUpdate --> StudentExplore
        StudentExplore --> StudentUpdate
        StudentUpdate --> ValidEval
        ValidEval --> ModelSave
        ModelSave --> TestEval
    end
```

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:18-239]()
- [trademaster/trainers/order_execution/pd_trainer.py:115-196]()
- [trademaster/trainers/order_execution/pd_trainer.py:197-268]()

### Key Components

The PD Trainer manages both private and public state information:

- **Public State**: Market information available to all participants
- **Private State**: Order-specific information (remaining quantity, time constraints)

#### Training Workflow

1. **Initialization**: Set up the environment, agent, and replay buffer
2. **Teacher Training**:
   - Explore environment with perfect information
   - Store experiences in teacher buffer
   - Update teacher network
3. **Student Training**:
   - Explore environment with imperfect information
   - Store experiences in student buffer
   - Update student network with knowledge distilled from teacher
4. **Evaluation and Model Saving**:
   - Validate student model performance
   - Save best model based on validation scores

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:115-196]()
- [trademaster/trainers/order_execution/pd_trainer.py:237-268]()

## End-to-End Optimal (ETEO) Trainer

The ETEO trainer implements a more direct approach to order execution, using a single agent that learns an optimal policy through direct interaction with the environment.

### Architecture of the ETEO Trainer

```mermaid
flowchart TD
    subgraph "OrderExecutionETEOTrainer"
        LastState["Agent Last State"]
        Buffer["Buffer Management"]
        TrainProcess["Training Process"]
        
        subgraph "Agent Interaction"
            Explore["Environment Exploration"]
            UpdateNet["Network Update"]
        end
        
        subgraph "Evaluation"
            Validation["Validation Process"]
            ModelSave["Model Saving"]
            Testing["Testing Process"]
        end
        
        LastState --> Buffer
        Buffer --> TrainProcess
        
        TrainProcess --> Explore
        Explore --> UpdateNet
        UpdateNet --> Validation
        Validation --> ModelSave
        ModelSave --> Testing
    end
```

Sources:
- [trademaster/trainers/order_execution/eteo_trainer.py:16-236]()
- [trademaster/trainers/order_execution/eteo_trainer.py:104-196]()
- [trademaster/trainers/order_execution/eteo_trainer.py:198-236]()

### Key Components

The ETEO Trainer processes temporal state information for optimal order execution:

- **Time-Series State**: Historical market data represented in time-steps
- **Action Space**: Continuous action space representing order quantities

#### Training Workflow

1. **Initialization**: Set up the environment, agent, and replay buffer
2. **Training Loop**:
   - Explore environment to collect experiences
   - Store experiences in buffer
   - Update agent network
3. **Evaluation and Model Saving**:
   - Validate model performance
   - Save best model based on validation scores
   - Test performance on unseen data

Sources:
- [trademaster/trainers/order_execution/eteo_trainer.py:104-196]()
- [trademaster/trainers/order_execution/eteo_trainer.py:198-236]()

## Implementation Details

### Transition Data Structure

Both trainers use a custom transition data structure to manage experience data. The structure differs slightly between implementations:

#### PD Trainer Transition Structure

```
{
    'state': (buffer_size, num_envs, time_steps, state_dim),
    'action': (buffer_size, num_envs, 1),
    'reward': (buffer_size, num_envs),
    'undone': (buffer_size, num_envs),
    'next_state': (buffer_size, num_envs, time_steps, state_dim),
    'public_state': (buffer_size, num_envs, time_steps * 2, public_state_dim),
    'private_state': (buffer_size, num_envs, time_steps, private_state_dim),
    'next_public_state': (buffer_size, num_envs, time_steps * 2, public_state_dim),
    'next_private_state': (buffer_size, num_envs, time_steps, private_state_dim)
}
```

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:72-82]()

#### ETEO Trainer Transition Structure

```
{
    'state': (buffer_size, num_envs, time_steps, state_dim),
    'action': (buffer_size, num_envs, 2),
    'reward': (buffer_size, num_envs),
    'undone': (buffer_size, num_envs),
    'next_state': (buffer_size, num_envs, time_steps, state_dim)
}
```

Sources:
- [trademaster/trainers/order_execution/eteo_trainer.py:66-72]()

### Training and Testing Methods

Both trainers implement similar methods for training and evaluation:

1. **init_before_training()**: Initializes random seeds, directories, and checkpoints
2. **train_and_valid()**: Runs the main training loop and validation process
3. **test()**: Tests the trained model on new data

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:87-114]()
- [trademaster/trainers/order_execution/pd_trainer.py:115-236]()
- [trademaster/trainers/order_execution/pd_trainer.py:237-268]()
- [trademaster/trainers/order_execution/eteo_trainer.py:76-102]()
- [trademaster/trainers/order_execution/eteo_trainer.py:104-196]()
- [trademaster/trainers/order_execution/eteo_trainer.py:198-236]()

## Training Workflow

The following diagram illustrates the general training workflow used by order execution trainers:

```mermaid
sequenceDiagram
    participant Trainer as "Order Execution Trainer"
    participant Environment as "Order Execution Environment"
    participant Agent as "RL Agent"
    participant Buffer as "Replay Buffer"
    
    Trainer->>Environment: Initialize & Reset
    Environment->>Trainer: Initial State
    Trainer->>Agent: Set Initial State
    
    loop Training Loop
        Trainer->>Agent: Explore Environment
        Agent->>Environment: Take Actions
        Environment->>Agent: State, Reward, Done
        Agent->>Buffer: Store Transitions
        
        Trainer->>Agent: Update Networks
        Agent->>Buffer: Sample Batch
        Buffer->>Agent: Transition Batch
        Agent->>Agent: Update Parameters
        
        alt Validation Time
            Trainer->>Environment: Reset Validation Env
            loop Validation Episode
                Agent->>Environment: Take Actions
                Environment->>Agent: State, Reward, Done
            end
            Trainer->>Trainer: Save Model if Best
        end
    end
    
    Trainer->>Environment: Reset Test Env
    loop Test Episode
        Agent->>Environment: Take Actions
        Environment->>Agent: State, Reward, Done
    end
    Trainer->>Trainer: Save Results
```

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:115-236]()
- [trademaster/trainers/order_execution/eteo_trainer.py:104-196]()

## Integration with Other Components

The order execution trainers integrate with other TradeMaster components through a standardized interface:

### Component Interactions

```mermaid
flowchart LR
    subgraph "Training System"
        Config["Configuration Files"]
        TrainerBuilder["Trainer Builder"]
        EnvBuilder["Environment Builder"]
        AgentBuilder["Agent Builder"]
        
        Config --> TrainerBuilder
        Config --> EnvBuilder
        Config --> AgentBuilder
        
        EnvBuilder --> OrderExecEnv["Order Execution Environment"]
        AgentBuilder --> RLAgent["Reinforcement Learning Agent"]
        TrainerBuilder --> OrderExecTrainer["Order Execution Trainer"]
        
        OrderExecEnv --> OrderExecTrainer
        RLAgent --> OrderExecTrainer
    end
    
    subgraph "Environment Implementations"
        PDEnv["PD Environment"]
        ETEOEnv["ETEO Environment"]
    end
    
    subgraph "Trainer Implementations"
        PDTrainer["OrderExecutionPDTrainer"]
        ETEOTrainer["OrderExecutionETEOTrainer"]
    end
    
    OrderExecEnv --> PDEnv
    OrderExecEnv --> ETEOEnv
    OrderExecTrainer --> PDTrainer
    OrderExecTrainer --> ETEOTrainer
```

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:18-239]()
- [trademaster/trainers/order_execution/eteo_trainer.py:16-236]()
- [trademaster/environments/order_execution/pd_environment.py:17-240]()

## Performance Visualization

Order execution trainers include specialized visualization tools to analyze trading execution performance:

1. **Trading Decision Visualization**: Plots trading decisions against market price movements
2. **Performance Metrics**: Compares execution performance against baseline strategies

The visualization functions are implemented in the utility module and called after training and testing:

```python
# Plot trading decisions (PD Trainer)
plot_log_trading_decision_on_market(
    market_features_dict=save_dict_list[max_index]['market_features_dict'],
    trading_points=save_dict_list[max_index]['trading_points'],
    alg='Oracle Policy Distillation', 
    task='valid', 
    color='darkcyan',
    save_dir=self.work_dir, 
    metric_name='Trading'
)

# Plot total assets (ETEO Trainer)
plot_metric_against_baseline(
    total_asset=return_dict['cash_left_by_tick'],
    buy_and_hold=None,
    alg='End to End Optimal',
    task='test',
    color='darkcyan',
    save_dir=self.work_dir,
    metric_name='Cash left'
)
```

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:220-226]()
- [trademaster/trainers/order_execution/pd_trainer.py:255-266]()
- [trademaster/trainers/order_execution/eteo_trainer.py:187-188]()
- [trademaster/trainers/order_execution/eteo_trainer.py:224-231]()

## Summary

Order Execution Trainers in TradeMaster provide two different approaches to training agents for optimal trade execution:

1. **Policy Distillation (PD)**: A teacher-student architecture where a teacher with perfect market information trains a student with imperfect information.

2. **End-to-End Optimal (ETEO)**: A direct approach using a single agent to learn optimal execution policies through interaction with the environment.

Both trainers follow a similar workflow of initialization, training, validation, and testing, while integrating with the broader TradeMaster ecosystem through standardized interfaces. The key difference lies in how they process market information and structure the learning problem.

---

# Page: High Frequency Trading Trainers

# High Frequency Trading Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trademaster/datasets/portfolio_management/dataset.py](trademaster/datasets/portfolio_management/dataset.py)
- [trademaster/environments/order_execution/pd_environment.py](trademaster/environments/order_execution/pd_environment.py)
- [trademaster/trainers/algorithmic_trading/trainer.py](trademaster/trainers/algorithmic_trading/trainer.py)
- [trademaster/trainers/high_frequency_trading/trainer.py](trademaster/trainers/high_frequency_trading/trainer.py)
- [trademaster/trainers/order_execution/eteo_trainer.py](trademaster/trainers/order_execution/eteo_trainer.py)
- [trademaster/trainers/order_execution/pd_trainer.py](trademaster/trainers/order_execution/pd_trainer.py)
- [trademaster/trainers/portfolio_management/deeptrader_trainer.py](trademaster/trainers/portfolio_management/deeptrader_trainer.py)
- [trademaster/trainers/portfolio_management/eiie_trainer.py](trademaster/trainers/portfolio_management/eiie_trainer.py)
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py](trademaster/trainers/portfolio_management/investor_imitator_trainer.py)
- [trademaster/trainers/portfolio_management/sarl_trainer.py](trademaster/trainers/portfolio_management/sarl_trainer.py)
- [trademaster/trainers/portfolio_management/trainer.py](trademaster/trainers/portfolio_management/trainer.py)

</details>



## Purpose and Scope

This document details the implementation and usage of High Frequency Trading (HFT) Trainers in the TradeMaster framework. High Frequency Trading Trainers orchestrate the training, validation, and testing of reinforcement learning agents for executing high-frequency trading strategies. These trainers manage the interactions between trading environments and agents, handle experience collection, and optimize model parameters.

For information about HFT environments, see [High Frequency Trading Environment](#3.4).

## Trainer Architecture

### HFT Trainer Position in TradeMaster

```mermaid
graph TD
    subgraph "TradeMaster Training Framework"
        A["TRAINERS Registry"] --> B["AbstractTrainer"]
        B --> C["HighFrequencyTradingTrainer"]
        
        subgraph "Other Trainer Types"
            B --> D["PortfolioManagementTrainer"]
            B --> E["AlgorithmicTradingTrainer"]
            B --> F["OrderExecutionTrainer"]
        end
    end

    subgraph "Agent Interaction"
        C --> G["Agent (e.g., DDQN)"]
        G --> H["ReplayBufferHFT"]
    end

    subgraph "Environment Interaction"
        C --> I["train_environment"]
        C --> J["valid_environment"]
        C --> K["test_environment"]
    end
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:12-14](), [trademaster/trainers/high_frequency_trading/trainer.py:23-30](), [trademaster/trainers/high_frequency_trading/trainer.py:112-114]()

### Class Hierarchy and Registration

The `HighFrequencyTradingTrainer` is registered to the `TRAINERS` registry using the decorator pattern, allowing it to be instantiated via configuration files:

```mermaid
classDiagram
    class Trainer {
        <<abstract>>
        +train_and_valid()
        +test()
    }
    
    class TRAINERS {
        <<registry>>
        +register_module()
        +build()
    }
    
    class HighFrequencyTradingTrainer {
        -num_envs: int
        -device: torch.device
        -train_environment: Environment
        -valid_environment: Environment
        -test_environment: Environment
        -agent: Agent
        -buffer_size: int
        -batch_size: int
        -n_step: int
        -horizon_len: int
        -epochs: int
        +__init__(kwargs)
        +init_before_training()
        +train_and_valid()
        +test()
        +test_with_customize_policy()
    }
    
    Trainer <|-- HighFrequencyTradingTrainer
    TRAINERS --> HighFrequencyTradingTrainer : registers
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:13-14](), [trademaster/trainers/high_frequency_trading/trainer.py:16-72]()

## Core Components

### Initialization

The `HighFrequencyTradingTrainer` initializes with several key parameters:

- **Environments**: Training, validation, and testing environments for simulating HFT scenarios
- **Agent**: Implementation of a reinforcement learning algorithm (typically DDQN)
- **Device**: CPU or GPU for computation
- **Buffer Parameters**: Size, batch size, and other configurations for the replay buffer
- **Training Parameters**: Number of epochs, exploration steps, etc.

```python
# Key initialization parameters
self.num_envs = int(get_attr(kwargs, "num_envs", 1))
self.device = get_attr(kwargs, "device", torch.device(f"cuda:0" if torch.cuda.is_available() else "cpu"))
self.train_environment = get_attr(kwargs, "train_environment", None)
self.valid_environment = get_attr(kwargs, "valid_environment", None)
self.test_environment = get_attr(kwargs, "test_environment", None)
self.agent = get_attr(kwargs, "agent", None)
self.buffer_size = int(get_attr(kwargs, "buffer_size", 1e5))
self.batch_size = int(get_attr(kwargs, "batch_size", 512))
self.n_step = get_attr(kwargs, "n_step", 10)
self.epochs = int(get_attr(kwargs, "epochs", 2))
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:18-70]()

### Training Workflow

The `train_and_valid` method orchestrates the complete training process. Here is the workflow:

```mermaid
flowchart TD
    A["Initialize ReplayBufferHFT"] --> B["Initial exploration (if_random=True)"]
    B --> C["Start training loop"]
    C --> D["Explore environment\n(collect experiences)"]
    D --> E["Update replay buffer"]
    E --> F["Update agent networks"]
    F --> G{"Episode completed?"}
    G -->|"No"| D
    G -->|"Yes"| H["Validate agent"]
    H --> I["Save model checkpoint"]
    I --> J{"More epochs?"}
    J -->|"Yes"| C
    J -->|"No"| K["Select best model"]
    K --> L["Save best model"]
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:110-179]()

### Key Components Interaction

```mermaid
sequenceDiagram
    participant Trainer as "HighFrequencyTradingTrainer"
    participant Buffer as "ReplayBufferHFT"
    participant Agent as "Agent (DDQN)"
    participant TrainEnv as "train_environment"
    participant ValidEnv as "valid_environment"
    
    Trainer->>Buffer: Initialize buffer
    loop For each epoch
        Trainer->>Agent: explore_env(train_environment, horizon_len, buffer)
        Agent->>TrainEnv: reset()
        loop For horizon_len steps
            Agent->>TrainEnv: step(action)
            TrainEnv-->>Agent: state, reward, done, info
            Agent->>Buffer: Add experience
        end
        Agent-->>Trainer: Updated buffer
        
        Trainer->>Agent: update_net(buffer)
        Agent->>Buffer: Sample batch
        Buffer-->>Agent: Experiences batch
        Agent->>Agent: Update networks
        
        alt Episode completed
            Trainer->>ValidEnv: reset()
            loop Until done
                Trainer->>Agent: get_action_test(state, info)
                Agent-->>Trainer: action
                Trainer->>ValidEnv: step(action)
                ValidEnv-->>Trainer: state, reward, done, info
            end
            Trainer->>Trainer: Save model checkpoint
        end
    end
    Trainer->>Trainer: Select and save best model
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:110-179](), [trademaster/trainers/high_frequency_trading/trainer.py:133-168]()

## HFT Training Specific Features

### Replay Buffer HFT

Unlike standard replay buffers, the `ReplayBufferHFT` is specifically designed for high-frequency trading scenarios:

- Supports n-step returns for more effective learning
- Handles HFT-specific state and action formats
- Optimized for efficient sampling and updates

```mermaid
classDiagram
    class ReplayBufferHFT {
        -device: torch.device
        -buffer_size: int
        -batch_size: int
        -gamma: float
        -n_step: int
        -ptr: int
        -size: int
        -states: tensor
        -actions: tensor
        -rewards: tensor
        -next_states: tensor
        -dones: tensor
        +add(state, action, reward, next_state, done)
        +sample()
        +update_n_step_buffer()
    }
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:112-119](), [trademaster/trainers/high_frequency_trading/trainer.py:9]()

### Random Start Positions

The HFT trainer employs a unique approach for generating diverse training episodes by randomly selecting starting positions within the market data:

```python
self.random_start_list = random.sample(
    range(
        len(self.train_environment.df) -
        self.train_environment.episode_length),
    self.epochs * int(
        len(self.train_environment.df) /
        self.train_environment.episode_length))
```

This technique helps prevent overfitting to specific market conditions and improves generalization.

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:74-80]()

## Configuration Parameters

The trainer accepts numerous configuration parameters to customize training behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `num_envs` | Number of parallel environments | 1 |
| `device` | Computing device (CPU/GPU) | CUDA if available, else CPU |
| `seeds_list` | List of random seeds to choose from | (12345,) |
| `epochs` | Number of training epochs | 2 |
| `if_discrete` | Whether action space is discrete | False |
| `if_off_policy` | Whether to use off-policy learning | True |
| `batch_size` | Size of training batches | 512 |
| `horizon_len` | Number of steps to collect before update | 512 |
| `buffer_size` | Size of replay buffer | 1e5 |
| `n_step` | Number of steps for n-step returns | 10 |

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:17-70]()

## Testing Process

The HFT trainer provides two methods for testing trained models:

1. `test()`: Evaluates the best model using the standard test environment
2. `test_with_customize_policy()`: Allows testing with custom trading policies

```mermaid
flowchart TD
    A["load_best_model"] --> B["Reset test environment"]
    B --> C["Loop until done"]
    C --> D["Agent selects action"]
    D --> E["Environment executes action"]
    E --> F["Store results"]
    F --> G{"Done?"}
    G -->|"No"| C
    G -->|"Yes"| H["Save test results"]
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:181-196](), [trademaster/trainers/high_frequency_trading/trainer.py:198-213]()

## Usage Example

A typical usage of the `HighFrequencyTradingTrainer` follows this pattern:

```python
# Create environments
train_env = build_environment(cfg.train_environment)
valid_env = build_environment(cfg.valid_environment)
test_env = build_environment(cfg.test_environment)

# Create agent
agent = build_agent(cfg.agent)

# Create trainer
trainer = HighFrequencyTradingTrainer(
    train_environment=train_env,
    valid_environment=valid_env,
    test_environment=test_env,
    agent=agent,
    work_dir=cfg.work_dir,
    epochs=cfg.epochs,
    batch_size=cfg.batch_size,
    buffer_size=cfg.buffer_size,
    n_step=cfg.n_step
)

# Train and validate model
trainer.train_and_valid()

# Test trained model
results = trainer.test()
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:16-196]()

## Comparison with Other Trainers

The `HighFrequencyTradingTrainer` shares a common structure with other trainers in the system but has several key differences:

| Feature | HFT Trainer | Other Trainers |
|---------|-------------|---------------|
| Replay Buffer | Specialized `ReplayBufferHFT` | General replay buffers |
| Action Space | Typically discrete | Often continuous |
| Sampling Strategy | Uses random start positions | Various strategies |
| Learning Algorithm | DDQN | PPO, SAC, EIIE, etc. |
| State Representation | Time series features | Various representations |

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:13-14](), [trademaster/trainers/high_frequency_trading/trainer.py:112-119](), [trademaster/trainers/portfolio_management/eiie_trainer.py:18-19](), [trademaster/trainers/algorithmic_trading/trainer.py:17-18]()

## Integration with TradeMaster System

The `HighFrequencyTradingTrainer` integrates with other components of the TradeMaster system:

```mermaid
graph TD
    subgraph "TradeMaster Framework"
        A["Configuration System"] --> B["HighFrequencyTradingTrainer"]
        C["Dataset"] --> D["HighFrequencyTradingEnvironment"]
        D --> B
        E["DDQN Agent"] --> B
        B --> F["Evaluation Metrics"]
        B --> G["Visualization Tools"]
    end
    
    subgraph "File Structure"
        H["trainers/high_frequency_trading/trainer.py"] -.-> B
        I["environments/high_frequency_trading/environment.py"] -.-> D
        J["agents/high_frequency_trading/ddqn.py"] -.-> E
    end
    
    subgraph "Training Process"
        B --> K["Model Checkpoints"]
        K --> L["Best Model"]
        L --> M["Testing Results"]
    end
```

Sources: [trademaster/trainers/high_frequency_trading/trainer.py:12-14](), [trademaster/trainers/high_frequency_trading/trainer.py:23-30](), [trademaster/trainers/high_frequency_trading/trainer.py:181-196]()

## Conclusion

The `HighFrequencyTradingTrainer` provides a specialized framework for training reinforcement learning agents for high-frequency trading scenarios. It orchestrates the training, validation, and testing processes, manages experience collection and model optimization, and provides tools for evaluating trained models. Its integration with the broader TradeMaster system enables efficient development and testing of high-frequency trading strategies.

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/data_preprocessor/yahoofinance/dj30.py](configs/_base_/data_preprocessor/yahoofinance/dj30.py)
- [configs/_base_/datasets/algorithmic_trading/FX.py](configs/_base_/datasets/algorithmic_trading/FX.py)
- [configs/data_preprocessor/yahoofinance/dj30.py](configs/data_preprocessor/yahoofinance/dj30.py)
- [configs/data_preprocessor/yahoofinance/sp500.py](configs/data_preprocessor/yahoofinance/sp500.py)
- [configs/data_preprocessor/yahoofinance/sse50.py](configs/data_preprocessor/yahoofinance/sse50.py)
- [tools/data_preprocessor/yahoofinance/dj30.py](tools/data_preprocessor/yahoofinance/dj30.py)
- [tools/data_preprocessor/yahoofinance/sp500.py](tools/data_preprocessor/yahoofinance/sp500.py)
- [tools/data_preprocessor/yahoofinance/sse50.py](tools/data_preprocessor/yahoofinance/sse50.py)
- [trademaster/collector/helper/celery_app.py](trademaster/collector/helper/celery_app.py)
- [trademaster/collector/helper/celery_config.py](trademaster/collector/helper/celery_config.py)
- [trademaster/collector/helper/pika_connection.py](trademaster/collector/helper/pika_connection.py)
- [trademaster/collector/helper/run_celery.py](trademaster/collector/helper/run_celery.py)
- [trademaster/collector/helper/websocket_consumer.py](trademaster/collector/helper/websocket_consumer.py)
- [trademaster/collector/helper/websocket_producer.py](trademaster/collector/helper/websocket_producer.py)
- [trademaster/preprocessor/__init__.py](trademaster/preprocessor/__init__.py)
- [trademaster/preprocessor/yfinance_preprocessor/processor.py](trademaster/preprocessor/yfinance_preprocessor/processor.py)

</details>



This page documents the data processing pipeline in the TradeMaster framework, covering the collection, preprocessing, and feature engineering of market data for use in quantitative trading models. The pipeline plays a critical role in preparing high-quality data inputs for the trading environments and reinforcement learning agents.

For information about the market dynamics modeling system that utilizes processed data, see [Market Dynamics Modeling System](#2).

## Pipeline Overview

The TradeMaster data processing pipeline transforms raw financial data from multiple sources into feature-rich datasets suitable for training and evaluating reinforcement learning trading agents.

```mermaid
flowchart TD
    subgraph "Data Sources"
        A1["Yahoo Finance API"]
        A2["Binance WebSocket"]
        A3["Custom CSV Files"]
    end

    subgraph "Data Collection"
        B1["YfinancePreprocessor"]
        B2["WebSocket Producer"]
        B3["Data Loader"]
    end

    subgraph "Data Preprocessing"
        C1["Data Cleaning"]
        C2["Missing Value Handling"]
        C3["Data Standardization"]
    end

    subgraph "Feature Engineering"
        D1["Basic Price Features"]
        D2["Technical Indicators"]
        D3["Alpha158 Features"]
    end

    subgraph "Data Splitting"
        E1["Train Dataset"]
        E2["Validation Dataset"]
        E3["Test Dataset"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> C2
    C2 --> C3
    
    C3 --> D1
    C3 --> D2
    C3 --> D3
    
    D1 --> E1 & E2 & E3
    D2 --> E1 & E2 & E3
    D3 --> E1 & E2 & E3
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:18-36](), [trademaster/collector/helper/websocket_producer.py:1-16]()

## Data Collection Mechanisms

TradeMaster supports multiple data collection mechanisms to handle different data sources and trading frequencies.

### Yahoo Finance Data Collection

The Yahoo Finance preprocessor uses the `yfinance` Python library to collect historical stock price data. It supports configuration of:
- Ticker symbols
- Date ranges
- Types of technical indicators to generate

```python
# Example configuration for Yahoo Finance data collection
data = dict(
    type="YfinancePreprocessor",
    data_path="workdir/dj30",
    train_path="workdir/dj30/train.csv",
    valid_path="workdir/dj30/valid.csv",
    test_path="workdir/dj30/test.csv",
    start_date="2000-01-01",
    end_date="2019-01-01",
    train_valid_test_portion=[0.8, 0.1, 0.1],
    indicator='alpha158_novolume',
    tickers=["AAPL", "MSFT", "JPM", /* other tickers */],
)
```

Sources: [configs/data_preprocessor/yahoofinance/dj30.py:6-49](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:38-49]()

### Real-time Data Collection

TradeMaster implements a WebSocket-based real-time data collection system for high-frequency trading applications, primarily focused on cryptocurrency markets through Binance.

```mermaid
flowchart TD
    subgraph "Binance WebSocket API"
        A["wss://stream.binance.com:9443"]
    end

    subgraph "Data Collection System"
        B["WebSocketApp"]
        C["Data Processor"]
        D["Message Queue\n(RabbitMQ)"]
    end

    subgraph "Data Consumers"
        E["Celery Workers"]
        F["High-Frequency Trading Environment"]
    end

    A --"Orderbook Data\nKline Data"--> B
    B --"Raw JSON"--> C
    C --"Processed Data"--> D
    D --> E
    E --> F
```

The WebSocket producer:
1. Establishes connection to Binance WebSocket API
2. Processes orderbook and kline (candlestick) data
3. Combines synchronized data points
4. Publishes to RabbitMQ for consumption by trading agents

Sources: [trademaster/collector/helper/websocket_producer.py:8-103](), [trademaster/collector/helper/pika_connection.py:1-27]()

## Data Preprocessing

After collection, raw financial data undergoes several preprocessing steps to ensure quality and consistency.

### Data Cleaning

The preprocessing pipeline includes several data cleaning operations:
- Removing stocks with missing data
- Handling date alignment across multiple instruments
- Normalizing column names
- Removing duplicates

```python
# Example of the cleaning process for Yahoo Finance data
def clean_data(self):
    # Find tickers that exist for all dates
    initial_ticker_list = self.df[self.df.index == self.df.index.unique()[0]]["ticker"].values.tolist()
    initial_ticker_list = set(initial_ticker_list)
    for index in tqdm(self.df.index.unique()):
        ticker_list = self.df[self.df.index == index]["ticker"].values.tolist()
        ticker_list = set(ticker_list)
        initial_ticker_list = initial_ticker_list & ticker_list
    
    # Filter and reformat the dataframe
    # ...
    return df
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:51-76]()

### Missing Value Handling

Missing values are handled through:
- Forward filling (using the last known value)
- Backward filling (using the next known value) when forward filling is not possible
- For more complex imputation methods, see [Missing Value Imputation](#5.3)

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:113-114](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:279-280]()

## Feature Engineering

The TradeMaster framework provides comprehensive feature engineering capabilities, generating technical indicators from raw price data.

### Basic Price Features

Basic price features include:
- Normalized open, high, low, close prices
- Price ratios between different points
- Simple moving averages

```python
# Examples of basic feature creation
self.df["zopen"] = self.df["open"] / self.df["close"] - 1
self.df["zhigh"] = self.df["high"] / self.df["close"] - 1
self.df["zlow"] = self.df["low"] / self.df["close"] - 1
self.df["zadjcp"] = self.df["adjclose"] / self.df["close"] - 1
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:79-116]()

### Advanced Technical Indicators

TradeMaster implements Microsoft's Qlib Alpha158 technical indicators (with and without volume-related features). These indicators include:

| Indicator Category | Examples | Description |
|-------------------|----------|-------------|
| Price Signals | KMID, KLEN, KMID2 | Price relationship indicators |
| Trend Indicators | MA5, MA10, MA20, MA30, MA60 | Moving averages with different windows |
| Momentum Indicators | RSV5, RSV10, RSV20 | Price position between resistance levels |
| Volatility Indicators | STD5, STD10, STD20 | Standard deviation of price |
| Volume Indicators | VMA5, VMA10, VMA20 | Volume moving averages |
| Pattern Recognition | IMAX, IMIN, IMXD | Indicators for trend pattern recognition |

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:147-275](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:314-481]()

```mermaid
flowchart TB
    subgraph "Raw Price Data"
        A["OHLCV Data"]
    end

    subgraph "Feature Engineering Process"
        B["Basic Normalization"]
        C["Simple Moving Averages"]
        
        subgraph "Alpha158 Features" 
            D1["Price-Based\nIndicators"]
            D2["Trend\nIndicators"]
            D3["Momentum\nIndicators"]
            D4["Volatility\nIndicators"]
            D5["Volume\nIndicators"]
        end
        
        E["Feature Selection"]
    end

    subgraph "Final Dataset"
        F["Feature-Rich\nDataset"]
    end

    A --> B
    B --> C
    C --> D1 & D2 & D3 & D4 & D5
    D1 & D2 & D3 & D4 & D5 --> E
    E --> F
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:118-482]()

### Key Technical Indicators Implementation

Below are the key categories of technical indicators implemented in TradeMaster:

1. **Candlestick Pattern Indicators**:
   - `KMID`: (Close + Open) / Open
   - `KLEN`: (High - Low) / Open
   - `KSFT`: (2×Close - High - Low) / Open

2. **Price Trend Indicators**:
   - `MA`: Simple Moving Averages (various windows)
   - `ROC`: Rate of Change
   - `BETA`: Linear regression slope of price

3. **Momentum Indicators**:
   - `RSV`: Price position relative to high/low range
   - `CNTP/CNTN`: Percentage of up/down days
   - `SUMP/SUMN`: Similar to Relative Strength Index (RSI)

4. **Volatility Indicators**:
   - `STD`: Standard deviation of price
   - `MAX/MIN`: Maximum/minimum price in window
   - `QTLU/QTLD`: Quantile-based resistance levels

5. **Cycle Indicators**:
   - `IMAX/IMIN`: Days since high/low (Aroon indicator components)
   - `IMXD`: Momentum direction indicator

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:327-448]()

## Data Splitting

TradeMaster implements time-based splitting for financial datasets, respecting the temporal nature of market data:

```mermaid
flowchart LR
    subgraph "Time Series Data"
        A["Full Dataset\n(2000-01-01 to 2019-01-01)"]
    end
    
    A --> B["Training Set\n(80%)"]
    A --> C["Validation Set\n(10%)"]
    A --> D["Test Set\n(10%)"]
    
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

The splitting procedure:
1. Calculates date ranges based on configured proportions
2. Creates chronologically sequential train, validation, and test sets
3. Ensures no data leakage between sets

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:492-541]()

## Configuration System

TradeMaster uses a flexible configuration system for data preprocessing. Configuration files define:

- Data source parameters
- Preprocessing steps
- Feature engineering options
- Data splitting ratios

Example configuration file structure:
```python
_base_ = [
    "../../_base_/data_preprocessor/yahoofinance/dj30.py",
]

data = dict(
    type="YfinancePreprocessor",
    data_path="workdir/dj30",
    train_path="workdir/dj30/train.csv",
    valid_path="workdir/dj30/valid.csv",
    test_path="workdir/dj30/test.csv",
    start_date="2000-01-01",
    end_date="2019-01-01",
    train_valid_test_portion=[0.8, 0.1, 0.1],
    indicator='alpha158_novolume',  # Options: 'basic', 'alpha158_novolume', 'alpha158'
    tickers=[
        "AAPL", "MSFT", "JPM", /* other tickers */
    ],
)
```

To run the data preprocessor, use the corresponding tool script:
```bash
python tools/data_preprocessor/yahoofinance/dj30.py --config configs/data_preprocessor/yahoofinance/dj30.py
```

Sources: [configs/data_preprocessor/yahoofinance/dj30.py:1-49](), [tools/data_preprocessor/yahoofinance/dj30.py:25-34]()

## End-to-End Processing Flow

The complete data processing pipeline executes the following steps:

```mermaid
sequenceDiagram
    participant Config as "Configuration Files"
    participant Builder as "Preprocessor Builder"
    participant YFProcessor as "YahooFinance Preprocessor"
    participant DataCleaner as "Data Cleaning Modules"
    participant FeatureEng as "Feature Engineering"
    participant FileSys as "File System"
    
    Config->>Builder: Load configuration
    Builder->>YFProcessor: Create preprocessor instance
    YFProcessor->>YFProcessor: Download data from Yahoo Finance
    Note over YFProcessor: download_data()
    
    YFProcessor->>DataCleaner: Clean downloaded data
    Note over DataCleaner: clean_data()
    
    DataCleaner->>YFProcessor: Return cleaned data
    
    YFProcessor->>FeatureEng: Generate features
    Note over FeatureEng: make_feature() or make_alpha() or make_alpha158()
    
    FeatureEng->>YFProcessor: Return featured data
    
    YFProcessor->>YFProcessor: Split into train/valid/test
    Note over YFProcessor: split()
    
    YFProcessor->>FileSys: Save processed datasets
    Note over FileSys: CSV files in configured paths
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:543-579](), [tools/data_preprocessor/yahoofinance/dj30.py:25-35]()

## Conclusion

The data processing pipeline in TradeMaster provides a robust framework for collecting, preprocessing, and engineering features from financial data. It supports multiple data sources and includes extensive feature engineering capabilities, particularly the implementation of Microsoft's Qlib Alpha158 technical indicators. The configuration-driven approach allows flexibility in specifying data sources, processing steps, and output formats.

For information on collecting and processing additional data types, see [Data Collection](#5.1). For details on advanced feature engineering techniques, see [Feature Engineering](#5.2).

---

# Page: Data Collection

# Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/data_preprocessor/yahoofinance/dj30.py](configs/_base_/data_preprocessor/yahoofinance/dj30.py)
- [configs/_base_/datasets/algorithmic_trading/FX.py](configs/_base_/datasets/algorithmic_trading/FX.py)
- [configs/data_preprocessor/yahoofinance/dj30.py](configs/data_preprocessor/yahoofinance/dj30.py)
- [configs/data_preprocessor/yahoofinance/sp500.py](configs/data_preprocessor/yahoofinance/sp500.py)
- [configs/data_preprocessor/yahoofinance/sse50.py](configs/data_preprocessor/yahoofinance/sse50.py)
- [tools/data_preprocessor/yahoofinance/dj30.py](tools/data_preprocessor/yahoofinance/dj30.py)
- [tools/data_preprocessor/yahoofinance/sp500.py](tools/data_preprocessor/yahoofinance/sp500.py)
- [tools/data_preprocessor/yahoofinance/sse50.py](tools/data_preprocessor/yahoofinance/sse50.py)
- [trademaster/collector/helper/celery_app.py](trademaster/collector/helper/celery_app.py)
- [trademaster/collector/helper/celery_config.py](trademaster/collector/helper/celery_config.py)
- [trademaster/collector/helper/pika_connection.py](trademaster/collector/helper/pika_connection.py)
- [trademaster/collector/helper/run_celery.py](trademaster/collector/helper/run_celery.py)
- [trademaster/collector/helper/websocket_consumer.py](trademaster/collector/helper/websocket_consumer.py)
- [trademaster/collector/helper/websocket_producer.py](trademaster/collector/helper/websocket_producer.py)
- [trademaster/preprocessor/__init__.py](trademaster/preprocessor/__init__.py)
- [trademaster/preprocessor/yfinance_preprocessor/processor.py](trademaster/preprocessor/yfinance_preprocessor/processor.py)

</details>



## Purpose and Scope

This document details the data collection mechanisms within the TradeMaster framework for quantitative trading. It covers how TradeMaster obtains market data from different sources, the data formats, and implementation details of data collection components. For information about how collected data is processed and engineered into features, see [Feature Engineering](#5.2).

## Overview

TradeMaster supports multi-modal market data collection from various sources, with built-in support for:

1. **Yahoo Finance** - Historical stock market data
2. **Binance** - Real-time cryptocurrency market data

```mermaid
flowchart TB
    subgraph "Data Collection System"
        direction TB
        A["External Data Sources"] --> B["Data Collection Components"]
        B --> C["Raw Data Storage"]
        C --> D["Data Preprocessing"]
        
        subgraph "External Data Sources"
            A1["Yahoo Finance API"]
            A2["Binance WebSocket API"]
        end
        
        subgraph "Data Collection Components"
            B1["YfinancePreprocessor"]
            B2["WebSocket Producer"]
        end
        
        subgraph "Data Storage"
            C1["CSV Files"]
            C2["Message Queue (RabbitMQ)"]
        end
        
        A1 --> B1
        A2 --> B2
        B1 --> C1
        B2 --> C2
    end
    
    D --> E["Trading Environment"]
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py](), [trademaster/collector/helper/websocket_producer.py]()

## Yahoo Finance Data Collection

### Configuration

The Yahoo Finance data collection is implemented through the `YfinancePreprocessor` class, which accepts configuration parameters including:

- `data_path`: Directory where data will be saved
- `train_path`, `valid_path`, `test_path`: Paths for train/validation/test split files
- `start_date`, `end_date`: Date range for data collection
- `tickers`: List of stock symbols to collect
- `train_valid_test_portion`: Ratio for splitting data
- `indicator`: Feature generation mode ('basic', 'alpha158_novolume', or 'alpha158')

Configuration is typically defined in Python files:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        A["configs/data_preprocessor/yahoofinance/dj30.py"] --> B["configs/_base_/data_preprocessor/yahoofinance/dj30.py"]
        C["configs/data_preprocessor/yahoofinance/sp500.py"] --> B
        D["configs/data_preprocessor/yahoofinance/sse50.py"] --> B
    end
    
    subgraph "Data Collection Scripts"
        E["tools/data_preprocessor/yahoofinance/dj30.py"]
        F["tools/data_preprocessor/yahoofinance/sp500.py"]
        G["tools/data_preprocessor/yahoofinance/sse50.py"]
    end
    
    A --> E
    C --> F
    D --> G
    
    E --> H["YfinancePreprocessor.run()"]
    F --> H
    G --> H
```

Sources: [configs/data_preprocessor/yahoofinance/dj30.py](), [configs/_base_/data_preprocessor/yahoofinance/dj30.py](), [tools/data_preprocessor/yahoofinance/dj30.py]()

### Data Collection and Processing Workflow

The Yahoo Finance data collection process follows these steps:

1. **Download data**: Retrieves data for specified tickers using the yfinance library
2. **Clean data**: Filters out tickers with missing data and ensures consistent data format
3. **Feature engineering**: Generates technical indicators based on specified configuration
4. **Split data**: Divides data into training, validation, and test sets
5. **Save data**: Stores processed data as CSV files

```mermaid
sequenceDiagram
    participant Script as "Data Collection Script"
    participant Config as "Configuration"
    participant Preprocessor as "YfinancePreprocessor"
    participant YFinance as "yfinance Library"
    participant FileSystem as "File System"
    
    Script->>Config: Load configuration
    Script->>Preprocessor: Build preprocessor with config
    Script->>Preprocessor: Call run() method
    Preprocessor->>YFinance: download_data()
    YFinance-->>Preprocessor: Raw ticker data
    Preprocessor->>Preprocessor: clean_data()
    Preprocessor->>Preprocessor: make_feature() / make_alpha() / make_alpha158()
    Preprocessor->>Preprocessor: split(train_valid_test_portion)
    Preprocessor->>FileSystem: Save train.csv
    Preprocessor->>FileSystem: Save valid.csv
    Preprocessor->>FileSystem: Save test.csv
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:38-43](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:51-76](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:543-579]()

### Implementation Details

The `YfinancePreprocessor` class handles the entire workflow and is registered in the TradeMaster framework using the `@PREPROCESSOR.register_module()` decorator. Key methods include:

- `download_data()`: Downloads stock data using yfinance API
- `clean_data()`: Ensures data consistency and removes stocks with missing data
- `make_feature()`, `make_alpha()`, `make_alpha158()`: Generate technical indicators
- `split()`: Splits data into train/validation/test sets based on time
- `run()`: Orchestrates the entire data collection and processing workflow

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:19-27](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:38-576]()

### Example Data Features

The preprocessor generates various technical indicators depending on the chosen indicator mode:

| Feature Type | Examples | Description |
|--------------|----------|-------------|
| Basic Indicators | zopen, zhigh, zlow, zadjcp, zclose | Normalized open, high, low, adjusted close, and close prices |
| Moving Averages | zd_5, zd_10, zd_15, zd_20, zd_25, zd_30, zd_60 | Moving averages over different periods |
| Alpha 158 | KMID, KLEN, KMID2, KUP, KLOW, etc. | Technical indicators from Microsoft Qlib Alpha 158 |
| Price Statistics | ROC, MA, STD, BETA, RSQR, MAX, MIN, etc. | Statistical measures of price movements |
| Volume Indicators | VMA, VSTD, WVMA, etc. | Volume-related indicators (when using 'alpha158' mode) |

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:78-116](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:118-282](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:284-490]()

## Binance Real-time Data Collection

TradeMaster also supports collecting real-time cryptocurrency data from Binance using WebSockets and RabbitMQ for data storage and distribution.

### Architecture

The Binance data collection system consists of three main components:

1. **WebSocket Producer**: Connects to Binance WebSocket API to collect real-time data
2. **RabbitMQ**: Message broker for storing and distributing collected data
3. **WebSocket Consumer**: Retrieves data from RabbitMQ for processing

```mermaid
flowchart LR
    A["Binance WebSocket API"] --> B["WebSocket Producer<br>(websocket_producer.py)"]
    B --> C["RabbitMQ<br>(Message Broker)"]
    C --> D["WebSocket Consumer<br>(websocket_consumer.py)"]
    D --> E["Data Processing Pipeline"]
    
    subgraph "Celery Task System"
        F["Celery Worker"]
        G["Celery Beat<br>(Scheduler)"]
    end
    
    G --> F
    F --> B
```

Sources: [trademaster/collector/helper/websocket_producer.py](), [trademaster/collector/helper/pika_connection.py](), [trademaster/collector/helper/websocket_consumer.py](), [trademaster/collector/helper/celery_app.py](), [trademaster/collector/helper/celery_config.py]()

### Data Types

The Binance WebSocket API provides two main types of market data:

1. **Orderbook Data**: Market depth information (bid/ask prices and sizes)
2. **Kline Data**: Candlestick chart data (open, high, low, close prices)

These are processed and combined into a unified data format for trading algorithms.

| Orderbook Data | Kline Data |
|----------------|------------|
| Timestep | Timestep |
| Bid prices (5 levels) | Open price |
| Bid sizes (5 levels) | High price |
| Ask prices (5 levels) | Low price |
| Ask sizes (5 levels) | Close price |

Sources: [trademaster/collector/helper/websocket_producer.py:9-47](), [trademaster/collector/helper/websocket_producer.py:51-66]()

### WebSocket Producer

The WebSocket producer connects to Binance's WebSocket API and processes incoming data:

1. Establishes a WebSocket connection to Binance's streaming API
2. Processes incoming orderbook and kline data
3. Stores data in RabbitMQ when both orderbook and kline data are available for the same timestamp
4. Uses Celery for task scheduling and automatic reconnection

```mermaid
sequenceDiagram
    participant Binance as "Binance WebSocket API"
    participant Producer as "WebSocket Producer"
    participant RabbitMQ as "RabbitMQ"
    participant Celery as "Celery Beat"
    
    Celery->>Producer: restart_producer() task
    Producer->>Binance: Connect to wss://stream.binance.com
    Binance-->>Producer: Stream data (orderbook & kline)
    loop For each message
        Producer->>Producer: process_data()
        Producer->>RabbitMQ: store_data_in_rabbitmq()
    end
    
    Note over Producer,RabbitMQ: Data persisted in queue
```

Sources: [trademaster/collector/helper/websocket_producer.py:69-128](), [trademaster/collector/helper/websocket_producer.py:130-132]()

### WebSocket Consumer

The WebSocket consumer retrieves data from RabbitMQ:

1. Connects to RabbitMQ queue
2. Retrieves messages containing market data
3. Acknowledges received messages
4. Yields processed data for further use in trading algorithms

Sources: [trademaster/collector/helper/websocket_consumer.py:5-28]()

## Usage Examples

### Collecting Yahoo Finance Data

To collect data from Yahoo Finance for the Dow Jones 30 stocks:

1. Configure data collection parameters in a config file (e.g., `configs/data_preprocessor/yahoofinance/dj30.py`)
2. Run the data collection script:

```bash
python tools/data_preprocessor/yahoofinance/dj30.py
```

The script will download historical stock data from Yahoo Finance, process it, and save it to the specified output paths as CSV files.

Sources: [tools/data_preprocessor/yahoofinance/dj30.py:25-38]()

### Collecting Binance Real-time Data

To collect real-time data from Binance:

1. Ensure RabbitMQ server is running
2. Start the Celery worker with beat scheduler:

```bash
python trademaster/collector/helper/run_celery.py
```

This will start the WebSocket producer that connects to Binance and stores data in RabbitMQ. The consumer can be integrated into trading applications to retrieve the data.

Sources: [trademaster/collector/helper/run_celery.py:1-5]()

## Conclusion

The data collection system in TradeMaster provides flexible mechanisms for obtaining market data from various sources. The Yahoo Finance integration allows collecting historical stock data for backtesting and model training, while the Binance WebSocket integration enables real-time cryptocurrency trading. These data sources form the foundation for the subsequent data preprocessing and feature engineering steps in the TradeMaster pipeline.

---

# Page: Feature Engineering

# Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/data_preprocessor/yahoofinance/dj30.py](configs/_base_/data_preprocessor/yahoofinance/dj30.py)
- [configs/_base_/datasets/algorithmic_trading/FX.py](configs/_base_/datasets/algorithmic_trading/FX.py)
- [configs/_base_/datasets/algorithmic_trading/IBM.py](configs/_base_/datasets/algorithmic_trading/IBM.py)
- [configs/data_preprocessor/yahoofinance/dj30.py](configs/data_preprocessor/yahoofinance/dj30.py)
- [configs/data_preprocessor/yahoofinance/sp500.py](configs/data_preprocessor/yahoofinance/sp500.py)
- [configs/data_preprocessor/yahoofinance/sse50.py](configs/data_preprocessor/yahoofinance/sse50.py)
- [tools/data_preprocessor/yahoofinance/dj30.py](tools/data_preprocessor/yahoofinance/dj30.py)
- [tools/data_preprocessor/yahoofinance/sp500.py](tools/data_preprocessor/yahoofinance/sp500.py)
- [tools/data_preprocessor/yahoofinance/sse50.py](tools/data_preprocessor/yahoofinance/sse50.py)
- [trademaster/preprocessor/__init__.py](trademaster/preprocessor/__init__.py)
- [trademaster/preprocessor/yfinance_preprocessor/processor.py](trademaster/preprocessor/yfinance_preprocessor/processor.py)

</details>



## Introduction and Purpose

This document details the feature engineering processes within the TradeMaster framework for quantitative trading. Feature engineering transforms raw market data into informative features that can be used by trading algorithms to make decisions. For data collection methods, see [Data Collection](#5.1).

The TradeMaster feature engineering system provides multiple levels of technical indicators, from basic price-derived features to comprehensive technical indicator sets based on Microsoft's Qlib Alpha158 factors.

```mermaid
graph TD
    subgraph "Feature Engineering Process"
        A["Raw Market Data"] --> B["Basic Feature Generation"]
        B --> C["Technical Indicator Calculation"]
        C --> D["Feature Selection"]
        D --> E["Normalized Feature Set"]
    end

    subgraph "Data Pipeline Context"
        Z["Data Collection"] --> A
        E --> Y["Trading Environment"]
        Y --> X["RL Agent Training"]
    end
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:78-116](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:562-568]()

## Feature Engineering Components

The feature engineering system primarily operates through the `YfinancePreprocessor` class, which provides methods for generating different sets of technical indicators.

```mermaid
classDiagram
    class YfinancePreprocessor {
        +download_data()
        +clean_data()
        +make_feature()
        +make_alpha()
        +make_alpha158()
        +run()
    }
    
    YfinancePreprocessor --> "Basic Features" : generates
    YfinancePreprocessor --> "Alpha158 NoVolume" : generates
    YfinancePreprocessor --> "Alpha158 Full" : generates
    
    class "Basic Features" {
        +zopen
        +zhigh
        +zlow
        +zadjcp
        +zclose
        +Moving Averages
    }
    
    class "Alpha158 NoVolume" {
        +All Basic Features
        +Price Pattern Factors
        +Trend Factors
        +Momentum Factors
    }
    
    class "Alpha158 Full" {
        +All NoVolume Features
        +Volume-related Factors
    }
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:19-23](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:78-116](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:118-282](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:284-490]()

## Basic Feature Generation

The basic feature set is created by the `make_feature()` method. These features normalize price data relative to the closing price to make them scale-invariant:

| Feature | Description | Formula |
|---------|-------------|---------|
| zopen | Normalized open price | open / close - 1 |
| zhigh | Normalized high price | high / close - 1 |
| zlow | Normalized low price | low / close - 1 |
| zadjcp | Normalized adjusted close | adjclose / close - 1 |
| zclose | Normalized close (relative to previous) | close / (rolling sum of 2 closes - close) - 1 |
| zd_5, zd_10, zd_15, zd_20, zd_25, zd_30, zd_60 | Moving averages | (rolling sum of n closes / n) / close - 1 |

These normalized features help the learning algorithms focus on relative price movements rather than absolute price levels, making the model more generalizable across different stocks and time periods.

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:78-116]()

## Advanced Technical Indicators (Alpha Factors)

TradeMaster provides two levels of advanced technical indicators:

1. **Alpha158 NoVolume** (`make_alpha()` method): Price-based technical indicators without volume-related factors
2. **Full Alpha158** (`make_alpha158()` method): Complete implementation including volume-related factors

These indicators are largely based on Microsoft's Qlib Alpha158 factor library and include the following categories:

### Price Pattern Factors

| Factor | Description | Window Sizes |
|--------|-------------|--------------|
| KMID | Price center | N/A |
| KLEN | Price range | N/A |
| KMID2, KUP, KUP2, KLOW, KLOW2, KSFT, KSFT2 | Candle pattern factors | N/A |

### Trend Factors

| Factor | Description | Window Sizes |
|--------|-------------|--------------|
| ROC | Rate of change | 5, 10, 20, 30, 60 days |
| MA | Moving average | 5, 10, 20, 30, 60 days |
| BETA | Linear regression slope | 5, 10, 20, 30, 60 days |
| RSQR | R-squared of linear trend | 5, 10, 20, 30, 60 days |

### Volatility Factors

| Factor | Description | Window Sizes |
|--------|-------------|--------------|
| STD | Standard deviation of price | 5, 10, 20, 30, 60 days |
| MAX | Maximum price | 5, 10, 20, 30, 60 days |
| MIN | Minimum price | 5, 10, 20, 30, 60 days |
| QTLU | 80% quantile of price | 5, 10, 20, 30, 60 days |
| QTLD | 20% quantile of price | 5, 10, 20, 30, 60 days |

### Momentum and Reversal Factors

| Factor | Description | Window Sizes |
|--------|-------------|--------------|
| IMAX | Days since high | 5, 10, 20, 30, 60 days |
| IMIN | Days since low | 5, 10, 20, 30, 60 days |
| IMXD | Difference between IMAX and IMIN | 5, 10, 20, 30, 60 days |
| RANK | Percentile rank of current price | 5, 10, 20, 30, 60 days |
| RSV | Price position between resistance levels | 5, 10, 20, 30, 60 days |

### Volume-based Factors (Full Alpha158 only)

| Factor | Description | Window Sizes |
|--------|-------------|--------------|
| CORR | Price-volume correlation | 5, 10, 20, 30, 60 days |
| CORD | Price change-volume change correlation | 5, 10, 20, 30, 60 days |
| VMA | Volume moving average | 5, 10, 20, 30, 60 days |
| VSTD | Volume standard deviation | 5, 10, 20, 30, 60 days |
| WVMA | Volume-weighted price change volatility | 5, 10, 20, 30, 60 days |
| VSUMP, VSUMN, VSUMD | Volume change metrics | 5, 10, 20, 30, 60 days |

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:118-282](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:284-490]()

## Implementation Details

Technical indicators are calculated separately for each ticker in the dataset. The implementation follows these steps:

1. Sort data by ticker and date
2. For each ticker:
   - Calculate basic normalized price features
   - Calculate moving averages at different time windows
   - Calculate technical indicators based on the selected feature set
3. Combine the results and handle missing values by forward and backward filling

Missing values that can occur at the beginning of time series (due to the need for historical data to calculate indicators) are handled through forward and backward filling methods.

```mermaid
flowchart TB
    subgraph "YfinancePreprocessor"
        A["run()"] --> B["download_data()"]
        B --> C["clean_data()"]
        C --> D{"Feature Set Selection"}
        D -->|"indicator='basic'"| E["make_feature()"]
        D -->|"indicator='alpha158_novolume'"| F["make_alpha()"]
        D -->|"indicator='alpha158'"| G["make_alpha158()"]
        E --> H["Data Split & Export"]
        F --> H
        G --> H
    end

    subgraph "Indicator Calculation"
        I["Per-ticker Processing"] --> J["Basic Features"]
        J --> K["Moving Averages"]
        K --> L["Technical Indicators"]
        L --> M["Combine Results"]
        M --> N["Handle Missing Values"]
    end

    E --> I
    F --> I
    G --> I
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:543-579](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:89-116](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:118-282]()

## Configuration and Usage

Feature engineering options are specified in configuration files. The main configuration parameter is `indicator`, which can be set to:

- `basic`: Only basic normalized price features
- `alpha158_novolume`: Price-based technical indicators (no volume factors)
- `alpha158`: Complete Alpha158 feature set including volume-related factors

Example configuration in a Dow Jones 30 dataset:

```python
data = dict(
    type="YfinancePreprocessor",
    data_path="workdir/dj30",
    train_path="workdir/dj30/train.csv",
    valid_path="workdir/dj30/valid.csv",
    test_path="workdir/dj30/test.csv",
    start_date = "2000-01-01",
    end_date = "2019-01-01",
    train_valid_test_portion = [0.8,0.1,0.1],
    indicator='alpha158_novolume',  # Choose feature set here
    tickers=["AAPL", "MSFT", "JPM", ...],
)
```

To run the feature engineering process:

1. Create a configuration file like the example above
2. Use the preprocessor tool: `python tools/data_preprocessor/yahoofinance/dj30.py --config configs/data_preprocessor/yahoofinance/dj30.py`

Sources: [configs/data_preprocessor/yahoofinance/dj30.py:1-49](), [tools/data_preprocessor/yahoofinance/dj30.py:25-35]()

## Using Features in Trading Algorithms

After feature generation, the selected technical indicators need to be specified in the dataset configuration through the `tech_indicator_list` parameter. For example:

```python
data = dict(
    type = "AlgorithmicTradingDataset",
    data_path = "data/algorithmic_trading/IBM",
    train_path = "data/algorithmic_trading/IBM/train.csv",
    valid_path = "data/algorithmic_trading/IBM/valid.csv",
    test_path = "data/algorithmic_trading/IBM/test.csv",
    tech_indicator_list = [
        "high", "low", "open", "close", "adjcp",
        "zopen", "zhigh", "zlow", "zadjcp", "zclose",
        "zd_5", "zd_10", "zd_15", "zd_20", "zd_25", "zd_30"
    ],
    backward_num_day = 5,
    forward_num_day = 5,
)
```

This configuration is then used by trading environments to create appropriate state representations for reinforcement learning agents.

Sources: [configs/_base_/datasets/algorithmic_trading/IBM.py:1-29](), [configs/_base_/datasets/algorithmic_trading/FX.py:1-29]()

---

# Page: Missing Value Imputation

# Missing Value Imputation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py](configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py)
- [configs/order_execution/order_execution_PD_BTC_pd_pd_adam_mse.py](configs/order_execution/order_execution_PD_BTC_pd_pd_adam_mse.py)
- [docs/source/script/yahoo.md](docs/source/script/yahoo.md)
- [docs/source/tool/csdi.md](docs/source/tool/csdi.md)
- [docs/source/tutorial/index.rst](docs/source/tutorial/index.rst)
- [tutorial/Tutorial7_auto_tuning.ipynb](tutorial/Tutorial7_auto_tuning.ipynb)

</details>



## Overview

This document explains the missing value imputation system implemented in TradeMaster, specifically focused on the Conditional Score-based Diffusion Imputation (CSDI) technique for handling missing values in financial time series data. Missing values are a common challenge when working with financial datasets collected from various sources, and proper imputation is essential for downstream machine learning tasks.

Rather than simply dropping rows or columns with missing values (which is the most common approach), TradeMaster provides a sophisticated imputation method based on diffusion models that generates more realistic values while preserving the statistical properties of the data.

For information about data collection, see [Data Collection](#5.1). For details about feature engineering after imputation, see [Feature Engineering](#5.2).

Sources: [docs/source/tool/csdi.md:1-19]()

## CSDI Technique

The CSDI (Conditional Score-based Diffusion Models for Probabilistic Time Series Imputation) technique is based on research published in NeurIPS 2021 and provides a robust method for handling missing values in financial time series data.

### How CSDI Works

```mermaid
flowchart TD
    subgraph "CSDI Imputation Process"
        A["Raw Financial Data with Missing Values"] --> B["Identify Observed vs Missing Values"]
        B --> C["Use Observed Values as Conditional Input"]
        C --> D["Apply Diffusion Model"]
        D --> E["Generate Missing Values via Diffusion Process"]
        E --> F["Complete Financial Dataset"]
    end
```

CSDI is a diffusion model that:

1. Takes financial time series with missing values as input
2. Uses all observed (non-missing) values as conditional inputs
3. Applies a diffusion process to generate missing values
4. Produces a complete dataset as output

The model is trained by optimizing an unsupervised task: recovering a certain percentage of masked observed data by using the remaining observed data as conditional input. This approach allows the model to learn the underlying data patterns and distributions.

Sources: [docs/source/tool/csdi.md:6-12]()

### Training Process

```mermaid
flowchart LR
    subgraph "CSDI Training Framework"
        A["Complete Training Data"] --> B["Mask Portion of Observed Values"]
        B --> C["Use Remaining Values as Conditional Input"]
        C --> D["Train Diffusion Model to Recover Masked Values"]
        D --> E["Evaluate Recovery Performance"]
        E --> F["Optimize Model Parameters"]
    end
```

During training, the CSDI model:
- Takes a complete portion of the data
- Artificially masks some observed values
- Learns to recover those masked values using the remaining ones
- Optimizes its parameters to minimize the difference between the original and recovered values

This approach enables the model to learn how to impute missing values while respecting the temporal dependencies and statistical properties of financial time series.

Sources: [docs/source/tool/csdi.md:10-12]()

## Integration with TradeMaster Data Pipeline

The CSDI imputation technique is implemented as a component of the TradeMaster data processing pipeline, addressing the challenge of missing data before further feature engineering and model training.

```mermaid
flowchart TD
    subgraph "TradeMaster Data Processing Pipeline"
        A["Data Collection<br>(Yahoo Finance, Binance, etc.)"] --> B["Raw Financial Data<br>(with Missing Values)"]
        B --> C["CSDI Missing Value Imputation"]
        C --> D["Complete Dataset"]
        D --> E["Feature Engineering"]
        E --> F["Training Ready Dataset"]
        F --> G["Trading Environment"]
    end
```

This integration ensures that downstream components in TradeMaster receive complete datasets, which is crucial for training effective trading agents and making accurate predictions.

Sources: [docs/source/tool/csdi.md:1-19](), [tutorial/Tutorial7_auto_tuning.ipynb:31-57](), [configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py:21-34]()

## Implementation Details

TradeMaster implements CSDI as a ready-to-use toolbox specifically optimized for financial data imputation. The implementation follows the methodology from the original paper but is specialized for financial time series.

### Technical Components

```mermaid
flowchart TD
    subgraph "CSDI Implementation Architecture"
        A["run.py<br>(Main Entry Point)"] --> B["Dataset Loader"]
        A --> C["CSDI Model"]
        A --> D["Visualization Module"]
        
        B --> E["Data Preprocessing"]
        C --> F["Diffusion Process"]
        C --> G["Training Module"]
        
        E --> H["Normalization"]
        E --> I["Missing Value Identification"]
        
        F --> J["Forward Diffusion"]
        F --> K["Reverse Diffusion"]
        
        G --> L["Loss Calculation"]
        G --> M["Parameter Optimization"]
        
        D --> N["Imputation Results Visualization"]
        D --> O["Performance Metrics"]
    end
```

The implementation in TradeMaster consists of several key components:

1. **Dataset Loader**: Handles loading various financial datasets with missing values
2. **CSDI Model**: Implements the diffusion model for imputation
3. **Training Module**: Manages the training process of the CSDI model
4. **Visualization Module**: Provides tools to visualize the imputation results

Sources: [docs/source/tool/csdi.md:12-19]()

## Usage Instructions

To use the CSDI imputation tool in TradeMaster, you'll need to run the imputation script with appropriate parameters:

```
python tools/missing_value_imputation/run.py --dataset [dataset name] --tic [ticker name]
```

Where:
- `[dataset name]` is the name of your dataset
- `[ticker name]` is the specific ticker symbol for which you want to impute missing values

This command will:
1. Load the specified dataset
2. Train a CSDI model on the available data
3. Impute all missing values in the dataset
4. Visualize the imputation results

The imputed dataset will be saved and can be used for further processing in the TradeMaster pipeline.

Sources: [docs/source/tool/csdi.md:14-17]()

## Integration with Trading Environments

The imputed financial data is critical for the proper functioning of TradeMaster's trading environments. All supported trading environments benefit from complete datasets without missing values:

| Trading Environment | How Imputation Benefits |
|---------------------|-------------------------|
| Algorithmic Trading | Ensures continuous price series for pattern recognition |
| Portfolio Management | Provides complete asset data for allocation decisions |
| Order Execution | Maintains consistent market state representations |
| High-Frequency Trading | Eliminates gaps in tick data that could affect strategy performance |

Sources: [configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py:21-34](), [configs/order_execution/order_execution_PD_BTC_pd_pd_adam_mse.py:22-51]()

## Visualization of Imputation Results

The CSDI implementation in TradeMaster provides visualization tools to assess the quality of imputation. These visualizations help users verify that the imputed values maintain the statistical properties and patterns of the original data.

```mermaid
flowchart TD
    subgraph "Imputation Visualization Process"
        A["Original Data with Missing Values"] --> B["CSDI Imputation"]
        B --> C["Complete Data"]
        
        C --> D["Time Series Plot<br>(Original vs. Imputed)"]
        C --> E["Distribution Analysis<br>(Original vs. Imputed)"]
        C --> F["Statistical Tests"]
        
        D --> G["Visual Inspection"]
        E --> H["Distribution Matching"]
        F --> I["Statistical Verification"]
        
        G --> J["Imputation Quality Assessment"]
        H --> J
        I --> J
    end
```

The visualization components help traders and researchers:
- Identify regions where imputation occurred
- Compare the statistical properties of original and imputed data
- Assess the impact of imputation on downstream trading tasks

Sources: [docs/source/tool/csdi.md:12-19]()

## Advantages over Traditional Methods

The CSDI approach offers several advantages over traditional missing value imputation methods:

| Method | Approach | Limitations | Advantage of CSDI |
|--------|----------|-------------|-------------------|
| Dropping Rows | Remove records with missing values | Information loss, dataset reduction | Preserves all time points |
| Mean/Median Filling | Replace missing values with statistical measures | Reduces variance, ignores patterns | Preserves statistical distributions |
| Linear Interpolation | Connect points with straight lines | Ignores complex patterns | Captures non-linear patterns |
| Forward/Backward Fill | Copy last/next observed value | Creates artificial plateaus | Generates realistic variations |
| Classical Machine Learning | Predict missing values | May miss temporal dependencies | Fully captures temporal context |

By leveraging diffusion models, CSDI creates more realistic imputations that maintain the statistical properties and temporal dependencies of financial time series data.

Sources: [docs/source/tool/csdi.md:6-12]()

## Conclusion

The CSDI missing value imputation technique implemented in TradeMaster provides a sophisticated solution to the common problem of missing data in financial time series. By leveraging diffusion models, TradeMaster ensures that missing values are imputed in a way that preserves the statistical properties and temporal dependencies of the data.

This capability is crucial for the effectiveness of downstream components in the TradeMaster system, from feature engineering to the training of trading agents. Proper imputation helps avoid biases and improves the reliability of trading strategies developed with the TradeMaster framework.

---

# Page: Training and Evaluation Workflow

# Training and Evaluation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/algorithmic_trading/train.py](tools/algorithmic_trading/train.py)
- [tools/high_frequency_trading/train.py](tools/high_frequency_trading/train.py)
- [tools/order_execution/train_eteo.py](tools/order_execution/train_eteo.py)
- [tools/order_execution/train_pd.py](tools/order_execution/train_pd.py)
- [tools/portfolio_management/train.py](tools/portfolio_management/train.py)
- [tools/portfolio_management/train_deeptrader.py](tools/portfolio_management/train_deeptrader.py)
- [tools/portfolio_management/train_eiie.py](tools/portfolio_management/train_eiie.py)
- [tools/portfolio_management/train_sarl.py](tools/portfolio_management/train_sarl.py)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)

</details>



This document provides a comprehensive guide to the training and evaluation workflow in TradeMaster. It covers the end-to-end process from configuration setup to model training and performance evaluation for reinforcement learning-based trading agents. For information about specific trading environments, see [Trading Environments](#3), and for details on different trainer implementations, see [Trainer Implementations](#4).

## Configuration System

The configuration system is the foundation of TradeMaster's training and evaluation workflow, providing a structured way to define experiment parameters.

### Configuration Files

Configuration files in TradeMaster are Python files located in the `configs` directory and follow this naming convention:

```
{task_name}_{dataset_name}_{net_name}_{agent_name}_{optimizer_name}_{loss_name}.py
```

For example, `portfolio_management_dj30_eiie_eiie_adam_mse.py` indicates:
- Task: Portfolio Management
- Dataset: DJ30 (Dow Jones 30)
- Network: EIIE
- Agent: EIIE
- Optimizer: Adam
- Loss: MSE

### Configuration Structure

A typical configuration contains sections for:

1. **Data**: Dataset parameters, data paths, technical indicators
2. **Environment**: Trading environment type and parameters
3. **Agent**: Reinforcement learning agent parameters
4. **Trainer**: Settings for the training process
5. **Loss**: Loss function specification
6. **Optimizer**: Optimizer settings
7. **Neural Network**: Architecture specifications
8. **Task-specific parameters**: Parameters specific to the trading task

### Configuration Management Workflow

```mermaid
graph TD
    A["Configuration File (.py)"] --> B["Config Object"]
    C["Command Line Arguments"] --> D["Parameter Updates"]
    B --> D
    D --> E["Final Configuration"]
    
    E --> F["Data Configuration"]
    E --> G["Environment Configuration"]
    E --> H["Agent Configuration"]
    E --> I["Trainer Configuration"]
    E --> J["Network Configuration"]
    E --> K["Optimizer Configuration"]
    E --> L["Loss Configuration"]
    
    F --> M["build_dataset()"]
    G --> N["build_environment()"]
    H --> O["build_agent()"]
    I --> P["build_trainer()"]
    J --> Q["build_net()"]
    K --> R["build_optimizer()"]
    L --> S["build_loss()"]
```

Sources: [tools/algorithmic_trading/train.py:38-43](), [tools/portfolio_management/train.py:39-46](), [tutorial/Tutorial1_EIIE.ipynb:72-81]()

## Training Workflow

The training workflow in TradeMaster follows a modular builder pattern where each component is constructed based on the configuration.

### Component Building Process

```mermaid
graph TD
    A["Config"] --> B["build_dataset()"]
    B --> C["Dataset"]
    
    C --> D1["build_environment() - Train"]
    C --> D2["build_environment() - Valid"]
    C --> D3["build_environment() - Test"]
    
    D1 --> E["Extract State/Action Dimensions"]
    E --> F1["build_net() - Actor"]
    E --> F2["build_net() - Critic"]
    
    F1 --> G1["build_optimizer() - Actor"]
    F2 --> G2["build_optimizer() - Critic"]
    
    G1 --> H["build_loss()"]
    G2 --> H
    H --> I["build_transition()"]
    
    I --> J["build_agent()"]
    J --> K["build_trainer()"]
    
    K --> L["train_and_valid()"]
    L --> M["test()"]
    
    N["Checkpoints"] <--> L
```

Sources: [tools/algorithmic_trading/train.py:50-110](), [tutorial/Tutorial1_EIIE.ipynb:117-124](), [tools/portfolio_management/train_eiie.py:51-112]()

### Dataset Building

First, the dataset component is constructed:

```python
dataset = build_dataset(cfg)
```

This loads financial data according to the configuration and prepares it for use in environments.

Sources: [tools/algorithmic_trading/train.py:50](), [tutorial/Tutorial1_EIIE.ipynb:117]()

### Environment Building

Trading environments are constructed for training, validation, and testing:

```python
train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
valid_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="valid"))
test_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="test"))
```

For dynamic testing with different market conditions, additional environments can be created:

```python
test_dynamic_environments = []
for i, path in enumerate(dataset.test_dynamic_paths):
    test_dynamic_environments.append(build_environment(cfg, default_args=dict(
        dataset=dataset, task="test_dynamic", dynamics_test_path=path,
        task_index=i, work_dir=cfg.work_dir
    )))
```

Sources: [tools/algorithmic_trading/train.py:54-64](), [tutorial/Tutorial1_EIIE.ipynb:133-136]()

### Network Building

Neural networks for the actor and critic are constructed based on the environment's dimensions:

```python
action_dim = train_environment.action_dim
state_dim = train_environment.state_dim

cfg.act.update(dict(action_dim=action_dim, state_dim=state_dim))
act = build_net(cfg.act)

if cfg.cri:
    cfg.cri.update(dict(action_dim=action_dim, state_dim=state_dim))
    cri = build_net(cfg.cri)
else:
    cri = None
```

Sources: [tools/algorithmic_trading/train.py:66-78](), [tutorial/Tutorial1_EIIE.ipynb:340-351]()

### Agent and Trainer Building

The agent and trainer are constructed using the previously built components:

```python
agent = build_agent(cfg, default_args=dict(
    action_dim=action_dim, state_dim=state_dim,
    act=act, cri=cri, act_optimizer=act_optimizer,
    cri_optimizer=cri_optimizer, criterion=criterion,
    transition=transition, device=device
))

trainer = build_trainer(cfg, default_args=dict(
    train_environment=train_environment,
    valid_environment=valid_environment,
    test_environment=test_environment,
    agent=agent, device=device
))
```

Sources: [tools/algorithmic_trading/train.py:84-108](), [tutorial/Tutorial1_EIIE.ipynb:399-431]()

## Training and Evaluation Process

### Training and Validation

Training and validation are executed by calling:

```python
trainer.train_and_valid()
```

This trains the agent for the specified number of epochs, periodically validating on the validation environment. During training, the agent:

1. Interacts with the environment
2. Collects experiences
3. Updates model parameters
4. Periodically evaluates on validation data
5. Saves checkpoints of the best models

Sources: [tools/algorithmic_trading/train.py:112-114](), [tutorial/Tutorial1_EIIE.ipynb:478]()

### Testing

After training, the agent is evaluated on the test environment:

```python
trainer.test()
```

For dynamic testing across different market conditions:

```python
daily_return_list = []
for trainer in trainers:
    daily_return_list.extend(trainer.test())
```

Sources: [tools/algorithmic_trading/train.py:115-117](), [tutorial/Tutorial1_EIIE.ipynb:508]()

### Evaluation Process

```mermaid
graph TD
    A["Trained Agent"] --> B["Test Environment"]
    B --> C["Performance Evaluation"]
    
    C --> D1["Standard Metrics Calculation"]
    C --> D2["Task-Specific Metrics"]
    
    D1 --> E1["Total Return"]
    D1 --> E2["Sharpe Ratio"]
    D1 --> E3["Volatility"]
    D1 --> E4["Max Drawdown"]
    D1 --> E5["Win Rate"]
    
    D2 --> F1["Portfolio Management Metrics"]
    D2 --> F2["Algorithmic Trading Metrics"]
    D2 --> F3["Order Execution Metrics"]
    D2 --> F4["High-Frequency Trading Metrics"]
    
    E1 --> G["Visualization"]
    E2 --> G
    E3 --> G
    E4 --> G
    E5 --> G
    F1 --> G
    F2 --> G
    F3 --> G
    F4 --> G
    
    G --> H1["Performance Tables"]
    G --> H2["Asset Value Plots"]
    G --> H3["Radar Charts"]
```

Sources: [tools/algorithmic_trading/train.py:124-139](), [tools/portfolio_management/train_eiie.py:132-147]()

## Task-Specific Workflows

### Portfolio Management

Portfolio management involves allocating capital across multiple assets to maximize returns while managing risk.

```python
# For EIIE-based portfolio management
cfg.act.update(dict(input_dim=input_dim, time_steps=time_steps))
cfg.cri.update(dict(input_dim=input_dim, action_dim=action_dim, time_steps=time_steps))
```

Sources: [tools/portfolio_management/train_eiie.py:69-71](), [tutorial/Tutorial1_EIIE.ipynb:345-346]()

### Algorithmic Trading

Algorithmic trading involves making trading decisions (buy, sell, hold) based on market data.

```python
# For DeepScalper algorithmic trading
act = build_net(cfg.act)
act_optimizer = build_optimizer(cfg, default_args=dict(params=act.parameters()))
```

Sources: [tools/algorithmic_trading/train.py:69-71](), [tutorial/Tutorial2_DeepScalper.ipynb:346-358]()

### Order Execution

Order execution involves optimizing the execution of large orders to minimize market impact.

```python
# For order execution
action_dim = train_environment.action_dim
state_dim = train_environment.state_dim
public_state_dim = train_environment.public_state_dim
private_state_dim = train_environment.private_state_dim
```

Sources: [tools/order_execution/train_pd.py:64-67]()

### High-Frequency Trading

High-frequency trading involves executing many trades in very short time frames.

```python
# For high-frequency trading
cfg.environment = cfg.train_environment
train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
```

Sources: [tools/high_frequency_trading/train.py:77-78](), [tutorial/Tutorial6_DDQN.ipynb:139-140]()

## Hyperparameter Tuning

TradeMaster supports automatic hyperparameter tuning using Optuna.

### Tunable Parameters

Parameters that can be tuned include:
- Learning rate
- Batch size
- Network architecture (layer sizes, activation functions)
- Agent-specific parameters (gamma, exploration rate, etc.)
- Training parameters (epochs, buffer size, etc.)

### Tuning Process

1. Define parameter search space
2. Define objective function (typically validation performance)
3. Run optimization trials
4. Select best parameters for final model training

## Command-Line Interface

TradeMaster provides command-line scripts for training and evaluation:

### Training Scripts

Each trading task has dedicated training scripts:

- `tools/portfolio_management/train.py`: For portfolio management
- `tools/algorithmic_trading/train.py`: For algorithmic trading
- `tools/order_execution/train_eteo.py`: For order execution with ETEO
- `tools/order_execution/train_pd.py`: For order execution with PD
- `tools/high_frequency_trading/train.py`: For high-frequency trading

### Common Command-Line Arguments

```
--config: Path to the configuration file
--task_name: Task to perform (train, test, dynamics_test)
--test_dynamic: Dynamic test index
--verbose: Verbosity level (0 or 1)
```

Example usage:

```bash
python tools/portfolio_management/train.py --config configs/portfolio_management/portfolio_management_dj30_eiie_eiie_adam_mse.py --task_name train
```

Sources: [tools/algorithmic_trading/train.py:26-34](), [tools/portfolio_management/train.py:26-35]()

## Evaluation Metrics

### Standard Metrics

TradeMaster calculates several standard metrics to evaluate trading performance:

| Metric | Description |
|--------|-------------|
| Total Return | The overall percentage return of the strategy |
| Sharpe Ratio | Return divided by risk (volatility) |
| Volatility | Standard deviation of returns |
| Maximum Drawdown | Largest percentage drop from peak to trough |
| Win Rate | Percentage of profitable trades |

### Task-Specific Metrics

Different trading tasks have specialized metrics:

| Task | Metrics |
|------|---------|
| Portfolio Management | Asset allocation, turnover ratio |
| Algorithmic Trading | Profit per trade, trade frequency |
| Order Execution | Implementation shortfall, VWAP ratio |
| High-Frequency Trading | Latency, fill rate |

Sources: [tools/portfolio_management/train_eiie.py:136-144](), [tools/order_execution/train_eteo.py:127-132]()

## Example Workflow

Below is an example workflow for training a portfolio management model using EIIE:

1. **Configuration Loading**:
   ```python
   cfg = Config.fromfile(args.config)
   cfg = replace_cfg_vals(cfg)
   ```

2. **Dataset Building**:
   ```python
   dataset = build_dataset(cfg)
   ```

3. **Environment Building**:
   ```python
   train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
   valid_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="valid"))
   test_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="test"))
   ```

4. **Network and Agent Building**:
   ```python
   # Extract dimensions
   action_dim = train_environment.action_dim
   state_dim = train_environment.state_dim
   
   # Build networks and components
   act = build_net(cfg.act)
   cri = build_net(cfg.cri)
   act_optimizer = build_optimizer(cfg, default_args=dict(params=act.parameters()))
   cri_optimizer = build_optimizer(cfg, default_args=dict(params=cri.parameters()))
   criterion = build_loss(cfg)
   transition = build_transition(cfg)
   
   # Build agent
   agent = build_agent(cfg, default_args=dict(
       action_dim=action_dim, state_dim=state_dim,
       act=act, cri=cri, act_optimizer=act_optimizer,
       cri_optimizer=cri_optimizer, criterion=criterion,
       transition=transition, device=device
   ))
   ```

5. **Trainer Building and Execution**:
   ```python
   trainer = build_trainer(cfg, default_args=dict(
       train_environment=train_environment,
       valid_environment=valid_environment,
       test_environment=test_environment,
       agent=agent, device=device
   ))
   
   # Training and evaluation
   trainer.train_and_valid()
   trainer.test()
   ```

Sources: [tutorial/Tutorial1_EIIE.ipynb:72-508]()

## Conclusion

The TradeMaster framework provides a comprehensive training and evaluation workflow for reinforcement learning-based trading strategies. By following this standardized process, researchers and practitioners can efficiently develop, test, and compare various trading algorithms across different market conditions and trading tasks.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/agents/market_dynamics_modeling/Null.py](configs/_base_/agents/market_dynamics_modeling/Null.py)
- [configs/_base_/datasets/market_dynamics_modeling/custom.py](configs/_base_/datasets/market_dynamics_modeling/custom.py)
- [configs/_base_/environments/market_dynamics_modeling/env.py](configs/_base_/environments/market_dynamics_modeling/env.py)
- [configs/_base_/trainers/market_dynamics_modeling/trainer.py](configs/_base_/trainers/market_dynamics_modeling/trainer.py)
- [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py](configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py)
- [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py](configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py)
- [configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py](configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py)
- [data/algorithmic_trading/BTC/test.csv](data/algorithmic_trading/BTC/test.csv)
- [data/algorithmic_trading/BTC/train.csv](data/algorithmic_trading/BTC/train.csv)
- [data/algorithmic_trading/BTC/valid.csv](data/algorithmic_trading/BTC/valid.csv)
- [data/high_frequency_trading/small_BTC/test.csv](data/high_frequency_trading/small_BTC/test.csv)
- [data/high_frequency_trading/small_BTC/test_labeled_3_300_-0.01_0.01.csv](data/high_frequency_trading/small_BTC/test_labeled_3_300_-0.01_0.01.csv)
- [data/order_execution/BTC/test.csv](data/order_execution/BTC/test.csv)
- [trademaster/agents/high_frequency_trading/ddqn.py](trademaster/agents/high_frequency_trading/ddqn.py)

</details>



The Configuration System in TradeMaster provides a flexible and modular way to define experiment parameters for training and evaluating reinforcement learning-based trading strategies. It allows researchers to specify all aspects of their experiments through Python configuration files, including dataset paths, environment settings, agent parameters, optimization methods, and training procedures.

For information about training scripts and execution flow, see [Training Scripts](#6.2).

## Configuration File Structure

Configuration files in TradeMaster are organized hierarchically with a base-and-extension pattern. A typical configuration file includes:

1. **Task variables**: Define high-level experiment settings
2. **Base configuration imports**: Use the `_base_` list to import reusable components
3. **Component-specific configurations**: Override specific parameters for the experiment

Here's a simplified example from an algorithmic trading configuration:

```python
# Task variables
task_name = "algorithmic_trading"
dataset_name = "BTC"
optimizer_name = "adam"
loss_name = "mse"
net_name = "deepscalper"
agent_name = "deepscalper"
work_dir = f"work_dir/{task_name}_{dataset_name}_{net_name}_{agent_name}_{optimizer_name}_{loss_name}"

# Base configuration imports
_base_ = [
    f"../_base_/datasets/{task_name}/{dataset_name}.py",
    f"../_base_/environments/{task_name}/env.py",
    f"../_base_/agents/{task_name}/{agent_name}.py",
    f"../_base_/trainers/{task_name}/trainer.py",
    f"../_base_/losses/{loss_name}.py",
    f"../_base_/optimizers/{optimizer_name}.py",
    f"../_base_/nets/{net_name}.py",
    f"../_base_/transition/transition.py"
]

# Component-specific configurations
batch_size = 64
data = dict(
    type='AlgorithmicTradingDataset',
    data_path='data/algorithmic_trading/BTC',
    # Other parameters...
)
environment = dict(type='AlgorithmicTradingEnvironment')
# Other components...
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:1-40](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:1-21]()

## Base Configurations and Inheritance

TradeMaster adopts a modular approach by separating configurations into reusable base components stored in the `configs/_base_/` directory:

```
configs/_base_/
├── agents/           # Agent configurations
├── datasets/         # Dataset configurations
├── environments/     # Environment configurations
├── losses/           # Loss function configurations
├── nets/             # Network architectures
├── optimizers/       # Optimizer configurations
├── trainers/         # Trainer configurations
└── transition/       # Transition configurations
```

The inheritance mechanism works as follows:

1. The task-specific configuration file lists base configurations in the `_base_` list
2. These base configurations are imported and merged with the task-specific configuration
3. Parameters defined in the task-specific configuration override those in the base configurations

This allows researchers to reuse common configurations while customizing specific parameters for their experiments.

Sources: [configs/_base_/environments/market_dynamics_modeling/env.py:1-4](), [configs/_base_/trainers/market_dynamics_modeling/trainer.py:1-3](), [configs/_base_/agents/market_dynamics_modeling/Null.py:1-4](), [configs/_base_/datasets/market_dynamics_modeling/custom.py:1-10]()

## Configuration Architecture

Here's a diagram showing the overall architecture of the TradeMaster configuration system:

```mermaid
graph TD
    subgraph "Configuration Components"
        Config["Task-specific Config File"] --> Base["_base_ List"]
        Base --> BaseDataset["Base Dataset Config"]
        Base --> BaseEnv["Base Environment Config"]
        Base --> BaseAgent["Base Agent Config"]
        Base --> BaseTrainer["Base Trainer Config"]
        Base --> BaseLoss["Base Loss Config"]
        Base --> BaseOptimizer["Base Optimizer Config"]
        Base --> BaseNetwork["Base Network Config"]
        
        Config --> TaskVars["Task Variables"]
        TaskVars --> TaskName["task_name"]
        TaskVars --> DatasetName["dataset_name"] 
        TaskVars --> OptimizerName["optimizer_name"]
        TaskVars --> LossName["loss_name"]
        TaskVars --> NetName["net_name"]
        TaskVars --> AgentName["agent_name"]
        TaskVars --> WorkDir["work_dir"]
        
        Config --> CompConfigs["Component Configurations"]
        CompConfigs --> DataDict["data dict"]
        CompConfigs --> EnvDict["environment dict"]
        CompConfigs --> AgentDict["agent dict"]
        CompConfigs --> TrainerDict["trainer dict"]
        CompConfigs --> LossDict["loss dict"]
        CompConfigs --> OptimizerDict["optimizer dict"]
        CompConfigs --> ActDict["act dict"]
        CompConfigs --> CriDict["cri dict"]
        
        BaseDataset --> DataDict
        BaseEnv --> EnvDict
        BaseAgent --> AgentDict
        BaseTrainer --> TrainerDict
        BaseLoss --> LossDict
        BaseOptimizer --> OptimizerDict
        BaseNetwork --> ActDict
        BaseNetwork --> CriDict
    end
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:1-40](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:1-21](), [configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py:1-18]()

## Component Configurations

TradeMaster's configuration system defines several component dictionaries that specify different aspects of the experiment:

### Data Configuration

The `data` configuration defines the dataset used for training and evaluation:

```python
data = dict(
    type='AlgorithmicTradingDataset',  # Dataset class name
    data_path='data/algorithmic_trading/BTC',  # Data directory path
    train_path='data/algorithmic_trading/BTC/train.csv',  # Training data path
    valid_path='data/algorithmic_trading/BTC/valid.csv',  # Validation data path
    test_path='data/algorithmic_trading/BTC/test.csv',  # Test data path
    test_dynamic_path='data/algorithmic_trading/BTC/Market_Dynamics_Model/BTC/test_labeled_slice_and_merge_model_3dynamics_minlength12_quantile_labeling.csv',
    tech_indicator_list=[  # Technical indicators used by the model
        'high', 'low', 'open', 'close', 'adjcp', 'zopen', 'zhigh', 'zlow',
        'zadjcp', 'zclose', 'zd_5', 'zd_10', 'zd_15', 'zd_20', 'zd_25', 'zd_30'
    ],
    backward_num_day=5,  # Number of historical days to consider
    forward_num_day=5,  # Number of future days to predict
    test_dynamic='-1'  # Market dynamics testing parameter
)
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:21-35](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:21-102]()

### Environment Configuration

The `environment` configuration defines the trading environment:

```python
# Simple environment configuration
environment = dict(type='AlgorithmicTradingEnvironment')

# More complex environment configuration for high-frequency trading
environment = dict(type="HighFrequencyTradingEnvironment")
train_environment = dict(type="HighFrequencyTradingTrainingEnvironment")
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:36](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:104-105]()

### Agent Configuration

The `agent` configuration defines the reinforcement learning agent:

```python
agent = dict(
    type='AlgorithmicTradingDQN',  # Agent class name
    max_step=12345,                # Maximum steps per episode
    reward_scale=1,                # Reward scaling factor
    repeat_times=1,                # Times to repeat updates
    gamma=0.9,                     # Discount factor
    batch_size=batch_size,         # Training batch size
    clip_grad_norm=3.0,            # Gradient clipping norm
    soft_update_tau=0,             # Soft update parameter
    state_value_tau=0.005          # State value update parameter
)
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:40-50](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:107-117]()

### Trainer Configuration

The `trainer` configuration defines the training process:

```python
trainer = dict(
    type='AlgorithmicTradingTrainer',  # Trainer class
    epochs=20,                         # Training epochs
    work_dir=work_dir,                 # Directory to save results
    seeds_list=(42, ),                 # Random seeds
    batch_size=batch_size,             # Batch size
    horizon_len= 128,                  # Training horizon length
    buffer_size=1000000.0,             # Replay buffer size
    num_threads=8,                     # Threads for data loading
    if_remove=False,                   # Remove existing results
    if_discrete=True,                  # Discrete action space
    if_off_policy=True,                # Off-policy training
    if_keep_save=True,                 # Keep all checkpoints
    if_over_write=False,               # Overwrite existing results
    if_save_buffer=False,              # Save replay buffer
)
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:51-65](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:118-133]()

### Loss, Optimizer, and Network Configurations

```python
# Loss function configuration
loss = dict(type='MSELoss')

# Optimizer configuration
optimizer = dict(type='Adam', lr=0.001)

# Actor network configuration
act = dict(
    type='QNet',
    state_dim=82,
    action_dim=3,
    dims=(64, 32),
    explore_rate=0.25
)

# Critic network configuration (if None, same as actor)
cri = None
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:66-70](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:134-137]()

## Component Relationships and Data Flow

The following diagram illustrates the relationships between the different configuration components:

```mermaid
graph TD
    subgraph "Configuration Component Relationships"
        Data["data dict"] --> DataType["type: DatasetClass"]
        Data --> DataPaths["data_path, train_path, valid_path, test_path"]
        Data --> TechIndicators["tech_indicator_list"]
        Data --> TaskParams["Task-specific Parameters"]
        
        Env["environment dict"] --> EnvType["type: EnvironmentClass"]
        Env --> EnvParams["Environment Parameters"]
        
        Agent["agent dict"] --> AgentType["type: AgentClass"]
        Agent --> RewardScale["reward_scale: float"]
        Agent --> Gamma["gamma: float"]
        Agent --> BatchSize["batch_size: int"]
        Agent --> AgentParams["Other Agent Parameters"]
        
        Trainer["trainer dict"] --> TrainerType["type: TrainerClass"]
        Trainer --> Epochs["epochs: int"]
        Trainer --> WorkDir["work_dir: str"]
        Trainer --> SeedsList["seeds_list: tuple"]
        Trainer --> TrainerParams["Other Trainer Parameters"]
        
        Loss["loss dict"] --> LossType["type: LossClass"]
        Loss --> LossParams["Loss Parameters"]
        
        Optimizer["optimizer dict"] --> OptimizerType["type: OptimizerClass"]
        Optimizer --> LR["lr: float"]
        Optimizer --> OptimizerParams["Optimizer Parameters"]
        
        Act["act dict"] --> ActType["type: NetworkClass"]
        Act --> StateDim["state_dim: int"]
        Act --> ActionDim["action_dim: int"]
        Act --> Dims["dims: tuple"]
        Act --> ExploreRate["explore_rate: float"]
        
        Cri["cri dict or None"] --> CriType["type: NetworkClass or None"]
        Cri --> CriParams["Critic Parameters"]
    end
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:20-70](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:20-137](), [configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py:22-245]()

## Configuration Processing and Loading

The configuration inheritance and loading process in TradeMaster follows this flow:

```mermaid
graph TD
    subgraph "Configuration Inheritance Flow"
        ConfigFile["Task-specific Config File"] --> LoadBase["Load Base Configs"]
        LoadBase --> InheritBase["Inherit Base Configs"]
        ConfigFile --> TaskOverrides["Task-specific Overrides"]
        InheritBase --> MergeConfigs["Merge Configurations"]
        TaskOverrides --> MergeConfigs
        MergeConfigs --> FinalConfig["Final Configuration"]
        FinalConfig --> BuildComponents["Build Components"]
        BuildComponents --> Dataset["Dataset Object"]
        BuildComponents --> Environment["Environment Object"]
        BuildComponents --> Agent["Agent Object"]
        BuildComponents --> Trainer["Trainer Object"]
        BuildComponents --> Loss["Loss Object"]
        BuildComponents --> Optimizer["Optimizer Object"]
        BuildComponents --> Networks["Network Objects"]
        
        Dataset --> TrainingProcess["Training Process"]
        Environment --> TrainingProcess
        Agent --> TrainingProcess
        Trainer --> TrainingProcess
        Loss --> TrainingProcess
        Optimizer --> TrainingProcess
        Networks --> TrainingProcess
    end
```

Sources: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:9-18](), [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:10-18](), [configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py:9-18]()

## Task-specific Configuration Examples

TradeMaster provides configurations for various trading tasks, each with its own specific requirements and parameters:

### Algorithmic Trading Configuration

```python
task_name = "algorithmic_trading"
dataset_name = "BTC"
optimizer_name = "adam"
loss_name = "mse"
net_name = "deepscalper"
agent_name = "deepscalper"
work_dir = f"work_dir/{task_name}_{dataset_name}_{net_name}_{agent_name}_{optimizer_name}_{loss_name}"

_base_ = [
    f"../_base_/datasets/{task_name}/{dataset_name}.py",
    f"../_base_/environments/{task_name}/env.py",
    f"../_base_/agents/{task_name}/{agent_name}.py",
    f"../_base_/trainers/{task_name}/trainer.py",
    f"../_base_/losses/{loss_name}.py",
    f"../_base_/optimizers/{optimizer_name}.py",
    f"../_base_/nets/{net_name}.py",
    f"../_base_/transition/transition.py"
]
```

Source: [configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py:1-18]()

### High Frequency Trading Configuration

```python
task_name = "high_frequency_trading"
dataset_name = "BTC"
optimizer_name = "adam"
loss_name = "mse"
auxiliry_loss_name = "KLdiv"
net_name = "high_frequency_trading_dqn"
agent_name = "ddqn"
work_dir = f"work_dir/{task_name}_{dataset_name}_{net_name}_{agent_name}_{optimizer_name}_{loss_name}"

_base_ = [
    f"../_base_/datasets/{task_name}/{dataset_name}.py",
    f"../_base_/environments/{task_name}/env.py",
    f"../_base_/agents/{task_name}/{agent_name}.py",
    f"../_base_/trainers/{task_name}/trainer.py",
    f"../_base_/losses/{loss_name}.py",
    f"../_base_/optimizers/{optimizer_name}.py",
    f"../_base_/nets/{net_name}.py",
]
```

Source: [configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py:1-18]()

### Order Execution Configuration

```python
task_name = "order_execution"
dataset_name = "BTC"
net_name = "eteo"
agent_name = "eteo"
optimizer_name = "adam"
loss_name = "mse"
work_dir = f"work_dir/{task_name}_{dataset_name}_{net_name}_{agent_name}_{optimizer_name}_{loss_name}"

_base_ = [
    f"../_base_/datasets/{task_name}/{dataset_name}.py",
    f"../_base_/environments/{task_name}/env.py",
    f"../_base_/agents/{task_name}/{agent_name}.py",
    f"../_base_/trainers/{task_name}/eteo_trainer.py",
    f"../_base_/losses/{loss_name}.py",
    f"../_base_/optimizers/{optimizer_name}.py",
    f"../_base_/nets/{net_name}.py",
    f"../_base_/transition/transition.py"
]
```

Source: [configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py:1-18]()

## Summary

The TradeMaster Configuration System provides a flexible, modular way to define experiment parameters for reinforcement learning-based trading strategies. By using a hierarchical approach with base configurations and task-specific overrides, researchers can easily reuse common components while customizing specific parameters for their experiments. The system supports various trading tasks including algorithmic trading, high-frequency trading, and order execution, with dedicated configurations for each component of the trading pipeline.

---

# Page: Training Scripts

# Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/algorithmic_trading/train.py](tools/algorithmic_trading/train.py)
- [tools/high_frequency_trading/train.py](tools/high_frequency_trading/train.py)
- [tools/order_execution/train_eteo.py](tools/order_execution/train_eteo.py)
- [tools/order_execution/train_pd.py](tools/order_execution/train_pd.py)
- [tools/portfolio_management/train.py](tools/portfolio_management/train.py)
- [tools/portfolio_management/train_deeptrader.py](tools/portfolio_management/train_deeptrader.py)
- [tools/portfolio_management/train_eiie.py](tools/portfolio_management/train_eiie.py)
- [tools/portfolio_management/train_sarl.py](tools/portfolio_management/train_sarl.py)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)

</details>



Training scripts in TradeMaster provide a standardized way to train, validate, and test reinforcement learning models for various quantitative trading tasks. These scripts handle the entire workflow from loading configurations to building the necessary components (dataset, environment, agent, etc.) and executing the training or evaluation process.

For information about the configuration system used by these scripts, see [Configuration System](#6.1). For details on hyperparameter tuning, see [Hyperparameter Tuning](#6.3).

## Overview of Training Script Structure

All training scripts in TradeMaster follow a similar structure and workflow, regardless of the specific trading task they address. This consistent pattern makes it easier to understand, modify, and extend the training process.

```mermaid
flowchart TD
    A["Parse Command-Line Arguments"] --> B["Load Configuration File"]
    B --> C["Replace Config Values"]
    C --> D["Build Dataset"]
    D --> E["Create Environment(s)"]
    E --> F["Define Network(s)"]
    F --> G["Create Optimizer(s)"]
    G --> H["Define Loss Function"]
    H --> I["Build Agent"]
    I --> J["Create Trainer"]
    J --> K{"Task Type?"}
    K -- "train" --> L["Execute Training and Validation"]
    K -- "test" --> M["Execute Testing"]
    K -- "dynamics_test" --> N["Test on Different Market Dynamics"]
```

**Diagram: General workflow of TradeMaster training scripts**

Sources:
- [tools/algorithmic_trading/train.py:37-143]()
- [tools/portfolio_management/train.py:36-63]()
- [tools/portfolio_management/train_eiie.py:38-147]()

## Component Builder Pattern

Training scripts in TradeMaster use a builder pattern to instantiate the necessary components for the training process. This design promotes modularity and makes it easy to swap components.

```mermaid
flowchart LR
    Config["Configuration Object"] --> |build_dataset| Dataset["Dataset"]
    Config --> |build_environment| Environment["Environment"]
    Config --> |build_net| ActNet["Actor Network"]
    Config --> |build_net| CriNet["Critic Network (optional)"]
    Config --> |build_optimizer| ActOptimizer["Actor Optimizer"]
    Config --> |build_optimizer| CriOptimizer["Critic Optimizer (optional)"]
    Config --> |build_loss| Loss["Loss Function"]
    Config --> |build_transition| Transition["Transition (optional)"]
    
    Dataset --> Environment
    ActNet --> Agent
    CriNet --> Agent
    ActOptimizer --> Agent
    CriOptimizer --> Agent
    Loss --> Agent
    Transition --> Agent
    
    Config --> |build_agent| Agent["Agent"]
    
    Environment --> Trainer
    Agent --> Trainer
    Config --> |build_trainer| Trainer["Trainer"]
```

**Diagram: Builder pattern in TradeMaster training scripts**

Sources:
- [tools/algorithmic_trading/train.py:50-102]()
- [tools/portfolio_management/train_eiie.py:51-96]()
- [tutorial/Tutorial1_EIIE.ipynb:34-100]()

## Training Methods

Training scripts support three main modes of operation, selectable via the `task_name` command-line argument:

1. **Training and Validation**: Trains the model on the training dataset while periodically validating on a separate validation dataset.
2. **Testing**: Evaluates a trained model on the test dataset.
3. **Dynamics Testing**: Tests a model across different market conditions to evaluate its robustness.

```mermaid
graph TD
    subgraph TrainerClass["Trainer Class"]
        Train["train_and_valid()"] --> |Trains model| TrainEnv["Training Environment"]
        Train --> |Validates model| ValidEnv["Validation Environment"]
        Test["test()"] --> |Tests model| TestEnv["Test Environment"]
        DynamicsTest["dynamics_test()"] --> |Tests on different market conditions| DynamicEnvs["Dynamic Test Environments"]
    end
    
    TrainEnv --> |Returns| TrainMetrics["Training Metrics"]
    ValidEnv --> |Returns| ValidMetrics["Validation Metrics"]
    TestEnv --> |Returns| TestMetrics["Test Metrics"]
    DynamicEnvs --> |Returns| DynamicMetrics["Dynamics Test Metrics"]
    
    TrainMetrics --> |Used for| ModelSaving["Model Checkpoints"]
    ValidMetrics --> |Used for| BestModel["Best Model Selection"]
    TestMetrics --> |Used for| Performance["Performance Evaluation"]
    DynamicMetrics --> |Used for| Robustness["Robustness Analysis"]
```

**Diagram: Training methods and their relationships**

Sources:
- [tools/algorithmic_trading/train.py:112-139]()
- [tools/portfolio_management/train_eiie.py:113-147]()
- [tutorial/Tutorial1_EIIE.ipynb:440-508]()

## Task-Specific Training Scripts

TradeMaster provides specialized training scripts for different trading tasks, each tailored to the specific requirements of that task.

### Algorithmic Trading

The algorithmic trading training script is designed for training models that make trading decisions (buy, sell, hold) based on market data.

**Key features:**
- Supports DeepScalper and DQN-based algorithms
- Handles dynamics testing for robustness evaluation
- Includes baseline comparisons for performance benchmarking

```bash
python tools/algorithmic_trading/train.py --config configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py --task_name train
```

Sources:
- [tools/algorithmic_trading/train.py:1-149]()
- [tutorial/Tutorial2_DeepScalper.ipynb:34-407]()

### Portfolio Management

Portfolio management scripts focus on training models for asset allocation across multiple securities.

**Key features:**
- Supports various portfolio management algorithms:
  - EIIE: Ensemble of Identical Independent Evaluators
  - SARL: State Adversarial Reinforcement Learning
  - PPO: Proximal Policy Optimization
  - DeepTrader: Deep neural network approach for portfolio management

```bash
python tools/portfolio_management/train_eiie.py --config configs/portfolio_management/portfolio_management_dj30_eiie_eiie_adam_mse.py --task_name train
```

Sources:
- [tools/portfolio_management/train.py:1-71]()
- [tools/portfolio_management/train_eiie.py:1-156]()
- [tools/portfolio_management/train_sarl.py:1-73]()
- [tools/portfolio_management/train_deeptrader.py:1-151]()
- [tutorial/Tutorial1_EIIE.ipynb:34-508]()
- [tutorial/Tutorial3_SARL.ipynb:39-305]()
- [tutorial/Tutorial4_PPO.ipynb:30-198]()

### Order Execution

Order execution scripts train models to execute large orders efficiently, minimizing market impact and execution costs.

**Key features:**
- ETEO: Execution-Time-and-Execution-Outcome aware framework
- PD: Pointer Distillation method for order execution

```bash
python tools/order_execution/train_eteo.py --config configs/order_execution/order_execution_BTC_eteo_eteo_adam_mse.py --task_name train
```

Sources:
- [tools/order_execution/train_eteo.py:1-148]()
- [tools/order_execution/train_pd.py:1-147]()

### High-Frequency Trading

High-frequency trading scripts focus on training models for making rapid trading decisions in millisecond to microsecond timeframes.

**Key features:**
- DDQN: Double Deep Q-Network implementation for high-frequency trading
- Special handling of limit order book data

```bash
python tools/high_frequency_trading/train.py --config configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py --task_name train
```

Sources:
- [tools/high_frequency_trading/train.py:1-168]()
- [tutorial/Tutorial6_DDQN.ipynb:34-461]()

## Command-Line Interface

All training scripts provide a consistent command-line interface with the following common arguments:

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `--config` | Path to the configuration file | Task-specific default config |
| `--task_name` | Type of task to perform (`train`, `test`, or `dynamics_test`) | `train` |
| `--test_dynamic` | Specifies which market dynamics to test on | `-1` (all) |
| `--verbose` | Controls the verbosity of output | `1` |

Example usage:

```bash
python tools/algorithmic_trading/train.py --config configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py --task_name train --verbose 1
```

Sources:
- [tools/algorithmic_trading/train.py:26-34]()
- [tools/portfolio_management/train_eiie.py:27-35]()
- [tools/order_execution/train_eteo.py:28-36]()
- [tools/high_frequency_trading/train.py:25-40]()

## Core Training Functions

The heart of each training script is the `main()` function, which orchestrates the entire training process. Let's look at the typical steps involved:

```mermaid
sequenceDiagram
    participant Args as Command-Line Arguments
    participant Config as Configuration
    participant Components as Components
    participant Trainer as Trainer
    participant Model as Model

    Args->>Config: Load and update config
    Config->>Components: Build dataset
    Config->>Components: Build environment(s)
    Config->>Components: Build networks
    Config->>Components: Build optimizer(s)
    Config->>Components: Build loss function
    Config->>Components: Build agent
    Config->>Components: Build trainer
    
    alt Training Task
        Trainer->>Model: Train and validate
        Model-->>Trainer: Return metrics
        Trainer->>Model: Save checkpoints
    else Testing Task
        Trainer->>Model: Test
        Model-->>Trainer: Return test metrics
    else Dynamics Testing Task
        Trainer->>Model: Test on various market conditions
        Model-->>Trainer: Return dynamics test metrics
        Trainer->>Config: Generate performance visualizations
    end
```

**Diagram: Sequence diagram of the training process**

Sources:
- [tools/algorithmic_trading/train.py:37-143]()
- [tools/portfolio_management/train_eiie.py:38-147]()
- [tools/order_execution/train_eteo.py:39-139]()

## Differences Between Tutorial and Tool Scripts

While the tutorial notebooks and the tool scripts follow the same general structure, there are some differences:

1. **Notebook vs. Command-Line Interface**: Tutorial notebooks provide a step-by-step interactive experience, while tools are designed for command-line usage.
2. **Explanation vs. Efficiency**: Tutorials include explanatory text and code inspection cells, while tools focus on efficient execution.
3. **Visualization**: Tutorials often include additional visualization steps to help understand the results.
4. **Environment Setup**: Tutorials sometimes include additional code for setting up the environment (e.g., initializing Ray for distributed training).

Example for `train_and_valid()` in a tutorial:

```python
# Tutorial notebook
trainer.train_and_valid()

# Visualize the results
plot(trainer.test_environment.save_asset_memory(), alg="EIIE")
```

Compared to the tool script:

```python
# Tool script
if task_name.startswith("train"):
    trainer.train_and_valid()
    print("train end")
```

Sources:
- [tutorial/Tutorial1_EIIE.ipynb:477-508]()
- [tools/portfolio_management/train_eiie.py:113-115]()

## Device Handling

Training scripts automatically detect and use available hardware acceleration:

```python
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
```

This allows the scripts to take advantage of GPU acceleration when available while falling back to CPU execution when necessary.

Sources:
- [tools/algorithmic_trading/train.py:52]()
- [tools/portfolio_management/train_eiie.py:53]()
- [tutorial/Tutorial1_EIIE.ipynb:399]()

## Dynamics Testing

A unique feature of TradeMaster training scripts is the ability to test models on different market dynamics, providing a more comprehensive evaluation of model robustness. This is implemented through the `dynamics_test` task:

```mermaid
flowchart TD
    A["Load Test Dynamic Paths"] --> B["Build Dynamic Test Environments"]
    B --> C["Create Trainers for Each Environment"]
    C --> D["Test Model on Each Environment"]
    D --> E["Test Baseline Strategies"]
    E --> F["Calculate Performance Metrics"]
    F --> G["Generate Radar Chart Visualization"]
```

**Diagram: Dynamics testing workflow**

Sources:
- [tools/algorithmic_trading/train.py:119-139]()
- [tools/portfolio_management/train_eiie.py:119-147]()
- [tools/high_frequency_trading/train.py:140-163]()

## Summary

Training scripts in TradeMaster provide a comprehensive and flexible framework for training, validating, and testing reinforcement learning models for various quantitative trading tasks. They follow a consistent structure while accommodating task-specific requirements, making them both easy to use and adaptable to different needs.

The standardized command-line interface and modular component architecture enable researchers and practitioners to efficiently experiment with different models, algorithms, and trading strategies, facilitating the development and evaluation of innovative quantitative trading approaches.

---

# Page: Hyperparameter Tuning

# Hyperparameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py](configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py)
- [configs/order_execution/order_execution_PD_BTC_pd_pd_adam_mse.py](configs/order_execution/order_execution_PD_BTC_pd_pd_adam_mse.py)
- [docs/source/script/yahoo.md](docs/source/script/yahoo.md)
- [docs/source/tool/csdi.md](docs/source/tool/csdi.md)
- [docs/source/tutorial/index.rst](docs/source/tutorial/index.rst)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)
- [tutorial/Tutorial7_auto_tuning.ipynb](tutorial/Tutorial7_auto_tuning.ipynb)

</details>



This document describes the hyperparameter tuning capabilities in TradeMaster, a process used to automatically find optimal model configurations for trading strategies. Hyperparameter tuning is crucial for maximizing model performance as it systematically searches for the best combination of parameters that control the learning process. TradeMaster implements this functionality through integration with Optuna, a powerful hyperparameter optimization framework.

## Overview of Hyperparameter Tuning

Hyperparameter tuning in TradeMaster allows researchers and practitioners to automatically search for optimal configurations without manual trial-and-error experimentation. The framework supports tuning various types of hyperparameters including:

- Learning rates for optimizers
- Network architecture parameters (e.g., hidden layer dimensions)
- Reinforcement learning specific parameters (e.g., exploration rates, discount factors)
- Training parameters (e.g., batch sizes, buffer sizes)

```mermaid
flowchart TD
    subgraph "Hyperparameter Tuning System"
        A["Optuna Trial"] --> B["Parameter Sampling"]
        B --> C["Model Configuration"]
        C --> D["Model Training"]
        D --> E["Performance Evaluation"]
        E --> F["Optimization Objective"]
        F --> G["Next Trial Selection"]
        G --> A
    end

    subgraph "Configuration"
        H["Config Files"] --> C
    end

    subgraph "Evaluation"
        D --> I["Validation Performance"]
        I --> E
    end
```

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:67-100]()
[tutorial/Tutorial7_auto_tuning.ipynb:182-203]()

## Integration with Optuna

TradeMaster uses Optuna, a hyperparameter optimization framework that implements various search algorithms to efficiently navigate the hyperparameter space. The integration allows users to:

1. Define hyperparameter search spaces with specific distributions
2. Specify an objective function to be optimized
3. Run multiple trials with different hyperparameter settings
4. Track and analyze the performance of different configurations

```mermaid
flowchart LR
    subgraph "TradeMaster"
        A["Config Files"] --> B["Builder Functions"]
        B --> C["RL Models/Agents"]
        C --> D["Training Process"]
        D --> E["Evaluation Metrics"]
    end

    subgraph "Optuna Framework"
        F["Trial Object"] --> G["Parameter Samplers"]
        G --> H["Hyperparameter Values"]
        H --> A
        E --> I["Objective Function"]
        I --> J["Optimization Algorithm"]
        J --> F
    end
```

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:30-58]()
[tutorial/Tutorial7_auto_tuning.ipynb:195-203]()
[tutorial/Tutorial7_auto_tuning.ipynb:223-230]()

## Implementing Hyperparameter Tuning

### Step 1: Define the Parameter Search Space

The first step is to define which hyperparameters to tune and their potential values. TradeMaster supports different types of parameter sampling through Optuna:

```python
def sample_params(trial: optuna.Trial):
    # Sample a floating point value between 1e-4 and 1e-3 on a logarithmic scale
    lr = trial.suggest_float("lr", 1e-4, 1e-3, log=True)
    
    # Sample a floating point value between 0.15 and 0.3 with a step of 0.05
    explore_rate = trial.suggest_float("explore_rate", 0.15, 0.3, step=0.05)
    
    # Sample categorical values (network architecture dimensions)
    dims = trial.suggest_categorical("hidden_nodes", [(64,32), (128,64)])
    
    # Store the trial number for tracking
    trial_number = trial.number
    
    # Return all sampled parameters as a dictionary
    return dict(lr=lr, explore_rate=explore_rate, dims=dims, trial_number=trial_number)
```

You can define various types of parameter distributions:
- Continuous parameters with `suggest_float`
- Integer parameters with `suggest_int`
- Categorical parameters with `suggest_categorical`
- Discrete parameters with step sizes

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:195-203]()

### Step 2: Define the Objective Function

The objective function builds a model with the sampled hyperparameters, trains it, and returns a performance metric that Optuna will try to optimize:

```python
def objective(trial: optuna.Trial) -> float:
    # Parse command line arguments
    args = parse_args()
    
    # Sample hyperparameters for this trial
    sampled_params = sample_params(trial)
    
    # Build the model with sampled hyperparameters
    trainer = build_model_with_params(args, sampled_params)
    
    # Train the model and get validation performance
    valid_score = trainer.train_and_valid_trial(sampled_params['trial_number'])
    
    # Return the score to be optimized
    return valid_score
```

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:223-230]()

### Step 3: Configure the Study and Optimization

Set up the Optuna study with the appropriate optimization direction and run the trials:

```python
# Create an Optuna study that maximizes the objective
study = optuna.create_study(direction="maximize")

# Run the optimization for a specified number of trials
study.optimize(objective, n_trials=args.n_trials)

# Get the best parameters and performance
best_params = study.best_params
best_value = study.best_value
```

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:242-296]()

## Hyperparameter Tuning for Different Trading Strategies

The hyperparameter tuning process can be customized for different trading strategies and algorithms. Below are examples for key trading strategies in TradeMaster:

### DeepScalper Hyperparameter Tuning

DeepScalper is an algorithm for trading cryptocurrency. Key hyperparameters to tune include:

- Learning rate for the Adam optimizer
- Exploration rate for the DQN algorithm
- Network architecture (hidden layer dimensions)

```mermaid
flowchart TD
    subgraph "DeepScalper Hyperparameter Tuning"
        A["QNet Architecture"] --> B["Hidden Dimensions"]
        A --> C["Exploration Rate"]
        D["Optimizer"] --> E["Learning Rate"]
        F["RL Parameters"] --> G["Gamma (Discount Factor)"]
        F --> H["Batch Size"]
        F --> I["Buffer Size"]
    end

    subgraph "TradeMaster Components"
        J["AlgorithmicTradingDQN Agent"] --- A
        J --- D
        J --- F
        K["Algorithmic Trading Environment"] --- J
    end
```

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:108-176]()
[tutorial/Tutorial2_DeepScalper.ipynb:67-107]()
[configs/algorithmic_trading/algorithmic_trading_FX_deepscalper_deepscalper_adam_mse.py:38-69]()

### PPO for Portfolio Management

For portfolio management with PPO, important hyperparameters include:

- Policy network architecture
- Value network architecture
- PPO-specific parameters (clip range, entropy coefficient)
- Learning rates

The tuning process follows a similar pattern to DeepScalper but with different parameter spaces.

Sources:
[tutorial/Tutorial4_PPO.ipynb:74-86]()
[tutorial/Tutorial4_PPO.ipynb:122-141]()

## Example Implementation

Below is a step-by-step example of implementing hyperparameter tuning for a DeepScalper model:

1. Set up the configuration with auto_tuning flag:

```python
parser.add_argument("--config", default="configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py")
parser.add_argument("--auto_tuning", default=True, type=bool)
parser.add_argument("--n_trials", default=5, type=int)
```

2. Use existing builder functions but modify them to accept and use sampled hyperparameters:

```python
# Update configuration with sampled hyperparameters
if args.auto_tuning == True:
    explore_rate = sampled_params['explore_rate']
    dims = sampled_params['dims']
    cfg.act.update(dict(explore_rate=explore_rate, dims=dims))
```

3. Create a modified training function that returns the validation score:

```python
def train_and_valid_trial(self, trial_number):
    # Training code...
    
    # Get validation performance
    valid_score = self.valid()
    
    # Save results for this trial
    self.save_trial_results(trial_number, valid_score)
    
    return valid_score
```

4. Execute the optimization process:

```python
study = optuna.create_study(direction="maximize")
study.optimize(objective, n_trials=args.n_trials)
print(f"Best trial: {study.best_trial.number}")
print(f"Best parameters: {study.best_params}")
print(f"Best value: {study.best_value}")
```

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:79-87]()
[tutorial/Tutorial7_auto_tuning.ipynb:126-134]()
[tutorial/Tutorial7_auto_tuning.ipynb:242-296]()

## Best Practices

When implementing hyperparameter tuning in TradeMaster, consider the following best practices:

1. **Define appropriate parameter ranges**: Too narrow ranges might miss optimal values, while too wide ranges make the search inefficient.

2. **Choose the right optimization metric**: For trading strategies, consider both returns and risk-adjusted metrics like Sharpe ratio.

3. **Limit the number of parameters to tune**: Focus on the most impactful parameters to reduce search time.

4. **Use pruning**: Enable Optuna's pruning functionality to stop unpromising trials early.

5. **Parallel execution**: Configure Optuna to run multiple trials in parallel for faster tuning.

6. **Save and analyze results**: Store all trial results for further analysis beyond just the best parameters.

7. **Cross-validation**: Consider implementing cross-validation to ensure robustness of the tuned parameters.

```mermaid
flowchart TD
    A["Parameter Selection"] --> B["Parameter Range Definition"]
    B --> C["Search Algorithm Selection"]
    C --> D["Number of Trials Configuration"]
    D --> E["Execution"]
    E --> F["Result Analysis"]
    F --> G["Final Model Selection"]
```

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:195-203]()
[tutorial/Tutorial7_auto_tuning.ipynb:239-296]()

## Example Hyperparameter Values

The table below shows example hyperparameter ranges that have worked well for different TradeMaster algorithms:

| Algorithm | Parameter | Range | Notes |
|-----------|-----------|-------|-------|
| DeepScalper | explore_rate | 0.15 - 0.3 | Controls exploration vs. exploitation |
| DeepScalper | hidden_dims | (64,32) or (128,64) | Neural network architecture |
| DeepScalper | lr | 1e-4 - 1e-3 | Adam optimizer learning rate |
| PPO | lr | 5e-5 - 1e-3 | Typically lower than DQN |
| PPO | gamma | 0.9 - 0.99 | Discount factor |
| DDQN | batch_size | 32 - 512 | Larger for more stability |

Sources:
[tutorial/Tutorial7_auto_tuning.ipynb:195-203]()
[tutorial/Tutorial2_DeepScalper.ipynb:67-107]()
[tutorial/Tutorial6_DDQN.ipynb:73-84]()
[tutorial/Tutorial4_PPO.ipynb:74-86]()

By following this guide, you should be able to effectively implement hyperparameter tuning for your TradeMaster trading strategies to achieve optimal performance.

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/market_dynamics_modeling/djia.py](configs/market_dynamics_modeling/djia.py)
- [configs/market_dynamics_modeling/market_dynamics_modeling.py](configs/market_dynamics_modeling/market_dynamics_modeling.py)
- [deploy/backend_service.py](deploy/backend_service.py)
- [docs/source/tool/EvaluationSandbox_MDM.md](docs/source/tool/EvaluationSandbox_MDM.md)
- [figure/visualization/diversity_heatmap.jpg](figure/visualization/diversity_heatmap.jpg)
- [figure/visualization/net_value_curve.jpg](figure/visualization/net_value_curve.jpg)
- [figure/visualization/performance_profile.jpg](figure/visualization/performance_profile.jpg)
- [figure/visualization/rank_distribution.jpg](figure/visualization/rank_distribution.jpg)
- [figure/visualization/tsne.jpg](figure/visualization/tsne.jpg)
- [tools/market_dynamics_labeling/run.py](tools/market_dynamics_labeling/run.py)
- [tools/market_dynamics_labeling/run_PM.py](tools/market_dynamics_labeling/run_PM.py)
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py](trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py)
- [trademaster/utils/__init__.py](trademaster/utils/__init__.py)
- [trademaster/utils/market_dynamics_modeling_analysis.py](trademaster/utils/market_dynamics_modeling_analysis.py)
- [trademaster/utils/utils.py](trademaster/utils/utils.py)

</details>



This page describes the comprehensive evaluation metrics system used in TradeMaster to assess the performance of trading strategies. It covers the calculation of financial performance metrics, the normalization and scoring methodology, and visualization techniques. For information about running evaluations with the market dynamics modeling system, see [Evaluation Sandbox](#2.2).

## Overview of Evaluation Metrics

TradeMaster employs a suite of financial metrics to evaluate trading strategies across different tasks. The evaluation system is designed to measure both profitability and risk control aspects of trading strategies, providing a balanced assessment of performance.

```mermaid
graph TD
    subgraph "Evaluation Process"
        A["Trading Strategy Results"] --> B["Raw Metrics Calculation"]
        B --> C["Normalization Against Baselines"]
        C --> D["Radar Plot Generation"]
        C --> E["Performance Tables"]
    end
    
    subgraph "Metrics Categories"
        F["Profitability Metrics"] --- G["- Excess Profit<br>- Total Return<br>- Sharpe Ratio<br>- Calmar Ratio<br>- Sortino Ratio"]
        H["Risk Control Metrics"] --- I["- Volatility<br>- Maximum Drawdown"]
    end
    
    subgraph "Baseline Strategies"
        J["Do Nothing<br>(Score 0)"]
        K["Blind Buy<br>(Score 50/-50)"]
        L["Strategy Under Test"]
    end
    
    B --> F
    B --> H
    J --> C
    K --> C
    L --> C
```

Sources: [trademaster/utils/utils.py:222-268](). [trademaster/utils/utils.py:274-351]().

## Core Financial Metrics

TradeMaster calculates the following key financial metrics to evaluate trading strategies:

| Metric | Description | Interpretation | Category |
|--------|-------------|----------------|----------|
| Excess Profit | Profit above a benchmark | Higher is better | Profitability |
| Total Return (TR) | Final portfolio value divided by initial value minus 1 | Higher is better | Profitability |
| Sharpe Ratio | Return per unit of risk (volatility) | Higher is better | Profitability |
| Volatility | Standard deviation of daily returns | Lower is better | Risk Control |
| Maximum Drawdown (MDD) | Largest percentage drop from peak to trough | Lower is better | Risk Control |
| Calmar Ratio (CR) | Return divided by maximum drawdown | Higher is better | Profitability |
| Sortino Ratio (SOR) | Return per unit of downside risk | Higher is better | Profitability |

### Metrics Calculation

The metrics are calculated in the `evaluate_metrics` function, which processes score dictionaries from multiple test runs to produce average performance statistics:

```mermaid
flowchart TD
    A["scores_dicts (List of test results)"] --> B["evaluate_metrics()"]
    B --> C["Extract metrics from each test"]
    C --> D["Calculate aggregate statistics"]
    D --> E["Return output_dict with averaged metrics"]
    
    subgraph "Key Calculations"
        F["TR = final_assets / initial_assets - 1"]
        G["Sharpe = mean(returns) * √time_scale / std(returns)"]
        H["MDD = max(peak - trough) / peak"]
        I["CR = sum(daily_returns) / MDD"]
        J["SOR = sum(returns) / std(negative_returns)"]
    end
```

Sources: [trademaster/utils/utils.py:222-272]().

## Radar Scoring System

TradeMaster implements a normalized scoring system that allows comparison between different strategies on a standardized scale. The system uses two baseline strategies for calibration:

1. **Do Nothing** (score 0): A strategy that takes no action
2. **Blind Buy/Blind Bid** (score 50): A simple strategy that buys as much as possible

The scoring system follows these steps:

```mermaid
flowchart TD
    A["Baseline Metrics Calculation"] --> B["Calculate metrics_sigma_dict"]
    B --> C["Calculate metrics for test strategy"]
    C --> D["Convert raw metrics to normalized scores"]
    D --> E["Calculate composite metrics"]
    
    subgraph "Normalization Process"
        F["Profit metrics: normal distribution mapping to -100 to 100"]
        G["Risk metrics: inverse normal distribution mapping"]
        H["Profitability = average of profit metric scores"]
        I["Risk Control = average of risk metric scores"]
    end
    
    E --> J["Generate Radar Plot"]
```

The system assumes that scores follow a normal distribution, with Do Nothing at the 0.5 percentile and Blind Buy at the 0.75 percentile (0.675 sigma away from Do Nothing). Metrics are converted to scores using this statistical relationship.

Sources: [trademaster/utils/utils.py:274-351](). [trademaster/utils/utils.py:353-420]().

### Score Calculation Details

For profitability metrics (higher is better):
```
score = norm.cdf((test_metric - zero_metric) / metric_sigma) * 200 - 100
```

For risk metrics (lower is better):
```
score = norm.cdf(3 - (test_metric - zero_metric) / metric_sigma) * 200 - 100
```

Where:
- `zero_metric` is the value for the Do Nothing strategy
- `metric_sigma` is calculated from the difference between baselines
- `norm.cdf` is the cumulative distribution function of the normal distribution

Sources: [trademaster/utils/utils.py:330-335]().

## Visualization Methods

### Radar Plot

The radar plot is the primary visualization method for the normalized scores. It displays:

1. A hexagonal plot showing the six core metrics
2. A profitability bar representing the average of profit-related metrics
3. A risk control bar representing the average of risk-related metrics

```mermaid
flowchart TD
    A["test_metrics_scores_dict"] --> B["plot_radar_chart()"]
    B --> C["Extract metric scores"]
    C --> D["Prepare data for polar plot"]
    D --> E["Create radar plot with plotly"]
    E --> F["Add profitability and risk control bars"]
    F --> G["Save radar chart to specified path"]
    
    subgraph "Radar Plot Components"
        H["Excess Profit (0°)"]
        I["Sharpe Ratio (60°)"]
        J["Calmar Ratio (120°)"]
        K["Sortino Ratio (180°)"]
        L["Volatility (240°)"]
        M["Max Drawdown (300°)"]
        N["Profitability Bar (90°)"]
        O["Risk Control Bar (270°)"]
    end
```

Sources: [trademaster/utils/utils.py:353-420]().

### Performance Curve Visualization

TradeMaster also provides functions to visualize the performance of strategies over time, including:

1. `plot_metric_against_baseline`: Plots total assets over time, comparing a strategy against a buy-and-hold baseline
2. `plot_log_trading_decision_on_market`: Visualizes trading decisions (buy/sell) overlaid on market data

```mermaid
flowchart TD
    A["total_asset array"] --> B["plot_metric_against_baseline()"]
    B --> C["Normalize by first value"]
    C --> D["Plot strategy performance"]
    D --> E["Add buy-and-hold baseline"]
    E --> F["Save visualization"]
    
    G["market_features_dict + trading_points"] --> H["plot_log_trading_decision_on_market()"]
    H --> I["Plot market features"]
    I --> J["Add buy/sell indicators"]
    J --> K["Save visualization and trading log"]
```

Sources: [trademaster/utils/utils.py:440-481](). [trademaster/utils/utils.py:483-598]().

## Integration with Market Dynamics Modeling

A key feature of TradeMaster is the ability to evaluate strategies across different market dynamics. This is achieved by:

1. Labeling market data with dynamics using the Market Dynamics Modeling system
2. Running evaluations specifically for each market dynamic
3. Comparing performance across different market conditions

```mermaid
flowchart TD
    A["Market Data"] --> B["Dynamic Labeling"]
    B --> C["Segmented Data by Market Dynamic"]
    C --> D["Strategy Evaluation in Each Dynamic"]
    D --> E["Comparative Analysis Across Dynamics"]
    
    subgraph "Analysis Components"
        F["Per-dynamic metrics tables"]
        G["Radar plots for each dynamic"]
        H["Comparative metrics visualization"]
    end
    
    E --> F
    E --> G
    E --> H
```

Sources: [tools/market_dynamics_labeling/run.py:98-147](). [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:93-150]().

## Usage in Training and Evaluation Workflow

The evaluation metrics system is integrated into the training and testing workflow of TradeMaster as follows:

```mermaid
flowchart TD
    A["Training Process"] --> B["Model Checkpoint"]
    B --> C["Test Strategy on Dataset"]
    C --> D["Calculate Raw Metrics"]
    D --> E["Compare with Baselines"]
    E --> F["Generate Performance Reports"]
    F --> G["Radar Plot Visualization"]
    F --> H["Performance Curve Visualization"]
    
    subgraph "Backend Service Integration"
        I["test_status() API"]
        J["evaluate_metrics()"]
        K["create_radar_score_baseline()"]
        L["calculate_radar_score()"]
        M["plot_radar_chart()"]
    end
    
    C --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

When a strategy is tested, the following steps occur:
1. The strategy is run on test data to generate trading decisions
2. Raw performance metrics are calculated
3. Baseline strategies are run for comparison
4. Metrics are normalized into scores
5. Visualizations are generated to display the results

Sources: [deploy/backend_service.py:553-586](). [trademaster/utils/utils.py:222-272]().

## Example Evaluation Output

The evaluation process generates several outputs:

1. **Metrics Table**: A table showing raw performance metrics:

```
+----------------+--------+
| Excess Profit  | 8.42%  |
| Sharp Ratio    | 1.53   |
| Volatility     | 0.024  |
| Max Drawdown   | 0.18   |
| Calmar Ratio   | 2.34   |
| Sortino Ratio  | 2.76   |
+----------------+--------+
```

2. **Normalized Scores Table**:

```
+----------------+--------+
| Excess Profit  | 62.45  |
| Sharp Ratio    | 48.76  |
| Volatility     | 73.21  |
| Max Drawdown   | 65.38  |
| Calmar Ratio   | 54.63  |
| Sortino Ratio  | 58.91  |
+----------------+--------+
```

3. **Radar Plot**: A visual representation of the scores

4. **Performance Curve**: A plot showing the growth of assets over time

These outputs provide a comprehensive view of the strategy's performance from different angles, allowing for detailed analysis and comparison.

Sources: [trademaster/utils/utils.py:258-271](). [trademaster/utils/utils.py:339-351](). [trademaster/utils/utils.py:353-420]().

## Time Scale Factors

Different trading frequencies require different annualization factors for metrics like Sharpe ratio. TradeMaster uses a time scale factor of 252 (trading days in a year) by default, but this can be adjusted for high-frequency trading tasks.

Sources: [trademaster/utils/utils.py:224]().

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)

</details>



This page provides an overview of the practical tutorials and examples available in the TradeMaster framework. These resources demonstrate how to implement various reinforcement learning algorithms for different quantitative trading tasks. For conceptual information about the framework architecture, see [Overview](#1) and [Key Features and Components](#1.1).

## Tutorial Structure and Organization

TradeMaster provides Jupyter notebook tutorials covering four main trading tasks: portfolio management, algorithmic trading, order execution, and high-frequency trading. Each tutorial follows a similar step-by-step approach to implementing and training trading agents.

```mermaid
graph TD
    subgraph "TradeMaster Tutorial Workflow"
        A["1. Import Packages"] --> B["2. Load Configuration"]
        B --> C["3. Build Dataset"]
        C --> D["4. Build Environment"]
        D --> E["5. Build Network"]
        E --> F["6. Build Loss Function"]
        F --> G["7. Build Agent"]
        G --> H["8. Build Trainer"]
        H --> I["9. Train & Evaluate Model"]
    end
```

Sources: [tutorial/Tutorial1_EIIE.ipynb:12-19](), [tutorial/Tutorial2_DeepScalper.ipynb:12-19](). [tutorial/Tutorial4_PPO.ipynb:12-19](), [tutorial/Tutorial6_DDQN.ipynb:12-19]()

## Portfolio Management Tutorials

Portfolio management involves the continuous reallocation of capital across multiple financial assets to optimize returns while managing risk.

```mermaid
graph LR
    subgraph "Portfolio Management Algorithms"
        EIIE["EIIE Tutorial<br>Ensemble of Identical<br>Independent Evaluators"]
        SARL["SARL Tutorial<br>State Augmented<br>Reinforcement Learning"]
        PPO["PPO Tutorial<br>Proximal Policy<br>Optimization"]
    end
    
    subgraph "Implementation Components"
        Config["Configuration"]
        Data["Dataset"]
        Env["Environment"]
        Agent["Agent"]
        Train["Trainer"]
    end
    
    EIIE --> Config
    SARL --> Config
    PPO --> Config
    
    Config --> Data
    Data --> Env
    Env --> Agent
    Agent --> Train
```

Sources: [docs/source/tutorial/tutorial1.md:1-18](), [docs/source/tutorial/tutorial3.md:1-17](), [docs/source/tutorial/tutorial4.md:1-12]()

### EIIE for Portfolio Management

The Ensemble of Identical Independent Evaluators (EIIE) tutorial demonstrates how to implement a deep reinforcement learning approach for portfolio management using US stock market data.

Key components of the tutorial:
1. Dataset creation with historical stock data
2. Environment configuration for portfolio simulation
3. Implementation of the EIIE network architecture
4. Training process and evaluation metrics

To run this tutorial:
- Jupyter notebook: [Tutorial1_EIIE.ipynb](https://github.com/TradeMaster-NTU/TradeMaster/blob/main/tutorial/Tutorial1_EIIE.ipynb)
- Script version: [train_eiie.py](https://github.com/TradeMaster-NTU/TradeMaster/blob/1.0.0/tools/portfolio_management/train_eiie.py)

Sources: [docs/source/tutorial/tutorial1.md:1-18](), [tutorial/Tutorial1_EIIE.ipynb:7-9]()

### SARL for Portfolio Management

The State Augmented Reinforcement Learning (SARL) tutorial shows how to enhance portfolio management with external information like financial news.

The tutorial covers:
1. Encoding external information to augment state representation
2. Building the SARL environment
3. Training with augmented states
4. Evaluating portfolio performance with metrics

To run this tutorial:
- Jupyter notebook: [Tutorial3_SARL.ipynb](https://github.com/TradeMaster-NTU/TradeMaster/blob/main/tutorial/Tutorial3_SARL.ipynb)
- Script version: [train_sarl.py](https://github.com/TradeMaster-NTU/TradeMaster/blob/main/tools/portfolio_management/train_sarl.py)

Sources: [docs/source/tutorial/tutorial3.md:1-17](), [tutorial/Tutorial3_SARL.ipynb:9-10]()

### PPO for Portfolio Management

This tutorial demonstrates using Proximal Policy Optimization (PPO), a popular reinforcement learning algorithm, for portfolio management tasks.

The tutorial includes:
1. Setting up PPO with Ray/RLlib integration
2. Configuring the portfolio environment
3. Training the PPO agent
4. Performance evaluation and visualization

To run this tutorial:
- Jupyter notebook: [Tutorial4_PPO.ipynb](https://github.com/TradeMaster-NTU/TradeMaster/blob/main/tutorial/Tutorial4_PPO.ipynb)
- Script version: [train_ppo.py](https://github.com/TradeMaster-NTU/TradeMaster/blob/main/tools/portfolio_management/train_ppo.py)

Sources: [docs/source/tutorial/tutorial4.md:1-12](), [tutorial/Tutorial4_PPO.ipynb:9-10]()

## Algorithmic Trading Tutorials

Algorithmic trading involves using automated systems to execute trading decisions for a single asset based on predefined criteria and market conditions.

### DeepScalper for Algorithmic Trading

DeepScalper is a deep reinforcement learning algorithm for intraday cryptocurrency trading, utilizing both micro and macro-level market information.

```mermaid
graph TD
    subgraph "DeepScalper Implementation Flow"
        Config["Load Configuration<br>algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py"]
        Data["Build Dataset<br>AlgorithmicTradingDataset"]
        Env["Build Environment<br>AlgorithmicTradingEnvironment"]
        Net["Build Network<br>QNet"]
        Agent["Build Agent<br>AlgorithmicTradingDQN"]
        Train["Train Agent<br>AlgorithmicTradingTrainer"]
        Eval["Evaluate Performance"]
    end
    
    Config --> Data
    Data --> Env
    Env --> Net
    Net --> Agent
    Agent --> Train
    Train --> Eval
```

The tutorial covers:
1. Setting up the BTC trading dataset
2. Configuring the trading environment with appropriate rewards
3. Implementing the deep Q-network
4. Training with hindsight reward mechanism
5. Performance evaluation

To run this tutorial:
- Jupyter notebook: [Tutorial2_DeepScalper.ipynb](https://github.com/TradeMaster-NTU/TradeMaster/blob/main/tutorial/Tutorial2_DeepScalper.ipynb)
- Script version: [train.py](https://github.com/TradeMaster-NTU/TradeMaster/blob/1.0.0/tools/algorithmic_trading/train.py)

Sources: [docs/source/tutorial/tutorial2.md:1-15](), [tutorial/Tutorial2_DeepScalper.ipynb:8-9]()

## Order Execution Tutorials

Order execution focuses on optimizing the execution of large orders to minimize market impact and transaction costs.

### ETEO for Order Execution

The Efficient Trade Execution Optimizer (ETEO) tutorial demonstrates an end-to-end adaptive framework for optimal trade execution based on Proximal Policy Optimization (PPO).

Key aspects of the tutorial:
1. Processing limit order book (LOB) information
2. Building neural networks for time dependencies (LSTM or FCN)
3. Training with PPO for execution decisions
4. Evaluating execution performance

To run this tutorial:
- Jupyter notebook: [Tutorial5_ETEO.ipynb](https://github.com/TradeMaster-NTU/TradeMaster/blob/main/tutorial/Tutorial5_ETTO.ipynb)

Sources: [docs/source/tutorial/tutorial5.md:1-10]()

## High Frequency Trading Tutorials

High frequency trading involves executing a large number of orders at extremely high speeds, typically holding positions for very short periods.

### Double DQN for High Frequency Trading

This tutorial shows how to implement a Double Deep Q-Network (DDQN) for Bitcoin high frequency trading.

```mermaid
graph TD
    subgraph "Double DQN Implementation Components"
        Config["Configuration<br>high_frequency_trading_BTC_dqn_dqn_adam_mse.py"]
        Dataset["HFT Dataset<br>HighFrequencyTradingDataset"]
        Env["HFT Environment<br>HighFrequencyTradingEnvironment"]
        Net["QNet<br>HFTQNet"]
        Agent["DDQN Agent<br>HighFrequencyTradingDDQN"]
        Train["Trainer<br>HighFrequencyTradingTrainer"]
    end
    
    Config --> Dataset
    Dataset --> Env
    Env --> Net
    Net --> Agent
    Agent --> Train
```

The tutorial covers:
1. Preparing high-frequency Bitcoin trading data
2. Building appropriate environment for rapid trading
3. Implementing Double DQN architecture
4. Training with a decayed supervised regulator
5. Performance evaluation metrics

To run this tutorial:
- Jupyter notebook: [Tutorial6_DDQN.ipynb](https://github.com/TradeMaster-NTU/TradeMaster/blob/main/tutorial/Tutorial6_DDQN.ipynb)
- Script version: [train.py](https://github.com/TradeMaster-NTU/TradeMaster/blob/1.0.0/tools/high_frequency_trading/train.py)

Sources: [docs/source/tutorial/tutorial6.md:1-14](), [tutorial/Tutorial6_DDQN.ipynb:7-8]()

## Advanced Usage

### Automatic Hyperparameter Tuning with Optuna

This tutorial demonstrates how to use Optuna to automatically tune hyperparameters for the DeepScalper algorithm.

```mermaid
graph TD
    subgraph "Optuna Hyperparameter Tuning Process"
        Define["Define Parameter Search Space"]
        Objective["Create Objective Function"]
        Study["Create Optuna Study"]
        Optimize["Optimize Parameters"]
        Best["Get Best Parameters"]
        Train["Train with Best Parameters"]
    end
    
    Define --> Objective
    Objective --> Study
    Study --> Optimize
    Optimize --> Best
    Best --> Train
```

The tutorial covers:
1. Setting up the hyperparameter search space
2. Defining an objective function for Optuna
3. Running the optimization process
4. Using the best parameters to train the final model

To run this tutorial:
- Jupyter notebook: [Tutorial7_auto_tuning.ipynb](https://github.com/TradeMaster-NTU/TradeMaster/blob/1.0.0/tutorial/Tutorial7_auto_tuning.ipynb)
- Script version: [auto_train.py](https://github.com/TradeMaster-NTU/TradeMaster/blob/1.0.0/tools/algorithmic_trading/auto_train.py)

Sources: [docs/source/tutorial/tutorial7.md:1-15]()

## Common Tutorial Steps

All tutorials in TradeMaster follow a similar workflow. The table below provides an overview of the common steps across all tutorials:

| Step | Description | Key Components |
|------|-------------|----------------|
| 1. Import Packages | Import necessary libraries and TradeMaster modules | `trademaster.datasets`, `trademaster.environments`, `trademaster.agents`, `trademaster.trainers` |
| 2. Load Config | Load configuration file with algorithm parameters | MMCV Config from `.py` config files |
| 3. Build Dataset | Construct dataset from financial data | Historical price data, technical indicators |
| 4. Build Environment | Create trading simulation environment | State/action space, reward function |
| 5. Build Network | Construct neural network architecture | Actor/critic networks, Q-networks |
| 6. Build Loss | Define loss function | MSE, custom loss functions |
| 7. Build Agent | Create reinforcement learning agent | DQN, PPO, custom agents |
| 8. Build Trainer | Configure training process | Epochs, optimization parameters |
| 9. Train and Evaluate | Train agent and evaluate performance | Trading metrics, visualization |

Sources: [tutorial/Tutorial1_EIIE.ipynb:13-162](), [tutorial/Tutorial4_PPO.ipynb:13-199](), [tutorial/Tutorial6_DDQN.ipynb:13-499]()

## Running the Tutorials

### Prerequisites

To run the tutorials, you need:
1. TradeMaster installed (see [Installation Guide](#1.2))
2. Required datasets (typically included in the repository)
3. Dependencies installed (PyTorch, Ray, etc.)

### Notebook vs Script Execution

TradeMaster provides both Jupyter notebooks for interactive exploration and Python scripts for batch execution:

- **Jupyter Notebooks**: Located in the `tutorial/` directory, these provide step-by-step execution with explanations.
- **Python Scripts**: Located in `tools/` directories organized by trading task, these provide command-line options for running experiments.

Example script execution:
```bash
python tools/portfolio_management/train_eiie.py --config configs/portfolio_management/portfolio_management_dj30_eiie_eiie_adam_mse.py
```

### Configuration Files

All tutorials use configuration files located in the `configs/` directory. These files define:

- Dataset parameters
- Environment parameters
- Agent parameters
- Training parameters
- Network architecture

Example configuration structure for EIIE:
```python
# configs/portfolio_management/portfolio_management_dj30_eiie_eiie_adam_mse.py
{
  'data': {
    'type': 'PortfolioManagementDataset',
    'data_path': 'data/portfolio_management/dj30',
    # other data parameters
  },
  'environment': {
    'type': 'PortfolioManagementEIIEEnvironment'
  },
  'agent': {
    'type': 'PortfolioManagementEIIE',
    # agent parameters
  },
  # other configuration sections
}
```

Sources: [tutorial/Tutorial1_EIIE.ipynb:73-83](), [tutorial/Tutorial4_PPO.ipynb:73-82](), [tutorial/Tutorial6_DDQN.ipynb:73-83]()

---

# Page: Portfolio Management Tutorials

# Portfolio Management Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)

</details>



This document provides a comprehensive guide to portfolio management in TradeMaster, showcasing how to implement various reinforcement learning algorithms for optimizing asset allocation. Portfolio management is a quantitative trading task that involves continuously reallocating capital across multiple financial assets to maximize returns while managing risk.

For algorithmic trading with a single asset, see [Algorithmic Trading Tutorials](#7.2). For order execution strategies, see [Order Execution Tutorials](#7.3).

## What is Portfolio Management?

Portfolio management is the decision-making process of allocating capital across multiple assets and periodically rebalancing these allocations based on market conditions. In the reinforcement learning context, this involves:

1. Observing the current state of the market (prices, indicators, etc.)
2. Deciding on a portfolio allocation across available assets
3. Receiving a reward based on the performance of the allocation
4. Learning to improve future allocation decisions

```mermaid
graph TD
    subgraph "Portfolio Management Process"
        A["Market Data"] --> B["State Representation"]
        B --> C["RL Agent"]
        C --> D["Portfolio Allocation"]
        D --> E["Market Simulation/Execution"]
        E --> F["Performance Evaluation"]
        F --> G["Learning Update"]
        G --> C
    end
```

Sources: docs/source/tutorial/tutorial1.md, docs/source/introduction.md

## Portfolio Management in TradeMaster

TradeMaster provides implementations of several state-of-the-art portfolio management algorithms. The general workflow follows these steps:

```mermaid
flowchart TB
    subgraph "TradeMaster Portfolio Management Workflow"
        A["1. Configuration"] --> B["2. Dataset Building"]
        B --> C["3. Environment Setup"]
        C --> D["4. Agent Creation"]
        D --> E["5. Training Process"]
        E --> F["6. Validation"]
        F --> G["7. Testing & Evaluation"]
    end
```

Sources: tutorial/Tutorial1_EIIE.ipynb, tutorial/Tutorial3_SARL.ipynb, tutorial/Tutorial4_PPO.ipynb

## Supported Algorithms

TradeMaster currently supports the following portfolio management algorithms:

1. **EIIE (Ensemble of Identical Independent Evaluators)** - Uses a CNN-based topology with Portfolio-Vector Memory
2. **SARL (State Augmented Reinforcement Learning)** - Augments the state representation with additional information
3. **PPO (Proximal Policy Optimization)** - A policy gradient method with a clipped objective function
4. **DeepTrader** - A DRL approach incorporating market dynamics
5. **Investor-Imitator** - A framework for trading knowledge extraction

Each algorithm has its own characteristics and performance profiles. The tutorials below demonstrate how to implement and use these algorithms.

## EIIE Tutorial

EIIE (Ensemble of Identical Independent Evaluators) is a portfolio management algorithm that uses a convolutional neural network architecture to process historical price data and make allocation decisions.

### EIIE Architecture

```mermaid
graph TD
    subgraph "EIIE Architecture"
        A["Price Tensor Input"] --> B["CNN Layers"]
        B --> C["Portfolio Vector Memory (PVM)"]
        C --> D["Portfolio Weights Output"]
    end
```

Sources: tutorial/Tutorial1_EIIE.ipynb, docs/source/tutorial/tutorial1.md

### EIIE Implementation Example

The following steps demonstrate how to implement EIIE for portfolio management:

1. Import necessary packages and set configurations:

```python
# Import packages
import torch
from trademaster.datasets.builder import build_dataset
from trademaster.environments.builder import build_environment
from trademaster.nets.builder import build_net
from trademaster.agents.builder import build_agent
from trademaster.optimizers.builder import build_optimizer
from trademaster.losses.builder import build_loss
from trademaster.trainers.builder import build_trainer
from trademaster.transition.builder import build_transition

# Load configuration
cfg = Config.fromfile("configs/portfolio_management/portfolio_management_dj30_eiie_eiie_adam_mse.py")
```

2. Build the dataset and environment:

```python
# Build dataset
dataset = build_dataset(cfg)

# Build environments
train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
valid_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="valid"))
test_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="test"))
```

3. Set up the neural network, optimizer, and loss function:

```python
# Update dimensions
action_dim = train_environment.action_dim
state_dim = train_environment.state_dim
input_dim = len(train_environment.tech_indicator_list)
time_steps = train_environment.time_steps

cfg.act.update(dict(input_dim=input_dim, time_steps=time_steps))
cfg.cri.update(dict(input_dim=input_dim, action_dim=action_dim, time_steps=time_steps))

# Build networks and optimizers
act = build_net(cfg.act)
cri = build_net(cfg.cri)
act_optimizer = build_optimizer(cfg, default_args=dict(params=act.parameters()))
cri_optimizer = build_optimizer(cfg, default_args=dict(params=cri.parameters()))

# Build loss function
criterion = build_loss(cfg)

# Build transition
transition = build_transition(cfg)
```

4. Create the agent and trainer:

```python
# Build agent
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
agent = build_agent(cfg, default_args=dict(
    action_dim=action_dim,
    state_dim=state_dim,
    time_steps=time_steps,
    act=act,
    cri=cri,
    act_optimizer=act_optimizer,
    cri_optimizer=cri_optimizer,
    criterion=criterion,
    transition=transition,
    device=device
))

# Build trainer
trainer = build_trainer(cfg, default_args=dict(
    train_environment=train_environment,
    valid_environment=valid_environment,
    test_environment=test_environment,
    agent=agent,
    device=device
))
```

5. Train and test the model:

```python
# Train and validate
trainer.train_and_valid()

# Test
trainer.test()
```

Sources: tutorial/Tutorial1_EIIE.ipynb

## SARL Tutorial

SARL (State Augmented Reinforcement Learning) enhances portfolio management by augmenting the market state with additional information, such as financial news.

### SARL Architecture

```mermaid
graph TD
    subgraph "SARL Architecture"
        A["Asset Price Data"] --> C["Original State s'"]
        B["External Information"] --> D["Encoded Information"]
        D --> E["Augmentation"]
        C --> E
        E --> F["Augmented State s"]
        F --> G["Policy Network"]
        G --> H["Portfolio Allocation"]
    end
```

Sources: tutorial/Tutorial3_SARL.ipynb, docs/source/tutorial/tutorial3.md

### SARL Implementation Example

The following steps demonstrate how to implement SARL for portfolio management:

1. Import necessary packages and set configurations:

```python
# Import packages
import torch
import ray
from ray.tune.registry import register_env
from trademaster.environments.portfolio_management.sarl_environment import PortfolioManagementSARLEnvironment
from trademaster.datasets.builder import build_dataset
from trademaster.trainers.builder import build_trainer

# Load configuration
cfg = Config.fromfile("configs/portfolio_management/portfolio_management_dj30_sarl_sarl_adam_mse.py")
```

2. Build the dataset and trainer:

```python
# Build dataset
dataset = build_dataset(cfg)

# Initialize device
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Build trainer
trainer = build_trainer(cfg, default_args=dict(dataset=dataset, device=device))
```

3. Train and test the model:

```python
# Train and validate
trainer.train_and_valid()

# Initialize ray and register environment for testing
def env_creator(env_name):
    if env_name == 'portfolio_management_sarl':
        env = PortfolioManagementSARLEnvironment
    else:
        raise NotImplementedError
    return env

ray.init(ignore_reinit_error=True)
register_env("portfolio_management_sarl", lambda config: env_creator("portfolio_management_sarl")(config))

# Test
trainer.test()
```

Sources: tutorial/Tutorial3_SARL.ipynb

## PPO Tutorial

PPO (Proximal Policy Optimization) is a popular reinforcement learning algorithm that can be effectively applied to portfolio management.

### PPO Architecture

```mermaid
graph TD
    subgraph "PPO for Portfolio Management"
        A["Market Data"] --> B["State Representation"]
        B --> C["Policy Network"]
        B --> D["Value Network"]
        C --> E["Portfolio Allocation (Actions)"]
        D --> F["Value Estimation"]
        E --> G["Market Simulation"]
        G --> H["Rewards"]
        H --> I["Policy Update with Clipped Objective"]
        F --> I
    end
```

Sources: tutorial/Tutorial4_PPO.ipynb, docs/source/tutorial/tutorial4.md

### PPO Implementation Example

The following steps demonstrate how to implement PPO for portfolio management:

1. Import necessary packages and set configurations:

```python
# Import packages
import torch
import ray
from ray.tune.registry import register_env
from trademaster.environments.portfolio_management.environment import PortfolioManagementEnvironment
from trademaster.datasets.builder import build_dataset
from trademaster.trainers.builder import build_trainer

# Load configuration
cfg = Config.fromfile("configs/portfolio_management/portfolio_management_exchange_ppo_ppo_adam_mse.py")
```

2. Build the dataset and register the environment:

```python
# Build dataset
dataset = build_dataset(cfg)

# Define environment creator function
def env_creator(env_name):
    if env_name == 'portfolio_management':
        env = PortfolioManagementEnvironment
    else:
        raise NotImplementedError
    return env

# Initialize ray and register environment
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
work_dir = os.path.join(ROOT, cfg.trainer.work_dir)
ray.init(ignore_reinit_error=True)
register_env("portfolio_management", lambda config: env_creator("portfolio_management")(config))
```

3. Build the trainer and train/test the model:

```python
# Build trainer
trainer = build_trainer(cfg, default_args=dict(dataset=dataset, device=device))

# Train and validate
trainer.train_and_valid()

# Test
trainer.test()
```

Sources: tutorial/Tutorial4_PPO.ipynb

## Portfolio Management Environment and Data

TradeMaster provides specialized environments for portfolio management simulations. These environments handle the interaction between the agent and the market.

### Environment Structure

```mermaid
classDiagram
    class PortfolioManagementEnvironment {
        +df: DataFrame
        +price_array: array
        +tech_array: array
        +reset()
        +step(action)
        +get_state()
        +calculate_reward()
    }
    
    class PortfolioManagementEIIEEnvironment {
        +get_normalized_weights()
        +step(action)
    }
    
    class PortfolioManagementSARLEnvironment {
        +augment_state()
        +step(action)
    }
    
    PortfolioManagementEnvironment <|-- PortfolioManagementEIIEEnvironment
    PortfolioManagementEnvironment <|-- PortfolioManagementSARLEnvironment
```

Sources: tutorial/Tutorial1_EIIE.ipynb, tutorial/Tutorial3_SARL.ipynb, tutorial/Tutorial4_PPO.ipynb

### Data Format

The data used for portfolio management typically contains the following information:

| Field | Description |
|-------|-------------|
| date | Trading date |
| tic | Ticker symbol of the asset |
| open | Opening price |
| high | Highest price during the period |
| low | Lowest price during the period |
| close | Closing price |
| adjcp | Adjusted closing price |
| zopen | Normalized opening price |
| zhigh | Normalized highest price |
| zlow | Normalized lowest price |
| zadjcp | Normalized adjusted closing price |
| zclose | Normalized closing price |
| zd_5, zd_10, etc. | Technical indicators (e.g., 5-day moving average) |

Sources: tutorial/Tutorial1_EIIE.ipynb

## Performance Evaluation

TradeMaster provides various metrics to evaluate portfolio management strategies:

| Metric | Description |
|--------|-------------|
| Total Return | Overall percentage gain or loss |
| Sharp Ratio | Risk-adjusted return measure |
| Volatility | Standard deviation of returns |
| Max Drawdown | Maximum observed loss from a peak |

Example output from training:

```
+--------------+-------------+------------+--------------+
| Total Return | Sharp Ratio | Volatility | Max Drawdown |
+--------------+-------------+------------+--------------+
| 180.462766%  |   1.141238  | 0.756975%  |  15.019211%  |
+--------------+-------------+------------+--------------+
```

Sources: tutorial/Tutorial1_EIIE.ipynb, tutorial/Tutorial3_SARL.ipynb, tutorial/Tutorial4_PPO.ipynb

## Configuration Examples

TradeMaster uses configuration files to define the parameters for portfolio management models. Below are examples for different algorithms:

### EIIE Configuration

```python
# EIIE configuration example
{
    'data': {
        'type': 'PortfolioManagementDataset',
        'data_path': 'data/portfolio_management/dj30',
        'train_path': 'data/portfolio_management/dj30/train.csv',
        'valid_path': 'data/portfolio_management/dj30/valid.csv',
        'test_path': 'data/portfolio_management/dj30/test.csv',
        'tech_indicator_list': ['zopen', 'zhigh', 'zlow', 'zadjcp', 'zclose', 
                               'zd_5', 'zd_10', 'zd_15', 'zd_20', 'zd_25', 'zd_30'],
        'length_day': 10,
        'initial_amount': 100000,
        'transaction_cost_pct': 0.001,
    },
    'environment': {'type': 'PortfolioManagementEIIEEnvironment'},
    'agent': {'type': 'PortfolioManagementEIIE', 'memory_capacity': 1000},
    'trainer': {'type': 'PortfolioManagementEIIETrainer', 'epochs': 2},
    'loss': {'type': 'MSELoss'},
    'optimizer': {'type': 'Adam', 'lr': 0.001},
}
```

### SARL Configuration

```python
# SARL configuration example
{
    'data': {
        'type': 'PortfolioManagementDataset',
        'data_path': 'data/portfolio_management/dj30',
        'train_path': 'data/portfolio_management/dj30/train.csv',
        'valid_path': 'data/portfolio_management/dj30/valid.csv',
        'test_path': 'data/portfolio_management/dj30/test.csv',
        'tech_indicator_list': ['high', 'low', 'open', 'close', 'adjcp', 'zopen', 
                               'zhigh', 'zlow', 'zadjcp', 'zclose', 'zd_5', 'zd_10'],
        'length_day': 5,
        'initial_amount': 10000,
        'transaction_cost_pct': 0.001,
    },
    'environment': {'type': 'PortfolioManagementSARLEnvironment'},
    'trainer': {'type': 'PortfolioManagementSARLTrainer', 'agent_name': 'ddpg', 'epochs': 2},
    'loss': {'type': 'MSELoss'},
    'optimizer': {'type': 'Adam', 'lr': 0.001},
}
```

### PPO Configuration

```python
# PPO configuration example
{
    'data': {
        'type': 'PortfolioManagementDataset',
        'data_path': 'data/portfolio_management/exchange',
        'train_path': 'data/portfolio_management/exchange/train.csv',
        'valid_path': 'data/portfolio_management/exchange/valid.csv',
        'test_path': 'data/portfolio_management/exchange/test.csv',
        'tech_indicator_list': ['zopen', 'zhigh', 'zlow', 'zadjcp', 'zclose', 
                               'zd_5', 'zd_10', 'zd_15', 'zd_20', 'zd_25', 'zd_30'],
        'length_day': 10,
        'initial_amount': 100000,
        'transaction_cost_pct': 0.001,
    },
    'environment': {'type': 'PortfolioManagementEnvironment'},
    'trainer': {'type': 'PortfolioManagementPPOTrainer', 'epochs': 2},
    'loss': {'type': 'MSELoss'},
    'optimizer': {'type': 'Adam', 'lr': 0.001},
}
```

Sources: tutorial/Tutorial1_EIIE.ipynb, tutorial/Tutorial3_SARL.ipynb, tutorial/Tutorial4_PPO.ipynb

## Summary

This tutorial has covered the implementation of various portfolio management algorithms in TradeMaster:

1. **EIIE** - Uses CNN-based architecture for portfolio allocation
2. **SARL** - Augments state representation with additional information
3. **PPO** - Uses a policy gradient approach with a clipped objective function

Each algorithm follows a similar workflow:
- Configuration setup
- Dataset building
- Environment creation
- Agent construction
- Training and testing

By following these tutorials, you can implement and evaluate different portfolio management strategies to find the most effective approach for your specific trading requirements.

Sources: tutorial/Tutorial1_EIIE.ipynb, tutorial/Tutorial3_SARL.ipynb, tutorial/Tutorial4_PPO.ipynb, docs/source/introduction.md

---

# Page: Algorithmic Trading Tutorials

# Algorithmic Trading Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)

</details>



This document provides comprehensive tutorials for implementing algorithmic trading strategies using the TradeMaster framework. Algorithmic trading in this context refers to the use of reinforcement learning (RL) techniques to make trading decisions for individual assets (as opposed to [Portfolio Management Tutorials](#7.1) which deal with multiple asset allocation or [High Frequency Trading Tutorials](#7.4) which focus on ultra-fast timescales).

For algorithmic trading, TradeMaster offers several RL-based algorithms, with DeepScalper being the primary focus of this tutorial. DeepScalper uses deep Q-networks to optimize trading decisions for intraday trading on crypto assets.

## Understanding Algorithmic Trading with TradeMaster

Algorithmic trading in TradeMaster involves training an RL agent to make discrete trading decisions (buy, sell, or hold) for a single asset at regular intervals. The objective is to maximize cumulative profit over time.

### Typical Workflow

```mermaid
flowchart TD
    subgraph "Algorithmic Trading Workflow"
        A["Load Configuration"] --> B["Build Dataset"]
        B --> C["Create Trading Environment"]
        C --> D["Initialize RL Agent"]
        D --> E["Train Agent"]
        E --> F["Evaluate Performance"]
        F --> G["Deploy Strategy"]
    end
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:33-422]()

### DeepScalper Architecture

DeepScalper is an RL-based algorithm specifically designed for intraday trading. It uses deep Q-networks to optimize trading decisions based on market data.

```mermaid
flowchart TD
    subgraph "DeepScalper Architecture"
        direction TB
        A["Market Data Input"] --> B["State Representation"]
        B --> C["Deep Q-Network"]
        C --> D["Action Selection \n(Buy/Sell/Hold)"]
        D --> E["Trade Execution"]
        E --> F["Reward Calculation"]
        F --> B
    end
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:342-407]()

## Setting Up the Environment

To implement algorithmic trading with TradeMaster, you first need to set up your environment and load the required packages.

```python
import torch
import argparse
import os.path as osp
from mmcv import Config
from trademaster.utils import replace_cfg_vals
from trademaster.nets.builder import build_net
from trademaster.environments.builder import build_environment
from trademaster.datasets.builder import build_dataset
from trademaster.agents.builder import build_agent
from trademaster.optimizers.builder import build_optimizer
from trademaster.losses.builder import build_loss
from trademaster.trainers.builder import build_trainer
from trademaster.transition.builder import build_transition
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:34-58]()

## Loading Configuration

TradeMaster uses configuration files to manage settings for different trading algorithms. For DeepScalper, the configuration file is located at `configs/algorithmic_trading/algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py`.

```python
parser = argparse.ArgumentParser(description='Download Alpaca Datasets')
parser.add_argument("--config", default=osp.join(ROOT, "configs", "algorithmic_trading", 
                   "algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py"),
                   help="download datasets config file path")
parser.add_argument("--task_name", type=str, default="train")
args, _= parser.parse_known_args()

cfg = Config.fromfile(args.config)
task_name = args.task_name
cfg = replace_cfg_vals(cfg)
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:77-86]()

### Key Configuration Parameters

The configuration file for DeepScalper includes the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `data.tech_indicator_list` | Technical indicators used for state representation |
| `data.backward_num_day` | Number of days to look back for state representation |
| `data.forward_num_day` | Number of days to look forward for reward calculation |
| `agent.gamma` | Discount factor for future rewards |
| `agent.batch_size` | Batch size for training |
| `trainer.epochs` | Number of training epochs |
| `act.explore_rate` | Exploration rate for the agent |

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:95-107]()

## Building Components for Training

### Building Dataset

The dataset contains historical price and technical indicator data for the asset being traded.

```python
dataset = build_dataset(cfg)
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:122]()

### Building Trading Environments

TradeMaster creates separate environments for training, validation, and testing.

```python
train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
valid_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="valid"))
test_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="test"))
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:139-141]()

### Building Neural Networks

For DeepScalper, we need to build a Q-Network for action selection.

```python
action_dim = train_environment.action_dim
state_dim = train_environment.state_dim

cfg.act.update(dict(action_dim=action_dim, state_dim=state_dim))
act = build_net(cfg.act)
act_optimizer = build_optimizer(cfg, default_args=dict(params=act.parameters()))
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:346-350]()

### Building Agent

The agent is responsible for interacting with the environment and making trading decisions.

```python
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
agent = build_agent(cfg, default_args=dict(
    action_dim=action_dim,
    state_dim=state_dim,
    act=act,
    cri=cri,
    act_optimizer=act_optimizer,
    cri_optimizer=cri_optimizer,
    criterion=criterion,
    transition=transition,
    device=device))
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:406-407]()

## System Architecture and Components

The following diagram shows the relationship between various components in the algorithmic trading system:

```mermaid
flowchart TD
    subgraph "TradeMaster Framework Components"
        config["Config \n(algorithmic_trading_BTC_deepscalper_deepscalper_adam_mse.py)"] --> dataset["AlgorithmicTradingDataset"]
        config --> environment["AlgorithmicTradingEnvironment"]
        config --> agent["AlgorithmicTradingDQN"]
        config --> trainer["AlgorithmicTradingTrainer"]
        
        dataset --> environment
        environment --> agent
        agent --> trainer
        
        subgraph "Agent Components"
            qnet["QNet (Neural Network)"]
            optimizer["Adam Optimizer"]
            loss["MSE Loss"]
            transition["Transition"]
            
            qnet --> agent
            optimizer --> agent
            loss --> agent
            transition --> agent
        end
    end
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:77-86](), [tutorial/Tutorial2_DeepScalper.ipynb:346-407]()

## Training Process

### Building Trainer

The trainer orchestrates the training process, including environment interactions, agent updates, and performance evaluation.

```python
trainer = build_trainer(cfg, default_args=dict(
    train_environment=train_environment,
    valid_environment=valid_environment,
    test_environment=test_environment,
    agent=agent,
    device=device))

cfg.dump(osp.join(ROOT, cfg.work_dir, osp.basename(args.config)))
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:426-432]()

### Training and Validation

The training process involves the agent interacting with the environment, learning from its experiences, and updating its policy.

```python
trainer.train_and_valid()
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:450]()

### Testing

After training, the agent's performance is evaluated on a separate test dataset.

```python
trainer.test()
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:470]()

## Data Flow in DeepScalper

The following diagram illustrates the data flow during the training process:

```mermaid
sequenceDiagram
    participant Dataset as "AlgorithmicTradingDataset"
    participant Environment as "AlgorithmicTradingEnvironment"
    participant Agent as "AlgorithmicTradingDQN"
    participant QNet as "QNet"
    participant Optimizer as "Adam Optimizer"
    
    Environment->>Dataset: Get market data
    Environment->>Environment: Create initial state
    loop Training Loop
        Agent->>Environment: Take action (buy/sell/hold)
        Environment->>Environment: Execute action
        Environment->>Environment: Calculate reward
        Environment->>Environment: Update state
        Environment->>Agent: Return new state, reward
        Agent->>Agent: Store experience in buffer
        Agent->>QNet: Forward pass with batch
        QNet->>Agent: Return Q-values
        Agent->>Agent: Calculate loss
        Agent->>Optimizer: Update network weights
    end
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:77-470]()

## Evaluating Performance

The performance of the algorithmic trading strategy is evaluated using various metrics, including:

1. Total return
2. Sharpe ratio
3. Volatility
4. Maximum drawdown

You can visualize the performance using the plotting functionality provided by TradeMaster:

```python
plot(trainer.test_environment.save_asset_memory(), alg="DeepScalper")
```

Sources: [tutorial/Tutorial2_DeepScalper.ipynb:470-472]()

## Customizing the Algorithm

You can customize the DeepScalper algorithm by modifying the configuration file or implementing your own agent. The modularity of TradeMaster makes it easy to experiment with different components:

1. **Data**: Modify the technical indicators used for state representation
2. **State representation**: Change the look-back window or feature engineering
3. **Neural network architecture**: Modify the size and structure of the Q-network
4. **Reward function**: Implement a custom reward function for your trading objective
5. **Exploration strategy**: Adjust the exploration rate or implement a different exploration strategy

## Automated Hyperparameter Tuning

TradeMaster provides support for automated hyperparameter tuning using Optuna. For more details, see [Tutorial 7: Automatic Hyperparameter Tuning](#7).

## Conclusion

This tutorial has provided a comprehensive guide to implementing algorithmic trading strategies using TradeMaster, with a focus on DeepScalper for intraday crypto trading. By following the steps outlined in this tutorial, you can train and evaluate your own algorithmic trading agents.

For more examples and advanced usage, refer to the [TradeMaster GitHub repository](https://github.com/TradeMaster-NTU/TradeMaster).

---

# Page: Order Execution Tutorials

# Order Execution Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive guide to using TradeMaster for order execution tasks. Order execution in quantitative trading involves the process of optimizing how large orders are broken down and executed to minimize market impact and transaction costs while maximizing execution performance. This tutorial covers the key components, workflow, and implementation details for training and evaluating order execution models within the TradeMaster framework, with a specific focus on the ETEO (End-to-End Trade Execution Optimization) algorithm.

For information about high-frequency trading, see [High Frequency Trading Tutorials](#7.4). For portfolio management, see [Portfolio Management Tutorials](#7.1).

Sources: [docs/source/tutorial/tutorial5.md](), [docs/source/introduction.md]()

## Order Execution in TradeMaster

Order execution is one of the four main trading tasks supported by TradeMaster alongside portfolio management, algorithmic trading, and high-frequency trading. Order execution strategies in TradeMaster focus on optimizing the execution of large trading orders to minimize market impact and maximize trading performance.

### Framework Overview

```mermaid
graph TD
    subgraph "Order Execution Framework"
        A["Data Preparation"] --> B["Environment Setup"]
        B --> C["Agent Configuration"]
        C --> D["Training Process"]
        D --> E["Evaluation & Testing"]
    end

    subgraph "Key Components"
        F["Order Execution Environments\n(ETEO, PD)"] --- B
        G["Order Execution Agents\n(ETTO based on PPO)"] --- C
        H["Order Execution Trainers"] --- D
        I["Evaluation Metrics"] --- E
    end
    
    subgraph "Config & Parameters"
        J["Environment Parameters"] --- B
        K["Agent Parameters"] --- C
        L["Training Parameters"] --- D
    end
```

Sources: [docs/source/introduction.md](), [docs/source/tutorial/tutorial5.md]()

## Key Components and Workflow

### Order Execution Environments

TradeMaster provides specialized environments for order execution tasks, primarily:

1. **ETEO Environment**: Implements the End-to-End Trade Execution Optimization environment
2. **PD Environment**: Implements the Policy Distillation environment for order execution

These environments simulate market conditions and provide the interface for agents to learn optimal order execution strategies.

```mermaid
classDiagram
    class OrderExecutionEnvironment {
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    class ETEOEnvironment {
        -lob_data
        -current_step
        -order_size
        -time_horizon
        +reset()
        +step(action)
        +_calculate_reward()
    }
    
    class PDEnvironment {
        -market_data
        -current_step
        -remaining_inventory
        +reset()
        +step(action)
        +_calculate_reward()
    }
    
    OrderExecutionEnvironment <|-- ETEOEnvironment
    OrderExecutionEnvironment <|-- PDEnvironment
```

Sources: [docs/source/tutorial/tutorial5.md]()

### ETTO Algorithm

ETTO (End-to-End Adaptive Framework for Optimal Trade Execution) is the primary algorithm implemented in TradeMaster for order execution tasks. It is based on Proximal Policy Optimization (PPO) and offers two approaches for handling time dependencies in market data:

1. **LSTM-based**: Using Long Short-Term Memory networks to capture temporal patterns
2. **FCN-based**: Using Fully-Connected Networks with stacked recent Limit Order Book (LOB) information

The ETTO framework processes level-2 limit order book information (bid/ask prices and volumes) directly, without requiring manually designed attributes.

```mermaid
graph LR
    subgraph "ETTO Framework"
        A["Market Data\n(LOB Information)"] --> B["Feature Processing"]
        B --> C1["LSTM Network"]
        B --> C2["FCN Network"]
        C1 --> D["Policy Network (PPO)"]
        C2 --> D
        D --> E["Execution Decision"]
        E --> F["Market Impact"]
        F --> G["Reward Calculation"]
        G --> D
    end
```

Sources: [docs/source/tutorial/tutorial5.md](), [docs/source/introduction.md]()

## Getting Started with Order Execution

To implement an order execution strategy using TradeMaster, follow these general steps based on the framework's standard workflow:

### 1. Environment Setup

First, ensure you have TradeMaster properly installed. Then, import the necessary packages:

```python
import warnings
warnings.filterwarnings("ignore")
import sys
from pathlib import Path
import os
import torch

ROOT = os.path.dirname(os.path.abspath("."))
sys.path.append(ROOT)

import argparse
import os.path as osp
from mmcv import Config
from trademaster.utils import replace_cfg_vals
from trademaster.nets.builder import build_net
from trademaster.environments.builder import build_environment
from trademaster.datasets.builder import build_dataset
from trademaster.agents.builder import build_agent
from trademaster.optimizers.builder import build_optimizer
from trademaster.losses.builder import build_loss
from trademaster.trainers.builder import build_trainer
from trademaster.utils import plot
from trademaster.utils import set_seed
set_seed(2023)
```

Sources: [tutorial/Tutorial4_PPO.ipynb:23-54](), [tutorial/Tutorial1_EIIE.ipynb:34-56]()

### 2. Configuration Loading

Load the configuration file specific to order execution:

```python
parser = argparse.ArgumentParser(description='Order Execution Training')
parser.add_argument("--config", default=osp.join(ROOT, "configs", "order_execution", "order_execution_eteo_ppo_adam_mse.py"),
                    help="config file path")
parser.add_argument("--task_name", type=str, default="train")
args, _ = parser.parse_known_args()

cfg = Config.fromfile(args.config)
task_name = args.task_name
cfg = replace_cfg_vals(cfg)
```

Sources: [tutorial/Tutorial4_PPO.ipynb:74-82](), [tutorial/Tutorial1_EIIE.ipynb:73-81]()

### 3. Dataset Building

Load and process the dataset for order execution:

```python
dataset = build_dataset(cfg)
```

Sources: [tutorial/Tutorial4_PPO.ipynb:102](), [tutorial/Tutorial1_EIIE.ipynb:117]()

### 4. Environment Building

Create the order execution environment based on the dataset:

```python
train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
valid_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="valid"))
test_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="test"))
```

Sources: [tutorial/Tutorial1_EIIE.ipynb:133-135](), [tutorial/Tutorial6_DDQN.ipynb:137-140]()

### 5. Network and Agent Building

Build the neural network model and agent for the ETTO algorithm:

```python
action_dim = train_environment.action_dim
state_dim = train_environment.state_dim

cfg.act.update(dict(action_dim=action_dim, state_dim=state_dim))
act = build_net(cfg.act)
act_optimizer = build_optimizer(cfg, default_args=dict(params=act.parameters()))

# Build the agent
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
agent = build_agent(cfg, default_args=dict(
    action_dim=action_dim,
    state_dim=state_dim,
    act=act,
    cri=None,
    act_optimizer=act_optimizer,
    cri_optimizer=None,
    criterion=build_loss(cfg),
    device=device
))
```

Sources: [tutorial/Tutorial1_EIIE.ipynb:340-351, 399-401](), [tutorial/Tutorial6_DDQN.ipynb:373-386, 417-418]()

### 6. Trainer Building and Execution

Create and execute the trainer for order execution:

```python
# Build trainer
trainer = build_trainer(cfg, default_args=dict(
    train_environment=train_environment,
    valid_environment=valid_environment,
    test_environment=test_environment,
    agent=agent,
    device=device
))

# Create work directory
work_dir = os.path.join(ROOT, cfg.trainer.work_dir)
if not os.path.exists(work_dir):
    os.makedirs(work_dir)
cfg.dump(osp.join(work_dir, osp.basename(args.config)))

# Train and evaluate
trainer.train_and_valid()
trainer.test()
```

Sources: [tutorial/Tutorial4_PPO.ipynb:122-139, 159, 189](), [tutorial/Tutorial1_EIIE.ipynb:425-430, 478, 508]()

## Order Execution with ETEO: Detailed Workflow

This section provides a detailed explanation of the order execution process using the ETEO algorithm.

### Data Structure and Environment

The order execution environment in TradeMaster simulates the market conditions for executing large orders. It takes into account:

1. **Limit Order Book (LOB) Data**: Including bid/ask prices and volumes
2. **Order Size**: The total size of the order to be executed
3. **Execution Horizon**: The time window for executing the order

```mermaid
flowchart TD
    subgraph "Order Execution Process"
        A["Initialize\nEnvironment"] --> B["Observe Market\nState"]
        B --> C["Agent Determines\nExecution Strategy"]
        C --> D["Execute Action\n(Order Quantity)"]
        D --> E["Environment Updates\n(Market Impact)"]
        E --> F["Calculate Reward\n(Execution Performance)"]
        F --> G["Update Agent Policy"]
        G --> H{"Execution\nComplete?"}
        H -->|"No"| B
        H -->|"Yes"| I["Evaluate Overall\nExecution Performance"]
    end
```

Sources: [docs/source/tutorial/tutorial5.md]()

### Key Parameters and Configuration

When setting up an order execution task, pay attention to these important parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `environment.type` | Type of order execution environment | `"OrderExecutionEnvironment"`, `"ETEOEnvironment"`, `"PDEnvironment"` |
| `agent.type` | Type of RL agent for order execution | `"OrderExecutionPPO"` |
| `data.tech_indicator_list` | Market features used for decision making | LOB features, price data, volume data |
| `act.type` | Network architecture | `"ActorPPO"` for PPO-based implementations |
| `trainer.type` | Type of trainer | `"OrderExecutionTrainer"` |
| `trainer.epochs` | Number of training epochs | Depends on dataset size and complexity |

Sources: [tutorial/Tutorial4_PPO.ipynb:74-82](), [tutorial/Tutorial1_EIIE.ipynb:92-101](), [tutorial/Tutorial6_DDQN.ipynb:137-140]()

### Implementation Details and Neural Network Architecture

ETEO provides two types of neural network architectures for learning the optimal order execution policy:

1. **LSTM-based Architecture**: Captures temporal dependencies in market data
   - Input: Series of LOB states
   - Process: LSTM layers extract temporal patterns
   - Output: Action values (order quantities)

2. **FCN-based Architecture**: Uses stacked LOB states as input
   - Input: Stacked recent LOB states
   - Process: Fully-connected layers extract features
   - Output: Action values (order quantities)

Both architectures are trained using the PPO algorithm, which optimizes the policy while controlling the divergence from the previous policy to ensure stable learning.

Sources: [docs/source/tutorial/tutorial5.md]()

### Evaluation Metrics

When evaluating order execution strategies, TradeMaster considers several key metrics:

| Metric | Description |
|--------|-------------|
| Implementation Shortfall | Difference between ideal execution price and actual execution price |
| Market Impact | Price movement caused by the executed orders |
| Execution Efficiency | How efficiently the order was executed over time |
| Total Cost | Overall cost of executing the entire order |
| Price Improvement | Better prices achieved compared to benchmark |

Sources: [docs/source/tutorial/tutorial5.md]()

## Example Analysis and Results

After training and evaluating an order execution model, you can visualize and analyze the results to understand the performance of your strategy:

```python
# Plot the execution performance
plot(trainer.test_environment.save_asset_memory(), alg="ETEO")
```

This will generate a visualization of your execution performance, showing metrics such as implementation shortfall, market impact, and execution profile over time.

Sources: [tutorial/Tutorial4_PPO.ipynb:198](), [tutorial/Tutorial1_EIIE.ipynb:513-514]()

## Conclusion

This tutorial has covered the essentials of implementing order execution strategies using TradeMaster, with a focus on the ETEO algorithm. By following the workflow outlined in this guide, you can set up, train, and evaluate order execution models to optimize trading performance.

For more detailed implementations and advanced use cases, please refer to the actual tutorial notebooks and the TradeMaster documentation.

Sources: [docs/source/tutorial/tutorial5.md](), [docs/source/introduction.md]()

---

# Page: High Frequency Trading Tutorials

# High Frequency Trading Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [tutorial/Tutorial1_EIIE.ipynb](tutorial/Tutorial1_EIIE.ipynb)
- [tutorial/Tutorial2_DeepScalper.ipynb](tutorial/Tutorial2_DeepScalper.ipynb)
- [tutorial/Tutorial3_SARL.ipynb](tutorial/Tutorial3_SARL.ipynb)
- [tutorial/Tutorial4_PPO.ipynb](tutorial/Tutorial4_PPO.ipynb)
- [tutorial/Tutorial6_DDQN.ipynb](tutorial/Tutorial6_DDQN.ipynb)

</details>



## Introduction and Purpose

This page provides a comprehensive guide to implementing and training high-frequency trading (HFT) strategies using TradeMaster's Double DQN (DDQN) implementation. High-frequency trading involves executing a large number of trades in very short time intervals (often seconds or milliseconds) to capitalize on small price movements. 

For information about other trading approaches within TradeMaster, please refer to [Portfolio Management Tutorials](#7.1), [Algorithmic Trading Tutorials](#7.2), or [Order Execution Tutorials](#7.3).

## Overview of High Frequency Trading in TradeMaster

### The HFT Framework Architecture

```mermaid
flowchart TD
    subgraph "Data Processing"
        A["Market Data"] --> B["Feature Engineering"]
        B --> C["Processed HFT Data"]
    end

    subgraph "HFT Environment"
        C --> D["HighFrequencyTradingEnvironment"]
        D --> E["State Representation"]
        D --> F["Action Space"]
        F --> G["Reward Calculation"]
        G --> E
    end
    
    subgraph "DDQN Agent"
        E --> H["State Input"]
        H --> I["Online Q-Network"]
        H --> J["Target Q-Network"]
        I --> K["Action Selection"]
        J --> L["Q-Value Estimation"]
        K --> M["Memory Buffer"]
        M --> I
    end
    
    subgraph "Training & Evaluation"
        K --> N["Trading Execution"]
        N --> O["Performance Metrics"]
        O --> P["Model Update"]
        P --> I
    end
```

Sources: [tutorial/Tutorial6_DDQN.ipynb:1-227]()

### Key HFT Components and Their Relationships

```mermaid
classDiagram
    class HighFrequencyTradingDataset {
        +data_path
        +tech_indicator_list
        +backward_num_timestamp
        +max_holding_number
        +num_action
        +max_punish
        +episode_length
    }
    
    class HighFrequencyTradingEnvironment {
        +reset()
        +step(action)
        +get_state()
        +calculate_reward()
        +seed(seed)
        +render()
    }
    
    class HighFrequencyTradingTrainingEnvironment {
        +reset()
        +step(action)
    }
    
    class HighFrequencyTradingDDQN {
        +auxiliary_coffient
        +reward_scale
        +gamma
        +batch_size
        +soft_update_tau
        +forward()
        +select_action()
        +update()
    }
    
    class HFTQNet {
        +state_dim
        +action_dim
        +dims
        +explore_rate
        +forward()
    }
    
    class HFTLoss {
        +ada
        +forward()
    }
    
    HighFrequencyTradingDataset --> HighFrequencyTradingEnvironment: Provides data
    HighFrequencyTradingEnvironment --> HighFrequencyTradingDDQN: Provides states, rewards
    HighFrequencyTradingDDQN --> HFTQNet: Uses for action selection
    HighFrequencyTradingDDQN --> HFTLoss: Uses for learning
    HighFrequencyTradingEnvironment <|-- HighFrequencyTradingTrainingEnvironment: Inherits
```

Sources: [tutorial/Tutorial6_DDQN.ipynb:34-58](), [tutorial/Tutorial6_DDQN.ipynb:119-141](), [tutorial/Tutorial6_DDQN.ipynb:372-386](), [tutorial/Tutorial6_DDQN.ipynb:416-418]()

## Implementation Details

### Data Structure and Features

The high-frequency trading dataset includes detailed market information with various technical indicators to represent the market state:

| Category | Features |
|----------|----------|
| Order Book Data | bid/ask prices and volumes at multiple levels |
| Price Indicators | mid prices, spreads, trade differences |
| Technical Indicators | moving averages (MA), volatility, momentum indicators |
| Derived Features | imbalance volumes, relative strength values (RSV) |
| Sizing Features | normalized bid/ask sizes |

The dataset structure processes raw market data into a comprehensive feature set as shown in the sample below:

```
bid1_price, bid1_size, ask1_price, ask1_size, imblance_volume_oe, sell_spread_oe,
buy_spread_oe, kmid2, bid1_size_n, ksft2, ma_10, ksft, kmid, ask1_size_n,
trade_diff, qtlu_10, qtld_10, cntd_10, beta_10, roc_10, ...
```

Sources: [tutorial/Tutorial6_DDQN.ipynb:147-189](), [tutorial/Tutorial6_DDQN.ipynb:92-104]()

### Environment Configuration and Setup

The HFT environment simulates a cryptocurrency market with the following key parameters:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `backward_num_timestamp` | Historical data points for state | 1 |
| `max_holding_number` | Maximum position size | 0.01 |
| `num_action` | Number of possible actions | 11 |
| `max_punish` | Penalty for invalid actions | 1000000000000.0 |
| `episode_length` | Steps per training episode | 14400 |
| `transcation_cost` | Cost per trade | 0 |

The environment processes states, executes actions, and calculates rewards based on trading performance.

Sources: [tutorial/Tutorial6_DDQN.ipynb:92-104](), [tutorial/Tutorial6_DDQN.ipynb:137-141]()

### DDQN Agent Architecture

```mermaid
flowchart LR
    subgraph "DDQN Agent Architecture"
        A["Environment State"] --> B["DDQN Agent"]
        B --> C["Online Q-Network"]
        B --> D["Target Q-Network"]
        C --> E["Action Selection"]
        E --> F["Environment Interaction"]
        F --> G["Reward"]
        G --> H["Experience Buffer"]
        H --> I["Batch Sampling"]
        I --> J["Network Update"]
        J --> C
        J -- "Soft Update" --> D
    end
```

The DDQN (Double Deep Q-Network) agent includes:

1. **State Processing**: Transforms market data into a format suitable for the neural network
2. **Dual Q-Networks**: An online network for action selection and a target network for stable learning
3. **Experience Replay**: Stores and reuses past experiences for more stable learning
4. **Exploration Strategy**: Balances exploration and exploitation with an explore rate parameter

Sources: [tutorial/Tutorial6_DDQN.ipynb:372-386](), [tutorial/Tutorial6_DDQN.ipynb:416-418]()

## Tutorial Walkthrough

### Step 1: Configuration and Setup

To start implementing an HFT strategy with DDQN, first set up the necessary imports and configuration:

```python
# Import essential packages
import torch
import argparse
import os.path as osp
from mmcv import Config
from trademaster.utils import replace_cfg_vals
from trademaster.nets.builder import build_net
from trademaster.environments.builder import build_environment
from trademaster.datasets.builder import build_dataset
from trademaster.agents.builder import build_agent
from trademaster.optimizers.builder import build_optimizer
from trademaster.losses.builder import build_loss
from trademaster.trainers.builder import build_trainer
from trademaster.utils import set_seed

# Load configuration
parser = argparse.ArgumentParser()
parser.add_argument("--config", default="configs/high_frequency_trading/high_frequency_trading_BTC_dqn_dqn_adam_mse.py")
parser.add_argument("--task_name", type=str, default="train")
args, _ = parser.parse_known_args()
cfg = Config.fromfile(args.config)
cfg = replace_cfg_vals(cfg)
```

The configuration file defines parameters for dataset, environment, agent, and training settings.

Sources: [tutorial/Tutorial6_DDQN.ipynb:34-84]()

### Step 2: Building Environment Components

Next, build the dataset and environments for training, validation, and testing:

```python
# Build dataset
dataset = build_dataset(cfg)

# Build environments
valid_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="valid"))
test_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="test"))
cfg.environment = cfg.train_environment
train_environment = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
```

Sources: [tutorial/Tutorial6_DDQN.ipynb:119-141]()

### Step 3: Creating the Neural Network Architecture

The Q-network for action value approximation needs to be created with the appropriate dimensions:

```python
# Get dimensions from environment
action_dim = train_environment.action_dim
state_dim = train_environment.state_dim

# Build neural network
cfg.act.update(dict(action_dim=action_dim, state_dim=state_dim))
act = build_net(cfg.act)
act_optimizer = build_optimizer(cfg, default_args=dict(params=act.parameters()))
```

Sources: [tutorial/Tutorial6_DDQN.ipynb:372-386]()

### Step 4: Constructing the DDQN Agent

Create the DDQN agent with the appropriate network and training components:

```python
# Build loss function
criterion = build_loss(cfg)

# Create device (CPU/GPU)
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Build agent
agent = build_agent(cfg, default_args=dict(
    action_dim=action_dim,
    state_dim=state_dim,
    act=act,
    cri=cri,
    act_optimizer=act_optimizer,
    cri_optimizer=cri_optimizer,
    criterion=criterion,
    device=device
))
```

Sources: [tutorial/Tutorial6_DDQN.ipynb:401-418]()

### Step 5: Training Process

The training process involves:

```python
# Build trainer
trainer = build_trainer(cfg, default_args=dict(
    train_environment=train_environment,
    valid_environment=valid_environment,
    test_environment=test_environment,
    agent=agent,
    device=device
))

# Train agent
trainer.train_and_valid()
```

The trainer handles the interaction between the agent and environment, updating the agent's policy based on experiences.

Sources: [tutorial/Tutorial6_DDQN.ipynb:442-455](), [tutorial/Tutorial6_DDQN.ipynb:460-502]()

### Step 6: Evaluation and Analysis

After training, evaluate the agent on the test dataset:

```python
# Test agent
trainer.test()

# Plot results
plot(trainer.test_environment.save_asset_memory(), alg="DDQN")
```

Results are evaluated based on profit margin, Sharpe ratio, volatility, and maximum drawdown.

Sources: [tutorial/Tutorial6_DDQN.ipynb:504-521]()

## Performance Evaluation and Metrics

The DDQN agent's performance is evaluated using several key financial metrics:

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| Profit Margin | Final portfolio value compared to initial investment | Higher is better; >0% indicates profitable strategy |
| Sharpe Ratio | Risk-adjusted return (return divided by volatility) | Higher is better; >1.0 generally considered good |
| Volatility | Standard deviation of returns | Lower is better for more stable strategies |
| Maximum Drawdown | Largest peak-to-trough decline | Lower is better; measures downside risk |

Example output from training:
```
+---------------+--------------+------------+--------------+
| Profit Margin | Sharp Ratio  | Volatility | Max Drawdown |
+---------------+--------------+------------+--------------+
|  -19.710863%  | -2792.392715 | 0.003066%  |  19.713213%  |
+---------------+--------------+------------+--------------+
```

During initial training, the agent may show negative profits but should improve over time with additional epochs.

Sources: [tutorial/Tutorial6_DDQN.ipynb:460-502](), [docs/source/tutorial/tutorial6.md:1-14]()

## HFT Trading Strategy Configuration

The DDQN implementation for high-frequency trading allows customization through the following key hyperparameters:

| Parameter Category | Key Parameters | Description |
|--------------------|----------------|-------------|
| Agent Configuration | `gamma` | Discount factor for future rewards (default: 0.99) |
| | `batch_size` | Size of mini-batch for training (default: 64) |
| | `auxiliary_coffient` | Weight for auxiliary learning objective (default: 512) |
| | `soft_update_tau` | Target network update rate (default: 0) |
| Network Architecture | `dims` | Hidden layer dimensions (default: 16) |
| | `explore_rate` | Exploration rate for ε-greedy policy (default: 0.01) |
| Training Settings | `epochs` | Number of training epochs (default: 10) |
| | `buffer_size` | Replay buffer capacity (default: 100,000) |
| | `horizon_len` | Episodes horizon length (default: 512) |

These parameters can be adjusted in the configuration file to optimize the trading performance for specific market conditions.

Sources: [tutorial/Tutorial6_DDQN.ipynb:92-104]()

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| High volatility in returns | Exploration rate too high | Reduce `explore_rate` parameter |
| Agent not learning | Learning rate issues | Adjust the optimizer's learning rate |
| Consistent negative returns | Insufficient training | Increase number of training epochs |
| Memory issues | Buffer size too large | Reduce `buffer_size` parameter |
| Poor generalization | Overfitting to training data | Add regularization or increase diversity in training data |

Sources: [tutorial/Tutorial6_DDQN.ipynb:460-502]()

## Conclusion

High-frequency trading with DDQN in TradeMaster offers a powerful framework for developing and testing automated trading strategies. The use of reinforcement learning allows the agent to adapt to market conditions and learn effective trading policies. By understanding the components and configuration options outlined in this tutorial, researchers and practitioners can leverage this framework to develop sophisticated high-frequency trading strategies.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)

</details>



## Purpose and Scope

This page provides a comprehensive reference guide to the TradeMaster API architecture, detailing the interfaces and components available for programmatic interaction with the platform. This documentation covers the core APIs for environments, trainers, market dynamics modeling, and data processing that power TradeMaster's quantitative trading capabilities.

For information about how to use these APIs in practice, see the [Tutorials and Examples](#7) section. For information about the training workflow, see [Training and Evaluation Workflow](#6).

## API Architecture Overview

The TradeMaster API is organized into four primary component categories, each serving a distinct role in the reinforcement learning-based trading pipeline:

```mermaid
graph TB
    subgraph "TradeMaster API Architecture"
        A["DataProcessor APIs"] --> B["Environment APIs"]
        B --> C["Trainer APIs"]
        D["Market Dynamics APIs"] --> B
        D --> E["Evaluation Utilities"]
        C --> E
    end
    
    subgraph "Key Interfaces"
        F["DatasetBuilder"]
        G["EnvironmentBuilder"]
        H["AgentBuilder"]
        I["TrainerBuilder"]
        J["DynamicLabeler"]
        K["Worker"]
    end
    
    A --- F
    B --- G
    C --- H
    C --- I
    D --- J
    D --- K
```

Sources: 
- docs/source/introduction.md
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md

## Environment APIs

The Environment APIs provide interfaces for different trading simulation environments, each tailored to specific quantitative trading tasks. These environments implement reinforcement learning interfaces for state representation, action processing, reward calculation, and transition dynamics.

### Base Environment Interface

All trading environments inherit from a common base environment class that implements core functionality:

```mermaid
classDiagram
    class "BaseEnvironment" {
        +reset(): State
        +step(Action): State, Reward, Done, Info
        +close()
        +render()
        +get_observation_space(): Space
        +get_action_space(): Space
    }
    
    "BaseEnvironment" <|-- "PortfolioManagementEnv"
    "BaseEnvironment" <|-- "AlgorithmicTradingEnv"
    "BaseEnvironment" <|-- "OrderExecutionEnv"
    "BaseEnvironment" <|-- "HighFrequencyTradingEnv"
    
    "PortfolioManagementEnv" <|-- "EIIEEnv"
    "PortfolioManagementEnv" <|-- "SARLEnv"
    "PortfolioManagementEnv" <|-- "DeepTraderEnv"
    "PortfolioManagementEnv" <|-- "InvestorImitatorEnv"
    
    "AlgorithmicTradingEnv" <|-- "DeepScalperEnv"
    "AlgorithmicTradingEnv" <|-- "DQNEnv"
    
    "OrderExecutionEnv" <|-- "ETEOEnv"
    "OrderExecutionEnv" <|-- "PDEnv"
    
    "HighFrequencyTradingEnv" <|-- "DDQNEnv"
```

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md 
- docs/source/tutorial/tutorial3.md
- docs/source/tutorial/tutorial4.md
- docs/source/tutorial/tutorial5.md
- docs/source/tutorial/tutorial6.md

### Portfolio Management Environment

Portfolio management environments simulate the allocation of capital across multiple assets. Key APIs include:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `reset()` | Resets the environment to initial state | None | Initial state observation |
| `step(action)` | Executes portfolio reallocation | `action`: Portfolio weights | Tuple of (next_state, reward, done, info) |
| `get_observation_space()` | Returns the observation space | None | Space object defining state dimensions |
| `get_action_space()` | Returns the action space | None | Space object defining action dimensions |

The portfolio management environments include specialized implementations for algorithms like EIIE, SARL, DeepTrader, and InvestorImitator.

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial3.md
- docs/source/tutorial/tutorial4.md

### Algorithmic Trading Environment

Algorithmic trading environments focus on trading a single asset with discrete actions. Key APIs include:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `reset()` | Resets the environment to initial state | None | Initial state observation |
| `step(action)` | Executes trading action (buy/sell/hold) | `action`: Trading decision | Tuple of (next_state, reward, done, info) |
| `get_observation_space()` | Returns the observation space | None | Space object defining state dimensions |
| `get_action_space()` | Returns the action space | None | Space object defining action dimensions |

Key implementations include DeepScalper and DQN-based environments.

Sources:
- docs/source/tutorial/tutorial2.md

### Order Execution Environment

Order execution environments focus on optimizing the execution of large orders to minimize market impact. Key APIs include:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `reset()` | Resets the environment to initial state | None | Initial state observation |
| `step(action)` | Executes an order slice | `action`: Order size to execute | Tuple of (next_state, reward, done, info) |
| `get_observation_space()` | Returns the observation space | None | Space object defining state dimensions |
| `get_action_space()` | Returns the action space | None | Space object defining action dimensions |

Implementations include ETEO and PD environments.

Sources:
- docs/source/tutorial/tutorial5.md

### High Frequency Trading Environment

High frequency trading environments simulate ultra-fast trading with considerations for order execution at microsecond timescales. Key APIs include:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `reset()` | Resets the environment to initial state | None | Initial state observation |
| `step(action)` | Executes a high-frequency trading action | `action`: Trading decision | Tuple of (next_state, reward, done, info) |
| `get_observation_space()` | Returns the observation space | None | Space object defining state dimensions |
| `get_action_space()` | Returns the action space | None | Space object defining action dimensions |

The main implementation is the DDQN environment.

Sources:
- docs/source/tutorial/tutorial6.md

## Trainer APIs

Trainer APIs orchestrate the training and evaluation of trading agents, managing the interaction between the agent and environment.

### Base Trainer Interface

```mermaid
classDiagram
    class "BaseTrainer" {
        +train(): TrainingResults
        +test(): TestResults
        +save_model(path)
        +load_model(path)
        +evaluate(): Metrics
    }
    
    "BaseTrainer" <|-- "PortfolioManagementTrainer"
    "BaseTrainer" <|-- "AlgorithmicTradingTrainer"
    "BaseTrainer" <|-- "OrderExecutionTrainer"
    "BaseTrainer" <|-- "HighFrequencyTradingTrainer"
    
    "PortfolioManagementTrainer" <|-- "EIIETrainer"
    "PortfolioManagementTrainer" <|-- "SARLTrainer"
    "PortfolioManagementTrainer" <|-- "DeepTraderTrainer"
    "PortfolioManagementTrainer" <|-- "InvestorImitatorTrainer"
    "PortfolioManagementTrainer" <|-- "PPOTrainer"
    
    "AlgorithmicTradingTrainer" <|-- "DeepScalperTrainer"
    "AlgorithmicTradingTrainer" <|-- "DQNTrainer"
    
    "OrderExecutionTrainer" <|-- "ETEOTrainer"
    "OrderExecutionTrainer" <|-- "PDTrainer"
    
    "HighFrequencyTradingTrainer" <|-- "DDQNTrainer"
```

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md
- docs/source/tutorial/tutorial3.md
- docs/source/tutorial/tutorial4.md
- docs/source/tutorial/tutorial5.md
- docs/source/tutorial/tutorial6.md
- docs/source/tutorial/tutorial7.md

### Training Process APIs

The training process in TradeMaster follows a builder pattern, where different components are constructed based on configuration. Key APIs include:

| Builder | Description | Key Methods |
|---------|-------------|------------|
| `DatasetBuilder` | Constructs dataset objects | `build_dataset(config)` |
| `EnvironmentBuilder` | Constructs environment objects | `build_env(config, mode)` |
| `AgentBuilder` | Constructs agent objects | `build_agent(config, env)` |
| `TrainerBuilder` | Constructs trainer objects | `build_trainer(config, env, agent)` |
| `NetworkBuilder` | Constructs neural network models | `build_network(config)` |
| `OptimizerBuilder` | Constructs optimizer objects | `build_optimizer(config, parameters)` |
| `LossBuilder` | Constructs loss function objects | `build_loss(config)` |

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md
- docs/source/tutorial/tutorial7.md

### Auto-Tuning APIs

TradeMaster provides APIs for automatic hyperparameter tuning using Optuna:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `objective(trial)` | Objective function for optimization | `trial`: Optuna trial object | Performance metric |
| `tune_hyperparameters(config)` | Run hyperparameter tuning | `config`: Configuration with parameter ranges | Best parameters |

Sources:
- docs/source/tutorial/tutorial7.md

## Market Dynamics APIs

Market Dynamics APIs provide interfaces for analyzing and labeling market data based on different dynamics patterns.

```mermaid
graph TD
    subgraph "Market Dynamics API Components"
        A["Worker"] --> B["Dynamic_labeler"]
        A --> C["Market_dynamics_label_generator"]
        B --> D["Slope_based_labeling"]
        B --> E["Quantile_based_labeling"]
        B --> F["DTW_based_labeling"]
        
        G["Evaluation_utils"] --> H["Performance_metrics"]
        G --> I["Visualization_tools"]
        I --> J["Radar_plots"]
        I --> K["Dynamics_visualizations"]
    end
```

Sources:
- docs/source/introduction.md

### Worker and Dynamic Labeler APIs

The Worker and Dynamic Labeler classes are central to market dynamics modeling:

| Class | Description | Key Methods |
|-------|-------------|------------|
| `Worker` | Processes time-series market data to extract parameters | `process_data(data)`, `extract_parameters(data)` |
| `Dynamic_labeler` | Labels market states based on different algorithms | `label_data(data, method)` |
| `Slope_based_labeling` | Labels based on price slope | `label(data, window_size)` |
| `Quantile_based_labeling` | Labels based on return quantiles | `label(data, quantiles)` |
| `DTW_based_labeling` | Labels using Dynamic Time Warping | `label(data, templates)` |

Sources:
- docs/source/introduction.md

## Data Processing APIs

The Data Processing APIs provide interfaces for collecting, preprocessing, and engineering features from financial data.

```mermaid
graph TD
    subgraph "Data Processing API Components"
        A["DataCollection"] --> B["YahooFinanceAPI"]
        A --> C["BinanceAPI"]
        A --> D["KaggleAPI"]
        
        E["DataPreprocessing"] --> F["FeatureEngineering"]
        E --> G["MissingValueImputation"]
        
        F --> H["TechnicalIndicatorProcessor"]
        G --> I["CSDIImputer"]
    end
```

Sources:
- docs/source/introduction.md

### Data Collection APIs

| API | Description | Key Methods |
|-----|-------------|------------|
| `YahooFinanceAPI` | Collects data from Yahoo Finance | `download_data(ticker, start_date, end_date)` |
| `BinanceAPI` | Collects cryptocurrency data from Binance | `download_data(symbol, interval, start_time, end_time)` |
| `KaggleAPI` | Interfaces with Kaggle datasets | `download_dataset(dataset_name)` |

Sources:
- docs/source/introduction.md

### Feature Engineering APIs

| API | Description | Key Methods |
|-----|-------------|------------|
| `TechnicalIndicatorProcessor` | Computes technical indicators | `add_indicators(data, indicators)` |
| `CSDIImputer` | Imputes missing values using CSDI technique | `impute(data)` |

Sources:
- docs/source/introduction.md

## Utility APIs

### Configuration System

The configuration system in TradeMaster uses a hierarchical structure to define parameters for experiments:

| Component | Description | Key Fields |
|-----------|-------------|------------|
| `ConfigManager` | Manages configuration loading and validation | `load_config(path)`, `validate_config(config)` |
| `EnvConfig` | Environment configuration | `task`, `dataset`, `environment parameters` |
| `AgentConfig` | Agent configuration | `algorithm`, `network`, `learning parameters` |
| `TrainerConfig` | Trainer configuration | `episodes`, `batch_size`, `validation_frequency` |

Sources:
- docs/source/tutorial/tutorial1.md
- docs/source/tutorial/tutorial2.md
- docs/source/tutorial/tutorial7.md

### Evaluation Metrics APIs

TradeMaster provides APIs for calculating and visualizing trading performance metrics:

| API | Description | Key Methods |
|-----|-------------|------------|
| `PerformanceMetrics` | Calculates trading performance metrics | `calculate_returns(portfolio_values)`, `calculate_sharpe(returns)`, `calculate_max_drawdown(portfolio_values)` |
| `VisualizationTools` | Visualizes performance and market dynamics | `plot_portfolio_value(portfolio_values)`, `plot_returns(returns)`, `plot_radar(metrics)` |

Sources:
- docs/source/introduction.md

## Integration with External Libraries

TradeMaster integrates with several external libraries for reinforcement learning algorithms:

| Integration | Description | Algorithms |
|-------------|-------------|------------|
| `RayIntegration` | Integration with Ray RLlib | PPO, A2C, Rainbow, SAC, DDPG, DQN, PG, TD3 |
| `PyTorchIntegration` | Custom PyTorch implementations | EIIE, SARL, DeepTrader, InvestorImitator, DeepScalper, OPD, ETTO |
| `OptunaIntegration` | Integration with Optuna for hyperparameter tuning | All algorithms |

Sources:
- docs/source/introduction.md
- docs/source/tutorial/tutorial7.md

---

# Page: Environment APIs

# Environment APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/backend_service_test.py](deploy/backend_service_test.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [tools/algorithmic_trading/auto_train.py](tools/algorithmic_trading/auto_train.py)
- [tools/missing_value_imputation/run.py](tools/missing_value_imputation/run.py)
- [tools/portfolio_management/train_investor_imitator.py](tools/portfolio_management/train_investor_imitator.py)
- [trademaster/environments/algorithmic_trading/environment.py](trademaster/environments/algorithmic_trading/environment.py)
- [trademaster/environments/high_frequency_trading/environment.py](trademaster/environments/high_frequency_trading/environment.py)
- [trademaster/environments/order_execution/eteo_environment.py](trademaster/environments/order_execution/eteo_environment.py)
- [trademaster/environments/portfolio_management/deeptrader_environment.py](trademaster/environments/portfolio_management/deeptrader_environment.py)
- [trademaster/environments/portfolio_management/eiie_environment.py](trademaster/environments/portfolio_management/eiie_environment.py)
- [trademaster/environments/portfolio_management/environment.py](trademaster/environments/portfolio_management/environment.py)
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py](trademaster/environments/portfolio_management/inverstor_imitator_environment.py)
- [trademaster/environments/portfolio_management/sarl_environment.py](trademaster/environments/portfolio_management/sarl_environment.py)

</details>



This document provides a comprehensive overview of the environment APIs in TradeMaster, which serve as the foundation for simulating various trading scenarios. Environments in TradeMaster follow the OpenAI Gym interface and are designed to simulate different trading tasks including algorithmic trading, portfolio management, order execution, and high-frequency trading.

For information about trainer implementations that utilize these environments, see [Trainer Implementations](#4).

## Environment Architecture

TradeMaster implements a modular environment system based on the OpenAI Gym interface with trading-specific extensions. 

```mermaid
classDiagram
    class "Environments" {
        +reset()
        +step()
        +action_space
        +observation_space
        +state_dim
        +action_dim
    }
    
    class "AlgorithmicTradingEnvironment" {
        +reset()
        +step()
        +save_portfolio_return_memory()
        +save_asset_memory()
        +analysis_result()
    }
    
    class "PortfolioManagementEnvironment" {
        +reset()
        +step()
        +normalization()
        +softmax()
        +save_portfolio_return_memory()
        +save_asset_memory()
    }
    
    class "OrderExecutionETEOEnvironment" {
        +reset()
        +step()
    }
    
    class "HighFrequencyTradingEnvironment" {
        +reset()
        +step()
        +sell_value()
        +buy_value()
        +calculate_value()
    }
    
    "Environments" <|-- "AlgorithmicTradingEnvironment"
    "Environments" <|-- "PortfolioManagementEnvironment"
    "Environments" <|-- "OrderExecutionETEOEnvironment"
    "Environments" <|-- "HighFrequencyTradingEnvironment"
    
    "PortfolioManagementEnvironment" <|-- "PortfolioManagementEIIEEnvironment"
    "PortfolioManagementEnvironment" <|-- "PortfolioManagementSARLEnvironment"
    "PortfolioManagementEnvironment" <|-- "PortfolioManagementDeepTraderEnvironment"
    "PortfolioManagementEnvironment" <|-- "PortfolioManagementInvestorImitatorEnvironment"
```

Sources: 
- [trademaster/environments/algorithmic_trading/environment.py]()
- [trademaster/environments/portfolio_management/environment.py]()
- [trademaster/environments/order_execution/eteo_environment.py]()
- [trademaster/environments/high_frequency_trading/environment.py]()

## Environment Registration and Initialization

TradeMaster uses a builder pattern for environment creation. All environments are registered with the `ENVIRONMENTS` registry using the `@ENVIRONMENTS.register_module()` decorator. This enables dynamic instantiation of environments based on configuration.

```mermaid
flowchart LR
    subgraph "Configuration Flow"
        Config[/"Config File"/] --> Builder["ENVIRONMENTS.build()"]
        Builder --> Environment["Environment Instance"]
    end
    
    subgraph "Environment Registration"
        EnvClass["@ENVIRONMENTS.register_module()"] --> Registry["ENVIRONMENTS Registry"]
        Registry --> Builder
    end
```

Sources:
- [trademaster/environments/algorithmic_trading/environment.py:19-20]()
- [trademaster/environments/portfolio_management/eiie_environment.py:19-20]()
- [trademaster/environments/order_execution/eteo_environment.py:17-18]()
- [trademaster/environments/high_frequency_trading/environment.py:21-22]()

## Common Environment Interface

All environments in TradeMaster inherit from the base `Environments` class and implement the following key methods:

### Core Methods

| Method | Description |
|--------|-------------|
| `__init__(**kwargs)` | Initializes the environment with configuration parameters |
| `reset()` | Resets the environment to an initial state and returns the initial observation |
| `step(action)` | Takes an action, updates the state, and returns (observation, reward, done, info) |
| `analysis_result()` | Calculates and returns trading performance metrics |
| `save_portfolio_return_memory()` | Saves the portfolio returns for each timestamp |
| `save_asset_memory()` | Saves the asset values for each timestamp |
| `evaluate(df)` | Evaluates trading performance based on metrics like returns, Sharpe ratio, volatility, etc. |

### Common Properties

| Property | Description |
|----------|-------------|
| `action_space` | Defines the valid action space (gym.spaces object) |
| `observation_space` | Defines the observation space (gym.spaces object) |
| `state_dim` | Dimension of the state space |
| `action_dim` | Dimension of the action space |

Sources:
- [trademaster/environments/algorithmic_trading/environment.py:20-87]()
- [trademaster/environments/portfolio_management/environment.py:24-75]()
- [trademaster/environments/order_execution/eteo_environment.py:18-87]()
- [trademaster/environments/high_frequency_trading/environment.py:22-84]()

## Environment Types

TradeMaster provides specialized environments for different trading tasks, each with its own state representation, action space, and dynamics.

### Algorithmic Trading Environment

This environment simulates trading scenarios where an agent buys and sells a single asset (e.g., Bitcoin) to maximize returns over time.

Key features:
- **Action Space**: Discrete action space with `2 * max_volume + 1` actions representing buy, sell, or hold decisions
- **Observation Space**: A vector combining technical indicators and current portfolio state
- **Reward**: Based on price changes and position value

```python
# Example usage
env = build_environment(cfg, default_args=dict(dataset=dataset, task="train"))
observation = env.reset()
done = False
while not done:
    action = agent.select_action(observation)
    observation, reward, done, info = env.step(action)
```

Sources:
- [trademaster/environments/algorithmic_trading/environment.py]()

### Portfolio Management Environments

These environments simulate portfolio allocation across multiple assets, with several specialized variants:

#### Base Portfolio Management Environment

- **Action Space**: Continuous space representing portfolio weights
- **Observation Space**: Technical indicators for each asset
- **Key Features**: Handles transaction costs, portfolio rebalancing, cash management

#### EIIE Environment (Ensemble of Identical Independent Evaluators)

- **Observation Space**: 3D tensor with shape (indicators, assets, time_steps)
- **Action Space**: Continuous vector representing portfolio weights
- **Key Feature**: Uses a time-series representation of technical indicators

#### SARL Environment (State Augmented Reinforcement Learning)

- **Observation Space**: Market features plus learned asset signals
- **Key Feature**: Incorporates a pre-trained neural network to augment state representation

#### DeepTrader Environment

- **Observation Space**: Similar to EIIE with a tensor of technical indicators
- **Key Feature**: Optimized for deep learning architectures

#### InvestorImitator Environment

- **Action Space**: Discrete actions selecting investment decision models
- **Key Feature**: Uses pre-trained models to generate portfolio weights

Sources:
- [trademaster/environments/portfolio_management/environment.py]()
- [trademaster/environments/portfolio_management/eiie_environment.py]()
- [trademaster/environments/portfolio_management/sarl_environment.py]()
- [trademaster/environments/portfolio_management/deeptrader_environment.py]()
- [trademaster/environments/portfolio_management/inverstor_imitator_environment.py]()

### Order Execution Environment (ETEO)

This environment focuses on executing large orders optimally over time to minimize market impact.

Key features:
- **Action Space**: Box space with dimensions (2,) representing volume and price
- **Observation Space**: Market microstructure features plus order information
- **Mechanics**: Simulates limit order book dynamics, order matching, and price impact

Sources:
- [trademaster/environments/order_execution/eteo_environment.py]()

### High Frequency Trading Environment

This environment simulates high-frequency trading with order book dynamics.

Key features:
- **Action Space**: Discrete actions representing position sizes
- **Observation Space**: Order book features and technical indicators
- **Mechanics**: Simulates buy/sell executions based on order book levels

Sources:
- [trademaster/environments/high_frequency_trading/environment.py]()

## Core Environment Components

### State and Action Space Definition

TradeMaster environments use Gym spaces to define their action and observation spaces. Here are common patterns:

```mermaid
flowchart TD
    subgraph "Action Spaces"
        DA["Discrete Actions"] --> |"Algorithmic Trading"| DiscAS["spaces.Discrete(n)"]
        DA --> |"High Frequency Trading"| DiscAS
        CA["Continuous Actions"] --> |"Portfolio Management"| BoxAS["spaces.Box(low, high, shape)"]
        CA --> |"Order Execution"| BoxAS
    end
    
    subgraph "Observation Spaces"
        TI["Technical Indicators"] --> BoxOS["spaces.Box(low, high, shape)"]
        MarketF["Market Features"] --> BoxOS
        PortF["Portfolio Features"] --> BoxOS
    end
```

Sources:
- [trademaster/environments/algorithmic_trading/environment.py:56-62]()
- [trademaster/environments/portfolio_management/eiie_environment.py:59-67]()
- [trademaster/environments/order_execution/eteo_environment.py:54-59]()
- [trademaster/environments/high_frequency_trading/environment.py:58-63]()

### Reward Design

TradeMaster environments have task-specific reward designs:

| Environment | Reward Design |
|-------------|---------------|
| Algorithmic Trading | Position value change + future price weighted component |
| Portfolio Management | Portfolio value change (after transaction costs) |
| Order Execution | Success rate compared to TWAP (Time-Weighted Average Price) |
| High Frequency Trading | Position value change and trade execution quality |

Sources:
- [trademaster/environments/algorithmic_trading/environment.py:233-238]()
- [trademaster/environments/portfolio_management/eiie_environment.py:183-184]()
- [trademaster/environments/order_execution/eteo_environment.py:379-382]()
- [trademaster/environments/high_frequency_trading/environment.py:235-236]()

### Evaluation Metrics

All environments provide consistent evaluation metrics:

```python
# Common metrics calculated in evaualte() methods
tr  # Total return
sharpe_ratio  # Sharpe ratio
vol  # Volatility
mdd  # Maximum drawdown
cr  # Calmar ratio
sor  # Sortino ratio
```

Sources:
- [trademaster/environments/algorithmic_trading/environment.py:316-335]()
- [trademaster/environments/portfolio_management/eiie_environment.py:248-267]()
- [trademaster/environments/high_frequency_trading/environment.py:388-407]()

## Environment Workflow

The typical workflow for using TradeMaster environments follows this pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant Dataset
    
    Agent->>Environment: build_environment(cfg)
    Environment->>Dataset: Load data
    Environment->>Environment: Initialize state
    
    Agent->>Environment: reset()
    Environment-->>Agent: initial_observation
    
    loop Until terminal state
        Agent->>Agent: select_action(observation)
        Agent->>Environment: step(action)
        Environment->>Environment: Update state
        Environment->>Environment: Calculate reward
        Environment-->>Agent: observation, reward, done, info
    end
    
    Agent->>Environment: analysis_result()
    Environment-->>Agent: trading_metrics
```

Sources:
- [tools/algorithmic_trading/auto_train.py:122-126]()
- [tools/portfolio_management/train_investor_imitator.py:73-103]()

## Environment Configuration

Environment configuration follows a standardized pattern across all types:

```python
# Example configuration parameters
env_config = {
    "dataset": {
        "train_path": "path/to/train_data.csv",
        "valid_path": "path/to/valid_data.csv",
        "test_path": "path/to/test_data.csv",
        "initial_amount": 100000,
        "transaction_cost_pct": 0.001,
        "tech_indicator_list": ["open", "high", "low", "close", "volume"],
    },
    "task": "train",  # "train", "valid", "test", "test_dynamic"
    "work_dir": "work_dir_path",
}
```

Sources:
- [trademaster/environments/algorithmic_trading/environment.py:21-45]()
- [trademaster/environments/portfolio_management/eiie_environment.py:21-45]()
- [trademaster/environments/high_frequency_trading/environment.py:21-47]()

## Creating Custom Environments

To create a custom environment, follow these steps:

1. Create a new class that inherits from `Environments`
2. Implement the core methods (`__init__`, `reset`, `step`)
3. Register the class with the `@ENVIRONMENTS.register_module()` decorator
4. Define the observation and action spaces
5. Implement the evaluation metrics

## Testing Features

TradeMaster environments support dynamic testing for evaluating strategies under different market conditions:

```python
# Example of dynamic testing
for i, path in enumerate(dataset.test_dynamic_paths):
    test_env = build_environment(
        cfg, 
        default_args=dict(
            dataset=dataset, 
            task="test_dynamic",
            dynamics_test_path=path,
            task_index=i,
            work_dir=work_dir
        )
    )
    # Test agent in this environment
```

Sources:
- [tools/portfolio_management/train_investor_imitator.py:56-62]()

## Environment Diagnostics and Visualization

All environments provide methods to save and analyze trading history:

```python
# Example methods
env.save_portfolio_return_memory()  # Returns DataFrame of returns
env.save_asset_memory()  # Returns DataFrame of asset values
env.analysis_result()  # Calculates trading metrics
```

The environments also store trade information for visualization:

```python
info = {
    "total_assets": assets,
    "daily_return": daily_return,
    "trading_points": trading_points,
    "market_features_dict": market_features_dict
}
```

Sources:
- [trademaster/environments/algorithmic_trading/environment.py:265-296]()
- [trademaster/environments/portfolio_management/eiie_environment.py:193-227]()
- [trademaster/environments/order_execution/eteo_environment.py:393-436]()

This documentation provides an overview of the Environment APIs in TradeMaster. Each environment type has specific behaviors and parameters, but they all follow the same core interface for seamless integration with agents and trainers.

---

# Page: Trainer APIs

# Trainer APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [trademaster/datasets/portfolio_management/dataset.py](trademaster/datasets/portfolio_management/dataset.py)
- [trademaster/environments/order_execution/pd_environment.py](trademaster/environments/order_execution/pd_environment.py)
- [trademaster/trainers/algorithmic_trading/trainer.py](trademaster/trainers/algorithmic_trading/trainer.py)
- [trademaster/trainers/high_frequency_trading/trainer.py](trademaster/trainers/high_frequency_trading/trainer.py)
- [trademaster/trainers/order_execution/eteo_trainer.py](trademaster/trainers/order_execution/eteo_trainer.py)
- [trademaster/trainers/order_execution/pd_trainer.py](trademaster/trainers/order_execution/pd_trainer.py)
- [trademaster/trainers/portfolio_management/deeptrader_trainer.py](trademaster/trainers/portfolio_management/deeptrader_trainer.py)
- [trademaster/trainers/portfolio_management/eiie_trainer.py](trademaster/trainers/portfolio_management/eiie_trainer.py)
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py](trademaster/trainers/portfolio_management/investor_imitator_trainer.py)
- [trademaster/trainers/portfolio_management/sarl_trainer.py](trademaster/trainers/portfolio_management/sarl_trainer.py)
- [trademaster/trainers/portfolio_management/trainer.py](trademaster/trainers/portfolio_management/trainer.py)

</details>



This document provides a technical reference for the various trainer implementations in the TradeMaster framework. Trainers are responsible for orchestrating the training, validation, and testing processes for reinforcement learning-based trading agents. For information about environment APIs, see [Environment APIs](#8.1), and for information about market dynamics modeling, see [Market Dynamics APIs](#8.3).

## Trainer Architecture

The TradeMaster framework implements a hierarchical structure of trainers that follow a common interface while providing specialized functionality for different trading tasks.

```mermaid
classDiagram
    class "Trainer" {
        +train_and_valid()
        +test()
        +init_before_training()
    }
    
    class "PortfolioManagementTrainer" {
        +train_and_valid()
        +test()
    }
    
    class "AlgorithmicTradingTrainer" {
        +train_and_valid()
        +test()
        +test_with_customize_policy()
    }
    
    class "OrderExecutionTrainer" {
        +train_and_valid()
        +test()
    }
    
    class "HighFrequencyTradingTrainer" {
        +train_and_valid()
        +test()
        +test_with_customize_policy()
    }
    
    Trainer <|-- PortfolioManagementTrainer
    Trainer <|-- AlgorithmicTradingTrainer
    Trainer <|-- OrderExecutionTrainer
    Trainer <|-- HighFrequencyTradingTrainer
    
    PortfolioManagementTrainer <|-- "PortfolioManagementEIIETrainer"
    PortfolioManagementTrainer <|-- "PortfolioManagementSARLTrainer"
    PortfolioManagementTrainer <|-- "PortfolioManagementDeepTraderTrainer"
    PortfolioManagementTrainer <|-- "PortfolioManagementInvestorImitatorTrainer"
    
    OrderExecutionTrainer <|-- "OrderExecutionETEOTrainer"
    OrderExecutionTrainer <|-- "OrderExecutionPDTrainer"
```

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py]()
- [trademaster/trainers/portfolio_management/sarl_trainer.py]()
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py]()
- [trademaster/trainers/portfolio_management/deeptrader_trainer.py]()
- [trademaster/trainers/order_execution/eteo_trainer.py]()
- [trademaster/trainers/order_execution/pd_trainer.py]()
- [trademaster/trainers/algorithmic_trading/trainer.py]()
- [trademaster/trainers/high_frequency_trading/trainer.py]()

## Common Trainer Workflow

All trainers in TradeMaster follow a similar workflow regardless of the specific trading task or algorithm:

```mermaid
flowchart TD
    A["Initialize Trainer Parameters"] --> B["Setup Environment & Agent"]
    B --> C["Initialize Experience Storage"]
    C --> D["Train Loop"]
    D --> E{{"For each epoch"}}
    E --> F["Explore Environment"]
    F --> G["Update Agent Network"]
    G --> H["Validate Agent"]
    H --> I["Save Checkpoint"]
    I --> J{{"End of epochs?"}}
    J -- "No" --> E
    J -- "Yes" --> K["Select Best Model"]
    K --> L["Test Best Model"]
    L --> M["Save Results"]
```

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:104-186]()
- [trademaster/trainers/algorithmic_trading/trainer.py:97-186]()
- [trademaster/trainers/order_execution/eteo_trainer.py:104-191]()

## Base Trainer Interface

All trainer implementations in TradeMaster inherit from a base `Trainer` class and implement the following core methods:

| Method | Description |
|--------|-------------|
| `__init__(**kwargs)` | Constructor that initializes trainer parameters |
| `init_before_training()` | Prepares the environment for training (sets seeds, creates directories) |
| `train_and_valid()` | Executes the training and validation loop |
| `test()` | Tests the trained model on the test environment |

Some trainers also implement specialized methods:

| Method | Description |
|--------|-------------|
| `test_with_customize_policy(policy, policy_id)` | Tests a custom policy instead of the trained model |
| `test_with_customize_actions(actions, actions_id)` | Tests with predefined actions |
| `train_and_valid_trial(trial_number)` | Training for hyperparameter tuning trials |
| `dynamics_test(test_dynamic, cfg)` | Tests the model under different market dynamics |

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:19-225]()
- [trademaster/trainers/algorithmic_trading/trainer.py:17-370]()
- [trademaster/trainers/portfolio_management/sarl_trainer.py:180-267]()

## Trainer Registry Pattern

TradeMaster uses a registry pattern for trainers, which allows for dynamic instantiation based on configuration:

```mermaid
flowchart LR
    A["Configuration File"] --> B["Builder Module"]
    B --> C["TRAINERS Registry"]
    C --> D["Trainer Instance"]
    
    subgraph "Registry Items"
        E["@TRAINERS.register_module()"]
        F["PortfolioManagementEIIETrainer"]
        G["PortfolioManagementSARLTrainer"]
        H["AlgorithmicTradingTrainer"]
        I["OrderExecutionETEOTrainer"]
        J["OrderExecutionPDTrainer"]
        K["HighFrequencyTradingTrainer"]
    end
    
    E --> F & G & H & I & J & K
```

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:18]()
- [trademaster/trainers/portfolio_management/sarl_trainer.py:58]()
- [trademaster/trainers/algorithmic_trading/trainer.py:17]()
- [trademaster/trainers/order_execution/eteo_trainer.py:16]()

## Task-Specific Trainers

### Portfolio Management Trainers

Portfolio management trainers are designed to train agents that allocate capital across multiple assets:

#### PortfolioManagementEIIETrainer

Implements training for the Ensemble of Identical Independent Evaluators algorithm:

```python
@TRAINERS.register_module()
class PortfolioManagementEIIETrainer(Trainer):
    # Core methods
    def train_and_valid(self)  # Lines 104-186
    def test(self)             # Lines 191-222
    def test_with_customize_policy(self, policy, customize_policy_id, extra_parameters=None)  # Lines 224-256
```

Key features:
- Uses `GeneralReplayBuffer` for experience replay
- Tracks portfolio state across time steps
- Supports testing with customized policies

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:19-256]()

#### PortfolioManagementSARLTrainer

Implements training for the State Augmented Reinforcement Learning algorithm:

```python
@TRAINERS.register_module()
class PortfolioManagementSARLTrainer(Trainer):
    # Core methods
    def train_and_valid(self)  # Lines 110-146
    def test(self)             # Lines 148-179
    def dynamics_test(self, test_dynamic, cfg)  # Lines 180-267
```

Key features:
- Integrates with Ray RLlib for training
- Supports multiple RL algorithms (PPO, A2C, DDPG, etc.)
- Includes dynamics testing capabilities
- Uses radar charts for performance visualization

Sources:
- [trademaster/trainers/portfolio_management/sarl_trainer.py:58-267]()

#### PortfolioManagementInvestorImitatorTrainer

Implements training for the Investor Imitator algorithm:

```python
@TRAINERS.register_module()
class PortfolioManagementInvestorImitatorTrainer(Trainer):
    # Core methods
    def train_and_valid(self)  # Lines 74-126
    def test(self)             # Lines 127-153
    def test_with_customize_policy(self, policy, customize_policy_id, extra_parameters=None)  # Lines 155-185
```

Key features:
- Implements policy gradient method for imitating investor strategies
- Simpler implementation compared to other PM trainers
- Supports testing with customized policies

Sources:
- [trademaster/trainers/portfolio_management/investor_imitator_trainer.py:15-186]()

### Algorithmic Trading Trainers

#### AlgorithmicTradingTrainer

Implements training for DeepScalper and related algorithms:

```python
@TRAINERS.register_module()
class AlgorithmicTradingTrainer(Trainer):
    # Core methods
    def train_and_valid(self)  # Lines 97-186
    def train_and_valid_trial(self, trial_number)  # Lines 188-271
    def test(self)  # Lines 272-304
    def test_with_customize_policy(self, policy, customize_policy_id)  # Lines 306-334
    def test_with_customize_actions(self, customize_actions, customize_actions_id)  # Lines 336-369
```

Key features:
- Supports both on-policy and off-policy learning
- Includes hyperparameter tuning via trial training
- Can test with custom policies or predefined action sequences
- Designed for intraday trading strategies

Sources:
- [trademaster/trainers/algorithmic_trading/trainer.py:17-370]()

### Order Execution Trainers

#### OrderExecutionETEOTrainer

Implements training for End-to-End Optimal execution algorithm:

```python
@TRAINERS.register_module()
class OrderExecutionETEOTrainer(Trainer):
    # Core methods
    def train_and_valid(self)  # Lines 104-196
    def test(self)  # Lines 198-236
```

Key features:
- Focuses on time-series state representations
- Supports visualization of trading decisions
- Optimized for order execution tasks

Sources:
- [trademaster/trainers/order_execution/eteo_trainer.py:16-237]()

#### OrderExecutionPDTrainer

Implements training for Oracle Policy Distillation algorithm:

```python
@TRAINERS.register_module()
class OrderExecutionPDTrainer(Trainer):
    # Core methods
    def train_and_valid(self)  # Lines 115-236
    def test(self)  # Lines 237-268
```

Key features:
- Implements a teacher-student framework
- Maintains separate state spaces for public and private information
- Uses privilege information for teacher policy training

Sources:
- [trademaster/trainers/order_execution/pd_trainer.py:17-268]()

## Experience Collection and Storage

TradeMaster trainers use different approaches to collect and store experiences for reinforcement learning:

```mermaid
flowchart TD
    A["Experience Collection"] --> B["Off-Policy Storage"]
    A --> C["On-Policy Storage"]
    
    B --> D["GeneralReplayBuffer"]
    B --> E["ReplayBufferHFT"]
    
    C --> F["Direct Storage in Lists"]
    C --> G["Ray's Internal Buffers"]
    
    D --> H["Experience Batch Sampling"]
    E --> H
    F --> I["Direct Policy Update"]
    G --> I
```

Key buffer implementations:
- `GeneralReplayBuffer`: Used by most off-policy trainers
- `ReplayBufferHFT`: Specialized for high-frequency trading
- List storage: Simple approach for on-policy algorithms
- Ray's buffers: Used when integrating with Ray RLlib

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:122-130]()
- [trademaster/trainers/algorithmic_trading/trainer.py:115-125]()
- [trademaster/trainers/order_execution/pd_trainer.py:131-153]()
- [trademaster/trainers/high_frequency_trading/trainer.py:112-126]()

## Model Checkpointing and Evaluation

All trainers implement a system for saving, evaluating, and loading models:

```mermaid
flowchart TD
    A["Training Loop"] --> B["Save Model at Each Epoch"]
    B --> C["Validate Model"]
    C --> D["Track Validation Scores"]
    D --> E["End of Training"]
    E --> F["Select Best Model"]
    F --> G["Save Best Model"]
    G --> H["Load Best Model for Testing"]
```

Key utilities:
- `save_model()`: Saves a model checkpoint at a specific epoch
- `load_model()`: Loads a model from a specific epoch
- `save_best_model()`: Saves the best model based on validation
- `load_best_model()`: Loads the best model for testing

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:168-189, 192]()
- [trademaster/trainers/algorithmic_trading/trainer.py:177-186, 273]()
- [trademaster/trainers/order_execution/eteo_trainer.py:176-196, 199]()

## Performance Visualization and Reporting

TradeMaster trainers include utilities for visualizing and reporting performance:

```mermaid
flowchart TD
    A["Test Results"] --> B["Metric Calculation"]
    B --> C["Performance Visualization"]
    C --> D["CSV Export"]
    
    subgraph "Visualization Types"
        E["Asset Value Plots"]
        F["Trading Decision Plots"]
        G["Radar Charts for Market Dynamics"]
    end
    
    C --> E & F & G
```

Key visualization functions:
- `plot_metric_against_baseline()`: Compares agent performance to a baseline
- `plot_log_trading_decision_on_market()`: Visualizes trading decisions
- `plot_radar_chart()`: Shows performance across market dynamics

Sources:
- [trademaster/trainers/portfolio_management/eiie_trainer.py:179-181, 208-210]()
- [trademaster/trainers/algorithmic_trading/trainer.py:177, 291-293]()
- [trademaster/trainers/order_execution/eteo_trainer.py:187-188, 225-228]()
- [trademaster/trainers/portfolio_management/sarl_trainer.py:141-143, 164-166, 265-266]()

## Example Usage Pattern

Below is a typical usage pattern for working with a TradeMaster trainer:

```python
# 1. Import necessary modules
from trademaster.trainers.builder import build_trainer

# 2. Configure trainer parameters
trainer_cfg = dict(
    type="AlgorithmicTradingTrainer",
    train_environment=train_env,
    valid_environment=valid_env, 
    test_environment=test_env,
    agent=agent,
    work_dir="./work_dir",
    epochs=20
)

# 3. Build trainer instance
trainer = build_trainer(trainer_cfg)

# 4. Train and validate
trainer.train_and_valid()

# 5. Test trained model
results = trainer.test()
```

## Integration with Other TradeMaster Components

Trainers in TradeMaster are designed to integrate with other components of the framework:

```mermaid
flowchart LR
    A["Dataset"] --> B["Environment"]
    B --> C["Trainer"]
    D["Agent"] --> C
    C --> E["Evaluator"]
    
    subgraph "Trainer Internal Flow"
        F["Environment Interaction"]
        G["Agent Learning"]
        H["Model Persistence"]
        I["Performance Tracking"]
    end
    
    C --> F --> G --> H --> I
```

Key integrations:
- Environments: Trainers interact with environments to generate experiences
- Agents: Trainers manage agent learning and exploration
- Datasets: Indirectly used through environments for market data
- Evaluation: Trainers incorporate evaluation metrics and visualization

Sources:
- Integration across multiple TradeMaster components can be seen in all trainer implementations

## Summary

The TradeMaster Trainer APIs provide a flexible and extensible framework for training reinforcement learning agents for various quantitative trading tasks. Each trainer follows a common interface while implementing task-specific optimizations and features. The registry pattern allows for easy configuration and instantiation of trainers, while the checkpoint system ensures that the best models are saved and can be loaded for testing.

---

# Page: Market Dynamics APIs

# Market Dynamics APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py](configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py)
- [configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py](configs/_base_/market_dynamics_model/algorithmic_trading/FX/mdm.py)
- [configs/_base_/market_dynamics_model/custom/custom/mdm.py](configs/_base_/market_dynamics_model/custom/custom/mdm.py)
- [configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py](configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py)
- [configs/_base_/market_dynamics_model/order_execution/PD_BTC/mdm.py](configs/_base_/market_dynamics_model/order_execution/PD_BTC/mdm.py)
- [configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py](configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py)
- [configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py](configs/_base_/market_dynamics_model/portfolio_management/exchange/mdm.py)
- [configs/market_dynamics_modeling/djia.py](configs/market_dynamics_modeling/djia.py)
- [configs/market_dynamics_modeling/market_dynamics_modeling.py](configs/market_dynamics_modeling/market_dynamics_modeling.py)
- [deploy/backend_service.py](deploy/backend_service.py)
- [docs/source/tool/EvaluationSandbox_MDM.md](docs/source/tool/EvaluationSandbox_MDM.md)
- [tools/market_dynamics_labeling/run.py](tools/market_dynamics_labeling/run.py)
- [tools/market_dynamics_labeling/run_PM.py](tools/market_dynamics_labeling/run_PM.py)
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py](trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py)
- [trademaster/utils/__init__.py](trademaster/utils/__init__.py)
- [trademaster/utils/labeling_util.py](trademaster/utils/labeling_util.py)
- [trademaster/utils/market_dynamics_modeling_analysis.py](trademaster/utils/market_dynamics_modeling_analysis.py)
- [trademaster/utils/utils.py](trademaster/utils/utils.py)

</details>



## Purpose and Scope

The Market Dynamics APIs in TradeMaster provide tools for analyzing, labeling, and categorizing financial time-series data into different market states or "dynamics." This documentation covers the core classes and methods used for market dynamics modeling, which enables researchers and traders to evaluate trading strategies under specific market conditions. For information about using market dynamics in the evaluation sandbox, see [Evaluation Sandbox](#2.2).

## System Overview

```mermaid
flowchart TB
    subgraph "Market Dynamics Modeling System"
        Raw["Raw Market Data"] --> Worker
        Worker --> DataPreprocessing["Data Preprocessing"]
        DataPreprocessing --> DynamicLabeler["Dynamic Labeler"]
        DynamicLabeler --> LabeledData["Labeled Market Data"]
        
        Worker -.-> MarketModel["Market Dynamics Model"]
        MarketModel --> Analysis["Market Dynamics Analysis"]
        MarketModel --> Visualization["Visualization"]
        
        subgraph "Labeling Methods"
            SlopeLabeling["Slope-based Labeling"]
            QuantileLabeling["Quantile-based Labeling"]
            DTWLabeling["DTW-based Labeling"]
        end
        
        DynamicLabeler --> SlopeLabeling
        DynamicLabeler --> QuantileLabeling
        DynamicLabeler --> DTWLabeling
    end
    
    subgraph "Evaluation & Integration"
        LabeledData --> MetricsCalculation["Performance Metrics"]
        Analysis --> DynamicsVisualization["Dynamics Visualization"]
        LabeledData --> TestingModule["Trading Strategy Testing"]
        TestingModule --> RadarVisual["Radar Plot Visualization"]
    end
```

Sources:
- [trademaster/utils/labeling_util.py:21-66]()
- [trademaster/utils/labeling_util.py:68-631]()
- [trademaster/utils/market_dynamics_modeling_analysis.py:7-317]()
- [tools/market_dynamics_labeling/run.py:22-114]()

## Core Components

The Market Dynamics APIs consist of four main components:

```mermaid
classDiagram
    class Worker {
        +init(data_path, method, filter_strength, key_indicator, timestamp, tic, labeling_method, min_length_limit, merging_threshold, merging_metric, merging_dynamic_constraint)
        +fit(dynamic_number, max_length_expectation, min_length_limit)
        +label(parameters, work_dir)
        +plot(tics, parameters, output_path, model_id)
        +get_turning_points(data_ori, tic, max_length_expectation)
        +find_index_of_turning(data)
        +butter_lowpass_filter(data, Wn, order)
        -adjcp_apply_filter(data, Wn_indicator, order)
    }
    
    class Dynamic_labeler {
        +init(labeling_method, dynamic_num, low, high, normalized_coef_list, data, turning_points)
        +get(coef)
        +DTW_clustering(data)
    }
    
    class Linear_Market_Dynamics_Model {
        +init(**kwargs)
        +run()
        -file_extension_selector(read)
        -wirte_data_as_segments(data, process_datafile_path)
    }
    
    class MarketDynamicsModelingAnalysis {
        +init(data_path, key_indicator)
        +run_analysis(data_path)
        +calculate_metrics(dynamics_num, data_folder)
        +save_data_by_dynamics(data, data_folder)
        -calculate_mdd_k(df)
        -calculate_mpp_k(df)
        -calculate_average_k(df)
    }
    
    Worker --> Dynamic_labeler : creates
    Linear_Market_Dynamics_Model --> Worker : uses
    Linear_Market_Dynamics_Model --> MarketDynamicsModelingAnalysis : uses for analysis
```

Sources:
- [trademaster/utils/labeling_util.py:21-66]()
- [trademaster/utils/labeling_util.py:68-631]()
- [trademaster/utils/market_dynamics_modeling_analysis.py:7-317]()
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:14-151]()

### Worker Class

The `Worker` class is the primary workhorse for market dynamics modeling. It handles:

1. Data preprocessing with filtering
2. Detection of turning points in time series data
3. Segmentation of the time series into chunks
4. Fitting linear models to segments
5. Merging similar segments based on distance metrics

Key methods include:

- `fit`: Processes the data to identify turning points and calculate slopes for each segment
- `label`: Assigns dynamic labels to each segment based on the selected labeling method
- `plot`: Creates visualizations of the labeled market dynamics

Sources:
- [trademaster/utils/labeling_util.py:68-631]()

### Dynamic_labeler Class

The `Dynamic_labeler` class is responsible for assigning labels to market segments based on one of three methods:

1. Slope-based labeling
2. Quantile-based labeling
3. DTW (Dynamic Time Warping) clustering

It categorizes market segments into a specified number of distinct dynamics.

Sources:
- [trademaster/utils/labeling_util.py:21-66]()

### Linear_Market_Dynamics_Model Class

This class serves as the main interface for market dynamics modeling in TradeMaster. It integrates with the configuration system and handles the end-to-end process of:

1. Loading and preprocessing data
2. Creating worker instances
3. Running the dynamics labeling process
4. Saving labeled data
5. Generating visualizations and analysis

Sources:
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:14-151]()

### MarketDynamicsModelingAnalysis Class

This class performs statistical analysis on the labeled market dynamics, including:

1. Calculating metrics for each market dynamic (average slope, max drawdown, etc.)
2. Segmenting data by dynamic labels for deeper analysis
3. Generating statistical visualizations of dynamics characteristics

Sources:
- [trademaster/utils/market_dynamics_modeling_analysis.py:7-317]()

## Labeling Methods

```mermaid
flowchart LR
    subgraph "Input Data"
        TimeSeriesData["Time Series Data"]
    end
    
    subgraph "Segmentation"
        TurningPoints["Find Turning Points"]
        Segments["Create Segments"]
    end
    
    subgraph "Labeling Methods"
        SlopeMethod["Slope-based Labeling"]
        QuantileMethod["Quantile-based Labeling"]
        DTWMethod["DTW-based Clustering"]
    end
    
    subgraph "Output"
        LabeledSegments["Labeled Segments"]
        MergedSegments["Merged Similar Segments"]
    end
    
    TimeSeriesData --> TurningPoints
    TurningPoints --> Segments
    Segments --> SlopeMethod
    Segments --> QuantileMethod
    Segments --> DTWMethod
    SlopeMethod --> LabeledSegments
    QuantileMethod --> LabeledSegments
    DTWMethod --> LabeledSegments
    LabeledSegments --> MergedSegments
```

Sources:
- [trademaster/utils/labeling_util.py:21-66]()

### Slope-based Labeling

In slope-based labeling, segments are categorized based on their linear regression slope:

1. A linear regression model is fitted to each segment
2. The slope coefficient is normalized by the segment's starting value
3. Thresholds (`low` and `high`) are used to categorize slopes into different dynamics
4. For example, with 4 dynamics, slopes are categorized as: very negative, moderately negative, moderately positive, and very positive

Sources:
- [trademaster/utils/labeling_util.py:25-32]()
- [trademaster/utils/labeling_util.py:56-65]()

### Quantile-based Labeling

Quantile-based labeling categorizes segments based on the distribution of slopes:

1. The normalized slopes of all segments are calculated
2. Quantile thresholds are determined based on the specified number of dynamics
3. Each segment is assigned to a dynamic based on where its slope falls within these quantiles

This method ensures a more balanced distribution of dynamics compared to fixed thresholds.

Sources:
- [trademaster/utils/labeling_util.py:33-37]()
- [trademaster/utils/labeling_util.py:56-65]()

### DTW-based Labeling

DTW (Dynamic Time Warping) based labeling uses a time-series clustering approach:

1. Segments are clustered using the DTW distance metric
2. The TimeSeriesKMeans algorithm is used to create a specified number of clusters
3. Each segment is assigned to the cluster (dynamic) that it most closely matches

This method can capture more complex patterns than simple slope-based approaches.

Sources:
- [trademaster/utils/labeling_util.py:38-45]()
- [trademaster/utils/labeling_util.py:48-54]()

## API Usage

### Configuration Parameters

Market dynamics modeling is configured through a set of parameters that control the segmentation, labeling, and analysis processes.

| Parameter | Description | Typical Values |
|-----------|-------------|---------------|
| `data_path` | Path to the raw market data | Path to CSV/feather file |
| `filter_strength` | Strength of low-pass filter for smoothing | 1 (default) |
| `dynamic_number` | Number of market dynamics to identify | 3-5 |
| `max_length_expectation` | Maximum expected segment length | Varies by market (100-3600) |
| `min_length_limit` | Minimum allowed segment length | Varies by market (12-60) |
| `key_indicator` | Column name for the main price indicator | "adjcp", "bid1_price" |
| `timestamp` | Column name for the timestamp | "date", "timestamp" |
| `tic` | Column name for the ticker symbol | "tic", "BTCUSDT" |
| `labeling_method` | Method for labeling segments | "slope", "quantile", "DTW" |
| `merging_metric` | Metric for merging similar segments | "DTW_distance" |
| `merging_threshold` | Threshold for merging segments | 0.001-0.03 |
| `merging_dynamic_constraint` | Constraint on merging segments with different dynamics | 1 (default) |
| `slope_interval` | Low and high thresholds for slope-based labeling | [-0.05, 0.05] |

Sources:
- [configs/market_dynamics_modeling/market_dynamics_modeling.py:1-24]()
- [configs/_base_/market_dynamics_model/portfolio_management/dj30/mdm.py:1-19]()
- [configs/_base_/market_dynamics_model/algorithmic_trading/BTC/mdm.py:1-19]()
- [configs/_base_/market_dynamics_model/order_execution/BTC/mdm.py:1-19]()

### Code Example

To use the Market Dynamics APIs, you typically need to:

1. Configure the parameters for your specific market and task
2. Create an instance of `Linear_Market_Dynamics_Model`
3. Call the `run()` method to perform the modeling
4. Access the labeled data and analysis results

The primary entry point is the `run.py` script in the `tools/market_dynamics_labeling` directory.

Sources:
- [tools/market_dynamics_labeling/run.py:63-114]()
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:54-150]()

## Workflow Process

```mermaid
sequenceDiagram
    participant User
    participant RunScript as "run.py"
    participant MDModel as "Linear_Market_Dynamics_Model"
    participant Worker as "Worker"
    participant DynamicLabeler as "Dynamic_labeler"
    participant MDMAnalysis as "MarketDynamicsModelingAnalysis"
    
    User->>RunScript: Configure parameters
    RunScript->>MDModel: build_market_dynamics_model(cfg)
    MDModel->>Worker: Create Worker(data_path, method, filter_strength, etc.)
    Worker->>Worker: Preprocess data
    MDModel->>Worker: fit(dynamic_number, max_length_expectation, min_length_limit)
    Worker->>Worker: Find turning points
    Worker->>Worker: Calculate slopes
    MDModel->>Worker: label(slope_interval, work_dir)
    Worker->>DynamicLabeler: Create Dynamic_labeler
    DynamicLabeler->>DynamicLabeler: Label segments based on method
    Worker->>Worker: Merge labeled data
    MDModel->>Worker: plot(tics, parameters, output_path, model_id)
    MDModel->>MDMAnalysis: run_analysis(process_datafile_path)
    MDMAnalysis->>MDMAnalysis: save_data_by_dynamics()
    MDMAnalysis->>MDMAnalysis: calculate_metrics()
    MDModel->>RunScript: Return paths to results
    RunScript->>User: Display results
```

Sources:
- [tools/market_dynamics_labeling/run.py:63-114]()
- [trademaster/evaluation/market_dynamics_labeling/model/slice_and_merge_model.py:54-150]()
- [trademaster/utils/labeling_util.py:21-631]()
- [trademaster/utils/market_dynamics_modeling_analysis.py:7-317]()

## Integration with TradeMaster Platform

Market dynamics modeling integrates with TradeMaster's evaluation system to enable testing and evaluating trading strategies under specific market conditions.

```mermaid
flowchart TB
    subgraph "Market Dynamics Modeling"
        MDM["Market Dynamics Model"]
        LabelData["Labeled Market Data"]
        MDM --> LabelData
    end
    
    subgraph "TradeMaster Evaluation"
        TestStyle["Test Style Configuration"]
        DynamicsTest["dynamics_test Mode"]
        EvalStrategy["Strategy Evaluation"]
        RadarPlot["Radar Plot Visualization"]
    end
    
    LabelData --> TestStyle
    TestStyle --> DynamicsTest
    DynamicsTest --> EvalStrategy
    EvalStrategy --> RadarPlot
    
    subgraph "Trading Tasks"
        AT["Algorithmic Trading"]
        PM["Portfolio Management"]
        OE["Order Execution"]
        HFT["High Frequency Trading"]
    end
    
    EvalStrategy --> AT
    EvalStrategy --> PM
    EvalStrategy --> OE
    EvalStrategy --> HFT
```

Sources:
- [docs/source/tool/EvaluationSandbox_MDM.md:1-56]()
- [deploy/backend_service.py:191-231]()
- [deploy/backend_service.py:242-292]()

### Radar Plot Evaluation

The labeled market dynamics enable comparative evaluation of trading strategies using radar plots, which visualize:

1. Profitability metrics (Excess Profit, Sharp Ratio, Calmar Ratio, Sortino Ratio)
2. Risk control metrics (Volatility, Max Drawdown)
3. Overall performance across different market dynamics

This provides insight into how strategies perform under specific market conditions.

Sources:
- [trademaster/utils/utils.py:222-351]()
- [trademaster/utils/utils.py:352-420]()
- [docs/source/tool/EvaluationSandbox_MDM.md:19-28]()

## Advanced Features

### Merging Similar Segments

The market dynamics modeling system includes sophisticated segment merging capabilities:

1. Segments shorter than the minimum length are merged with neighbors
2. Similar segments can be merged based on DTW distance if below the merging threshold
3. Optional dynamic constraint prevents merging segments with very different dynamics

This prevents excessive segmentation and produces more meaningful dynamics.

Sources:
- [trademaster/utils/labeling_util.py:398-628]()

### Market Dynamics Analysis

The `MarketDynamicsModelingAnalysis` class provides detailed statistical analysis of each identified market dynamic:

1. Average slope analysis
2. Maximum uptrend/downtrend detection
3. Segment length distribution
4. Visualization of dynamics characteristics

These analyses help users understand the distinctive features of each market dynamic.

Sources:
- [trademaster/utils/market_dynamics_modeling_analysis.py:141-296]()

## Backend Integration

The Market Dynamics APIs are integrated with TradeMaster's backend service for web-based access:

```mermaid
flowchart LR
    subgraph "Web UI"
        UI["Frontend Interface"]
    end
    
    subgraph "Backend Service"
        API["Flask API"]
        Sessions["Session Management"]
        Config["Configuration Handler"]
    end
    
    subgraph "Market Dynamics Module"
        MDMRunner["Market Dynamics Runner"]
        Visualizer["Visualization Generator"]
        Analysis["Analytics Engine"]
    end
    
    UI <--> API
    API <--> Sessions
    API --> Config
    Config --> MDMRunner
    MDMRunner --> Visualizer
    MDMRunner --> Analysis
    Visualizer --> UI
    Analysis --> UI
```

Sources:
- [deploy/backend_service.py:242-292]()
- [deploy/backend_service.py:60-189]()

The backend service provides:

1. Configuration parameters for different datasets
2. Session management for persistent results
3. Integration with the TradeMaster Sandbox environment

Sources:
- [deploy/backend_service.py:242-292]()
- [deploy/backend_service.py:60-189]()

---

# Page: Data Processing APIs

# Data Processing APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/_base_/data_preprocessor/yahoofinance/dj30.py](configs/_base_/data_preprocessor/yahoofinance/dj30.py)
- [configs/_base_/datasets/algorithmic_trading/FX.py](configs/_base_/datasets/algorithmic_trading/FX.py)
- [configs/data_preprocessor/yahoofinance/dj30.py](configs/data_preprocessor/yahoofinance/dj30.py)
- [configs/data_preprocessor/yahoofinance/sp500.py](configs/data_preprocessor/yahoofinance/sp500.py)
- [configs/data_preprocessor/yahoofinance/sse50.py](configs/data_preprocessor/yahoofinance/sse50.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/introduction.md](docs/source/introduction.md)
- [docs/source/tutorial/tutorial1.md](docs/source/tutorial/tutorial1.md)
- [docs/source/tutorial/tutorial2.md](docs/source/tutorial/tutorial2.md)
- [docs/source/tutorial/tutorial3.md](docs/source/tutorial/tutorial3.md)
- [docs/source/tutorial/tutorial4.md](docs/source/tutorial/tutorial4.md)
- [docs/source/tutorial/tutorial5.md](docs/source/tutorial/tutorial5.md)
- [docs/source/tutorial/tutorial6.md](docs/source/tutorial/tutorial6.md)
- [docs/source/tutorial/tutorial7.md](docs/source/tutorial/tutorial7.md)
- [tools/data_preprocessor/yahoofinance/dj30.py](tools/data_preprocessor/yahoofinance/dj30.py)
- [tools/data_preprocessor/yahoofinance/sp500.py](tools/data_preprocessor/yahoofinance/sp500.py)
- [tools/data_preprocessor/yahoofinance/sse50.py](tools/data_preprocessor/yahoofinance/sse50.py)
- [trademaster/preprocessor/__init__.py](trademaster/preprocessor/__init__.py)
- [trademaster/preprocessor/yfinance_preprocessor/processor.py](trademaster/preprocessor/yfinance_preprocessor/processor.py)

</details>



## Overview

The Data Processing APIs in TradeMaster provide tools and utilities for downloading, preprocessing, and transforming financial market data into formats suitable for training and testing reinforcement learning trading algorithms. These APIs handle data acquisition from sources like Yahoo Finance, feature engineering of technical indicators, and data partitioning for training/validation/testing.

For information about the data collection from alternative sources, see [Data Collection](#5.1). For feature engineering details beyond the API mechanics documented here, see [Feature Engineering](#5.2).

Sources: [docs/source/introduction.md:5-8]()

## Architecture

The data processing pipeline in TradeMaster follows a modular architecture that allows for flexibility in data sources and preprocessing methods:

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        A["Data Source APIs"] --> B["Preprocessor Registry"]
        B --> C["Feature Engineering"]
        C --> D["Data Splitting"]
        D --> E["Output Datasets"]
    end
    
    subgraph "Data Sources"
        F["Yahoo Finance API"] --> A
        G["Custom Data Files"] --> A
    end
    
    subgraph "Preprocessor Types"
        B --> H["YfinancePreprocessor"]
        B --> I["CustomPreprocessor"]
    end
    
    subgraph "Feature Sets"
        J["Basic Features"] --> C
        K["Alpha Indicators"] --> C
        L["Alpha158 Indicators"] --> C
    end
    
    E --> M["Train Data"]
    E --> N["Validation Data"]
    E --> O["Test Data"]
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:36-117](), [trademaster/preprocessor/__init__.py:1-3]()

## Core Components

The data processing system consists of the following key components:

### Preprocessor Registry

TradeMaster implements a registration-based module system to manage different preprocessor implementations. This allows for easy extension with new data sources and preprocessing methods.

```mermaid
classDiagram
    class PREPROCESSOR {
        +register_module()
    }
    
    class CustomPreprocessor {
        +__init__()
    }
    
    class YfinancePreprocessor {
        +__init__(kwargs)
        +download_data()
        +clean_data()
        +make_feature()
        +make_alpha()
        +make_alpha158()
        +get_date(df)
        +data_split(df, start, end, target_date_col)
        +split(data, portion)
        +normalization(portion)
        +run(custom_data_path)
    }
    
    CustomPreprocessor <|-- YfinancePreprocessor
    PREPROCESSOR ..> YfinancePreprocessor : registers
```

Sources: [trademaster/preprocessor/__init__.py:1-3](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:18-22]()

### YfinancePreprocessor

The `YfinancePreprocessor` is the main implementation for downloading and processing stock data from Yahoo Finance. It provides comprehensive methods for the entire data pipeline from acquisition to feature engineering:

```python
@PREPROCESSOR.register_module()
class YfinancePreprocessor(CustomPreprocessor):
    # Initialization with configuration parameters
    # Methods for downloading, cleaning, and processing data
```

Key parameters for the `YfinancePreprocessor` include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data_path` | Directory path to store the data | Required |
| `train_path` | Path to save the training dataset | Required |
| `valid_path` | Path to save the validation dataset | Required |
| `test_path` | Path to save the test dataset | Required |
| `start_date` | Start date for data collection | "2000-01-01" |
| `end_date` | End date for data collection | "2019-01-01" |
| `train_valid_test_portion` | Ratio for train/validation/test split | [0.8, 0.1, 0.1] |
| `tickers` | List of stock tickers to download | Required |
| `indicator` | Technical indicator set to generate | "basic" |

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:18-37](), [configs/data_preprocessor/yahoofinance/dj30.py:6-48]()

## Data Pipeline Process

The data processing workflow follows these main steps:

```mermaid
flowchart TD
    A["Configuration Loading"] --> B["Build Preprocessor"]
    B --> C["Download Data"]
    C --> D["Clean Data"]
    D --> E["Feature Engineering"]
    E --> F["Data Splitting"]
    F --> G["Save Output Datasets"]
    
    subgraph "Feature Engineering Options"
        E --> H["Basic Features"]
        E --> I["Alpha Indicators"]
        E --> J["Alpha158 Indicators"]
    end
    
    subgraph "Data Download"
        C --> K["yfinance.download()"]
        K --> L["DataFrame Preprocessing"]
    end
    
    subgraph "Data Cleaning"
        D --> M["Handle Missing Values"]
        D --> N["Filter Consistent Tickers"]
        D --> O["Sort by Date and Ticker"]
    end
    
    subgraph "Data Splitting"
        F --> P["Time-based Split"]
        P --> Q["Train/Valid/Test Division"]
    end
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:543-579](), [tools/data_preprocessor/yahoofinance/dj30.py:25-34]()

### 1. Data Download

The `download_data()` method fetches historical market data for the specified tickers from Yahoo Finance:

```python
def download_data(self):
    df_list = []
    for ticker in self.tickers:
        df = yf.download(ticker, self.start_date, self.end_date)
        # Process each ticker's data
    df = pd.concat(df_list, axis=0)
    # Format and sort the data
    return df
```

The downloaded data includes OHLCV (Open, High, Low, Close, Volume) price data along with adjusted close prices.

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:38-49]()

### 2. Data Cleaning

The data cleaning process handles issues such as:
- Ensuring all tickers have data for all trading days
- Removing tickers with incomplete data
- Handling missing values
- Standardizing date formats and indices

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:51-76]()

### 3. Feature Engineering

TradeMaster supports three levels of technical indicator generation:

1. **Basic Features** (default): Creates fundamental price-based indicators such as normalized open/high/low/close and simple moving averages.

2. **Alpha Indicators** (`alpha158_novolume`): Implements a subset of Microsoft's Qlib Alpha158 factors, excluding volume-related indicators:
   - Price momentum factors (ROC, MA)
   - Volatility factors (STD)
   - Trend factors (BETA, RSQR)
   - Resistance/support factors (MAX, MIN, QTLU, QTLD)
   - Pattern recognition factors (IMAX, IMIN)

3. **Full Alpha158** (`alpha158`): Implements the complete Microsoft Qlib Alpha158 factor library, including volume-related indicators.

The feature generation process creates technical indicators like:

| Category | Indicators | Description |
|----------|------------|-------------|
| Price Normalization | zopen, zhigh, zlow, zadjcp | Normalized price values relative to close |
| Moving Averages | zd_5, zd_10, zd_15, zd_20, zd_25, zd_30, zd_60 | N-day moving averages normalized |
| Candlestick | KMID, KLEN, KMID2, KUP, KUP2, KLOW, KLOW2, KSFT, KSFT2 | Candlestick pattern features |
| Momentum | ROC5, ROC10, ROC20, etc. | Rate of change indicators |
| Trend | BETA5, BETA10, BETA20, etc. | Linear regression slope indicators |
| Volatility | STD5, STD10, STD20, etc. | Standard deviation indicators |
| Support/Resistance | MAX5, MIN5, QTLU5, QTLD5, etc. | Support and resistance indicators |
| Volume-Price | CORR5, CORD5, etc. | Correlation between price and volume |
| Pattern | RANK5, RSV5, IMAX5, IMIN5, etc. | Pattern recognition indicators |

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:78-282](), [trademaster/preprocessor/yfinance_preprocessor/processor.py:283-489]()

### 4. Data Splitting

The data splitting process divides the preprocessed data into training, validation, and testing sets based on time:

```python
def split(self, data, portion):
    # Split the data by the portion into train, valid, test
    # Useful for time-based rolling window experiments
```

The `portion` parameter (default `[0.8, 0.1, 0.1]`) defines the ratio of data assigned to each set.

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:492-541]()

## Configuration System

TradeMaster uses a configuration-driven approach to define data processing parameters. Configuration files are located in the `configs/data_preprocessor/` directory:

```python
data = dict(type="YfinancePreprocessor",
            data_path="workdir/dj30",
            train_path="workdir/dj30/train.csv",
            valid_path="workdir/dj30/valid.csv",
            test_path="workdir/dj30/test.csv",
            start_date = "2000-01-01",
            end_date = "2019-01-01",
            train_valid_test_portion = [0.8,0.1,0.1],
            indicator='alpha158_novolume',  # Options: 'basic', 'alpha158_novolume', 'alpha158'
            tickers=["AAPL", "MSFT", "JPM", ...]  # List of stock tickers
)
```

The configuration system supports inheritance through base configuration files, allowing for customization while maintaining common settings.

Sources: [configs/data_preprocessor/yahoofinance/dj30.py:2-49](), [configs/_base_/data_preprocessor/yahoofinance/dj30.py:1-41]()

## Usage Example

To use the Data Processing APIs, you can run the provided scripts or create a custom script:

1. Using provided scripts:
```bash
python tools/data_preprocessor/yahoofinance/dj30.py --config configs/data_preprocessor/yahoofinance/dj30.py
```

2. In a custom script:
```python
from mmcv import Config
from trademaster.preprocessor.builder import build_preprocessor

# Load configuration
cfg = Config.fromfile("configs/data_preprocessor/yahoofinance/dj30.py")

# Build preprocessor
preprocessor = build_preprocessor(cfg)

# Run the preprocessing pipeline
preprocessor.run()
```

Sources: [tools/data_preprocessor/yahoofinance/dj30.py:16-38]()

## Integration with Training Pipelines

The processed data can be directly used in TradeMaster's training pipelines for various trading tasks:

```mermaid
flowchart TD
    subgraph "Data Processing"
        A["YfinancePreprocessor"] --> B["Processed CSV Files"]
    end
    
    subgraph "Trading Tasks"
        C["Portfolio Management"] 
        D["Algorithmic Trading"]
        E["Order Execution"]
        F["High Frequency Trading"]
    end
    
    B --> G["Dataset Builder"]
    G --> C
    G --> D
    G --> E
    G --> F
    
    subgraph "Training Process"
        C --> H["Environment Builder"]
        D --> H
        E --> H
        F --> H
        H --> I["Agent Builder"]
        I --> J["Training Loop"]
    end
```

The processed data serves as input for various trading task implementations:

1. **Portfolio Management**: For algorithms like EIIE, SARL, and PPO
2. **Algorithmic Trading**: For DeepScalper and other algorithms
3. **Order Execution**: For ETEO implementation
4. **High Frequency Trading**: For DDQN implementation

Sources: [docs/source/tutorial/tutorial1.md:11-18](), [docs/source/tutorial/tutorial2.md:14-15](), [docs/source/tutorial/tutorial5.md:7-9](), [docs/source/tutorial/tutorial6.md:10-14]()

## Extensibility

The data processing system is designed to be extensible, allowing users to:

1. Add new data sources by implementing custom preprocessors
2. Define new technical indicators
3. Customize data cleaning and preprocessing steps
4. Create custom data splitting strategies

To implement a new preprocessor, inherit from `CustomPreprocessor` and register it with the `PREPROCESSOR` registry:

```python
from trademaster.preprocessor.custom import CustomPreprocessor
from trademaster.preprocessor.builder import PREPROCESSOR

@PREPROCESSOR.register_module()
class MyCustomPreprocessor(CustomPreprocessor):
    def __init__(self, **kwargs):
        super(MyCustomPreprocessor, self).__init__()
        # Custom initialization
        
    def run(self):
        # Implement custom preprocessing logic
```

Sources: [trademaster/preprocessor/yfinance_preprocessor/processor.py:18-22](), [trademaster/preprocessor/__init__.py:1-3]()