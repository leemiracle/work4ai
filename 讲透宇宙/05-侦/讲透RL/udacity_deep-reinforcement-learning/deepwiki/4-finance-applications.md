<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/deep-reinforcement-learning · page 4 Finance Applications · fetched 2026-11-13 -->

# Finance Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finance/DRL.ipynb](finance/DRL.ipynb)
- [finance/syntheticChrissAlmgren.py](finance/syntheticChrissAlmgren.py)

</details>



## Purpose and Scope

This document details the application of Deep Reinforcement Learning (DRL) techniques to financial trading problems, specifically focusing on optimal execution of portfolio transactions. It demonstrates how reinforcement learning algorithms, particularly the Deep Deterministic Policy Gradient (DDPG) method, can be used to optimize trading strategies to minimize implementation shortfall when liquidating large volumes of shares. This page does not cover the fundamental concepts of reinforcement learning algorithms, which are covered in [Reinforcement Learning Algorithms](#2).

## Overview of Portfolio Optimization with Deep Reinforcement Learning

The financial application implemented in this repository demonstrates how to use DRL for optimizing the execution of large portfolio transactions. The primary goal is to minimize implementation shortfall (the difference between the ideal implementation of a trading strategy and the actual results) when liquidating a block of shares over a specified time period.

The implementation uses the Almgren and Chriss model as a benchmark and employs DDPG to learn optimal trading strategies.

```mermaid
flowchart TD
    subgraph "Portfolio Optimization with DRL"
        TradingProblem["Trading Problem: 
        Liquidate shares with minimal cost"]
        AC["Almgren-Chriss Model"]
        RL["Deep Reinforcement Learning Approach"]
        
        TradingProblem --> AC
        TradingProblem --> RL
        
        AC --> Benchmark["Benchmark Strategy"]
        RL --> OptimalPolicy["Learned Policy"]
        
        Benchmark --> Compare["Performance Comparison"]
        OptimalPolicy --> Compare
    end
```

Sources: [finance/DRL.ipynb:24-63]()

## The Almgren-Chriss Model for Optimal Liquidation

The Almgren-Chriss model provides a framework for optimizing trade execution by balancing the market impact costs with price risk. This model serves as both a benchmark and the basis for the simulation environment in our reinforcement learning approach.

Key components of the model include:
- Permanent impact: Long-term effect on stock price due to trading
- Temporary impact: Short-term price depression during execution
- Risk aversion parameter: Trader's sensitivity to price volatility
- Utility function: Combines expected cost and variance of cost

```mermaid
flowchart LR
    subgraph "Almgren-Chriss Model"
        E["Expected Cost E(x)"]
        V["Variance V(x)"]
        Lambda["Risk Aversion λ"]
        
        E --> Utility["Utility Function U(x) = E(x) + λV(x)"]
        V --> Utility
        Lambda --> Utility
        
        Utility --> OptimalTradingPath["Optimal Trading Path"]
    end
```

Sources: [finance/DRL.ipynb:108-113](), [finance/syntheticChrissAlmgren.py:222-259]()

## Reinforcement Learning Formulation

### State Representation

The state vector used to represent the environment at time t₍ₖ₎ consists of:
- Log-returns for the previous 6 time steps: `[rₖ₋₅, rₖ₋₄, rₖ₋₃, rₖ₋₂, rₖ₋₁, rₖ]`
- Normalized number of trades remaining: `mₖ = Nₖ/N`
- Normalized number of shares remaining: `iₖ = xₖ/X`

This 8-dimensional state vector captures the history of price movements and remaining inventory.

### Action Definition

The action represents the percentage of remaining shares to sell at the current time step. This approach ensures actions remain in the [0,1] range regardless of the total number of shares.

The number of shares to sell at time t₍ₖ₎ is calculated as:
```
nₖ = aₖ × xₖ
```
where aₖ is the action (percentage) and xₖ is the number of shares remaining.

### Reward Function

The reward function is derived from the utility function in the Almgren-Chriss model. At each time step, the reward is the normalized difference between consecutive utility values:

```
Rₜ = (U_t(x*_t) - U_{t+1}(x*_{t+1})) / U_t(x*_t)
```

This encourages the agent to follow a path that minimizes the implementation shortfall.

Sources: [finance/DRL.ipynb:70-119]()

## Implementation Architecture

The implementation consists of two main components: the simulation environment and the DDPG agent.

```mermaid
flowchart TD
    subgraph "Finance Application Architecture"
        subgraph "MarketEnvironment"
            ACModel["Almgren-Chriss Model"]
            PriceImpact["Price Impact Functions"]
            UtilityCalc["Utility Calculator"]
        end
        
        subgraph "DDPG Agent"
            Actor["Actor Network"]
            Critic["Critic Network"]
            ReplayBuffer["Experience Replay Buffer"]
            OUNoise["Ornstein-Uhlenbeck Noise"]
        end
        
        MarketEnvironment --> |"state"| DDPG
        DDPG --> |"action"| MarketEnvironment
        MarketEnvironment --> |"reward"| DDPG
        
        ACModel --> PriceImpact
        PriceImpact --> UtilityCalc
    end
```

Sources: [finance/DRL.ipynb:189-193](), [finance/syntheticChrissAlmgren.py:32-40]()

### Simulation Environment (MarketEnvironment)

The simulation environment is implemented in the `MarketEnvironment` class in [finance/syntheticChrissAlmgren.py](). It simulates a trading environment with the following features:

1. **Stock Price Dynamics**: Simulates stock prices following a discrete arithmetic random walk
2. **Market Impact**: Implements permanent and temporary market impact functions as defined in the Almgren-Chriss model
3. **State Management**: Tracks the remaining shares, time horizon, and historical log returns
4. **Reward Calculation**: Computes rewards based on the difference in utility functions

Key methods:
- `reset()`: Initializes the environment with given parameters
- `step(action)`: Executes the action and returns the new state, reward, done flag, and info
- `permanentImpact(sharesToSell)`: Calculates the permanent impact on the stock price
- `temporaryImpact(sharesToSell)`: Calculates the temporary impact on the stock price
- `compute_AC_utility(sharesToSell)`: Computes the utility function from the Almgren-Chriss model

```mermaid
classDiagram
    class MarketEnvironment {
        +reset(seed, liquid_time, num_trades, lamb)
        +start_transactions()
        +step(action)
        +permanentImpact(sharesToSell)
        +temporaryImpact(sharesToSell)
        +get_expected_shortfall(sharesToSell)
        +get_AC_expected_shortfall(sharesToSell)
        +get_AC_variance(sharesToSell)
        +compute_AC_utility(sharesToSell)
        +get_trade_list()
        +observation_space_dimension()
        +action_space_dimension()
        +stop_transactions()
    }
```

Sources: [finance/syntheticChrissAlmgren.py:32-287]()

### Configuration Parameters

The simulation environment uses two sets of parameters:

1. **Financial Parameters**: Define the characteristics of the financial market

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| ANNUAL_VOLAT | 0.12 | Annual volatility in stock price |
| BID_ASK_SP | 1/8 | Bid-ask spread |
| DAILY_TRADE_VOL | 5e6 | Average daily trading volume |
| TRAD_DAYS | 250 | Number of trading days in a year |
| DAILY_VOLAT | ANNUAL_VOLAT / √(TRAD_DAYS) | Daily volatility in stock price |
| STARTING_PRICE | 50 | Initial stock price per share |

2. **Almgren-Chriss Model Parameters**: Define the configuration for the optimal execution model

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| TOTAL_SHARES | 1,000,000 | Total number of shares to sell |
| LLAMBDA | 1e-6 | Trader's risk aversion |
| LIQUIDATION_TIME | 60 | Days to sell all shares |
| NUM_N | 60 | Number of trades |
| EPSILON | BID_ASK_SP / 2 | Fixed cost of selling |
| ETA | BID_ASK_SP / (0.01 * DAILY_TRADE_VOL) | Temporary price impact parameter |
| GAMMA | BID_ASK_SP / (0.1 * DAILY_TRADE_VOL) | Permanent price impact parameter |

Sources: [finance/syntheticChrissAlmgren.py:6-26]()

## Training Process

The training process involves using the DDPG algorithm to learn optimal trading strategies. The DDPG agent interacts with the `MarketEnvironment` to learn how to minimize implementation shortfall when liquidating a large block of shares.

```mermaid
sequenceDiagram
    participant Agent as "DDPG Agent"
    participant Env as "MarketEnvironment"
    
    Agent->>Env: Reset environment
    Env->>Agent: Initial state
    
    Env->>Env: start_transactions()
    
    loop For each trading step
        Agent->>Agent: Generate action using Actor
        Agent->>Env: Execute action (sell shares)
        Env->>Env: Update state (price, shares remaining)
        Env->>Env: Calculate reward (utility difference)
        Env->>Agent: Return (state, reward, done, info)
        Agent->>Agent: Store experience in replay buffer
        Agent->>Agent: Update Actor and Critic networks
    end
    
    Env->>Agent: Final implementation shortfall
```

The training loop:
1. Resets the environment at the beginning of each episode
2. For each step in the episode:
   - The agent generates an action using its actor network (with exploration noise)
   - The environment executes the action and returns the new state, reward, done flag, and info
   - The agent stores the experience in its replay buffer and updates its networks
3. After a fixed number of episodes, the agent learns an optimal policy for liquidating shares

Sources: [finance/DRL.ipynb:189-246]()

## Extending the Model

The repository provides a framework that can be extended in several ways:

1. **Custom Reward Functions**: Implement alternative reward functions to potentially achieve lower implementation shortfall than the Almgren-Chriss model
2. **Reward Timing**: Experiment with rewarding the agent at every step versus only at the end of an episode
3. **Price Dynamics**: Implement more realistic price dynamics, such as geometric Brownian motion
4. **Action Mapping**: Try different interpretations of the action, such as making it a function of the trading rate
5. **Additional Market Features**: Incorporate trading fees, market frictions, or other real-world dynamics

Sources: [finance/DRL.ipynb:253-269]()

## Technical Implementation Details

The finance application consists of the following key files:

1. **finance/DRL.ipynb**: Jupyter notebook demonstrating the application of DDPG to the optimal execution problem
2. **finance/syntheticChrissAlmgren.py**: Implementation of the market environment based on the Almgren-Chriss model
3. **finance/ddpg_agent.py** (referenced but not shown): Implementation of the DDPG agent
4. **finance/utils.py** (referenced but not shown): Utility functions for the simulation

The workflow for using this implementation is:
1. Configure the market environment parameters
2. Create instances of the environment and DDPG agent
3. Train the agent over multiple episodes
4. Evaluate the agent's performance against the Almgren-Chriss benchmark

Sources: [finance/DRL.ipynb:147-151](), [finance/DRL.ipynb:189-246]()

---

