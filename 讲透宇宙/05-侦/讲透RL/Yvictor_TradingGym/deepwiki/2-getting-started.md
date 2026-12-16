<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)
- [trading_env/test/__main__.py](trading_env/test/__main__.py)

</details>



This document guides you through installing TradingGym and creating your first reinforcement learning trading environment. You'll learn how to set up the basic dependencies, load market data, create a trading environment, and run your first trading simulation.

For detailed information about the different types of environments available, see [Environment Types](#4). For comprehensive API documentation, see [API Reference](#7).

## Installation Process

TradingGym can be installed directly from the source repository. The installation process involves cloning the repository and installing the package along with its dependencies.

### Installation Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to Directory"]
    B --> C["Run setup.py install"]
    C --> D["Dependencies Installed"]
    
    D --> E["pandas"]
    D --> F["numpy"] 
    D --> G["matplotlib"]
    D --> H["colour"]
    
    E --> I["trading_env Package Ready"]
    F --> I
    G --> I  
    H --> I
    
    I --> J["Import trading_env"]
    J --> K["Ready to Create Environments"]
```

### Installation Commands

```bash
git clone https://github.com/Yvictor/TradingGym.git
cd TradingGym
python setup.py install
```

The `setup.py` file defines the core dependencies that will be automatically installed:

| Dependency | Purpose |
|------------|---------|
| `pandas` | Market data manipulation and DataFrame operations |
| `numpy` | Numerical computations and array operations |
| `matplotlib` | Rendering trading charts and visualizations |
| `colour` | Color management for visualization components |

Sources: [setup.py:9-12](), [README.md:9-14]()

## Basic Usage Workflow

The core workflow involves importing the `trading_env` module, preparing market data, creating an environment instance, and interacting with it through the standard reinforcement learning interface.

### Environment Creation and Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant trading_env as "trading_env.make()"
    participant Environment as "TradingEnvironment"
    participant Data as "pandas.DataFrame"
    
    User->>Data: "Load market data (CSV/HDF5)"
    User->>trading_env: "make(env_id='training_v1', df=data, ...)"
    trading_env->>Environment: "Create environment instance"
    trading_env-->>User: "Return env object"
    
    User->>Environment: "reset()"
    Environment-->>User: "initial_observation"
    
    loop "Trading Steps"
        User->>Environment: "step(action)"
        Environment->>Environment: "Process action, update position"
        Environment->>Environment: "Calculate rewards"
        Environment-->>User: "(observation, reward, done, info)"
        
        alt "Visualization"
            User->>Environment: "render()"
            Environment-->>User: "Display trading chart"
        end
    end
```

Sources: [README.md:17-46](), [trading_env/test/__main__.py:9-28]()

## Your First Trading Environment

Here's a complete example that demonstrates the essential steps to create and use a trading environment:

### Data Preparation

First, load your market data into a pandas DataFrame. TradingGym expects specific column formats:

```python
import pandas as pd
import trading_env
import numpy as np

# Load market data (CSV or HDF5 format)
df = pd.read_csv('trading_env/test/data/SGXTWsample.csv', 
                 index_col=0, parse_dates=['datetime'])
```

The DataFrame should contain these essential columns:
- `datetime`: Timestamp for each data point
- `Price`: Primary price column for reward calculations  
- `Volume`: Trading volume
- Market microstructure data: `Ask_price`, `Bid_price`, `Ask_deal_vol`, `Bid_deal_vol`
- Additional features: `Bid/Ask_deal`, `Updown`

### Environment Configuration

Create a trading environment using the `trading_env.make()` factory function:

```python
env = trading_env.make(
    env_id='training_v1',           # Environment type
    obs_data_len=256,               # Observation window length
    step_len=128,                   # Step size for rolling window
    df=df,                          # Market data DataFrame
    fee=0.1,                        # Transaction fee per trade
    max_position=5,                 # Maximum position size
    deal_col_name='Price',          # Column for reward calculation
    feature_names=['Price', 'Volume',   # Features for observations
                   'Ask_price', 'Bid_price',
                   'Ask_deal_vol', 'Bid_deal_vol',
                   'Bid/Ask_deal', 'Updown'],
    fluc_div=100.0                  # Normalization factor (optional)
)
```

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_id` | str | Environment version ('training_v1', 'backtest_v1', etc.) |
| `obs_data_len` | int | Length of observation window (number of data points) |
| `step_len` | int | Rolling window step size |
| `df` | DataFrame | Market data with required columns |
| `fee` | float | Transaction fee charged per trade |
| `max_position` | int | Maximum allowed position size |
| `deal_col_name` | str | Column name used for reward calculations |
| `feature_names` | list | List of column names to include in observations |

### Running the Environment

Once created, interact with the environment using the standard RL interface:

```python
# Initialize the environment
obs = env.reset()

# Run trading steps
for i in range(500):
    # Choose action: 0=hold, 1=buy, 2=sell
    action = np.random.randint(3)  # Random action for demo
    
    # Take step in environment
    observation, reward, done, info = env.step(action)
    
    # Optional: render trading chart
    env.render()
    
    # Check if episode is complete
    if done:
        break

# Access transaction details
transaction_details = env.transaction_details
```

### Action Space and Rewards

The environment uses a discrete action space with three actions:

| Action | Value | Description |
|--------|-------|-------------|
| Hold | 0 | No position change |
| Buy | 1 | Increase position by 1 share |
| Sell | 2 | Decrease position by 1 share |

Rewards are calculated based on:
- **Fluctuating rewards**: Unrealized P&L from position changes
- **Realized rewards**: P&L from closing positions
- **Transaction fees**: Deducted from rewards when trading

Sources: [README.md:17-46](), [trading_env/test/__main__.py:9-28](), [README.md:99-101]()

## Environment State and Observations

The environment provides observations as numpy arrays containing the selected features over the specified observation window. Each observation represents a sliding window of historical market data.

### Observation Structure

```mermaid
flowchart LR
    subgraph "Market Data"
        A["DataFrame with all columns"]
    end
    
    subgraph "Feature Selection"
        B["feature_names filter"]
        C["Selected columns only"]
    end
    
    subgraph "Window Processing"
        D["obs_data_len window"]
        E["Rolling window of size obs_data_len"]
    end
    
    subgraph "Agent Observation"
        F["numpy array shape: (obs_data_len, num_features)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

The observation array dimensions are:
- **Rows**: `obs_data_len` (time steps in the window)
- **Columns**: Number of features specified in `feature_names`

Sources: [README.md:47-48](), [README.md:58-64]()

## Next Steps

After completing this basic setup, you can:

1. **Explore different environment types**: See [Environment Types](#4) for training vs backtesting environments
2. **Implement your own agent**: Replace random actions with your trading strategy
3. **Analyze results**: Use the `transaction_details` DataFrame and `render()` method
4. **Work with your own data**: See [Working with Data](#6) for data requirements and preparation

For comprehensive examples including backtesting workflows and advanced usage patterns, see [Examples and Use Cases](#8).

Sources: [README.md:79-122](), [README.md:312-331]()

---

