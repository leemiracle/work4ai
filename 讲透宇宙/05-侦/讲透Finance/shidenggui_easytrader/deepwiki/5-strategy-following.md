<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 5 Strategy Following · fetched 2026-11-12 -->

# Strategy Following

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [easytrader/follower.py](easytrader/follower.py)
- [easytrader/joinquant_follower.py](easytrader/joinquant_follower.py)
- [easytrader/ricequant_follower.py](easytrader/ricequant_follower.py)
- [easytrader/xq_follower.py](easytrader/xq_follower.py)
- [tests/test_xq_follower.py](tests/test_xq_follower.py)
- [tests/test_xqtrader.py](tests/test_xqtrader.py)

</details>



## Purpose and Scope

This page documents the Strategy Following feature of the easytrader system, which enables users to automatically follow and replicate trading strategies from various quantitative platforms. The feature supports seamless translation of portfolio adjustments from strategy platforms into executable trading commands across different Chinese brokerages.

Strategy Following acts as a bridge between quantitative strategy platforms that generate trading signals and the actual trading accounts where orders are executed. This document covers the architecture, usage, and implementation details of this feature.

Sources: [README.md:9-11](), [easytrader/follower.py:17-27]()

## Architecture Overview

### Strategy Following System Structure

```mermaid
graph TD
    subgraph "Strategy Following System"
        BaseFollower["BaseFollower (Abstract)"] --> JQFollower["JoinQuantFollower"]
        BaseFollower --> RQFollower["RiceQuantFollower"]
        BaseFollower --> XQFollower["XueQiuFollower"]
        
        BaseFollower --> TradeQueue["Trade Command Queue"]
        TradeQueue --> TradeWorker["Trade Worker Thread"]
        
        JQFollower --> StrategyWorkerJQ["Strategy Tracking Worker (JoinQuant)"]
        RQFollower --> StrategyWorkerRQ["Strategy Tracking Worker (RiceQuant)"]
        XQFollower --> StrategyWorkerXQ["Strategy Tracking Worker (XueQiu)"]
        
        StrategyWorkerJQ --> TradeQueue
        StrategyWorkerRQ --> TradeQueue
        StrategyWorkerXQ --> TradeQueue
    end
    
    subgraph "External Platforms"
        JQPlatform["JoinQuant Platform"]
        RQPlatform["RiceQuant Platform"]
        XQPlatform["XueQiu Platform"]
    end
    
    subgraph "Trading Accounts"
        ClientTrader["Client Traders (e.g., Yinhe, Huatai)"]
        WebTrader["Web Traders (e.g., XueQiu)"]
    end
    
    JQFollower <--> JQPlatform
    RQFollower <--> RQPlatform
    XQFollower <--> XQPlatform
    
    TradeWorker --> ClientTrader
    TradeWorker --> WebTrader
```

Sources: [easytrader/follower.py:18-27](), [easytrader/joinquant_follower.py:10-17](), [easytrader/ricequant_follower.py:10-14](), [easytrader/xq_follower.py:15-21]()

### Data Flow Process

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Follower as "Strategy Follower"
    participant Platform as "Strategy Platform"
    participant Queue as "Trade Command Queue"
    participant Worker as "Trade Worker Thread"
    participant Account as "Trading Account"
    
    User->>Follower: follow(users, strategies)
    Follower->>Follower: load_expired_cmd_cache()
    Follower->>Worker: start_trader_thread()
    
    loop Every track_interval seconds
        Follower->>Platform: query_strategy_transaction()
        Platform-->>Follower: return transactions
        
        loop For each transaction
            Follower->>Follower: project_transactions()
            Follower->>Follower: is_cmd_expired()
            Follower->>Queue: trade_queue.put(trade_cmd)
            Follower->>Follower: add_cmd_to_expired_cmds()
        end
    end
    
    loop Until program terminates
        Worker->>Queue: trade_queue.get()
        Worker->>Worker: _execute_trade_cmd()
        Worker->>Account: buy/sell(security, price, amount)
        Account-->>Worker: order response
    end
