<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [easytrader/__init__.py](easytrader/__init__.py)

</details>



easytrader is a Python-based automation tool for stock trading in the Chinese securities market. It provides unified interfaces for interacting with various Chinese brokers' trading platforms, supporting desktop application automation, web-based trading, strategy following, and remote operation capabilities.

For detailed installation and setup instructions, see [Installation and Setup](#2).

## Key Features

easytrader offers several ways to automate trading activities:

1. **Desktop Client Automation**: Simulate user interactions with desktop trading applications from various Chinese brokers
2. **Web Trading Integration**: Interface with web-based platforms like XueQiu
3. **Strategy Following**: Monitor and replicate trades from quantitative strategy platforms (JoinQuant, RiceQuant)
4. **Quantitative Interface**: Support for brokers' official quantitative trading APIs (miniqmt)
5. **Remote Operation**: Control trading clients from remote machines

Sources: [README.md:5-11](), [docs/index.md:1-7]()

## Supported Platforms

### Broker Desktop Clients
- 海通/Haitong (海通网上交易系统独立委托)
- 华泰/Huatai (网上交易系统（专业版Ⅱ）)
- 国金/Guojin (全能行证券交易终端PC版)
- 同花顺/Tonghuashun (通用同花顺客户端及其他券商专用同花顺客户端)

### Web Trading Platforms
- 雪球/XueQiu (for portfolio rebalancing and tracking)

### Strategy Platforms
- JoinQuant
- RiceQuant
- XueQiu

Sources: [docs/index.md:16-23](), [docs/index.md:28]()

## System Architecture

The following diagram illustrates the high-level architecture of easytrader:

```mermaid
graph TD
    User["User Application"] --> |"use()"| API["easytrader.api"]
    API --> |"creates"| ClientTraders["Client Traders"]
    API --> |"creates"| WebTraders["Web Traders"]
    API --> |"creates"| StrategyFollowers["Strategy Followers"]
    API --> |"creates"| Quant["Quantitative Interface"]
    
    ClientTraders --> |"implements"| IClientTrader["IClientTrader Interface"]
    ClientTraders --> |"broker specific"| YHTrader["YHClientTrader (银河)"]
    ClientTraders --> |"broker specific"| HTTrader["HTClientTrader (华泰)"]
    ClientTraders --> |"broker specific"| GJTrader["GJClientTrader (国金)"]
    ClientTraders --> |"broker specific"| UniversalTrader["UniversalClientTrader (通用)"]
    
    WebTraders --> |"implements"| WebTraderClass["WebTrader Abstract Class"]
    WebTraders --> |"platform specific"| XueQiuTrader["XueQiuTrader"]
    
    StrategyFollowers --> |"implements"| BaseFollower["BaseFollower Abstract Class"]
    StrategyFollowers --> |"platform specific"| JQFollower["JoinQuantFollower"]
    StrategyFollowers --> |"platform specific"| RQFollower["RiceQuantFollower"]
    StrategyFollowers --> |"platform specific"| XQFollower["XueQiuFollower"]
    
    Config["Configuration Files (.json)"] --> ClientTraders
    Config --> WebTraders
```

Sources: [easytrader/__init__.py:4-5]()

## Core Components

easytrader is structured around several key components that work together to provide a unified trading interface:

### API Module

The API module serves as the entry point to the library, providing factory functions to create appropriate trader instances:

- `use()`: Creates trader instances for specific brokers/platforms
- `follower()`: Creates strategy follower instances

Sources: [easytrader/__init__.py:5]()

### Trader Implementations

Trader implementations are organized in a class hierarchy:

```mermaid
classDiagram
    class IClientTrader {
        <<interface>>
        +balance()
        +position()
        +buy()
        +sell()
        +cancel_entrust()
    }
    
    class ClientTrader {
        +connect()
    }
    
    class BaseLoginClientTrader {
        +login()
        +prepare()
    }
    
    class WebTrader {
        <<abstract>>
        +login()
        +balance
        +position
        +entrust
    }
    
    class BaseFollower {
        <<abstract>>
        +login()
        +follow()
        +trade_worker()
    }
    
    IClientTrader <|.. ClientTrader
    ClientTrader <|-- BaseLoginClientTrader
    BaseLoginClientTrader <|-- YHClientTrader
    BaseLoginClientTrader <|-- HTClientTrader
    BaseLoginClientTrader <|-- GJClientTrader
    BaseLoginClientTrader <|-- UniversalClientTrader
    
    WebTrader <|-- XueQiuTrader
    
    BaseFollower <|-- JoinQuantFollower
    BaseFollower <|-- RiceQuantFollower
    BaseFollower <|-- XueQiuFollower
```

Sources: Based on system architecture information provided

## Basic Usage Flow

The following diagram illustrates the basic flow of using easytrader:

```mermaid
sequenceDiagram
    participant User as User Application
    participant API as easytrader.api
    participant Trader as Trader Instance
    participant Platform as Trading Platform
    
    User->>API: use("broker_type")
    API->>Trader: creates appropriate trader
    activate Trader
    User->>Trader: prepare(config_file)
    Trader->>Platform: authenticate & connect
    
    Note over User,Platform: Basic Operations
    
    User->>Trader: balance()
    Trader->>Platform: request balance
    Platform->>Trader: balance data
    Trader->>User: formatted balance
    
    User->>Trader: position()
    Trader->>Platform: request positions
    Platform->>Trader: position data
    Trader->>User: formatted positions
    
    User->>Trader: buy/sell(code, price, amount)
    Trader->>Platform: place order
    Platform->>Trader: order result
    Trader->>User: result status
    
    deactivate Trader
```

Sources: Based on system architecture information provided

## Configuration System

easytrader uses JSON configuration files to define broker-specific parameters and behaviors. These files contain information such as:

- Menu operation paths
- Dialog identification patterns
- Grid extraction rules
- Button locations

For more information on configuration, see [Configuration System](#7).

## Project Information

easytrader is developed and maintained by shidenggui ([@shidenggui](https://github.com/shidenggui)).

Related projects:
- [easyquotation](https://github.com/shidenggui/easyquotation): Real-time market data for Chinese stocks
- [easyquant](https://github.com/shidenggui/easyqutant): A simplified quantitative trading framework

Current version: 0.23.6

Sources: [easytrader/__init__.py:10-11](), [README.md:22-29]()

---

