<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 4 Trader Types · fetched 2026-11-12 -->

# Trader Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/usage.md](docs/usage.md)
- [easytrader/api.py](easytrader/api.py)

</details>



## Purpose and Scope

This document provides an overview of the different trader implementations available in the easytrader system and explains their relationships. It covers the main trader types, their inheritance hierarchy, and how they are instantiated through the system's API. For details on broker-specific implementations, see [Broker-Specific Implementations](#4.2). For web-based traders, see [Web Traders](#4.3). For strategy following functionality, see [Strategy Following](#5).

## Trader Type Overview

Easytrader supports several types of trading interfaces, each designed for different trading platforms or methods:

1. **Client Traders** - Automate desktop trading applications (同花顺, 银河, etc.)
2. **Web Traders** - Interface with web-based trading platforms (雪球)
3. **Strategy Followers** - Follow trading strategies from quantitative platforms (JoinQuant, RiceQuant, 雪球)
4. **Quantitative Interface** - Official quantitative trading API (miniqmt)

### Trader Creation Process

Traders are created through factory methods in the easytrader API module:

```mermaid
flowchart TD
    A["User Code"] --> |"import easytrader"| B["easytrader module"]
    B --> |"user = easytrader.use('broker_type')"| C["easytrader.api.use()"]
    C --> |"Returns appropriate trader"| D["Trader Instance"]
    B --> |"follower = easytrader.follower('platform')"| E["easytrader.api.follower()"]
    E --> |"Returns appropriate follower"| F["Follower Instance"]
```

Sources: [easytrader/api.py:17-86](), [easytrader/api.py:89-113]()

## Trader Hierarchy

The system implements a well-defined inheritance hierarchy for different trader types:

```mermaid
classDiagram
    class IClientTrader {
        <<interface>>
        +app
        +main
        +config
        +wait(seconds)
        +refresh()
        +is_exist_pop_dialog()
    }
    
    class ClientTrader {
        +connect(exe_path)
        +balance()
        +position()
        +buy(security, price, amount)
        +sell(security, price, amount)
        +cancel_entrust(entrust_no)
    }
    
    class BaseLoginClientTrader {
        +login(user, password, exe_path)
        +prepare(config_path, user, password, exe_path)
    }
    
    class WebTrader {
        <<abstract>>
        +read_config(path)
        +prepare(config_file, user, password)
        +autologin()
        +login()*
        +balance
        +position
    }
    
    class BaseFollower {
        +login()*
        +follow(users, strategies)
        +query_strategy_transaction()
        +trade_worker()
    }
    
    IClientTrader <|.. ClientTrader
    ClientTrader <|-- BaseLoginClientTrader
    
    BaseLoginClientTrader <|-- YHClientTrader
    BaseLoginClientTrader <|-- HTClientTrader
    BaseLoginClientTrader <|-- GJClientTrader
    BaseLoginClientTrader <|-- HTZQClientTrader
    BaseLoginClientTrader <|-- UniversalClientTrader
    
    WebTrader <|-- XueQiuTrader
    
    BaseFollower <|-- JoinQuantFollower
    BaseFollower <|-- RiceQuantFollower
    BaseFollower <|-- XueQiuFollower
```

Sources: [easytrader/api.py:1-14](), [README.md:6-11]()

## Client Traders

Client traders are designed to automate desktop trading applications through GUI automation. They interface with the broker's desktop client software, simulating user actions to perform trading operations.

### IClientTrader Interface

`IClientTrader` is the core interface that defines the contract for all client traders. It provides fundamental methods for interacting with client applications:

| Method/Property | Description |
|----------------|-------------|
| `app` | Reference to the client application window |
| `main` | Main window of the application |
| `config` | Configuration settings |
| `wait(seconds)` | Wait for a specified number of seconds |
| `refresh()` | Refresh the client data |
| `is_exist_pop_dialog()` | Check if a popup dialog exists |

### ClientTrader Implementation

`ClientTrader` implements the `IClientTrader` interface and provides common functionality for all client-based traders:

| Method | Description |
|--------|-------------|
| `connect(exe_path)` | Connect to the client application |
| `balance()` | Get account balance information |
| `position()` | Get current positions |
| `buy(security, price, amount)` | Buy a security |
| `sell(security, price, amount)` | Sell a security |
| `cancel_entrust(entrust_no)` | Cancel an entrust order |

### BaseLoginClientTrader

`BaseLoginClientTrader` extends `ClientTrader` with login capabilities:

| Method | Description |
|--------|-------------|
| `login(user, password, exe_path)` | Login to the client |
| `prepare(config_path, user, password, exe_path)` | Prepare the trader with configuration |

### Broker-Specific Implementations

Multiple broker-specific traders extend `BaseLoginClientTrader`, each customized for a particular broker's client software:

| Trader Class | Broker |
|--------------|--------|
| `YHClientTrader` | 银河证券 (Yinhe) |
| `HTClientTrader` | 华泰证券 (Huatai) |
| `GJClientTrader` | 国金证券 (Guojin) |
| `HTZQClientTrader` | 海通证券 (Haitong) |
| `GFClientTrader` | 广发证券 (GF) |
| `UniversalClientTrader` | 通用同花顺客户端 |

Sources: [easytrader/api.py:37-75](), [docs/usage.md:9-25]()

## Web Traders

