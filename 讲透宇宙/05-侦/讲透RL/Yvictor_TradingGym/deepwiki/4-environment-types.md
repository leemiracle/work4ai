<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 4 Environment Types · fetched 2026-12-07 -->

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/envs/__init__.py](trading_env/envs/__init__.py)
- [trading_env/envs/backtest_v1.py](trading_env/envs/backtest_v1.py)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document describes the different types of trading environments available in TradingGym and their intended use cases. The system provides four distinct environment implementations designed for different phases of reinforcement learning development: training and backtesting, each with version variants.

For detailed information about the environment interface methods, see [Environment Interface](#3.1). For data requirements and preparation, see [Working with Data](#6).

## Environment Registry System

TradingGym uses a registry pattern to manage different environment types through the `available_envs_module` list. All environment types are registered in [trading_env/envs/__init__.py:6]() and can be instantiated using the factory function `trading_env.make()`.

```mermaid
graph TD
    Factory["trading_env.make()"] 
    Registry["available_envs_module"]
    
    Registry --> TrainingV0["training_v0"]
    Registry --> TrainingV1["training_v1"] 
    Registry --> BacktestV0["backtest_v0"]
    Registry --> BacktestV1["backtest_v1"]
    
    Factory --> Registry
    
    subgraph "Training Environments"
        TrainingV0
        TrainingV1
    end
    
    subgraph "Backtesting Environments" 
        BacktestV0
        BacktestV1
    end
```

**Available Environment Types:**

| Environment ID | Purpose | Data Selection | Episode Management |
|---------------|---------|----------------|-------------------|
| `training_v0` | RL Training | Random sections | Episodic |
| `training_v1` | RL Training | Random sections | Episodic |
| `backtest_v0` | Strategy Testing | Sequential sections | Continuous |
| `backtest_v1` | Strategy Testing | Sequential sections | Continuous |

Sources: [trading_env/envs/__init__.py:1-6]()

## Training vs Backtesting Paradigms

The fundamental distinction between environment types lies in their data selection strategy and episode management approach.

### Training Environments

Training environments are designed for reinforcement learning agent development. They implement random data section selection to provide diverse training experiences across different market conditions.

```mermaid
flowchart TD
    Reset["env.reset()"]
    RandomSelect["_random_choice_section()"]
    DataPool["Historical Data Pool<br/>Multiple Days"]
    
    Episode["Episode Execution"]
    Step["env.step(action)"]
    Done["Episode Done"]
    
    Reset --> RandomSelect
    RandomSelect --> DataPool
    DataPool --> Episode
    Episode --> Step
    Step --> Step
    Step --> Done
    Done --> Reset
    
    subgraph "Random Selection Logic"
        RandomInt["np.random.randint(date_leng)"]
        BeginPoint["begin_fs.index[random_int]"]
        SectionData["df_section = df.iloc[begin:end]"]
        
        RandomInt --> BeginPoint
        BeginPoint --> SectionData
    end
    
    RandomSelect --> RandomInt
```

Key characteristics of training environments:
- Use `_random_choice_section()` method for data selection
- Each `reset()` call selects a random trading day section
- Episodes terminate when data section is exhausted
- Designed for episodic RL training loops

Sources: [trading_env/envs/training_v1.py:68-76]()

### Backtesting Environments

Backtesting environments process historical data sequentially to evaluate trading strategies across complete datasets. They maintain state between data sections and provide comprehensive transaction analysis.

```mermaid
flowchart TD
    BacktestStart["Backtesting Start"]
    Sequential["_choice_section()"]
    DateRecord["date_record counter"]
    
    SectionProcess["Process Data Section"]
    Step["env.step(action)"]
    SectionDone["Section Complete"]
    
    CheckMore{"More Sections?"}
    BacktestDone["backtest_done = True"]
    Results["Final Results"]
    
    BacktestStart --> Sequential
    Sequential --> DateRecord
    DateRecord --> SectionProcess
    SectionProcess --> Step
    Step --> Step
    Step --> SectionDone
    SectionDone --> CheckMore
    CheckMore -->|Yes| Sequential
    CheckMore -->|No| BacktestDone
    BacktestDone --> Results
    
    subgraph "Sequential Selection Logic"
        SectionInt["section_int = date_record"]
        BeginPoint["begin_fs.index[section_int]"]
        Increment["date_record += 1"]
        
        SectionInt --> BeginPoint
        BeginPoint --> Increment
    end
    
    Sequential --> SectionInt
```

Key characteristics of backtesting environments:
- Use `_choice_section()` method for sequential data processing
- Maintain `date_record` counter to track processing progress
- Set `backtest_done` flag when all data sections are processed
- Provide comprehensive transaction history for analysis

Sources: [trading_env/envs/backtest_v1.py:72-84]()

## Core Environment Interface

Despite their different data selection strategies, all environment types implement the same core interface and trading mechanics.

### Common Class Structure

All environments share the same `trading_env` class structure with identical initialization parameters:

```mermaid
classDiagram
    class trading_env {
        +__init__(env_id, obs_data_len, step_len, df, fee, max_position, deal_col_name, feature_names, return_transaction, fluc_div, gameover_limit)
        +reset() : observations
        +step(action) : observations, reward, done, info
        +render(save) : void
        
        -action_space : 3
        -action_describe : dict
        -obs_len : int
        -feature_len : int
        -observation_space : array
        
        -_long(open_posi, enter_price, current_mkt_position, current_price_mean)
        -_short(open_posi, enter_price, current_mkt_position, current_price_mean)
        -_long_cover(current_price_mean, current_mkt_position)
        -_short_cover(current_price_mean, current_mkt_position)
        -_stayon(current_price_mean, current_mkt_position)
    }
```

### Action Space

All environments use the same discrete action space with three possible actions:

| Action | Value | Description | Implementation |
|--------|-------|-------------|----------------|
| Hold | 0 | Do nothing | `_stayon()` method |
| Long | 1 | Buy/Increase long position | `_long()` method |
| Short | 2 | Sell/Increase short position | `_short()` method |

Sources: [trading_env/envs/training_v1.py:40-43](), [trading_env/envs/backtest_v1.py:40-43]()

### Position Management

Both environment types implement identical position management logic:

```mermaid
stateDiagram-v2
    [*] --> NoPosition : "Initial State"
    
    NoPosition --> LongPosition : "Action 1 (Long)"
    NoPosition --> ShortPosition : "Action 2 (Short)"
    
    LongPosition --> LongPosition : "Action 1 (Increase)"
    LongPosition --> NoPosition : "Action 2 (Cover)"
    LongPosition --> LongPosition : "Action 0 (Hold)"
    
    ShortPosition --> ShortPosition : "Action 2 (Increase)"  
    ShortPosition --> NoPosition : "Action 1 (Cover)"
    ShortPosition --> ShortPosition : "Action 0 (Hold)"
    
    state "Long Position" as LongPosition {
        [*] --> OpenLong : "_long(open_posi=True)"
        OpenLong --> IncreaseLong : "_long(open_posi=False)"
        IncreaseLong --> IncreaseLong : "Repeat Action 1"
        IncreaseLong --> [*] : "_long_cover()"
    }
    
    state "Short Position" as ShortPosition {
        [*] --> OpenShort : "_short(open_posi=True)"
        OpenShort --> IncreaseShort : "_short(open_posi=False)"
        IncreaseShort --> IncreaseShort : "Repeat Action 2"
        IncreaseShort --> [*] : "_short_cover()"
    }
```

Sources: [trading_env/envs/training_v1.py:129-176](), [trading_env/envs/backtest_v1.py:138-184]()

## Version Differences

The codebase includes both v0 and v1 versions of training and backtesting environments. Based on the registry system, all versions are maintained for backward compatibility and potential feature differentiation.

### Environment Selection Guidelines

| Use Case | Recommended Environment | Reason |
|----------|-------------------------|---------|
| RL Agent Training | `training_v1` | Latest training implementation |
| Strategy Backtesting | `backtest_v1` | Latest backtesting implementation |
| Legacy Compatibility | `training_v0`, `backtest_v0` | Backward compatibility |

### Environment Instantiation

```python
# Training environment for RL development
env = trading_env.make(
    env_id='training_v1',
    df=market_data,
    obs_data_len=30,
    step_len=1,
    fee=0.01
)

# Backtesting environment for strategy evaluation  
env = trading_env.make(
    env_id='backtest_v1',
    df=complete_dataset,
    obs_data_len=30,
    step_len=1,
    fee=0.01
)
```

Sources: [trading_env/envs/__init__.py:6]()

## Data Requirements

All environment types require market data in a standardized pandas DataFrame format with specific columns:

### Required Columns

| Column | Type | Description | Usage |
|--------|------|-------------|--------|
| `price` | float | Market price for reward calculation | `deal_col_name` parameter |
| `datetime` | datetime | Timestamp for each data point | Episode identification |
| `serial_number` | int | Daily sequence identifier (0-based) | Day boundary detection |

### Feature Columns

Additional columns specified in `feature_names` parameter are used for agent observations. Common feature columns include:

- `volume`: Trading volume
- Technical indicators
- Market microstructure features

The `serial_number` column is critical for both environment types as it enables day boundary detection used in [trading_env/envs/training_v1.py:59-60]() and [trading_env/envs/backtest_v1.py:60-61]().

Sources: [trading_env/envs/training_v1.py:19-34](), [trading_env/envs/backtest_v1.py:19-34]()

---

