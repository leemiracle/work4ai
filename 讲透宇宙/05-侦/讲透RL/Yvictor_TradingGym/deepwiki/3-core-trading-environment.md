<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 3 Core Trading Environment · fetched 2026-12-07 -->

# Core Trading Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/__init__.py](trading_env/__init__.py)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document covers the main trading environment implementation that forms the heart of the TradingGym framework. It focuses on the `trading_env` class and its core mechanisms for processing market data, managing positions, and providing a reinforcement learning interface.

For information about different environment types and their specific use cases, see [Environment Types](#4). For details on the factory system and environment registry, see [Architecture Overview](#1.1).

## Environment Class Structure

The core trading environment is implemented in the `trading_env` class located in [trading_env/envs/training_v1.py:12-384](). This class provides the standard reinforcement learning interface while managing complex trading logic internally.

```mermaid
classDiagram
    class trading_env {
        +__init__(env_id, obs_data_len, step_len, df, fee, max_position, deal_col_name, feature_names)
        +reset() observation
        +step(action) observation, reward, done, info
        +render(save=False)
        -_random_choice_section() df_section
        -_long(open_posi, enter_price, current_mkt_position, current_price_mean)
        -_short(open_posi, enter_price, current_mkt_position, current_price_mean)
        -_long_cover(current_price_mean, current_mkt_position)
        -_short_cover(current_price_mean, current_mkt_position)
        -_stayon(current_price_mean, current_mkt_position)
        -_gen_trade_color(ind) color_tuple
        -_plot_trading()
        
        +action_space: int
        +action_describe: dict
        +observation_space: ndarray
        +df: DataFrame
        +price: ndarray
        +obs_features: ndarray
        +posi_arr: ndarray
        +reward_arr: ndarray
        +transaction_details: DataFrame
    }
    
    class make_function {
        +make(env_id, obs_data_len, step_len, df, fee, deal_col_name, feature_names) trading_env
    }
    
    make_function --> trading_env : creates
```

**Sources:** [trading_env/envs/training_v1.py:12-384](), [trading_env/__init__.py:8-26]()

## Data Flow and Processing Pipeline

The trading environment processes market data through a structured pipeline that transforms raw DataFrame input into observations suitable for reinforcement learning agents.

```mermaid
flowchart TD
    subgraph "Input Processing"
        DF["pandas DataFrame<br/>with price, volume, datetime, serial_number"]
        SECTION["_random_choice_section()"]
        SAMPLE["df_sample<br/>single day segment"]
    end
    
    subgraph "Feature Extraction"
        PRICE["price array<br/>from deal_col_name"]
        OBS_FEAT["obs_features array<br/>from feature_names"]
        ARRAYS["Internal State Arrays<br/>posi_arr, reward_arr, etc."]
    end
    
    subgraph "Observation Window"
        WINDOW["step_st:step_st+obs_len<br/>sliding window"]
        OBS_STATE["obs_state"]
        OBS_POSI["obs_posi"]
        OBS_REWARD["obs_reward"]
        CONCAT["np.concatenate()<br/>if return_transaction=True"]
        OBS_RETURN["final observation"]
    end
    
    DF --> SECTION
    SECTION --> SAMPLE
    SAMPLE --> PRICE
    SAMPLE --> OBS_FEAT
    PRICE --> ARRAYS
    OBS_FEAT --> ARRAYS
    
    ARRAYS --> WINDOW
    WINDOW --> OBS_STATE
    WINDOW --> OBS_POSI
    WINDOW --> OBS_REWARD
    OBS_STATE --> CONCAT
    OBS_POSI --> CONCAT
    OBS_REWARD --> CONCAT
    CONCAT --> OBS_RETURN
```

The environment extracts features from specified columns using the `feature_names` parameter and maintains multiple parallel arrays tracking positions, rewards, and price information. The observation window slides forward by `step_len` positions on each step.

**Sources:** [trading_env/envs/training_v1.py:78-126](), [trading_env/envs/training_v1.py:185-269]()

## Action Space and Position Management

The trading environment implements a discrete action space with three possible actions, processed through a sophisticated position management system.

```mermaid
flowchart TD
    subgraph "Action Space"
        A0["Action 0<br/>'do nothing'"]
        A1["Action 1<br/>'long'"]
        A2["Action 2<br/>'short'"]
    end
    
    subgraph "Position State Checks"
        CURR_POS["current_mkt_position<br/>from posi_arr"]
        MAX_CHECK["position vs max_position"]
        SIGN_CHECK["position sign check"]
    end
    
    subgraph "Position Actions"
        LONG["_long()<br/>open/increase long position"]
        SHORT["_short()<br/>open/increase short position"]
        LONG_COVER["_long_cover()<br/>close long position"]
        SHORT_COVER["_short_cover()<br/>close short position"]
        STAYON["_stayon()<br/>maintain position"]
    end
    
    subgraph "State Updates"
        POSI_UPD["posi_arr update"]
        PRICE_MEAN["price_mean_arr update"]
        REWARD_UPD["reward_arr calculation"]
        VAR_UPD["posi_variation_arr update"]
        ENTRY_UPD["posi_entry_cover_arr update"]
    end
    
    A0 --> CURR_POS
    A1 --> CURR_POS
    A2 --> CURR_POS
    
    CURR_POS --> MAX_CHECK
    CURR_POS --> SIGN_CHECK
    
    A1 --> LONG
    A1 --> SHORT_COVER
    A2 --> SHORT
    A2 --> LONG_COVER
    A0 --> STAYON
    
    LONG --> POSI_UPD
    SHORT --> POSI_UPD
    LONG_COVER --> POSI_UPD
    SHORT_COVER --> POSI_UPD
    STAYON --> POSI_UPD
    
    POSI_UPD --> PRICE_MEAN
    POSI_UPD --> REWARD_UPD
    POSI_UPD --> VAR_UPD
    POSI_UPD --> ENTRY_UPD
```

The action processing logic implements several key rules:
- Actions are constrained by `max_position` limits
- Action 1 (long) on a short position triggers short covering
- Action 2 (short) on a long position triggers long covering
- Position entry vs. increase is tracked separately
- All position changes update multiple parallel tracking arrays

**Sources:** [trading_env/envs/training_v1.py:177-256](), [trading_env/envs/training_v1.py:129-176]()

## Reward Calculation System

The environment implements a dual reward system combining fluctuating (unrealized) and realized rewards with transaction fees.

| Reward Component | Description | Calculation |
|------------------|-------------|-------------|
| `reward_fluctuant_arr` | Unrealized P&L from position changes | `(price - price_mean) * position - abs(position) * fee` |
| `reward_makereal_arr` | Realized P&L flag | Set to 1 when positions are closed |
| `reward_arr` | Final reward | `reward_fluctuant * reward_makereal` |

```mermaid
flowchart TD
    subgraph "Price Tracking"
        CURR_PRICE["current price<br/>from price array"]
        PRICE_MEAN["price_mean_arr<br/>average entry price"]
        PRICE_DIFF["price - price_mean"]
    end
    
    subgraph "Position Tracking"
        POSITION["current position<br/>from posi_arr"]
        POS_SIGN["position direction<br/>long: +1, short: -1"]
    end
    
    subgraph "Reward Components"
        FLUC_CALC["fluctuant reward<br/>(price_diff * position) - (abs(position) * fee)"]
        REAL_FLAG["makereal flag<br/>1 when position closed"]
        FINAL_REWARD["final reward<br/>fluctuant * makereal"]
    end
    
    subgraph "Fee Application"
        FEE["transaction fee<br/>applied on all position changes"]
        FEE_CALC["fee * abs(position_change)"]
    end
    
    CURR_PRICE --> PRICE_DIFF
    PRICE_MEAN --> PRICE_DIFF
    PRICE_DIFF --> FLUC_CALC
    POSITION --> FLUC_CALC
    POS_SIGN --> FLUC_CALC
    
    FEE --> FEE_CALC
    FEE_CALC --> FLUC_CALC
    
    FLUC_CALC --> FINAL_REWARD
    REAL_FLAG --> FINAL_REWARD
```

The reward system tracks both unrealized profits (fluctuating rewards) and realized profits when positions are closed. Fees are deducted from all position changes, making the reward calculation realistic for trading scenarios.

**Sources:** [trading_env/envs/training_v1.py:93-96](), [trading_env/envs/training_v1.py:256-257](), [trading_env/envs/training_v1.py:161-171]()

## Episode Management and Termination

The environment manages episode boundaries based on data availability and provides comprehensive transaction details upon completion.

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "trading_env"
    participant Data as "df_sample"
    
    Agent->>Env: "reset()"
    Env->>Env: "_random_choice_section()"
    Env->>Data: "select random day segment"
    Env->>Agent: "initial observation"
    
    loop "Episode Steps"
        Agent->>Env: "step(action)"
        Env->>Env: "check step_st + obs_len + step_len >= len(price)"
        
        alt "Episode Continues"
            Env->>Env: "process action"
            Env->>Env: "update observations"
            Env->>Agent: "obs, reward, False, info"
        else "Episode Done"
            Env->>Env: "force close all positions"
            Env->>Env: "create transaction_details DataFrame"
            Env->>Env: "join df_sample with transaction_details"
            Env->>Agent: "obs, reward, True, full_info"
        end
    end
```

When an episode terminates, the environment automatically closes all open positions and creates a comprehensive `transaction_details` DataFrame containing position history, price means, rewards, and other trading metadata.

**Sources:** [trading_env/envs/training_v1.py:206-228](), [trading_env/envs/training_v1.py:68-76]()

## Visualization and Rendering System

The environment provides a sophisticated matplotlib-based rendering system that visualizes price action, positions, rewards, and trading signals in real-time.

```mermaid
flowchart TD
    subgraph "Render Setup"
        RENDER_CALL["render()"]
        STYLE["matplotlib dark_background"]
        SUBPLOTS["3 subplot layout<br/>price, positions/rewards, features"]
    end
    
    subgraph "Plot Components"
        PRICE_PLOT["price line plot<br/>ax.plot()"]
        TRADE_SCATTER["trade entry/exit markers<br/>ax.scatter()"]
        OBS_BOX["observation window rectangle<br/>patches.Rectangle()"]
        REWARD_FILL["reward fill areas<br/>ax2.fill_between()"]
        POSI_FILL["position fill areas<br/>ax2.fill_between()"]
        FEAT_PLOT["feature plots<br/>ax3.plot()"]
    end
    
    subgraph "Color System"
        TRADE_COLORS["_gen_trade_color()<br/>entry vs cover colors"]
        FEAT_COLORS["feature color gradient<br/>yellow to cyan"]
        REWARD_COLORS["positive/negative reward colors"]
    end
    
    RENDER_CALL --> STYLE
    STYLE --> SUBPLOTS
    SUBPLOTS --> PRICE_PLOT
    SUBPLOTS --> TRADE_SCATTER
    SUBPLOTS --> OBS_BOX
    SUBPLOTS --> REWARD_FILL
    SUBPLOTS --> POSI_FILL
    SUBPLOTS --> FEAT_PLOT
    
    TRADE_SCATTER --> TRADE_COLORS
    FEAT_PLOT --> FEAT_COLORS
    REWARD_FILL --> REWARD_COLORS
```

The rendering system uses a three-panel layout displaying price action with trade markers, position/reward overlays, and feature visualizations. The system supports both interactive display and file saving for analysis.

**Sources:** [trading_env/envs/training_v1.py:333-382](), [trading_env/envs/training_v1.py:284-331](), [trading_env/envs/training_v1.py:273-283]()

---