```

Sources: [easytrader/follower.py:89-98](), [easytrader/follower.py:175-218](), [easytrader/follower.py:345-356]()

## Core Components

### BaseFollower Class

The `BaseFollower` class is the abstract base class that defines the framework for all strategy following implementations. It provides:

1. Authentication with strategy platforms
2. Strategy tracking and transaction processing
3. Trade command queue management
4. Trade execution with configurable parameters such as slippage

Key attributes and methods:

| Method | Purpose |
|--------|---------|
| `login(user, password, **kwargs)` | Authenticates with the strategy platform |
| `follow(users, strategies, ...)` | Main method to start following strategies |
| `track_strategy_worker(strategy, name, interval)` | Worker thread that polls for strategy updates |
| `trade_worker(users, expire_seconds, ...)` | Worker thread that executes trade commands |
| `query_strategy_transaction(strategy)` | Retrieves transactions from the strategy platform |
| `extract_transactions(history)` | Extracts transaction data from platform response |
| `project_transactions(transactions, ...)` | Normalizes transaction data to internal format |
| `_execute_trade_cmd(trade_cmd, users, ...)` | Executes a trade command on user accounts |

Sources: [easytrader/follower.py:18-27](), [easytrader/follower.py:39-59](), [easytrader/follower.py:89-113]()

### Transaction and Command Processing

The system handles transactions in a standardized format with the following fields:

```
{
    "strategy": "strategy_id",
    "strategy_name": "Strategy Name",
    "action": "buy" or "sell",
    "stock_code": "sh600000" or "sz000001",
    "amount": 100,              # Number of shares
    "price": 10.5,              # Price per share
    "datetime": datetime object # When the signal was generated
}
```

Transaction processing involves:

1. Fetching transactions from the strategy platform
2. Converting them to the internal format
3. Checking if they've been processed before (using command cache)
4. Adding valid commands to the trade queue
5. Executing commands with appropriate parameters (e.g., slippage)

Sources: [easytrader/follower.py:191-211](), [easytrader/follower.py:250-343]()

## Platform Implementations

### JoinQuant Follower

JoinQuantFollower implements BaseFollower for the JoinQuant platform, a popular quantitative trading platform in China.

Key features:
- Authenticates with JoinQuant's web platform
- Extracts transactions from JoinQuant's backtesting or live trading systems
- Converts JoinQuant's stock code format (e.g., `123456.XSHG`) to easytrader's format (e.g., `sh123456`)

Usage example:
```python
# Create JoinQuantFollower and authenticate
follower = easytrader.use('jq')
follower.login(user='username', password='password')

# Start following a strategy
follower.follow(
    users=[client_trader],           # easytrader user objects to execute trades
    strategies=['https://www.joinquant.com/algorithm/live/index?backtestId=xxx'],
    track_interval=10,               # Check for new transactions every 10 seconds
    trade_cmd_expire_seconds=120     # Ignore transactions older than 120 seconds
)
```

Sources: [easytrader/joinquant_follower.py:10-137]()

### RiceQuant Follower

RiceQuantFollower implements BaseFollower for the RiceQuant platform, another quantitative trading platform.

Key features:
- Uses RiceQuant's API client for authentication
- Extracts daily trades from RiceQuant's systems
- Similar stock code conversion as JoinQuantFollower

Usage example:
```python
# Create RiceQuantFollower and authenticate
follower = easytrader.use('rq')
follower.login(user='username', password='password')

# Start following a strategy
follower.follow(
    users=[client_trader],           # easytrader user objects to execute trades
    run_id=['strategy_run_id'],      # RiceQuant run IDs
    track_interval=10,               # Check for new transactions every 10 seconds
    trade_cmd_expire_seconds=120     # Ignore transactions older than 120 seconds
)
```

Sources: [easytrader/ricequant_follower.py:10-119]()

### XueQiu Follower

XueQiuFollower implements BaseFollower for the XueQiu platform, which is both a social investment platform and a trading platform.

Key features:
- Uses cookie-based authentication
- Can calculate assets based on portfolio net value
- Supports adjusting sell amounts based on actual holdings
- Handles weight-based portfolio adjustments (XueQiu's model)

Usage example:
```python
# Create XueQiuFollower and authenticate
follower = easytrader.use('xq')
follower.login(cookies='your-cookies-string')

# Start following a strategy
follower.follow(
    users=[client_trader],           # easytrader user objects to execute trades
    strategies=['ZH123456'],         # XueQiu portfolio codes
    total_assets=100000,             # Total assets for position sizing
    adjust_sell=True,                # Adjust sell amounts based on actual holdings
    track_interval=10,               # Check for new transactions every 10 seconds
    trade_cmd_expire_seconds=120     # Ignore transactions older than 120 seconds
)
```

Sources: [easytrader/xq_follower.py:15-249]()

## Advanced Features

### Command Caching

The system maintains a cache of executed commands to prevent re-executing the same commands if the program is restarted. This is controlled by the `cmd_cache` parameter in the `follow` method.

```python
follower.follow(
    users=user,
    strategies=strategy,
    cmd_cache=True  # Enable command caching
)
```

The cache is stored in a file named `cmd_cache.pk` using Python's pickle module.

Sources: [easytrader/follower.py:128-132](), [easytrader/follower.py:96-98]()

### Order Execution Control

Several parameters control how orders are executed:

| Parameter | Purpose |
|-----------|---------|
| `trade_cmd_expire_seconds` | Ignores transactions older than this many seconds |
| `entrust_prop` | Sets order type ('limit' or 'market') |
| `send_interval` | Delay between executing orders (useful to ensure sells complete before buys) |
| `slippage` | Adjusts price to account for market slippage (e.g., 0.05 for 5% slippage) |

Sources: [easytrader/follower.py:96-113](), [easytrader/follower.py:115-126]()

### Slippage Handling

Slippage is the difference between the expected price of a trade and the actual price at which the trade is executed. The system allows configuring slippage to simulate real-world trading conditions:

```python
follower.follow(
    users=user,
    strategies=strategy,
    slippage=0.05  # 5% slippage
)
```

For buy orders, the price is increased by the slippage percentage, and for sell orders, the price is decreased, simulating worst-case execution scenarios.

Sources: [easytrader/follower.py:115-126](), [tests/test_xq_follower.py:67-131]()

## Usage Examples

### Basic Strategy Following

```python
import easytrader

