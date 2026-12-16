<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 3 Core API · fetched 2026-11-12 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage.md](docs/usage.md)
- [easytrader/__init__.py](easytrader/__init__.py)
- [easytrader/api.py](easytrader/api.py)

</details>



This page documents the main API functions and entry points for easytrader, which serve as the primary interface for users to interact with the library. The Core API provides factory methods that instantiate various trader implementations based on the specified broker or platform type. For details on specific trader implementations, see [Trader Types](#4).

## Overview of API Entry Points

Easytrader provides two main entry points in its API:

1. `use()` - Creates trader instances for specific brokers
2. `follower()` - Creates follower instances for strategy platforms

These functions serve as factory methods that abstract away the complexity of instantiating specific trader implementations, allowing users to easily switch between different brokers or platforms.

```mermaid
graph TD
    subgraph "Core API Entry Points"
        use["easytrader.use()"]
        follower["easytrader.follower()"]
    end
    
    subgraph "Trader Implementations"
        use --> client["Client Traders"]
        use --> web["Web Traders"]
        use --> miniqmt["MiniqmtTrader"]
    end
    
    subgraph "Follower Implementations"
        follower --> jq["JoinQuantFollower"]
        follower --> rq["RiceQuantFollower"]
        follower --> xq_follow["XueQiuFollower"]
    end
    
    client --> yh["YHClientTrader"]
    client --> ht["HTClientTrader"]
    client --> gj["GJClientTrader"]
    client --> wk["WKClientTrader"]
    client --> htzq["HTZQClientTrader"]
    client --> gf["GFClientTrader"]
    client --> universal["UniversalClientTrader"]
    client --> ths["ClientTrader"]
    
    web --> xq["XueQiuTrader"]
```

Sources: [easytrader/api.py:17-86](), [easytrader/api.py:89-113]()

## The `use()` Function

The `use()` function is the primary entry point for creating trader instances. It takes a broker identifier and returns an appropriate trader object.

### Signature

```python
def use(broker, debug=False, **kwargs)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `broker` | str | Broker identifier (e.g., 'xq', 'ht_client', 'gj_client') |
| `debug` | bool | Controls display of debug logs (default: False) |
| `**kwargs` | dict | Additional parameters passed to trader constructors |

### Returns

Returns an instance of a trader class specific to the requested broker.

### Supported Brokers

| Broker Identifier | Description | Class Returned |
|-------------------|-------------|---------------|
| 'xq', '雪球' | XueQiu web platform | XueQiuTrader |
| 'yh_client', '银河客户端' | Yinhe client | YHClientTrader |
| 'ht_client', '华泰客户端' | Huatai client | HTClientTrader |
| 'wk_client', '五矿客户端' | Wukuang client | WKClientTrader |
| 'htzq_client', '海通证券客户端' | Haitong client | HTZQClientTrader |
| 'gj_client', '国金客户端' | Guojin client | GJClientTrader |
| 'gf_client', '广发客户端' | Guangfa client | GFClientTrader |
| 'universal_client', '通用同花顺客户端' | Universal Tonghuashun client | UniversalClientTrader |
| 'ths', '同花顺客户端' | Tonghuashun client | ClientTrader |
| 'miniqmt' | Miniature Quant Trading platform | MiniqmtTrader |

### Example Usage

```python
import easytrader

# Create a XueQiu trader instance
xq_user = easytrader.use('xq')
xq_user.prepare('xq.json')

# Create a Huatai client trader with debug logs enabled
ht_user = easytrader.use('ht_client', debug=True)
ht_user.prepare(user='username', password='password', comm_password='comm_password')
```

Sources: [easytrader/api.py:17-86](), [docs/usage.md:5-44]()

## The `follower()` Function

The `follower()` function creates strategy follower instances that can replicate trading strategies from various platforms.

### Signature

```python
def follower(platform, **kwargs)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `platform` | str | Platform identifier (e.g., 'jq', 'rq', 'xq') |
| `**kwargs` | dict | Additional parameters passed to follower constructors |

### Returns

Returns an instance of a follower class specific to the requested platform.

### Supported Platforms

| Platform Identifier | Description | Class Returned |
|--------------------|-------------|---------------|
| 'rq', 'ricequant', '米筐' | RiceQuant platform | RiceQuantFollower |
| 'jq', 'joinquant', '聚宽' | JoinQuant platform | JoinQuantFollower |
| 'xq', 'xueqiu', '雪球' | XueQiu platform | XueQiuFollower |

### Example Usage

```python
import easytrader

# Create a JoinQuant follower
jq_follower = easytrader.follower('jq')
jq_follower.login(user='username', password='password')

# Create a trader to follow
user = easytrader.use('xq')
user.prepare('xq.json')

# Follow strategies
jq_follower.follow(users=user, strategies=['strategies_link'])
```

Sources: [easytrader/api.py:89-113](), [docs/usage.md:93-105]()

## API Structure and Relationships

The following diagram illustrates the structure of the Core API and how the various classes relate to each other:

```mermaid
classDiagram
    class easytrader {
        +use(broker, debug, **kwargs)
        +follower(platform, **kwargs)
    }
    
    class IClientTrader {
        <<interface>>
        +app
        +main
        +config
        +connect(exe_path)
        +wait(seconds)
        +refresh()
        +is_exist_pop_dialog()
    }
    
    class WebTrader {
        <<abstract>>
        +read_config(path)
        +prepare(config_file, user, password)
        +autologin()
        +login()
        +balance
        +position
        +entrust
        +do(params)
    }
    
    class BaseFollower {
        <<abstract>>
        +login()
        +follow(users, strategies)
        +query_strategy_transaction()
        +trade_worker()
    }
    
    class ClientTrader {
        +connect(exe_path)
        +balance()
        +position()
        +buy(security, price, amount)
        +sell(security, price, amount)
        +cancel_entrust(entrust_no)
    }
    
    class XueQiuTrader {
        +portfolio_code
        +portfolio_market
        +cookies
        +autologin()
        +get_balance()
        +get_position()
        +adjust_weight()
    }
    
    class JoinQuantFollower {
        +login()
        +follow()
    }
    
    class RiceQuantFollower {
        +login()
        +follow()
    }
    
    class XueQiuFollower {
        +login()
        +follow()
        +calculate_assets()
        +extract_transactions()
    }
    
    easytrader --|> IClientTrader: creates
    easytrader --|> WebTrader: creates
    easytrader --|> BaseFollower: creates
    
    IClientTrader <|.. ClientTrader
    WebTrader <|-- XueQiuTrader
    BaseFollower <|-- JoinQuantFollower
    BaseFollower <|-- RiceQuantFollower
    BaseFollower <|-- XueQiuFollower
```

## Common API Methods

All trader instances created by `use()` share a common set of methods, though the exact implementation may vary depending on the trader type. The following are the most commonly used methods:

### Preparation Methods

| Method | Description |
|--------|-------------|
| `prepare(user=None, password=None, ...)` | Prepares the trader by setting up authentication |
| `connect(exe_path)` | Connects to a client application (client traders only) |

### Account Information Methods

| Method | Description | Return Example |
|--------|-------------|----------------|
| `balance` | Gets account balance information | List of balance dictionaries |
| `position` | Gets current positions | List of position dictionaries |
| `today_entrusts` | Gets orders for the current day | List of entrust dictionaries |
| `today_trades` | Gets trades for the current day | List of trade dictionaries |

### Trading Methods

| Method | Description | Parameters | Return |
|--------|-------------|------------|--------|
| `buy` | Places a buy order | security, price, amount | Entrust dictionary |
| `sell` | Places a sell order | security, price, amount | Entrust dictionary |
| `cancel_entrust` | Cancels an order | entrust_no | Success message |
| `auto_ipo` | Automatically applies for new IPO stocks | None | Success message |
| `refresh` | Refreshes data | None | None |

### Example Usage Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "easytrader.api"
    participant Trader as "Trader Instance"
    participant Platform as "Trading Platform"
    
    User->>API: use('broker_name')
    API-->>User: trader_instance
    User->>Trader: prepare('config.json') or prepare(user='...', password='...')
    Trader->>Platform: Login
    Platform-->>Trader: Authentication result
    
    Note over User,Platform: After successful login
    
    User->>Trader: balance
    Trader->>Platform: Request balance
    Platform-->>Trader: Balance data
    Trader-->>User: Formatted balance data
    
    User->>Trader: buy('600000', price=10.0, amount=100)
    Trader->>Platform: Submit buy order
    Platform-->>Trader: Order result
    Trader-->>User: Order information
    
    User->>Trader: refresh()
    Trader->>Platform: Refresh data
    Platform-->>Trader: Updated data
```

Sources: [docs/usage.md:134-278]()

## Data Flow Architecture

The following diagram shows the overall data flow when using the Core API:

```mermaid
graph TD
    subgraph "Application Code"
        app_code["User Application"]
    end
    
    subgraph "Core API"
        use["easytrader.use()"]
        follower["easytrader.follower()"]
    end
    
    subgraph "Trader Implementations"
        client["Client Traders"]
        web["Web Traders"]
        follow["Strategy Followers"]
    end
    
    subgraph "External Systems"
        desktop["Desktop Trading Clients"]
        browser["Web Trading Platforms"]
        strategy["Strategy Platforms"]
    end
    
    app_code -->|"1. Call"| use
    app_code -->|"1. Call"| follower
    
    use -->|"2. Return"| client
    use -->|"2. Return"| web
    follower -->|"2. Return"| follow
    
    client -->|"3. Automate UI"| desktop
    web -->|"3. API Calls"| browser
    follow -->|"3. API Calls"| strategy
    
    desktop -->|"4. Data/Results"| client
    browser -->|"4. Data/Results"| web
    strategy -->|"4. Strategy Info"| follow
    
    client -->|"5. Formatted Data"| app_code
    web -->|"5. Formatted Data"| app_code
    follow -->|"5. Strategy Actions"| app_code
```

## Usage Considerations

### Debug Mode

You can enable debug logging when creating trader instances:

```python
user = easytrader.use('ht_client', debug=True)
```

This will output more detailed information during operations, which can be helpful for troubleshooting.

### Configuration Files vs. Direct Parameters

You can authenticate traders either by using configuration files or by passing parameters directly:

1. **Using Configuration Files**:
   ```python
   user.prepare('/path/to/config.json')
   ```

2. **Using Direct Parameters**:
   ```python
   user.prepare(user='username', password='password')
   ```

### Platform-Specific Considerations

- **Client Traders**: Require the client application to be installed and may require UI automation adjustments
- **Web Traders**: Need valid authentication (cookies or credentials)
- **Strategy Followers**: Require access to the strategy platform APIs

Sources: [docs/usage.md:327-330](), [docs/usage.md:77-124]()

## Version Compatibility

Easytrader requires Python 3.6 or higher. Python 3.5 and below are not supported.

```python
if sys.version_info <= (3, 5):
    raise TypeError("不支持 Python3.5 及以下版本，请升级")
```

Sources: [easytrader/api.py:13-14]()

---

