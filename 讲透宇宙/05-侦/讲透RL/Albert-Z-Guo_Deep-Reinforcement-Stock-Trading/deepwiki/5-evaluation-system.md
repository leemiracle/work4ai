<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · page 5 Evaluation System · fetched 2026-11-13 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluate.py](evaluate.py)

</details>



## Purpose and Scope

The Evaluation System provides a comprehensive framework for testing and analyzing the performance of trained reinforcement learning agents on historical stock data. This system loads pre-trained models, simulates trading decisions over a specified time period, and generates detailed performance metrics and visualizations to assess agent effectiveness.

The evaluation system is designed for backtesting trained agents on out-of-sample data to validate their trading strategies. For information about training agents, see [Training System](#4). For details about the visualization outputs, see [Visualizations and Analysis](#7).

## Command-Line Interface

The evaluation system is accessed through the `evaluate.py` script, which accepts the following command-line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_to_load` | `DQN_ep10` | Name of the saved model to evaluate |
| `stock_name` | `^GSPC_2018` | Stock symbol and time period for evaluation |
| `initial_balance` | `50000` | Starting portfolio balance for simulation |
| `window_size` | `10` | Number of days for state observation window |

Example usage:
```bash
python3 evaluate.py --model_to_load=DDPG_ep20 --stock_name=^GSPC_2018
```

Sources: [evaluate.py:12-17](), [README.md:40-50]()

## Evaluation Pipeline Architecture

### System Components Overview

```mermaid
graph TB
    CLI["evaluate.py CLI Interface"] --> PARSER["Argument Parser"]
    PARSER --> LOADER["Model Loader"]
    LOADER --> AGENT["Agent Instance"]
    
    DATA["Stock Price Data"] --> STATE_GEN["State Generator"]
    STATE_GEN --> AGENT
    
    AGENT --> SIM["Trading Simulator"]
    SIM --> PORTFOLIO["Portfolio Tracker"]
    PORTFOLIO --> METRICS["Performance Metrics"]
    
    METRICS --> LOGGER["Logging System"]
    METRICS --> VIZ["Visualization Generator"]
    
    subgraph "Saved Models"
        MODELS["saved_models/ Directory"]
    end
    
    subgraph "Data Sources"
        CSV["data/ CSV Files"]
    end
    
    subgraph "Outputs"
        LOGS["logs/ Directory"]
        PLOTS["Performance Plots"]
    end
    
    LOADER --> MODELS
    DATA --> CSV
    LOGGER --> LOGS
    VIZ --> PLOTS
```

The evaluation system integrates with multiple components: it loads agents from [Model Persistence](#6), processes data through [Core Components](#3), and generates outputs via [Visualizations and Analysis](#7).

Sources: [evaluate.py:28](), [evaluate.py:55-56]()

### Evaluation Workflow

```mermaid
flowchart TD
    START["evaluate.py Execution"] --> ARGS["Parse CLI Arguments"]
    ARGS --> MODEL_NAME["Extract model_name from model_to_load"]
    MODEL_NAME --> IMPORT["importlib.import_module(f'agents.{model_name}')"]
    
    IMPORT --> CONFIG["Configure Logging"]
    CONFIG --> RETRY_LOOP["Retry Loop (portfolio_return == 0)"]
    
    RETRY_LOOP --> INIT_AGENT["Initialize Agent with is_eval=True"]
    INIT_AGENT --> LOAD_DATA["stock_close_prices(stock_name)"]
    LOAD_DATA --> INIT_STATE["generate_combined_state(0, window_size, ...)"]
    
    INIT_STATE --> TRADING_LOOP["Trading Loop (t=1 to trading_period)"]
    
    TRADING_LOOP --> PREDICT["Agent Prediction"]
    PREDICT --> ACTION_SELECT["Action Selection"]
    ACTION_SELECT --> EXECUTE["Execute Trading Action"]
    EXECUTE --> UPDATE_STATE["Update Portfolio State"]
    UPDATE_STATE --> LOG_STEP["Log Transaction Details"]
    LOG_STEP --> NEXT_STEP{"t < trading_period?"}
    
    NEXT_STEP -->|Yes| TRADING_LOOP
    NEXT_STEP -->|No| EVALUATE["evaluate_portfolio_performance()"]
    
    EVALUATE --> CHECK_RETURN{"portfolio_return > 0?"}
    CHECK_RETURN -->|No| RETRY_LOOP
    CHECK_RETURN -->|Yes| DISPLAY{"display == True?"}
    
    DISPLAY -->|Yes| VISUALIZE["plot_all(stock_name, agent)"]
    DISPLAY -->|No| END["Evaluation Complete"]
    VISUALIZE --> END
```

Sources: [evaluate.py:54-89](), [evaluate.py:90-94]()

## Agent Action Execution

The evaluation system implements specific trading actions that mirror real-world portfolio management:

### Action Dictionary and Execution

```mermaid
graph LR
    ACTION_DICT["action_dict = {0: 'Hold', 1: 'Hold', 2: 'Sell'}"] --> DECISION["Action Decision"]
    
    DECISION --> HOLD["action == 0: hold()"]
    DECISION --> BUY["action == 1: buy(t)"]
    DECISION --> SELL["action == 2: sell(t)"]
    
    HOLD --> LOG_HOLD["logging.info('Hold')"]
    
    BUY --> CHECK_BALANCE["agent.balance > stock_prices[t]"]
    CHECK_BALANCE --> EXECUTE_BUY["agent.balance -= stock_prices[t]<br/>agent.inventory.append(stock_prices[t])<br/>agent.buy_dates.append(t)"]
    EXECUTE_BUY --> LOG_BUY["logging.info('Buy: ${:.2f}')"]
    
    SELL --> CHECK_INVENTORY["len(agent.inventory) > 0"]
    CHECK_INVENTORY --> EXECUTE_SELL["agent.balance += stock_prices[t]<br/>bought_price = agent.inventory.pop(0)<br/>profit = stock_prices[t] - bought_price"]
    EXECUTE_SELL --> LOG_SELL["logging.info('Sell: ${:.2f} | Profit: ${:.2f}')"]
```

The system enforces realistic trading constraints: buy orders are only executed if sufficient balance exists, and sell orders require inventory holdings.

Sources: [evaluate.py:25](), [evaluate.py:30-47](), [evaluate.py:77-79]()

## Performance Tracking and Metrics

### Portfolio State Management

The evaluation system maintains comprehensive portfolio state throughout the simulation:

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| `previous_portfolio_value` | `len(agent.inventory) * stock_prices[t] + agent.balance` | Baseline for return calculation |
| `current_portfolio_value` | Updated after each action | Current total portfolio worth |
| `return_rates` | `(current - previous) / previous` | Step-wise return calculation |
| `portfolio_values` | Appended each step | Historical portfolio tracking |

Sources: [evaluate.py:72](), [evaluate.py:81-83]()

### Model-Specific Action Processing

The system handles different agent architectures through conditional logic:

```mermaid
graph TB
    AGENT_TYPE{"model_name == 'DDPG'?"}
    
    AGENT_TYPE -->|Yes| DDPG_FLOW["actions = agent.act(state, t)<br/>action = np.argmax(actions)"]
    AGENT_TYPE -->|No| DQN_FLOW["actions = agent.model.predict(state)[0]<br/>action = agent.act(state)"]
    
    DDPG_FLOW --> EXECUTE_ACTION["Execute Trading Action"]
    DQN_FLOW --> EXECUTE_ACTION
    
    EXECUTE_ACTION --> LOG_EXPLORATION["Log if action != np.argmax(actions)"]
```

This architecture allows the evaluation system to work seamlessly with both policy-gradient (DDPG) and value-based (DQN/DDQN) agents.

Sources: [evaluate.py:61-69](), [evaluate.py:76]()

## Logging and Output Generation

### Logging Configuration

The system implements comprehensive logging to track evaluation progress:

```python
logging.basicConfig(
    filename=f'logs/{model_name}_evaluation_{stock_name}.log',
    filemode='w',
    format='[%(asctime)s.%(msecs)03d %(filename)s:%(lineno)3s] %(message)s',
    datefmt='%m/%d/%Y %H:%M:%S',
    level=logging.INFO
)
```

### Stationary Case Handling

The evaluation includes a retry mechanism to handle cases where agents produce no portfolio movement:

```python
portfolio_return = 0
while portfolio_return == 0:  # hack to avoid stationary case
    # ... run evaluation simulation
    if done:
        portfolio_return = evaluate_portfolio_performance(agent, logging)
```

This ensures meaningful evaluation results by retrying if the agent's strategy results in zero portfolio movement.

Sources: [evaluate.py:48-51](), [evaluate.py:53-54](), [evaluate.py:87-88]()

## Integration with Utility Functions

The evaluation system leverages several utility functions from the core system:

- `stock_close_prices(stock_name)`: Loads historical price data
- `generate_combined_state()`: Creates state representations for agents
- `evaluate_portfolio_performance()`: Calculates comprehensive performance metrics
- `plot_all()`: Generates complete visualization suite

These functions are documented in detail in [Core Components](#3) and [Visualizations and Analysis](#7).

Sources: [evaluate.py:9](), [evaluate.py:56](), [evaluate.py:58](), [evaluate.py:71](), [evaluate.py:88](), [evaluate.py:93]()

---

