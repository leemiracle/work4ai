<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRL-Meta · page 7 Examples & Tutorials · fetched 2026-11-12 -->

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/Aarons_portfolio_optimization_example.ipynb](examples/Aarons_portfolio_optimization_example.ipynb)
- [examples/FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb](examples/FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb)
- [examples/FinRL_PaperTrading_Demo.ipynb](examples/FinRL_PaperTrading_Demo.ipynb)
- [examples/README.md](examples/README.md)
- [examples/Stock_NeurIPS2018_SB3.ipynb](examples/Stock_NeurIPS2018_SB3.ipynb)
- [examples/run_markowitz_portfolio_optimization.py](examples/run_markowitz_portfolio_optimization.py)
- [examples/run_rl_portfolio_optimization.py](examples/run_rl_portfolio_optimization.py)
- [meta/env_portfolio_allocation/env_portfolio_yahoofinance.py](meta/env_portfolio_allocation/env_portfolio_yahoofinance.py)
- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive guide to the examples and tutorials available in the FinRL-Meta framework. These examples demonstrate practical applications of deep reinforcement learning (DRL) in financial domains, helping users understand how to implement trading strategies, portfolio optimization, and market simulations using the framework.

For information about the underlying environment architecture, see [Environment Layer](#4), and for details about agent implementations, see [Agent Layer](#5).

## Example Types and Organization

FinRL-Meta includes several types of examples that demonstrate different aspects of financial DRL:

| Category | Description | Key Examples |
|----------|-------------|--------------|
| Portfolio Optimization | Examples demonstrating different approaches to portfolio allocation | RL-based and Markowitz optimization |
| Stock Trading | Examples showing how to train agents for stock trading | Single stock, multiple stocks, ensemble methods |
| Paper Trading | Examples connecting trained models to paper trading APIs | Alpaca paper trading integration |
| Benchmarks | Reproduction of research papers as benchmarks | Ensemble strategy from ICAIF 2020 |

### Examples Directory Structure

The examples are primarily located in the `examples/` directory and are organized as follows:

```
examples/
├── README.md                                 # Overview of examples
├── run_rl_portfolio_optimization.py          # RL-based portfolio optimization
├── run_markowitz_portfolio_optimization.py   # Classical Markowitz portfolio optimization
├── FinRL_PaperTrading_Demo.ipynb            # Paper trading with Alpaca
├── FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb  # Ensemble strategy (ICAIF 2020)
├── Stock_NeurIPS2018_SB3.ipynb              # Stock trading example based on NeurIPS 2018
└── Aarons_portfolio_optimization_example.ipynb   # Additional portfolio optimization tutorial
```

Sources: [examples/README.md]()

## Learning Path for Different User Levels

### Diagram: Recommended Learning Path

```mermaid
graph TD
    subgraph "Beginner Level"
        A["Stock_NeurIPS2018_SB3.ipynb"]
        B["run_markowitz_portfolio_optimization.py"]
    end
    
    subgraph "Intermediate Level"
        C["run_rl_portfolio_optimization.py"]
        D["FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb"]
    end
    
    subgraph "Advanced Level"
        E["FinRL_PaperTrading_Demo.ipynb"]
        F["Custom Implementation"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    D --> E
    D --> F
    E --> F
```

Sources: [examples/README.md](), [examples/Stock_NeurIPS2018_SB3.ipynb](), [examples/run_markowitz_portfolio_optimization.py](), [examples/run_rl_portfolio_optimization.py](), [examples/FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb](), [examples/FinRL_PaperTrading_Demo.ipynb]()

## Portfolio Optimization Examples

### RL-based Portfolio Optimization

The `run_rl_portfolio_optimization.py` example demonstrates how to use reinforcement learning to optimize a portfolio of assets. This example:

1. Uses the A2C algorithm from Stable-Baselines3
2. Constructs a portfolio environment with the DOW 30 stocks
3. Trains the agent to learn optimal portfolio weights
4. Evaluates the agent on test data

```mermaid
flowchart TD
    subgraph "run_rl_portfolio_optimization.py"
        A["Data Processing (DataProcessor)"]
        B["Environment Creation (StockPortfolioEnv)"]
        C["Agent Definition (DRLAgent)"]
        D["A2C Model Training"]
        E["Model Evaluation"]
        
        A --> |"price_array, tech_array, turbulence_array"| B
        B --> C
        C --> D
        D --> |"trained_a2c model"| E
    end
```

Key implementation details:
- Uses `DataProcessor` to download and process financial data
- Creates covariance matrices as part of the state representation
- Uses `StockPortfolioEnv` environment for portfolio allocation
- Employs A2C algorithm with custom hyperparameters
- Evaluates the model on historical test data

Sources: [examples/run_rl_portfolio_optimization.py]()

### Markowitz Portfolio Optimization

The `run_markowitz_portfolio_optimization.py` example implements the classical Markowitz mean-variance optimization approach as a baseline for comparison with RL methods. This example:

1. Processes the same data as the RL example
2. Implements a `MarkowitzAgent` class that performs optimization at each step
3. Uses convex optimization via `cvxpy` to solve for optimal weights
4. Compares performance against RL approaches

```mermaid
flowchart TD
    subgraph "run_markowitz_portfolio_optimization.py"
        A["Data Processing (DataProcessor)"]
        B["Environment Creation (StockPortfolioEnv)"]
        C["MarkowitzAgent Creation"]
        D["Optimization at each step"]
        E["Performance Evaluation"]
        
        A --> |"price_array, tech_array, turbulence_array"| B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "MarkowitzAgent Core"
        MA1["Extract mean returns"]
        MA2["Extract covariance matrix"]
        MA3["Setup optimization problem"]
        MA4["Solve for optimal weights"]
        
        MA1 --> MA3
        MA2 --> MA3
        MA3 --> MA4
    end
```

Key implementation details:
- The `MarkowitzAgent` implements the classic portfolio optimization formula: maximize (expected_return - risk_aversion * risk)
- Expected return is calculated as mean_returns @ portfolio_weights
- Risk is calculated as portfolio_weights.T @ cov @ portfolio_weights
- Constraints ensure weights are positive and sum to 1
- The agent makes decisions at each step based on updated market data

Sources: [examples/run_markowitz_portfolio_optimization.py]()

## Stock Trading Examples

### Stock Trading with Stable-Baselines3

The `Stock_NeurIPS2018_SB3.ipynb` notebook demonstrates how to use Stable-Baselines3 to implement stock trading strategies. This notebook:

1. Downloads historical stock data for the Dow 30 stocks
2. Preprocesses the data with technical indicators
3. Sets up a stock trading environment
4. Trains DRL agents using various algorithms
5. Backtests the trained agents' performance

This notebook serves as a good entry point for beginners as it covers the complete workflow from data acquisition to performance evaluation.

Sources: [examples/Stock_NeurIPS2018_SB3.ipynb]()

### Ensemble Strategy Example

The `FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb` notebook reimplements the paper "Deep Reinforcement Learning for Automated Stock Trading: An Ensemble Strategy" presented at ICAIF 2020. This advanced example:

1. Demonstrates an ensemble approach combining multiple DRL algorithms
2. Shows how to handle multiple stocks simultaneously
3. Implements sophisticated backtesting and performance evaluation
4. Compares results against market benchmarks

This notebook is suitable for intermediate users who want to explore more complex trading strategies.

Sources: [examples/FinRL_Ensemble_StockTrading_ICAIF_2020.ipynb]()

## Paper Trading Example

The `FinRL_PaperTrading_Demo.ipynb` notebook shows how to deploy a trained RL agent for paper trading using the Alpaca API. This advanced example:

1. Sets up API connections to Alpaca
2. Implements a PPO agent for trading
3. Demonstrates the Training-Testing-Trading pipeline
4. Shows how to monitor agent performance in near-real-time

```mermaid
sequenceDiagram
    participant User
    participant Agent as "PPO Agent"
    participant Alpaca as "Alpaca Paper Trading API"
    participant Market as "Market Data"
    
    User->>Agent: Configure API keys and parameters
    User->>Agent: Train model
    
    loop During Trading Hours
        Agent->>Alpaca: Request current market data
        Alpaca->>Market: Fetch data
        Market->>Alpaca: Return data
        Alpaca->>Agent: Provide market data
        Agent->>Agent: Predict action
        Agent->>Alpaca: Execute trade
        Alpaca->>Agent: Confirm execution
        Agent->>User: Update performance metrics
    end
```

Key implementation details:
- Uses PPO algorithm implementation
- Connects to Alpaca's paper trading API
- Shows real-time decision making
- Illustrates the complete pipeline from training to deployment

Sources: [examples/FinRL_PaperTrading_Demo.ipynb]()

## Running the Examples

### Prerequisites

Before running the examples, ensure you have the following dependencies installed:

```bash
# Core requirements
pip install -r requirements.txt

# For specific examples
pip install cvxpy  # For Markowitz portfolio optimization
pip install alpaca-trade-api>=2.1.0  # For paper trading
```

The main dependencies include:
- `stable-baselines3` for RL algorithms
- `pandas`, `numpy` for data processing
- `matplotlib` for visualization
- `yfinance` for data acquisition
- `gym` for reinforcement learning environments

Sources: [requirements.txt]()

### Example Execution Flow

```mermaid
graph TD
    subgraph "Execution Flow"
        A["Install Dependencies"]
        B["Download Data"]
        C["Preprocess Data"]
        D["Create Environment"]
        E["Train Model"]
        F["Evaluate Performance"]
        G["Paper Trading (Optional)"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
    end
    
    subgraph "Key Components"
        K1["DataProcessor"]
        K2["Environment Classes"]
        K3["DRLAgent"]
        K4["Trading Pipeline"]
        
        K1 --> K2
        K2 --> K3
        K3 --> K4
    end
```

Sources: [examples/run_rl_portfolio_optimization.py](), [examples/FinRL_PaperTrading_Demo.ipynb]()

## Common Example Patterns

Across the examples, several common patterns emerge that demonstrate the FinRL-Meta architecture:

### Data Processing Pattern

Most examples follow this pattern for data processing:

1. Initialize a `DataProcessor` with data source, date range, and interval
2. Download and preprocess data using the `run()` method
3. Add technical indicators and risk metrics
4. Convert processed data to arrays for the environment

```python
dp = DataProcessor(
    data_source=data_source,
    start_date=start_date,
    end_date=end_date,
    time_interval=time_interval,
)

price_array, tech_array, turbulence_array = dp.run(
    ticker_list, technical_indicator_list, if_vix=True
)
```

Sources: [examples/run_rl_portfolio_optimization.py:42-56]()

### Environment Creation Pattern

The examples typically create environments as follows:

1. Define environment parameters (initial amount, transaction costs, etc.)
2. Create the environment instance with the processed data
3. Split data into training and testing periods

```python
env_kwargs = {
    "hmax": hmax,
    "initial_amount": initial_amount,
    "transaction_cost_pct": transaction_cost_pct,
    "state_space": state_space,
    "stock_dim": stock_dimension,
    "tech_indicator_list": tech_indicator_list,
    "action_space": stock_dimension,
    "reward_scaling": reward_scaling,
}

e_train_gym = StockPortfolioEnv(df=train_df, **env_kwargs)
```

Sources: [examples/run_rl_portfolio_optimization.py:87-102]()

### Agent Training Pattern

Most examples train agents following this pattern:

1. Create a `DRLAgent` with the training environment
2. Get a model with the desired algorithm and hyperparameters
3. Train the model with a specified number of timesteps
4. Save the trained model for later use or evaluation

```python
agent = DRLAgent(env=e_train_gym)
model_a2c = agent.get_model(model_name="a2c", model_kwargs=A2C_PARAMS)
trained_a2c = agent.train_model(
    model=model_a2c, tb_log_name="a2c", total_timesteps=40000
)
```

Sources: [examples/run_rl_portfolio_optimization.py:102-110]()

### Evaluation Pattern

The examples typically evaluate trained models like this:

1. Create a test environment with the test data
2. Use the trained model to make predictions in the test environment
3. Collect performance metrics (returns, Sharpe ratio, etc.)
4. Visualize the results

```python
test_df = data_split(df, start=config.TEST_START_DATE, end=config.TEST_END_DATE)
e_test_gym = StockPortfolioEnv(df=test_df, **env_kwargs)
df_daily_return, df_actions = DRLAgent.DRL_prediction(
    model=trained_a2c,
    environment=e_test_gym,
)
```

Sources: [examples/run_rl_portfolio_optimization.py:113-119]()

## Customizing and Extending Examples

The examples provided in FinRL-Meta are designed to be modular and extensible. Here are some ways to customize them:

1. **Change data sources**: Modify the `data_source` parameter in `DataProcessor` to use different financial data providers like "yahoofinance", "alpaca", "binance", etc.

2. **Modify ticker lists**: Replace the default `DOW_30_TICKER` with custom ticker lists for different markets or sectors.

3. **Adjust time periods**: Change the `start_date` and `end_date` parameters to study different market conditions.

4. **Try different algorithms**: Replace the default RL algorithm (e.g., A2C) with other algorithms like PPO, DDPG, or SAC by changing the `model_name` parameter.

5. **Add custom technical indicators**: Extend the `technical_indicator_list` with additional indicators.

6. **Implement custom reward functions**: Modify the environment classes to use different reward calculations based on specific trading objectives.

Sources: [examples/run_rl_portfolio_optimization.py](), [examples/run_markowitz_portfolio_optimization.py](), [examples/FinRL_PaperTrading_Demo.ipynb]()

## Troubleshooting Common Issues

When running the examples, users might encounter some common issues:

| Issue | Possible Solution |
|-------|-------------------|
| Data download fails | Check internet connection or try a different data source |
| Out of memory errors | Reduce the number of tickers or date range |
| Slow training | Use a smaller dataset or fewer timesteps for initial testing |
| NaN values in data | Ensure proper data preprocessing and handling of missing values |
| Poor agent performance | Tune hyperparameters or try different RL algorithms |

For more complex issues or feature requests, refer to the GitHub repository's issues page or consider contributing to the project.

Sources: [README.md]()

## Additional Resources

For more tutorials and examples beyond those included in the FinRL-Meta repository, refer to:

- The [FinRL-Tutorials](https://github.com/AI4Finance-Foundation/FinRL-Tutorials) repository
- The documentation available on [Read the Docs](https://finrl.readthedocs.io/)
- Publications related to FinRL-Meta, referenced in the README

These resources provide additional context, deeper explanations, and more diverse applications of the FinRL-Meta framework.

Sources: [examples/README.md](), [README.md:20-25]()

---

