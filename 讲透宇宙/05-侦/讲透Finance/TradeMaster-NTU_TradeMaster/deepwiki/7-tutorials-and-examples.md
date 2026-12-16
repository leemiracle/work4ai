<!-- source: DeepWiki mcp.deepwiki.com · repo TradeMaster-NTU/TradeMaster · page 7 Tutorials and Examples · fetched 2026-11-12 -->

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

