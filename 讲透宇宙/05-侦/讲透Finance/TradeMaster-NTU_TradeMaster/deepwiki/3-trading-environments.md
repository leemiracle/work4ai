<!-- source: DeepWiki mcp.deepwiki.com · repo TradeMaster-NTU/TradeMaster · page 3 Trading Environments · fetched 2026-11-12 -->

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

