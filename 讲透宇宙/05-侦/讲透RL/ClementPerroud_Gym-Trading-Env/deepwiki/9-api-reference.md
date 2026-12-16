<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 9 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/documentation.rst](docs/source/documentation.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



This document provides a comprehensive overview of the Gym-Trading-Env public API. It serves as an entry point to the detailed API documentation for all classes, functions, and modules in the library.

**Scope**: This page covers the high-level organization of the API, relationships between major components, and quick reference summaries. For detailed method signatures, parameters, and examples, see the specific API reference pages listed below.

**Related Pages**:
- For usage patterns and configuration examples, see [Environment Configuration](#5.1)
- For conceptual explanations of trading mechanics, see [Position System](#5.2)
- For customization patterns, see [Customization Guide](#8)

## API Module Organization

The Gym-Trading-Env API is organized into five primary modules, each serving a distinct purpose in the trading environment workflow:

```mermaid
graph TB
    subgraph "gym_trading_env Package"
        ENVIRONMENTS["environments.py<br/>TradingEnv<br/>MultiDatasetTradingEnv"]
        DOWNLOADER["downloader/<br/>download()<br/>EXCHANGE_LIMIT_RATES"]
        RENDERER["renderer/<br/>Renderer"]
        UTILS["utils/<br/>History<br/>Portfolio<br/>TargetPortfolio"]
    end
    
    subgraph "External Interface"
        USER["User Code"]
        GYM["gymnasium.Env"]
    end
    
    USER -->|"gym.make('TradingEnv')"| ENVIRONMENTS
    USER -->|"download()"| DOWNLOADER
    USER -->|"Renderer()"| RENDERER
    
    ENVIRONMENTS -->|"Inherits from"| GYM
    ENVIRONMENTS -->|"Uses"| UTILS
    
    DOWNLOADER -->|"Provides data to"| ENVIRONMENTS
    RENDERER -->|"Loads logs from"| ENVIRONMENTS
    
    style ENVIRONMENTS fill:#e1f5ff
    style UTILS fill:#fff4e1
```

**Sources**: [src/gym_trading_env/environments.py:1-402]()

## Core API Components

The following table summarizes the main classes and functions available in the public API:

| Component | Module | Purpose | Detailed Docs |
|-----------|--------|---------|---------------|
| `TradingEnv` | `environments` | Single-dataset Gymnasium environment for RL trading | [TradingEnv API](#9.1) |
| `MultiDatasetTradingEnv` | `environments` | Multi-dataset environment with automatic dataset rotation | [MultiDatasetTradingEnv API](#9.2) |
| `download()` | `downloader` | Async function to fetch OHLCV data from cryptocurrency exchanges | [Downloader API](#9.3) |
| `EXCHANGE_LIMIT_RATES` | `downloader` | Dictionary of rate limits for supported exchanges | [Downloader API](#9.3) |
| `Renderer` | `renderer` | Flask-based web application for visualizing episode logs | [Renderer API](#9.4) |
| `History` | `utils.history` | Container for tracking historical state across episodes | [Utility Classes](#9.5) |
| `Portfolio` | `utils.portfolio` | Asset valuation and distribution tracking | [Utility Classes](#9.5) |
| `TargetPortfolio` | `utils.portfolio` | Portfolio with target position management | [Utility Classes](#9.5) |

## Environment API Structure

The environment classes follow the Gymnasium API contract and expose the following key interfaces:

```mermaid
graph LR
    subgraph "TradingEnv Class"
        INIT["__init__()<br/>Configuration"]
        RESET["reset()<br/>Returns obs, info"]
        STEP["step(action)<br/>Returns obs, reward,<br/>done, truncated, info"]
        RENDER["render()<br/>Display logs"]
        SAVE["save_for_render()<br/>Serialize episode"]
    end
    
    subgraph "Configuration Parameters"
        DF["df: DataFrame<br/>Market data"]
        POSITIONS["positions: list<br/>Allowed positions"]
        REWARD["reward_function<br/>Custom rewards"]
        FEES["trading_fees<br/>Transaction costs"]
    end
    
    subgraph "State Management"
        HISTORY_API["historical_info<br/>History object"]
        PORTFOLIO_API["_portfolio<br/>TargetPortfolio"]
    end
    
    subgraph "Customization API"
        METRIC["add_metric()<br/>Custom logging"]
        LIMIT["add_limit_order()<br/>Order management"]
    end
    
    INIT -->|"Accepts"| DF
    INIT -->|"Accepts"| POSITIONS
    INIT -->|"Accepts"| REWARD
    INIT -->|"Accepts"| FEES
    
    RESET -->|"Initializes"| HISTORY_API
    RESET -->|"Creates"| PORTFOLIO_API
    
    STEP -->|"Updates"| HISTORY_API
    STEP -->|"Updates"| PORTFOLIO_API
    
    SAVE -->|"Serializes"| HISTORY_API
    
    style INIT fill:#e1f5ff
    style RESET fill:#e1f5ff
    style STEP fill:#e1f5ff
```

**Sources**: [src/gym_trading_env/environments.py:26-308]()

## Function and Reward API

Several functions are exposed for customization and feature engineering:

```mermaid
graph TB
    subgraph "Reward Functions"
        BASIC_REWARD["basic_reward_function(history)<br/>Default log-return reward"]
        CUSTOM_REWARD["Custom reward_function<br/>User-defined"]
    end
    
    subgraph "Dynamic Feature Functions"
        LAST_POS["dynamic_feature_last_position_taken(history)<br/>Returns last position"]
        REAL_POS["dynamic_feature_real_position(history)<br/>Returns current position value"]
        CUSTOM_FEATURE["Custom dynamic features<br/>User-defined"]
    end
    
    subgraph "History Object API"
        HISTORY_ACCESS["history[key, index]<br/>Access historical data"]
        HISTORY_COLUMNS["history.columns<br/>Available keys"]
    end
    
    BASIC_REWARD -->|"Reads from"| HISTORY_ACCESS
    CUSTOM_REWARD -->|"Reads from"| HISTORY_ACCESS
    
    LAST_POS -->|"Reads from"| HISTORY_ACCESS
    REAL_POS -->|"Reads from"| HISTORY_ACCESS
    CUSTOM_FEATURE -->|"Reads from"| HISTORY_ACCESS
    
    style HISTORY_ACCESS fill:#fff4e1
```

**Sources**: [src/gym_trading_env/environments.py:17-24]()

## API Usage Flow

This diagram shows the typical sequence of API calls for a complete training workflow:

```mermaid
sequenceDiagram
    participant User
    participant download
    participant TradingEnv
    participant History
    participant Portfolio
    participant Renderer
    
    User->>download: download(exchange, symbol)
    download-->>User: OHLCV DataFrame
    
    User->>User: Preprocess DataFrame
    
    User->>TradingEnv: gym.make('TradingEnv', df=df, ...)
    TradingEnv-->>User: env instance
    
    User->>TradingEnv: reset()
    TradingEnv->>History: Initialize
    TradingEnv->>Portfolio: Create with initial_position
    TradingEnv-->>User: obs, info
    
    loop Training Loop
        User->>TradingEnv: step(action)
        TradingEnv->>Portfolio: Update position & value
        TradingEnv->>History: Record step data
        TradingEnv-->>User: obs, reward, done, truncated, info
    end
    
    User->>TradingEnv: save_for_render(dir)
    TradingEnv->>History: Serialize to .pkl
    
    User->>Renderer: Renderer(render_logs_dir)
    Renderer-->>User: Flask web app
    
    User->>Renderer: run()
    Renderer-->>User: Interactive charts
```

**Sources**: [src/gym_trading_env/environments.py:163-308]()

## Parameter Categories

The `TradingEnv` initialization parameters are organized into functional categories:

| Category | Parameters | Description |
|----------|------------|-------------|
| **Data** | `df` | Market data DataFrame with OHLCV and features |
| **Trading Rules** | `positions`, `trading_fees`, `borrow_interest_rate` | Position constraints and transaction costs |
| **Portfolio** | `portfolio_initial_value`, `initial_position` | Starting capital and position |
| **Episode Control** | `max_episode_duration`, `windows` | Episode length and observation window size |
| **Customization** | `reward_function`, `dynamic_feature_functions` | Custom reward and feature logic |
| **Logging** | `verbose`, `name`, `render_mode` | Output control and identification |

**Sources**: [src/gym_trading_env/environments.py:79-93]()

## MultiDatasetTradingEnv Extensions

The `MultiDatasetTradingEnv` extends `TradingEnv` with dataset management capabilities:

```mermaid
graph TB
    subgraph "MultiDatasetTradingEnv"
        MULTI_INIT["__init__()<br/>Accepts dataset_dir"]
        NEXT_DATASET["next_dataset()<br/>Selects next file"]
        PREPROCESS["preprocess function<br/>Applied to each dataset"]
        DATASET_TRACKING["dataset_nb_uses<br/>Tracks usage counts"]
    end
    
    subgraph "Dataset Selection Logic"
        GLOB["glob.glob(dataset_dir)<br/>Find all datasets"]
        SELECT["Select least-used dataset<br/>Balanced exploration"]
        LOAD["pd.read_pickle()<br/>Load DataFrame"]
    end
    
    MULTI_INIT -->|"Calls"| GLOB
    GLOB -->|"Returns paths"| DATASET_TRACKING
    
    NEXT_DATASET -->|"Uses"| DATASET_TRACKING
    NEXT_DATASET -->|"Calls"| SELECT
    SELECT -->|"Calls"| LOAD
    LOAD -->|"Applies"| PREPROCESS
    
    style MULTI_INIT fill:#e1f5ff
    style NEXT_DATASET fill:#e1f5ff
```

**Sources**: [src/gym_trading_env/environments.py:309-401]()

## Detailed API Documentation

The complete method signatures, parameters, return values, and examples for each component are available in the following dedicated pages:

### Environment APIs
- **[TradingEnv API](#9.1)**: Complete reference for the single-dataset environment including `reset()`, `step()`, `add_metric()`, and `add_limit_order()`
- **[MultiDatasetTradingEnv API](#9.2)**: Dataset management methods and parameters

### Data and Rendering APIs
- **[Downloader API](#9.3)**: Async download function signature, supported exchanges, and rate limit configuration
- **[Renderer API](#9.4)**: Flask application initialization, configuration, and visualization methods

### Utility APIs
- **[Utility Classes](#9.5)**: `History`, `Portfolio`, and `TargetPortfolio` class references including indexing, valuation, and distribution methods

## Common API Patterns

The following code patterns appear frequently when using the API:

### Pattern 1: Environment Creation
```python
import gymnasium as gym
import gym_trading_env

env = gym.make(
    'TradingEnv',
    df=df,  # Preprocessed DataFrame
    positions=[0, 0.5, 1],  # Allowed positions
    trading_fees=0.001,  # 0.1% fees
    reward_function=custom_reward
)
```

### Pattern 2: History Access
```python
# In reward function or dynamic feature
def my_function(history):
    current_value = history['portfolio_valuation', -1]
    prev_value = history['portfolio_valuation', -2]
    return current_value / prev_value - 1
```

### Pattern 3: Custom Metric Registration
```python
def sharpe_ratio(history):
    returns = np.diff(history['portfolio_valuation'])
    return np.mean(returns) / np.std(returns)

env.add_metric('Sharpe', sharpe_ratio)
```

**Sources**: [src/gym_trading_env/environments.py:26-308](), [docs/source/documentation.rst:1-8]()

---