# Create a trader to execute orders
trader = easytrader.use('ht')  # Huatai Securities
trader.prepare('ht_config.json')

# Create a follower for JoinQuant
follower = easytrader.use('jq')
follower.login(user='username', password='password')

# Start following a strategy
follower.follow(
    users=trader,
    strategies='https://www.joinquant.com/algorithm/live/index?backtestId=xxx',
    track_interval=10
)
```

### Following Multiple Strategies with Multiple Traders

```python
import easytrader

# Create multiple traders
trader1 = easytrader.use('ht')
trader1.prepare('ht_config1.json')

trader2 = easytrader.use('yh')
trader2.prepare('yh_config.json')

# Create a XueQiu follower
follower = easytrader.use('xq')
follower.login(cookies='your-cookies-string')

# Follow multiple strategies with multiple traders
follower.follow(
    users=[trader1, trader2],
    strategies=['ZH123456', 'ZH789012'],
    total_assets=[100000, 200000],  # Different assets for each strategy
    adjust_sell=True,
    track_interval=10
)
```

Sources: [easytrader/follower.py:89-113](), [easytrader/joinquant_follower.py:33-80](), [easytrader/xq_follower.py:49-121]()

## Implementation Details

### The Strategy Following Workflow

```mermaid
flowchart TD
    A["User calls follower.follow()"] --> B["Initialize follower parameters"]
    B --> C["Load expired command cache (if enabled)"]
    
    C --> D["Start trade worker thread"]
    C --> E["Create strategy worker threads"]
    
    E --> F["Strategy worker polls platform"]
    F --> G{"New transactions?"}
    G -->|"Yes"| H["Process transactions"]
    G -->|"No"| F
    
    H --> I["Normalize to internal format"]
    I --> J{"Command expired?"}
    J -->|"No"| K["Add to trade queue"]
    J -->|"Yes"| F
    K --> L["Add to expired commands cache"]
    L --> F
    
    D --> M["Trade worker waits for commands"]
    M --> N["Get command from queue"]
    N --> O["Check expiration and validity"]
    O --> P{"Valid?"}
    P -->|"Yes"| Q["Apply slippage adjustment"]
    P -->|"No"| M
    
    Q --> R["Execute on trading account(s)"]
    R --> M
```

Sources: [easytrader/follower.py:89-113](), [easytrader/follower.py:175-218](), [easytrader/follower.py:345-356]()

### Command Expiration Handling

Commands are considered expired if:

1. The time difference between the command generation time and the current time exceeds `trade_cmd_expire_seconds`
2. The command has been previously executed (identified by a combination of strategy name, stock code, action, amount, price, and datetime)

```python
def is_cmd_expired(self, cmd):
    key = self.generate_expired_cmd_key(cmd)
    return key in self.expired_cmds

def generate_expired_cmd_key(cmd):
    return "{}_{}_{}_{}_{}_{}".format(
        cmd["strategy_name"],
        cmd["stock_code"],
        cmd["action"],
        cmd["amount"],
        cmd["price"],
        cmd["datetime"],
    )
```

Sources: [easytrader/follower.py:221-237](), [easytrader/follower.py:263-276]()

## Troubleshooting and Limitations

### Common Issues

1. **Authentication Failures**: Different platforms have different authentication methods. For example, XueQiu requires cookies while JoinQuant and RiceQuant use username/password.

2. **Transaction Parsing Errors**: If the strategy platform changes its API or response format, the follower may fail to extract transactions correctly.

3. **Order Execution Failures**: Orders may fail to execute due to insufficient funds, price limits, market closure, etc. The system logs these failures but continues processing.

### Handling Execution Failures

If an order fails to execute, the system catches the `TradeError` exception, logs the error, and continues processing other commands. The failed command is still marked as executed to prevent repeated attempts.

```python
try:
    response = getattr(user, trade_cmd["action"])(**args)
except exceptions.TradeError as e:
    trader_name = type(user).__name__
    err_msg = "{}: {}".format(type(e).__name__, e.args)
    logger.error(
        "%s 执行 策略 [%s] 指令(股票: %s 动作: %s 数量: %s 价格(考虑滑点): %s 指令产生时间: %s) 失败, 错误信息: %s",
        trader_name,
        trade_cmd["strategy_name"],
        trade_cmd["stock_code"],
        trade_cmd["action"],
        trade_cmd["amount"],
        actual_price,
        trade_cmd["datetime"],
        err_msg,
    )
```

Sources: [easytrader/follower.py:317-332]()

## Integration with Other easytrader Components

The Strategy Following feature integrates with other easytrader components primarily through the trader objects passed to the `follow` method. These can be any trader object from easytrader (Client Traders or Web Traders) that implements the basic trading methods (`buy`, `sell`).

The system is designed to work with multiple trader objects simultaneously, allowing a single strategy to be executed across multiple accounts, potentially with different brokers.

Sources: [easytrader/follower.py:89-113](), [easytrader/follower.py:250-343]()

---

