<!-- source: DeepWiki mcp.deepwiki.com · repo sadighian/crypto-rl · page 4 Trading Environments · fetched 2026-12-07 -->

# Trading Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_trading/README.md](gym_trading/README.md)
- [gym_trading/__init__.py](gym_trading/__init__.py)
- [gym_trading/envs/README.md](gym_trading/envs/README.md)

</details>



## Purpose and Scope

This document details the OpenAI Gym trading environments implemented in the crypto-rl codebase. These environments enable reinforcement learning agents to interact with simulated cryptocurrency markets, learning trading strategies through trial and error. The environments handle state representation, action execution, and reward calculation within a standardized framework.

For information about the broker system that manages orders and positions, see [Broker System](#4.4). For details on how agents interact with these environments, see [Reinforcement Learning Agents](#6).

Sources: [gym_trading/envs/README.md:4-7](), [gym_trading/README.md:5-7]()

## Environment Architecture Overview

The trading environments in crypto-rl extend OpenAI's Gym framework, providing a standardized interface for reinforcement learning agents to interact with simulated cryptocurrency markets. These environments follow the Partially Observable Markov Decision Process (POMDP) paradigm, where agents receive observations, take actions, and receive rewards based on their trading performance.

```mermaid
classDiagram
    class "BaseEnvironment" {
        +reset()
        +step(action)
        +render()
        +map_action_to_broker()
        +calculate_reward(reward_type)
        +_load_and_process_data()
    }
    
    class "MarketMaker" {
        +map_action_to_broker(action)
        +_create_position_features()
        +id = "market-maker-v0"
    }
    
    class "TrendFollowing" {
        +map_action_to_broker(action)
        +_create_position_features()
        +id = "trend-following-v0"
    }
    
    "BaseEnvironment" <|-- "MarketMaker"
    "BaseEnvironment" <|-- "TrendFollowing"
```

**Environment Class Hierarchy**

Sources: [gym_trading/envs/README.md:9-15](), [gym_trading/__init__.py:1-18]()

### Base Environment

The base environment (`base_env.py`) serves as the foundation for all trading environments. It implements common functionality required by all trading environments:

1. Data loading and pre-processing
2. Integration with the broker system
3. Common attributes and methods required by the OpenAI Gym interface
4. Various reward calculation methods
5. Observation space normalization

The base environment handles market data observation, action execution through the broker, and reward calculation based on trading performance.

Sources: [gym_trading/envs/README.md:10-32]()

### Environment Registration

The environments are registered with OpenAI Gym to enable standardized creation using Gym's `gym.make()` API:

```mermaid
graph TD
    subgraph "Environment Registration"
        A["gym.envs.registration.register()"]
        B["TrendFollowing Environment<br>ID: trend-following-v0"]
        C["MarketMaker Environment<br>ID: market-maker-v0"]
        
        A --> B
        A --> C
    end
```

**Environment Registration Process**

Sources: [gym_trading/__init__.py:6-18]()

## Environment Types

The codebase implements two specialized trading environments, each designed for a specific trading strategy:

### Market Maker Environment

The Market Maker environment (`market_maker.py`) is designed for training agents that use **limit orders** to trade cryptocurrencies. In market making strategies, the agent attempts to profit from the bid-ask spread by placing limit orders on both sides of the market.

Key features:
- Focused on limit order placement
- Rewards based on realized PnL in FIFO order
- Handles partial executions by using average execution price for PnL calculations

Sources: [gym_trading/envs/README.md:41-47](), [gym_trading/README.md:12-13]()

### Trend Following Environment

The Trend Following environment (`trend_following.py`) is designed for training agents that use **market orders** to trade cryptocurrencies. In trend following strategies, the agent attempts to identify directional price movements ("price jumps") and profit from them.

Key features:
- Focused on market order execution
- Rewards based on realized PnL using the current midpoint price
- Designed to identify and capitalize on directional price movements

Sources: [gym_trading/envs/README.md:34-39](), [gym_trading/README.md:10-11]()

## Agent-Environment Interaction

The following diagram illustrates how reinforcement learning agents interact with the trading environments:

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "Environment" as E
    participant "Broker" as B
    
    Note over A,B: Initialization
    A->>E: reset()
    E->>A: initial_observation
    
    Note over A,B: Trading Loop
    loop Each step
        A->>E: step(action)
        E->>E: map_action_to_broker(action)
        E->>B: Execute order
        B->>B: Process order
        B->>E: Execution results
        E->>E: calculate_reward()
        E->>E: generate_next_observation()
        E->>A: observation, reward, done, info
    end
```

**Agent-Environment Interaction Flow**

Sources: [gym_trading/envs/README.md:4-7]()

## Key Components

### Observation Space

The observation space represents the state of the market and the agent's position. Features are normalized using z-score normalization, with outliers above +/-10 clipped to ensure numerical stability.

The observation space includes:
- Market data features (price, volume, etc.)
- Position features (current inventory, etc.)
- Technical indicators (if configured)

Sources: [gym_trading/envs/README.md:28-29]()

### Action Space

The action space differs between the environments:

- **Market Maker**: Actions typically represent different limit order placement strategies
- **Trend Following**: Actions typically represent market order decisions (buy, sell, or hold)

### Reward Functions

The environments support multiple reward function types:

1. **'default'**: Inventory count × change in midpoint price returns
2. **'default_with_fills'**: Default reward + closed trade PnL
3. **'realized_pnl'**: Change in realized PnL between time steps
4. **'differential_sharpe_ratio'**: Based on the differential Sharpe ratio
5. **'asymmetrical'**: Extended default reward with additional rewards for favorable executions
6. **'trade_completion'**: Rewards generated per completed round-trip trade

Sources: [gym_trading/envs/README.md:15-27]()

### Environment-Broker Integration

The trading environments interact with the broker system to execute trades and manage positions:

```mermaid
graph TD
    subgraph "Trading Environment"
        EO["map_action_to_broker()"]
        ER["calculate_reward()"]
    end
    
    subgraph "Broker System"
        BO["broker.add(order)"]
        BR["broker.remove(order)"]
        BP["broker.get_unrealized_pnl()"]
        BF["broker.flatten_inventory()"]
        PO["position.add(order)"]
        PR["position.remove(order)"]
    end
    
    EO --> BO
    ER --> BP
    BO --> PO
    BR --> PR
```

**Environment-Broker Interaction**

Sources: [gym_trading/envs/README.md:29-32](), [gym_trading/README.md:17-19]()

## Environment Usage Flow

The following diagram illustrates the complete workflow of using the trading environments within the crypto-rl system:

```mermaid
graph LR
    subgraph "Data Pipeline"
        DP["DataPipeline"]
        FE["Feature CSV Files"]
    end
    
    subgraph "Environment Setup"
        BE["BaseEnvironment"]
        MM["MarketMaker"]
        TF["TrendFollowing"]
    end
    
    subgraph "Agent Interaction"
        AG["DQN Agent"]
        RST["env.reset()"]
        STP["env.step(action)"]
        RWD["env.calculate_reward()"]
    end
    
    subgraph "Broker System"
        BK["Broker"]
        POS["Position"]
    end
    
    FE --> DP
    DP --> BE
    BE --> MM
    BE --> TF
    MM --> RST
    TF --> RST
    RST --> AG
    AG --> STP
    STP --> RWD
    STP --> BK
    BK --> POS
    RWD --> AG
```

**Complete Environment Usage Flow**

Sources: [gym_trading/README.md:8-13]()

## Summary

The trading environments in crypto-rl provide a standardized interface for reinforcement learning agents to learn trading strategies in cryptocurrency markets. The two specialized environments—Market Maker and Trend Following—are designed for different trading approaches, with the former focused on limit orders and the latter on market orders. These environments handle observation generation, action execution through the broker system, and reward calculation based on trading performance.

By extending the OpenAI Gym framework, these environments enable seamless integration with various reinforcement learning algorithms and frameworks, providing a flexible platform for developing and testing cryptocurrency trading strategies.

Sources: [gym_trading/envs/README.md:1-47](), [gym_trading/README.md:1-19]()

---