Web traders interface with web-based trading platforms through their HTTP APIs. Currently, the system supports trading through XueQiu (雪球).

### WebTrader Abstract Class

`WebTrader` is an abstract class that defines the contract for web-based traders:

| Method/Property | Description |
|----------------|-------------|
| `read_config(path)` | Read configuration from a file |
| `prepare(config_file, user, password)` | Prepare the trader with configuration |
| `autologin()` | Automatically login to the platform |
| `login()` | Login to the platform (abstract method) |
| `balance` | Get account balance information |
| `position` | Get current positions |

### XueQiuTrader Implementation

`XueQiuTrader` extends `WebTrader` to implement trading through XueQiu:

| Method/Property | Description |
|----------------|-------------|
| `portfolio_code` | XueQiu portfolio code |
| `portfolio_market` | Market for the portfolio |
| `cookies` | Authentication cookies |
| `autologin()` | Automatic login using cookies |
| `get_balance()` | Get portfolio balance |
| `get_position()` | Get current positions |
| `adjust_weight()` | Adjust position weight in portfolio |

Sources: [easytrader/api.py:34-35](), [docs/usage.md:28-32](), [docs/usage.md:280-286]()

## Strategy Followers

Strategy followers allow users to follow trading strategies from quantitative trading platforms such as JoinQuant, RiceQuant, and XueQiu.

### BaseFollower Abstract Class

`BaseFollower` is the abstract base class for all strategy followers:

| Method | Description |
|--------|-------------|
| `login()` | Login to the strategy platform (abstract) |
| `follow(users, strategies)` | Follow specified strategies |
| `query_strategy_transaction()` | Query transactions from the strategy |
| `trade_worker()` | Worker to execute trades |

### Platform-Specific Followers

| Follower Class | Platform |
|----------------|----------|
| `JoinQuantFollower` | 聚宽 (JoinQuant) |
| `RiceQuantFollower` | 米筐 (RiceQuant) |
| `XueQiuFollower` | 雪球 (XueQiu) |

Sources: [easytrader/api.py:89-113](), [README.md:11]()

## API Factory Methods

The easytrader API provides two main factory methods for creating trader instances:

### 1. `use(broker, debug=False, **kwargs)`

Creates a trader instance for the specified broker:

```python
# Example usage
import easytrader
user = easytrader.use('ht_client')  # Create a Huatai client trader
```

Supported broker values:

| Broker Value | Trader Type |
|--------------|-------------|
| 'xq', '雪球' | XueQiuTrader |
| 'yh_client', '银河客户端' | YHClientTrader |
| 'ht_client', '华泰客户端' | HTClientTrader |
| 'wk_client', '五矿客户端' | WKClientTrader |
| 'htzq_client', '海通证券客户端' | HTZQClientTrader |
| 'gj_client', '国金客户端' | GJClientTrader |
| 'gf_client', '广发客户端' | GFClientTrader |
| 'universal_client', '通用同花顺客户端' | UniversalClientTrader |
| 'ths', '同花顺客户端' | ClientTrader |
| 'miniqmt' | MiniqmtTrader |

### 2. `follower(platform, **kwargs)`

Creates a strategy follower for the specified platform:

```python
# Example usage
import easytrader
jq = easytrader.follower('jq')  # Create a JoinQuant follower
```

Supported platform values:

| Platform Value | Follower Type |
|----------------|---------------|
| 'jq', 'joinquant', '聚宽' | JoinQuantFollower |
| 'rq', 'ricequant', '米筐' | RiceQuantFollower |
| 'xq', 'xueqiu', '雪球' | XueQiuFollower |

Sources: [easytrader/api.py:17-86](), [easytrader/api.py:89-113](), [docs/usage.md:3-50]()

## Trader Initialization Flow

The following diagram illustrates the typical initialization flow for creating and preparing a trader instance:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "easytrader.api"
    participant Trader as "Trader Instance"
    
    User->>API: use('broker_type')
    API->>Trader: create appropriate trader
    API-->>User: return trader instance
    User->>Trader: prepare(config_file) or prepare(user, password)
    alt Client Trader
        User->>Trader: connect(exe_path)
    else Web Trader
        Trader->>Trader: autologin()
    end
    User->>Trader: balance, position, buy, sell, etc.
```

Sources: [docs/usage.md:53-75](), [easytrader/api.py:17-33]()

## Data Flow Within Traders

All trader types, despite their different implementations, follow a similar pattern for handling trading operations:

```mermaid
flowchart TD
    A["User Request"] --> B["Trader Interface"]
    B --> C["Authentication"]
    C --> |"Client Trader"| D["GUI Automation"]
    C --> |"Web Trader"| E["HTTP API"]
    C --> |"Strategy Follower"| F["Platform API"]
    D --> G["Trading Operation"]
    E --> G
    F --> G
    G --> H["Result Processing"]
    H --> I["Standardized Response"]
```

Sources: [README.md:6-11](), [docs/usage.md:134-252]()

## Summary

Easytrader provides a comprehensive set of trader implementations for various Chinese brokers and trading platforms. The system's architecture follows a clear inheritance hierarchy with well-defined interfaces for different trader types. The API's factory methods make it easy to create and use the appropriate trader for a specific broker or platform.

Users can interact with traders through a consistent interface, regardless of the underlying implementation, simplifying the development of trading applications that work across multiple brokers.

---

