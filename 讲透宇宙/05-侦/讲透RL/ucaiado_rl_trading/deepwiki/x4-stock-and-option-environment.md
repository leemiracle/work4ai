<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · extra page Stock and Option Environment · fetched 2026-12-07 -->

# Stock and Option Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market_gym/envs/stockn_option/__init__.py](market_gym/envs/stockn_option/__init__.py)
- [market_gym/envs/stockn_option/environment.py](market_gym/envs/stockn_option/environment.py)

</details>



This document covers the `StcknOptEnv` environment implementation for stock and option trading simulations within the market_gym framework. This environment provides agents with market state information and facilitates trading interactions for equity and derivative instruments.

For information about the interest rate trading environment, see [Interest Rate Environment](#3.2.2). For the broader environment system architecture, see [Environment System](#3.2).

## Overview

The `StcknOptEnv` class implements a trading environment specifically designed for stock and option markets. It extends the base `Env` class and provides market state sensing, agent state management, and performance logging capabilities for equity trading simulations.

```mermaid
graph TB
    Env["Env<br/>(Base Class)"]
    StcknOptEnv["StcknOptEnv<br/>(Stock & Option Environment)"]
    RewardFunc["RewardFunc<br/>(PnL-based rewards)"]
    BvmfFileMatching["BvmfFileMatching<br/>(Order matching engine)"]
    
    Env --> StcknOptEnv
    StcknOptEnv --> RewardFunc
    StcknOptEnv --> BvmfFileMatching
    
    StcknOptEnv --> sense["sense()<br/>(Market state)"]
    StcknOptEnv --> reset_agent_state["_reset_agent_state()<br/>(Initialize agent)"]
    StcknOptEnv --> update_agent_pnl["_update_agent_pnl()<br/>(Update P&L)"]
    StcknOptEnv --> log_trial["log_trial()<br/>(Performance logging)"]
```

Sources: [market_gym/envs/stockn_option/environment.py:65-95]()

## Environment Initialization

The `StcknOptEnv` constructor accepts the same parameters as the base environment class but configures itself specifically for stock and option trading.

| Parameter | Type | Description |
|-----------|------|-------------|
| `l_fname` | list | Container zip files for simulation data |
| `l_instrument` | list | List of instruments to be simulated |
| `NextStopTime` | NextStopTime | Synchronization object for market books |
| `s_main_intrument` | string | Primary instrument being traded |
| `i_idx` | integer | Starting file index (optional) |
| `s_log_fname` | string | Log file name (optional) |

The environment automatically configures a PnL-based reward function upon initialization:

```python
self.reward_fun = RewardFunc()
self.reward_fun.set_func('pnl')
self.s_rwd_fun = 'pnl'
```

Sources: [market_gym/envs/stockn_option/environment.py:70-95]()

## Market State Representation

The `sense` method provides comprehensive market state information to agents. This method constructs a detailed view of the current market conditions across all instruments.

```mermaid
graph LR
    agent["Agent"]
    sense["sense()"]
    
    subgraph "Market Data Sources"
        order_book["Order Book<br/>(BvmfFileMatching)"]
        book_stats["Book Statistics<br/>(OFI, Delta OFI, etc.)"]
    end
    
    subgraph "Market State Components"
        mid_prices["Mid Prices<br/>(d_mid)"]
        spreads["Spreads<br/>(d_spread)"]
        tob["Top of Book<br/>(d_book)"]
        ofi["Order Flow Imbalance<br/>(d_ofi)"]
        delta_ofi["Delta OFI<br/>(d_delta_ofi)"]
        ratios["Bid/Ask Ratios<br/>(d_ratio)"]
        sizes["Order Sizes<br/>(d_size)"]
        agent_orders["Agent Orders<br/>(d_best_prices)"]
    end
    
    agent --> sense
    sense --> order_book
    sense --> book_stats
    
    order_book --> mid_prices
    order_book --> spreads
    order_book --> tob
    book_stats --> ofi
    book_stats --> delta_ofi
    order_book --> ratios
    order_book --> sizes
    agent --> agent_orders
```

Sources: [market_gym/envs/stockn_option/environment.py:116-203]()

### Market State Dictionary Structure

The `sense` method returns a comprehensive dictionary containing:

| Key | Description | Data Type |
|-----|-------------|-----------|
| `midPrice` | Mid prices for all instruments | dict |
| `spread` | Bid-ask spreads in basis points | dict |
| `TOB` | Top of book (best bid/ask prices and quantities) | dict |
| `OFI` | Order flow imbalance statistics | dict |
| `dOFI` | Delta order flow imbalance | dict |
| `ratio` | Bid-ask quantity ratios | dict |
| `size` | Order sizes at best prices | dict |
| `agentOrders` | Agent's current best bid/ask prices | dict |
| `HighLow` | High-low price statistics | dict |
| `deltaMid2` | Mid-price changes | dict |

Sources: [market_gym/envs/stockn_option/environment.py:184-202]()

## Agent State Management

The environment maintains state information for each agent, including position tracking and performance metrics.

### Agent State Reset

The `_reset_agent_state` method initializes default values for agent state tracking:

```python
d_rtn = {'Pnl': 0., 'OFI_Pnl': 0., 'Rwrd_Pnl': 0., 'Agent': agent,
         'best_bid': False, 'best_offer': False}
```

### PnL Updates

The `_update_agent_pnl` method is designed to update agent profit and loss calculations, though the current implementation returns a placeholder value of 0.

Sources: [market_gym/envs/stockn_option/environment.py:96-114]()

## Performance Logging and Analytics

The `log_trial` method provides comprehensive performance tracking and analytics for completed trading sessions.

```mermaid
graph TD
    log_trial["log_trial()"]
    
    subgraph "Performance Metrics"
        pnl_stats["PnL Statistics<br/>(min, max, MDD, percentiles)"]
        duration_stats["Duration Statistics<br/>(min, max, avg)"]
        position_data["Position Data<br/>(trades, quantities)"]
        reward_data["Reward Tracking<br/>(total reward)"]
    end
    
    subgraph "Data Processing"
        filter_outliers["filterout_outliers()<br/>(Remove outlier data points)"]
        mdd_calc["MDD Calculation<br/>(Maximum drawdown)"]
        trade_adjustment["Trade Adjustment<br/>(Exclude initial positions)"]
    end
    
    subgraph "Output"
        json_log["JSON Log File<br/>(results_*.json)"]
        trial_data["Trial Data<br/>(Environment storage)"]
    end
    
    log_trial --> pnl_stats
    log_trial --> duration_stats
    log_trial --> position_data
    log_trial --> reward_data
    
    pnl_stats --> filter_outliers
    filter_outliers --> mdd_calc
    position_data --> trade_adjustment
    
    mdd_calc --> json_log
    trade_adjustment --> json_log
    log_trial --> trial_data
```

Sources: [market_gym/envs/stockn_option/environment.py:205-334]()

### Logged Performance Metrics

The environment tracks and logs the following key performance indicators:

| Metric Category | Specific Metrics |
|-----------------|------------------|
| **PnL Analysis** | Final PnL, minimum, maximum, maximum drawdown, first value |
| **Duration Statistics** | Last duration, maximum, minimum, average |
| **Position Tracking** | Current positions, total trades by instrument |
| **Risk Metrics** | Risk model parameters, spread settings |
| **Learning Parameters** | Alpha, gamma, epsilon, reward function, decay function |

### Data Filtering

The environment uses the `filterout_outliers` function to clean performance data by grouping values by minute intervals, helping to reduce noise in performance analytics.

Sources: [market_gym/envs/stockn_option/environment.py:37-58](), [market_gym/envs/stockn_option/environment.py:225-250]()

## Integration with Market Infrastructure

The `StcknOptEnv` integrates seamlessly with the broader market_gym infrastructure:

- **Order Matching**: Uses `BvmfFileMatching` for realistic order execution
- **Reward Calculation**: Leverages `RewardFunc` for flexible reward schemes  
- **Base Functionality**: Inherits core environment capabilities from `Env`
- **Agent Interface**: Provides standardized market sensing and state management

The environment is registered and accessible through the standard market_gym environment factory system.

Sources: [market_gym/envs/stockn_option/__init__.py:11](), [market_gym/envs/stockn_option/environment.py:18-23]()

---

