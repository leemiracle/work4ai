# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [docs/install.md](docs/install.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing and configuring easytrader, a utility for automating trading with Chinese brokerages. It covers basic installation, dependency management, client-specific configurations, and deployment considerations. For information about using the core API after installation, see [Core API](#3).

## System Requirements

easytrader is compatible with the following environments:

```mermaid
graph TD
    A["System Requirements"] --> B["Operating Systems"]
    A --> C["Python Versions"]
    A --> D["Third-party Software"]
    
    B --> B1["Windows (Primary)"]
    B --> B2["Linux (with VNC)"]
    
    C --> C1["Python 3.5+"]
    
    D --> D1["Trading Client Applications"]
    D --> D2["Optional: Tesseract OCR"]
    D --> D3["Optional: TightVNC (for cloud)"]
```

Sources: [setup.py:28-32]()

## Basic Installation

### Using pip (Recommended)

The simplest way to install easytrader is using pip:

```bash
pip install easytrader
```

To upgrade an existing installation:

```bash
pip install easytrader -U
```

### Installing Optional Components

For quantitative trading interface (miniqmt) support:

```bash
pip install easytrader[miniqmt]
```

Sources: [docs/install.md:26-34](), [setup.py:25-27]()

## Dependencies

easytrader relies on several dependencies to function properly:

### Core Dependencies

The following packages are automatically installed with easytrader:

| Dependency | Purpose |
|------------|---------|
| requests   | HTTP requests for web APIs |
| six        | Python 2/3 compatibility |
| easyutils  | Utility functions for Chinese trading |
| flask      | Web server for remote operation |
| pywinauto  | Windows GUI automation |
| pillow     | Image processing |
| pandas     | Data manipulation |

### Optional Dependencies

| Dependency | Purpose | Installation |
|------------|---------|-------------|
| xtquant    | Quantitative interface | `pip install easytrader[miniqmt]` |
| tesseract  | OCR for verification codes | Requires separate installation |

```mermaid
graph TD
    A["easytrader Dependencies"] --> B["Core Dependencies"]
    A --> C["Optional Dependencies"]
    
    B --> B1["requests"]
    B --> B2["six"]
    B --> B3["easyutils"]
    B --> B4["flask"]
    B --> B5["pywinauto"]
    B --> B6["pillow"]
    B --> B7["pandas"]
    
    C --> C1["xtquant (miniqmt)"]
    C --> C2["tesseract (verification codes)"]
```

Sources: [setup.py:16-27](), [requirements.txt:1-31]()

## Installation Process Diagram

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Method"}
    B -->|"Basic"| C["pip install easytrader"]
    B -->|"With miniqmt"| D["pip install easytrader[miniqmt]"]
    B -->|"From source"| E["Clone repository\nand run setup.py"]
    
    C --> F["Install External Dependencies"]
    D --> F
    E --> F
    
    F --> F1["Tesseract OCR\n(if needed for verification)"]
    F --> F2["Trading Client Applications\n(e.g., Tonghuashun)"]
    F --> F3["TightVNC\n(if cloud deployment)"]
    
    F --> G["Configure Trading Clients"]
    G --> H["Test Installation"]
    H --> I["Complete"]
```

Sources: [setup.py:5-39](), [docs/install.md:25-34]()

## Trading Client Setup

### Tonghuashun Client Configuration

The Tonghuashun client requires specific settings to work correctly with easytrader:

1. **System Settings > Interface Settings**:
   - Set "Interface inactivity timeout" to 0

2. **System Settings > Trading Settings**:
   - Clear default values for buy price, buy quantity, sell price, and sell quantity

3. **Client Window State**:
   - The client window must not be minimized
   - The client must not be in compact mode

Sources: [docs/install.md:3-10]()

## Handling Verification Codes

If your broker requires verification codes during login:

1. **Install Tesseract OCR**:
   - Download and install from [Tesseract GitHub](https://github.com/tesseract-ocr/tesseract/wiki)
   - Ensure the `tesseract` command is available from the command line

2. **Alternative Approach**:
   - Manually log in to the trading client
   - easytrader will detect the already logged-in window

Sources: [docs/install.md:16-22]()

## Cloud Deployment

When deploying easytrader on cloud servers:

1. **VNC Recommendation**:
   - The built-in remote desktop may cause issues
   - TightVNC is recommended for reliable operation

2. **Display Requirements**:
   - A virtual display is required for GUI automation
   - Trading clients must remain visible (not minimized)

Sources: [docs/install.md:12-14]()

## Installation Verification

After installation, verify that easytrader is working correctly:

```python
import easytrader
print(easytrader.__version__)  # Should show the installed version
```

The installation is successful if this code runs without errors and displays the version number.

## Codebase Integration Map

```mermaid
graph LR
    A["Installation & Setup"] --> B["Package Structure"]
    B --> B1["easytrader/"]
    B --> B2["easytrader/config/"]
    B --> B3["easytrader/utils/"]
    
    A --> C["Entry Points"]
    C --> C1["easytrader.api.use()"]
    
    A --> D["Configuration Files"]
    D --> D1["JSON Configs"]
    D --> D2["Broker-specific Settings"]
    
    A --> E["Dependencies"]
    E --> E1["Core Dependencies"]
    E --> E2["Optional Dependencies"]
    
    style A stroke-width:2px
```

Sources: [setup.py:33-38]()

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run `pip install -r requirements.txt` to install all dependencies |
| Tesseract not found | Ensure Tesseract is installed and in your PATH |
| Client automation fails | Verify trading client settings according to documentation |
| Package version conflicts | Create a virtual environment for a clean installation |

Sources: [requirements.txt:1-31](), [docs/install.md:16-22]()

---

# Page: Core API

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

# Page: Trader Types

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

# Page: Client Traders

# Client Traders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage.md](docs/usage.md)
- [easytrader/clienttrader.py](easytrader/clienttrader.py)
- [easytrader/pop_dialog_handler.py](easytrader/pop_dialog_handler.py)

</details>



## Purpose and Scope

Client Traders are a core component of the easytrader system, responsible for automating interactions with desktop-based trading applications from various Chinese brokerages. They use Windows GUI automation to simulate user actions, allowing automated trading without requiring the broker to provide an API.

This document covers the architecture, components, and functionality of Client Traders. For information about web-based trading interfaces, see [Web Traders](#4.3). For broker-specific implementation details, see [Broker-Specific Implementations](#4.2).

## Architecture Overview

Client Traders follow a well-structured inheritance hierarchy with abstract interfaces defining required capabilities and concrete implementations for specific brokers.

### Class Hierarchy

```mermaid
classDiagram
    class "IClientTrader" {
        <<interface>>
        +app
        +main
        +config
        +wait(seconds)
        +refresh()
        +is_exist_pop_dialog()
    }
    
    class "ClientTrader" {
        +grid_strategy
        +refresh_strategy
        +connect(exe_path)
        +balance()
        +position()
        +buy(security, price, amount)
        +sell(security, price, amount)
        +cancel_entrust(entrust_no)
    }
    
    class "BaseLoginClientTrader" {
        +login(user, password, exe_path)
        +prepare(config_path, user, password, exe_path)
    }
    
    class "BrokerClientTrader" {
        +broker_type: string
        +login()
    }
    
    "IClientTrader" <|.. "ClientTrader"
    "ClientTrader" <|-- "BaseLoginClientTrader"
    "BaseLoginClientTrader" <|-- "BrokerClientTrader"
```

Sources: [easytrader/clienttrader.py:28-60](), [easytrader/clienttrader.py:62-578](), [easytrader/clienttrader.py:580-617]()

## Core Components

### IClientTrader Interface

`IClientTrader` is the foundational abstract interface that defines the minimal required capabilities for all client trader implementations. It declares abstract properties and methods that must be implemented by concrete classes.

Key abstract methods include:
- `app` - Returns the current application instance
- `main` - Returns the main window instance
- `config` - Returns configuration instance
- `wait` - Implements waiting mechanism
- `refresh` - Refreshes trading data
- `is_exist_pop_dialog` - Checks for popup dialogs

Sources: [easytrader/clienttrader.py:28-60]()

### ClientTrader Class

`ClientTrader` is the main implementation of the `IClientTrader` interface and provides the core functionality for automating desktop trading applications.

Key features include:
- Connection to trading applications
- Trading operations (buy, sell, market orders)
- Data retrieval (balance, positions, entrusts)
- Dialog handling
- Menu navigation

Sources: [easytrader/clienttrader.py:62-578]()

### BaseLoginClientTrader Class

`BaseLoginClientTrader` extends `ClientTrader` to add authentication capabilities. It provides:
- Abstract `login` method to be implemented by broker-specific classes
- `prepare` method for setup using either configuration files or direct parameters

Sources: [easytrader/clienttrader.py:580-617]()

## Interaction Flow

The following diagram illustrates how Client Traders interact with desktop trading applications:

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "ClientTrader" as Trader
    participant "Desktop Trading App" as App
    participant "PopDialogHandler" as DialogHandler
    
    User->>Trader: Create trader instance
    User->>Trader: connect(exe_path)
    Trader->>App: Connect to application
    User->>Trader: balance()
    Trader->>App: Navigate to balance menu
    Trader->>App: Extract data with grid_strategy
    Trader-->>User: Return balance data
    
    User->>Trader: buy(security, price, amount)
    Trader->>App: Navigate to buy menu
    Trader->>App: Input security code
    Trader->>App: Input price
    Trader->>App: Input amount
    Trader->>App: Submit trade
    App->>Trader: Show confirmation dialog
    Trader->>DialogHandler: Handle dialog
    DialogHandler-->>Trader: Return result
    Trader-->>User: Return trade result
```

Sources: [easytrader/clienttrader.py:214-223](), [easytrader/clienttrader.py:414-421](), [easytrader/pop_dialog_handler.py:10-98]()

## Key Functionality

### Connection and Initialization

Client Traders connect to already-running trading applications using the specified executable path:

```python
user = easytrader.use('ths')  # or other client types
user.connect(r'C:\path\to\xiadan.exe')
```

The connection process involves:
1. Connecting to the application using pywinauto
2. Closing any prompt windows
3. Getting the main window handle
4. Initializing the toolbar

Sources: [easytrader/clienttrader.py:104-119](), [docs/usage.md:54-63]()

### Trading Operations

Client Traders support standard trading operations including:

| Operation | Method | Description |
|-----------|--------|-------------|
| Buy | `buy(security, price, amount)` | Normal limit order buy |
| Sell | `sell(security, price, amount)` | Normal limit order sell |
| Market Buy | `market_buy(security, amount, ttype=None)` | Market price buy order |
| Market Sell | `market_sell(security, amount, ttype=None)` | Market price sell order |
| Cancel Order | `cancel_entrust(entrust_no)` | Cancel a specific order |
| Cancel All | `cancel_all_entrusts()` | Cancel all pending orders |
| Auto IPO | `auto_ipo()` | Automatically apply for new IPO stocks |

Sources: [easytrader/clienttrader.py:214-223](), [easytrader/clienttrader.py:220-223](), [easytrader/clienttrader.py:226-240](), [easytrader/clienttrader.py:243-256](), [easytrader/clienttrader.py:169-176](), [easytrader/clienttrader.py:178-199](), [easytrader/clienttrader.py:323-347]()

### Data Retrieval

Client Traders can retrieve various account and market data:

| Data | Property | Description |
|------|----------|-------------|
| Balance | `balance` | Account balance and asset information |
| Positions | `position` | Currently held securities |
| Today's Orders | `today_entrusts` | Orders placed today |
| Today's Trades | `today_trades` | Executed trades for today |
| Cancellable Orders | `cancel_entrusts` | Orders that can be cancelled |

Sources: [easytrader/clienttrader.py:126-142](), [easytrader/clienttrader.py:144-148](), [easytrader/clienttrader.py:151-154](), [easytrader/clienttrader.py:157-160](), [easytrader/clienttrader.py:163-167]()

## Supporting Components

### Grid Strategies

The `grid_strategy` property determines how data is extracted from grid controls in the trading application:

```mermaid
classDiagram
    class "IGridStrategy" {
        <<interface>>
        +get(control_id)
        +set_trader(trader)
    }
    
    class "Copy" {
        +get(control_id)
    }
    
    class "Xls" {
        +get(control_id)
    }
    
    "IGridStrategy" <|.. "Copy"
    "IGridStrategy" <|.. "Xls"
```

Two main strategies are available:
- `Copy` - Uses clipboard to extract data (default)
- `Xls` - Saves grid data to Excel file then reads it (for applications that restrict clipboard copying)

Sources: [easytrader/clienttrader.py:65-66](), [easytrader/clienttrader.py:75-84](), [docs/usage.md:296-305]()

### Refresh Strategies

The `refresh_strategy` property determines how data is refreshed:

```mermaid
classDiagram
    class "IRefreshStrategy" {
        <<interface>>
        +refresh()
        +set_trader(trader)
    }
    
    class "Switch" {
        +refresh()
    }
    
    class "Toolbar" {
        +refresh_btn_index: int
        +refresh()
    }
    
    "IRefreshStrategy" <|.. "Switch"
    "IRefreshStrategy" <|.. "Toolbar"
```

Two strategies are available:
- `Switch` - Refreshes by switching menu tabs (default)
- `Toolbar` - Uses toolbar refresh button (faster but requires configuration)

Sources: [easytrader/clienttrader.py:67](), [easytrader/clienttrader.py:560-562](), [docs/usage.md:307-316]()

### Pop Dialog Handlers

Pop dialog handlers manage dialog windows that appear during trading operations:

```mermaid
classDiagram
    class "PopDialogHandler" {
        +handle(title)
        +_extract_content()
        +_submit_by_click()
        +_submit_by_shortcut()
    }
    
    class "TradePopDialogHandler" {
        +handle(title)
    }
    
    "PopDialogHandler" <|-- "TradePopDialogHandler"
```

- `PopDialogHandler` - Basic dialog handling
- `TradePopDialogHandler` - Specialized handling for trade-related dialogs, extracts order numbers

Sources: [easytrader/clienttrader.py:565-577](), [easytrader/pop_dialog_handler.py:11-58](), [easytrader/pop_dialog_handler.py:60-98]()

## Usage Examples

### Basic Connection

```python
import easytrader

# Create a trader for a specific broker
user = easytrader.use('ths')  # For generic Tonghuashun client

# Connect to an already running client
user.connect(r'C:\path\to\xiadan.exe')
```

### Trading Operations

```python
# Buy 100 shares of stock '162411' at price 0.55
result = user.buy('162411', price=0.55, amount=100)
# Returns {'entrust_no': 'order_number'}

# Sell 100 shares of stock '162411' at price 0.55
result = user.sell('162411', price=0.55, amount=100)

# Cancel an order
user.cancel_entrust('order_number')

# Apply for all available IPOs
user.auto_ipo()
```

### Data Retrieval

```python
# Get account balance
balance = user.balance

# Get current positions
positions = user.position

# Get today's orders
orders = user.today_entrusts

# Get today's trades
trades = user.today_trades
```

Sources: [docs/usage.md:1-292]()

---

# Page: Broker-Specific Implementations

# Broker-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easytrader/gj_clienttrader.py](easytrader/gj_clienttrader.py)
- [easytrader/ht_clienttrader.py](easytrader/ht_clienttrader.py)
- [easytrader/htzq_clienttrader.py](easytrader/htzq_clienttrader.py)
- [easytrader/yh_clienttrader.py](easytrader/yh_clienttrader.py)
- [gj_client.json](gj_client.json)
- [tests/test_easytrader.py](tests/test_easytrader.py)

</details>



## Introduction

This document details the various broker-specific implementations in the easytrader library. These implementations enable automated trading with different Chinese securities brokers, each with their own client applications and specific behaviors. For information about the general client trader architecture, see [Client Traders](#4.1).

Sources: [easytrader/yh_clienttrader.py:11-129](), [easytrader/ht_clienttrader.py:10-76](), [easytrader/gj_clienttrader.py:13-80](), [easytrader/htzq_clienttrader.py:10-61]()

## Inheritance Structure

All broker-specific implementations inherit from `BaseLoginClientTrader`, which provides common functionality while allowing brokers to implement their own login procedures and customize behavior.

### Inheritance Hierarchy Diagram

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
        +login(user, password, exe_path, comm_password)
        +prepare(config_path, user, password, exe_path)
    }
    
    class YHClientTrader {
        +broker_type: "yh"
        +grid_strategy: grid_strategies.Xls
        +login()
        +auto_ipo()
        +_handle_verify_code()
    }
    
    class HTClientTrader {
        +broker_type: "ht"
        +grid_strategy: grid_strategies.Xls
        +login()
        +_get_balance_from_statics()
    }
    
    class GJClientTrader {
        +broker_type: "gj"
        +login()
        +_handle_verify_code()
    }
    
    class HTZQClientTrader {
        +broker_type: "htzq"
        +grid_strategy: grid_strategies.Xls
        +login()
    }
    
    IClientTrader <|.. ClientTrader
    ClientTrader <|-- BaseLoginClientTrader
    BaseLoginClientTrader <|-- YHClientTrader
    BaseLoginClientTrader <|-- HTClientTrader
    BaseLoginClientTrader <|-- GJClientTrader
    BaseLoginClientTrader <|-- HTZQClientTrader
```

Sources: [easytrader/yh_clienttrader.py:11-22](), [easytrader/ht_clienttrader.py:10-15](), [easytrader/gj_clienttrader.py:13-16](), [easytrader/htzq_clienttrader.py:10-15]()

## Common Characteristics

All broker implementations share common characteristics:

1. Each defines a unique `broker_type` property to identify the broker
2. Each implements a custom `login` method for broker-specific authentication
3. Many implement custom methods for broker-specific operations

### Data Flow During Login

```mermaid
sequenceDiagram
    participant User as "User/Application"
    participant API as "easytrader.api"
    participant Trader as "BrokerClientTrader"
    participant App as "Trading Client App"
    
    User->>API: use("broker_type")
    API->>Trader: create trader instance
    User->>Trader: prepare(user, password, exe_path)
    Trader->>App: launch or connect to client
    Trader->>App: input credentials
    Trader->>App: handle verification code (if needed)
    Trader->>App: click login button
    Trader->>App: handle popup dialogs
    Trader->>User: return initialized trader
```

Sources: [easytrader/yh_clienttrader.py:26-84](), [easytrader/ht_clienttrader.py:17-58](), [easytrader/gj_clienttrader.py:18-71](), [easytrader/htzq_clienttrader.py:17-60]()

## Broker-Specific Implementations

### YH (Yinhe/银河) Client Trader

The `YHClientTrader` is designed to work with the 中国银河证券 (China Galaxy Securities) trading client.

#### Key Features:

- Uses `grid_strategies.Xls` for data extraction (requires saving to Excel first)
- Implements custom verification code handling using image recognition
- Supports automatic IPO subscription

#### Implementation Details:

- Broker type: `"yh"`
- Uses `recognize_verify_code()` with `"yh_client"` template for CAPTCHA recognition
- Custom window switching method (`_switch_window_to_normal_mode`) to handle UI state
- Provides specialized implementation for IPO subscription via `auto_ipo()` method

Sources: [easytrader/yh_clienttrader.py:11-129]()

### HT (Huatai/华泰) Client Trader

The `HTClientTrader` is designed to work with the 华泰证券 (Huatai Securities) trading client.

#### Key Features:

- Uses `grid_strategies.Xls` for data extraction
- Requires communication password (`comm_password`) for login
- Custom balance extraction method that retrieves data from static UI elements

#### Implementation Details:

- Broker type: `"ht"`
- Sets `_editor_need_type_keys = False` to use different text input method
- Retrieves balance data from static UI elements instead of grid data
- Handles window focus manually during login

Sources: [easytrader/ht_clienttrader.py:10-76]()

### GJ (Guojin/国金) Client Trader

The `GJClientTrader` is designed to work with the 国金证券 (Guojin Securities) trading client.

#### Key Features:

- Implements custom verification code handling
- Uses a different control ID strategy for UI automation

#### Implementation Details:

- Broker type: `"gj"`
- Custom verification code handling with specific control ID (0x5db)
- Uses regex to filter non-alphanumeric characters from verification code
- Specific handling for login confirmation dialogs

Sources: [easytrader/gj_clienttrader.py:13-80]()

### HTZQ (Haitong/海通) Client Trader

The `HTZQClientTrader` is designed to work with the 海通证券 (Haitong Securities) trading client.

#### Key Features:

- Uses `grid_strategies.Xls` for data extraction
- Similar login approach to HT with communication password requirement

#### Implementation Details:

- Broker type: `"htzq"`
- Sets `_editor_need_type_keys = False` like the HT implementation
- Requires communication password (`comm_password`) for login
- Uses a longer timeout (100) for waiting for login window to close

Sources: [easytrader/htzq_clienttrader.py:10-61]()

## Login Process Comparison

The following table compares key differences in login processes across broker implementations:

| Broker | Verification Code | Comm Password | Login Method Specifics |
|--------|------------------|---------------|------------------------|
| YH (银河) | Yes - Image recognition | No | Expanded capture area for verification code, switches window mode after login |
| HT (华泰) | No | Required | Uses `set_edit_text` instead of `type_keys` for password entry |
| GJ (国金) | Yes - Image recognition | No | Uses specific control IDs (0x3eb, 0x5db) for form elements |
| HTZQ (海通) | No | Required | Similar to HT with longer login wait timeout |

Sources: [easytrader/yh_clienttrader.py:26-84](), [easytrader/ht_clienttrader.py:17-58](), [easytrader/gj_clienttrader.py:18-71](), [easytrader/htzq_clienttrader.py:17-60]()

## Verification Code Handling

Two of the broker implementations (YH and GJ) require handling verification codes during login. The following diagram illustrates the verification code handling process:

```mermaid
flowchart TD
    A["Start Verification Code Handling"]
    B["Locate Verification Code Control"]
    C["Capture Image"]
    D["Save to Temporary File"]
    E["Process with recognize_verify_code()"]
    F["Return Formatted Code"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    subgraph "YH Implementation"
        Y1["Expand Capture Area"]
        Y2["Use 'yh_client' Recognition Template"]
        Y3["Extract Digits Only"]
    end
    
    subgraph "GJ Implementation"
        G1["Use Control ID 0x5db"]
        G2["Use 'gj_client' Recognition Template"]
        G3["Filter Alphanumeric Characters"]
    end
    
    C --> Y1
    E --> Y2
    F --> Y3
    
    C --> G1
    E --> G2
    F --> G3
```

Sources: [easytrader/yh_clienttrader.py:91-107](), [easytrader/gj_clienttrader.py:72-80]()

## Broker-Specific Methods

Besides the standard trading operations, some brokers implement additional functionality:

### YH (银河) Specific Methods

#### Auto IPO

The `auto_ipo()` method in `YHClientTrader` allows automated subscription to Initial Public Offerings:

1. Navigates to the IPO menu path specified in configuration
2. Retrieves available IPO stocks using grid data
3. Checks if there are eligible stocks for subscription
4. Clicks the auto IPO button and handles result dialogs

Sources: [easytrader/yh_clienttrader.py:114-129]()

### HT (华泰) Specific Methods

#### Balance Retrieval from Static UI

The HT implementation uses a different approach to retrieve balance information:

1. Switches to the balance menu
2. Uses `_get_balance_from_statics()` instead of grid data
3. Extracts balance values from Static UI elements using control IDs defined in configuration

Sources: [easytrader/ht_clienttrader.py:60-74]()

## Usage Examples

To use a specific broker implementation:

```python
# For Yinhe (银河) broker
yh_trader = easytrader.use('yh_client')
yh_trader.prepare(user='your_username', password='your_password', exe_path='path/to/client.exe')

# For Huatai (华泰) broker
ht_trader = easytrader.use('ht_client')
ht_trader.prepare(
    user='your_username', 
    password='your_password', 
    comm_password='your_comm_password',
    exe_path='path/to/client.exe'
)

# For Guojin (国金) broker
gj_trader = easytrader.use('gj_client')
gj_trader.prepare(user='your_username', password='your_password', exe_path='path/to/client.exe')

# For Haitong (海通) broker
htzq_trader = easytrader.use('htzq_client')
htzq_trader.prepare(
    user='your_username', 
    password='your_password', 
    comm_password='your_comm_password',
    exe_path='path/to/client.exe'
)
```

Sources: [tests/test_easytrader.py:14-180]()

## Grid Strategy Differences

Some broker implementations specify different grid strategies for extracting data:

- YH, HT, and HTZQ use `grid_strategies.Xls` due to limitations in directly extracting grid data
- GJ uses the default grid strategy inherited from the base class

The grid strategy determines how data is extracted from the trading client's UI, with the Xls strategy requiring export to Excel format first.

Sources: [easytrader/yh_clienttrader.py:20](), [easytrader/ht_clienttrader.py:11](), [easytrader/htzq_clienttrader.py:11]()

## Configuration Files

Broker-specific configurations are typically stored in JSON files. For example, for the Guojin (国金) broker:

```json
{
  "user": "国金用户名",
  "password": "国金明文密码"
}
```

These configuration files can be passed to the `prepare()` method as a path instead of providing individual parameters.

Sources: [gj_client.json:1-4]()

## Summary

The broker-specific implementations in easytrader provide tailored solutions for automating trading with different Chinese securities brokers. Each implementation inherits from a common base class while customizing the login process, data extraction strategies, and specialized features to work with the unique characteristics of each broker's trading client.

---

# Page: Web Traders

# Web Traders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easytrader/config/xq.json](easytrader/config/xq.json)
- [easytrader/webtrader.py](easytrader/webtrader.py)
- [easytrader/xqtrader.py](easytrader/xqtrader.py)
- [xq.json](xq.json)

</details>



## Purpose and Overview

Web Traders are components in easytrader that automate interactions with web-based trading platforms through HTTP requests, as opposed to [Client Traders](#4.1) which automate desktop trading applications. Currently, easytrader supports XueQiu (雪球) as its primary web trading platform.

Web Traders enable users to perform operations like checking account balances, retrieving positions, placing orders, and executing batch portfolio adjustments without directly interacting with the web interface. This automation allows for programmatic trading through these web platforms.

Sources: [easytrader/webtrader.py:18-246]()

## Architecture Overview

### Web Trader Class Hierarchy

```mermaid
classDiagram
    class "WebTrader" {
        <<abstract>>
        +config_path
        +global_config_path
        +__init__(debug)
        +read_config(path)
        +prepare(config_file, user, password, **kwargs)
        +autologin(limit)
        +login()* 
        +keepalive()
        +check_login()
        +heartbeat()
        +get_balance()
        +get_position()
        +get_entrust()
    }
    
    class "XueQiuTrader" {
        +config_path
        +_HEADERS
        +position_list
        +multiple
        +_set_cookies(cookies)
        +_prepare_account(user, password, **kwargs)
        +get_balance()
        +get_position()
        +adjust_weight(stock_code, weight)
        +adjust_weights(weights)
        +buy(security, price, amount, volume)
        +sell(security, price, amount, volume)
        +cancel_entrust(entrust_no)
    }
    
    WebTrader <|-- XueQiuTrader
```

Sources: [easytrader/webtrader.py:19-22](), [easytrader/xqtrader.py:16-18]()

### Web Trader Data Flow

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "easytrader.api" as API
    participant "XueQiuTrader" as XQTrader
    participant "XueQiu Platform" as XueQiu
    
    User->>API: use("xq")
    API->>XQTrader: create trader instance
    User->>XQTrader: prepare(config_file)
    XQTrader->>XQTrader: read_config(config_file)
    XQTrader->>XQTrader: _set_cookies(cookies)
    XQTrader->>XueQiu: authenticate request (with cookies)
    XueQiu-->>XQTrader: authentication response
    
    Note over User, XueQiu: After setup, user can execute trading operations
    
    User->>XQTrader: balance
    XQTrader->>XueQiu: HTTP request to portfolio_quote endpoint
    XueQiu-->>XQTrader: portfolio data
    XQTrader-->>User: formatted balance data
    
    User->>XQTrader: adjust_weight("SH601318", 10.5)
    XQTrader->>XueQiu: POST to rebalance_url
    XueQiu-->>XQTrader: rebalance result
    XQTrader-->>User: operation result
```

Sources: [easytrader/webtrader.py:42-56](), [easytrader/xqtrader.py:52-57](), [easytrader/xqtrader.py:146-168](), [easytrader/xqtrader.py:325-402]()

## WebTrader Abstract Base Class

The `WebTrader` abstract class provides the foundation for all web-based trading platforms. It handles common functionality such as:

1. Configuration management
2. Session management and heartbeat
3. Authentication
4. Standard trading operations

### Key Methods

| Method | Description |
|--------|-------------|
| `prepare(config_file, user, password, **kwargs)` | Entry point for setup and login |
| `autologin(limit=10)` | Attempts to login multiple times until successful |
| `keepalive()` | Starts a thread to maintain the session |
| `get_balance()` | Retrieves account balance information |
| `get_position()` | Retrieves current positions |
| `get_entrust()` | Retrieves current orders |
| `do(params)` | Core method to execute API requests |

The `WebTrader` implements a heartbeat mechanism to maintain the session alive, which is critical for web-based platforms that might time out inactive sessions. This is handled by a separate daemon thread that periodically checks login status.

Sources: [easytrader/webtrader.py:42-112](), [easytrader/webtrader.py:125-146](), [easytrader/webtrader.py:184-201]()

## XueQiuTrader Implementation

`XueQiuTrader` is a concrete implementation of `WebTrader` that interacts with the XueQiu (雪球) trading platform. XueQiu is a popular Chinese social trading platform that allows users to create and share stock portfolios.

### Authentication

Unlike many other trading platforms, XueQiu authentication is cookie-based. Users need to:

1. Log in to XueQiu website manually
2. Extract cookies from the browser
3. Provide these cookies in the configuration file

### Configuration

XueQiuTrader requires a configuration file with the following structure:

```json
{
  "cookies": "XueQiu cookies, see https://smalltool.github.io/2016/08/02/cookie/",
  "portfolio_code": "Portfolio code (e.g., ZH818559)",
  "portfolio_market": "Trading market (e.g., us, cn, or hk)"
}
```

The system also uses a predefined configuration file (`xq.json`) with API endpoints:

| Endpoint | Purpose |
|----------|---------|
| `portfolio_url_new` | Get portfolio information |
| `portfolio_quote` | Get portfolio quotes |
| `search_stock_url` | Search for stock information |
| `rebalance_url` | Adjust portfolio weights |
| `history_url` | Retrieve transaction history |

Sources: [easytrader/config/xq.json:1-11](), [xq.json:1-5]()

### Key Features

#### Virtual Trading with Asset Scaling

XueQiuTrader simulates trading with a configurable asset scale. This allows users to:

- Define the initial assets through the `initial_assets` parameter (defaults to 1,000,000)
- Execute trades using virtual capital
- Calculate position weights based on the virtual asset value

```python
# Example of asset scaling
asset_balance = self._virtual_to_balance(float(portfolio_info["net_value"]))
volume = pos["weight"] * balance["asset_balance"] / 100
```

Sources: [easytrader/xqtrader.py:34-45](), [easytrader/xqtrader.py:92-98]()

#### Portfolio Weight Adjustment

The primary trading operation in XueQiuTrader is portfolio weight adjustment. Instead of directly buying or selling specific amounts, users adjust the target percentage weight of stocks in their portfolio:

1. Single stock weight adjustment with `adjust_weight(stock_code, weight)`
2. Batch adjustments for multiple stocks with `adjust_weights(weights)`

```python
# Example of weight adjustment
trader.adjust_weight("SH601318", 10.5)  # Adjust a stock to 10.5% of portfolio
```

For convenience, the trader also provides traditional `buy()` and `sell()` methods that automatically calculate and adjust weights.

Sources: [easytrader/xqtrader.py:325-402](), [easytrader/xqtrader.py:559-644]()

## Usage Examples

### Initializing XueQiuTrader

```python
import easytrader

# Method 1: Using a config file
trader = easytrader.use('xq')
trader.prepare('xq.json')

# Method 2: Using parameters
trader = easytrader.use('xq')
trader.prepare(
    cookies='your-xueqiu-cookies',
    portfolio_code='ZH123456',
    portfolio_market='cn'
)
```

### Retrieving Account Information

```python
# Get account balance
balance = trader.balance

# Get positions
positions = trader.position

# Get orders
entrusts = trader.entrust
```

### Trading Operations

```python
# Adjust weight of a single stock
trader.adjust_weight('SH601318', 10.5)  # Adjust to 10.5% of portfolio

# Adjust multiple stocks in one operation
trader.adjust_weights({
    'SH601318': 10.5,
    'SZ000001': 5.2,
    'SH600036': 8.3
})

# Buy using amount
trader.buy('SH601318', price=50, amount=100)  # Buy 100 shares at ¥50

# Sell using amount
trader.sell('SH601318', price=55, amount=100)  # Sell 100 shares at ¥55

# Buy using volume
trader.buy('SH601318', volume=10000)  # Buy ¥10,000 worth of shares

# Cancel an entrust
trader.cancel_entrust('entrust_no')
```

## Limitations and Considerations

1. **Cookies-based Authentication**: Requires manual extraction of cookies and periodic refreshing if they expire.

2. **Delayed Execution**: As with most web-based trading platforms, there might be delays between the request and the actual execution.

3. **Market Restrictions**: XueQiu has trade timing and frequency limitations that apply to the API as well.

4. **Simulation Nature**: XueQiuTrader operates on simulated portfolios, not real trading accounts with actual money.

5. **Limited Platform Support**: Currently, easytrader only supports XueQiu as its web-based trading platform.

Sources: [easytrader/xqtrader.py:52-90](), [easytrader/xqtrader.py:538-556]()

---

# Page: Strategy Following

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

# Page: Data Extraction and Grid Strategies

# Data Extraction and Grid Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easytrader/clienttrader.py](easytrader/clienttrader.py)
- [easytrader/grid_strategies.py](easytrader/grid_strategies.py)
- [easytrader/utils/win_gui.py](easytrader/utils/win_gui.py)

</details>



## Overview

This document describes how easytrader extracts data from trading client applications, particularly focusing on grid data extraction methods. The grid strategies system provides a flexible way to read tabular data from trading interfaces by leveraging different extraction techniques.

In the context of easytrader, "grid data" refers to tabular information displayed in the trading client application such as positions, balances, entrusts, and transaction records. These are typically displayed in grid controls (tables) in the trading client's GUI.

Sources: [easytrader/clienttrader.py:489-490](), [easytrader/grid_strategies.py:22-35]()

## Grid Strategy Architecture

The grid strategy system is designed using a combination of the Strategy Pattern and Dependency Injection to make the data extraction mechanism customizable and extensible.

### Class Hierarchy

```mermaid
classDiagram
    class IGridStrategy {
        <<interface>>
        +get(control_id: int): List[Dict]
        +set_trader(trader: IClientTrader)
    }
    
    class BaseStrategy {
        -_trader: IClientTrader
        +set_trader(trader: IClientTrader)
        +get(control_id: int)*: List[Dict]
        #_get_grid(control_id: int)
        #_set_foreground(grid)
    }
    
    class Copy {
        -_need_captcha_reg: bool
        +get(control_id: int): List[Dict]
        -_format_grid_data(data: str): List[Dict]
        -_get_clipboard_data(): str
    }
    
    class WMCopy {
        +get(control_id: int): List[Dict]
    }
    
    class Xls {
        -tmp_folder: str
        +get(control_id: int): List[Dict]
        -_format_grid_data(data: str): List[Dict]
    }
    
    IGridStrategy <|.. BaseStrategy
    BaseStrategy <|-- Copy
    Copy <|-- WMCopy
    BaseStrategy <|-- Xls
```

Sources: [easytrader/grid_strategies.py:22-35](), [easytrader/grid_strategies.py:38-69](), [easytrader/grid_strategies.py:71-151](), [easytrader/grid_strategies.py:153-163](), [easytrader/grid_strategies.py:166-216]()

### Grid Strategy Integration with Client Trader

```mermaid
flowchart TB
    subgraph "Client Trader"
        ClientTrader["ClientTrader"]
        GridStrategyProperty["grid_strategy property"]
        GridInstance["grid_strategy_instance"]
        GetGridData["_get_grid_data()"]
    end
    
    subgraph "Grid Strategy System"
        IGridStrategy["IGridStrategy interface"]
        Copy["Copy strategy"]
        WMCopy["WMCopy strategy"]
        Xls["Xls strategy"]
    end
    
    ClientTrader --> GridStrategyProperty
    GridStrategyProperty --> |"default"| Copy
    GridStrategyProperty --> |"can be set to"| WMCopy
    GridStrategyProperty --> |"can be set to"| Xls
    
    ClientTrader --> GridInstance
    GridInstance --> |"creates/uses"| IGridStrategy
    
    ClientTrader --> GetGridData
    GetGridData --> |"calls"| GridInstance
    
    IGridStrategy --> Copy
    IGridStrategy --> WMCopy
    IGridStrategy --> Xls
```

Sources: [easytrader/clienttrader.py:64-66](), [easytrader/clienttrader.py:75-84](), [easytrader/clienttrader.py:489-490]()

## Grid Strategy Interface

All grid strategies implement the `IGridStrategy` interface, which defines two key methods:

| Method | Description |
|--------|-------------|
| `get(control_id: int)` | Extracts data from the grid control with the specified ID and returns it as a list of dictionaries |
| `set_trader(trader: IClientTrader)` | Sets the client trader instance that the strategy will work with |

The base implementation, `BaseStrategy`, provides common functionality like getting a reference to the grid control and setting it as the foreground window.

Sources: [easytrader/grid_strategies.py:22-35](), [easytrader/grid_strategies.py:38-69]()

## Available Grid Strategies

### Copy Strategy

The `Copy` strategy is the default approach used by easytrader. It works by:

1. Sending Ctrl+A keyboard shortcut to select all data in the grid
2. Sending Ctrl+C to copy the selected data to clipboard
3. Reading the clipboard content
4. Parsing the tab-delimited data into a structured format

This strategy also includes captcha handling logic for cases where the trading client shows a verification code before allowing data to be copied.

Sources: [easytrader/grid_strategies.py:71-151](), [easytrader/clienttrader.py:65]()

### WMCopy Strategy

The `WMCopy` strategy is a variation of the `Copy` strategy that uses Windows messages instead of keyboard shortcuts to trigger the copy operation. It sends the `WM_COMMAND` message with specific parameters to the grid control, which simulates selecting the "Copy" command from a context menu.

This approach can be more reliable in some scenarios as it doesn't depend on keyboard focus.

Sources: [easytrader/grid_strategies.py:153-163]()

### Xls Strategy

The `Xls` strategy takes a different approach by:

1. Sending Ctrl+S keyboard shortcut to trigger the save dialog
2. Setting a temporary file path in the save dialog
3. Saving the grid data as an XLS file
4. Reading and parsing the saved file

This strategy is useful when clipboard operations might be unreliable or when the grid data is complex.

Sources: [easytrader/grid_strategies.py:166-216]()

## Data Extraction Process

The following diagram illustrates how data is extracted from trading client grids:

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant ClientTrader as "ClientTrader"
    participant GridStrategy as "Grid Strategy"
    participant Parser as "Data Parser"
    
    Note over App: Displays grid with trading data
    
    ClientTrader->>ClientTrader: _get_grid_data(control_id)
    ClientTrader->>GridStrategy: get(control_id)
    
    alt Copy Strategy
        GridStrategy->>App: Send Ctrl+A, Ctrl+C
        App->>App: Copy data to clipboard
        GridStrategy->>GridStrategy: Read clipboard data
    else WMCopy Strategy
        GridStrategy->>App: Send WM_COMMAND message
        App->>App: Copy data to clipboard
        GridStrategy->>GridStrategy: Read clipboard data
    else Xls Strategy
        GridStrategy->>App: Send Ctrl+S
        App->>App: Show save dialog
        GridStrategy->>App: Set file path and save
        GridStrategy->>GridStrategy: Read saved file
    end
    
    GridStrategy->>Parser: Format data (pandas)
    Parser->>GridStrategy: Return structured data
    GridStrategy->>ClientTrader: Return list of dictionaries
```

Sources: [easytrader/grid_strategies.py:78-83](), [easytrader/grid_strategies.py:158-163](), [easytrader/grid_strategies.py:178-204]()

## How Grid Strategies Are Used in ClientTrader

The `ClientTrader` class is configured with a grid strategy through its `grid_strategy` class attribute. By default, it uses the `Copy` strategy:

```
grid_strategy: Union[IGridStrategy, Type[IGridStrategy]] = grid_strategies.Copy
```

When the trader needs to extract grid data, it calls its `_get_grid_data` method, which delegates to the grid strategy:

```
def _get_grid_data(self, control_id):
    return self.grid_strategy_instance.get(control_id)
```

The grid strategy instance is lazily created and cached when first accessed.

Sources: [easytrader/clienttrader.py:65](), [easytrader/clienttrader.py:489-490](), [easytrader/clienttrader.py:75-84]()

## Data Extraction Scenarios

The easytrader system uses grid strategies to extract various types of data from the trading client:

| Method | Description | Grid Strategy Usage |
|--------|-------------|---------------------|
| `position` | Gets current stock positions | Extracts data from the position grid |
| `balance` | Gets account balance information | Uses grid data combined with static text elements |
| `today_entrusts` | Gets today's order records | Extracts data from the entrusts grid |
| `today_trades` | Gets today's completed trades | Extracts data from the trades grid |
| `cancel_entrusts` | Gets cancellable orders | Extracts data from the cancel orders grid |

The control IDs for these grids are defined in the broker-specific configuration files.

Sources: [easytrader/clienttrader.py:144-148](), [easytrader/clienttrader.py:150-154](), [easytrader/clienttrader.py:156-160](), [easytrader/clienttrader.py:162-167]()

## Data Format and Conversion

Grid data is formatted into a structured format using pandas:

1. The raw text data (tab-delimited) is read into a pandas DataFrame
2. Data types are converted according to the configuration (`GRID_DTYPE`)
3. The DataFrame is converted to a list of dictionaries where each dictionary represents a row in the grid

```mermaid
flowchart LR
    RawText["Raw Text\n(Tab-delimited)"]
    DataFrame["Pandas DataFrame"]
    ListDict["List of Dictionaries"]
    
    RawText -->|"pd.read_csv(delimiter='\t')"| DataFrame
    DataFrame -->|"df.to_dict('records')"| ListDict
```

Sources: [easytrader/grid_strategies.py:85-93](), [easytrader/grid_strategies.py:206-216]()

## Customizing Grid Strategies

To use a different grid strategy with a client trader, you can either:

1. Set the `grid_strategy` class attribute to a different strategy class:
   ```python
   YourTraderClass.grid_strategy = grid_strategies.WMCopy
   ```

2. Create a strategy instance and assign it:
   ```python
   trader = YourTraderClass()
   trader.grid_strategy = grid_strategies.Xls(tmp_folder="/path/to/tmp")
   ```

This flexibility allows adapting to different trading clients which may have different behaviors or limitations.

Sources: [easytrader/clienttrader.py:64-66](), [easytrader/clienttrader.py:75-84]()

## Handling Special Cases

### Captcha Recognition

The `Copy` strategy includes logic to handle captcha challenges that may appear when attempting to copy data. It:

1. Detects if a captcha dialog appears
2. Captures the captcha image
3. Uses OCR to recognize the captcha
4. Inputs the recognized text
5. Attempts multiple times if recognition fails

This ensures the data extraction can continue even when security measures are in place.

Sources: [easytrader/grid_strategies.py:98-142]()

### Window Focus and Foreground Setting

Grid strategies need to ensure the trading client window is in the foreground to send keyboard shortcuts or messages. The `_set_foreground` method handles:

1. Restoring minimized windows
2. Bringing windows to the foreground
3. Ensuring the grid control has focus

Sources: [easytrader/grid_strategies.py:59-68](), [easytrader/utils/win_gui.py:1-3]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easytrader/config/client.py](easytrader/config/client.py)
- [easytrader/config/global.json](easytrader/config/global.json)

</details>



## Purpose and Scope

The Configuration System in easytrader serves as the foundation for supporting multiple Chinese brokerages through a unified interface. It defines broker-specific parameters, UI element identifiers, data formats, and trading behaviors that enable automated interactions with different trading platforms. This page focuses on the structure and usage of configuration files and classes that determine how easytrader interacts with various trading clients.

For information about how these configurations are used in actual trading operations, see [Core API](#3) and [Client Traders](#4.1).

## Configuration Architecture

The configuration system in easytrader consists of two main components:

1. **Broker-specific Python classes** - Define UI elements, control IDs, and other parameters specific to each broker's trading client
2. **Global JSON configurations** - Define data type formatting rules for consistent data handling across brokers

```mermaid
graph TD
    A["Configuration System"] --> B["Broker Config Classes <br> (client.py)"]
    A --> C["Global JSON Config <br> (global.json)"]
    
    B --> D["CommonConfig (Base)"]
    D --> E["YH (银河)"]
    D --> F["HT (华泰)"]
    D --> G["GJ (国金)"]
    D --> H["GF (广发)"]
    D --> I["HTZQ (海通)"]
    D --> J["UNIVERSAL (通用同花顺)"]
    
    C --> K["Response Format Specifications"]
    K --> L["Integer Fields"]
    K --> M["Float Fields"]
    
    N["Client Trader Classes"] --> B
    O["Grid Strategies"] --> B
    P["Data Extraction"] --> B
```

Sources: [easytrader/config/client.py:1-194](), [easytrader/config/global.json:1-53]()

## Configuration Factory Pattern

The configuration system implements a factory pattern through the `create` function that returns the appropriate configuration class based on the specified broker:

```mermaid
classDiagram
    class ConfigFactory {
        +create(broker)
    }
    
    class CommonConfig {
        +DEFAULT_EXE_PATH: str
        +TITLE: str
        +TRADE_SECURITY_CONTROL_ID: int
        +TRADE_PRICE_CONTROL_ID: int
        +TRADE_AMOUNT_CONTROL_ID: int
        +BALANCE_MENU_PATH: list
        +POSITION_MENU_PATH: list
        +GRID_DTYPE: dict
    }
    
    class YH {
        +DEFAULT_EXE_PATH: str
        +BALANCE_GRID_CONTROL_ID: int
        +GRID_DTYPE: dict
        +AUTO_IPO_MENU_PATH: list
    }
    
    class HT {
        +DEFAULT_EXE_PATH: str
        +BALANCE_CONTROL_ID_GROUP: dict
        +AUTO_IPO_MENU_PATH: list
    }
    
    ConfigFactory --> CommonConfig: creates
    ConfigFactory --> YH: creates
    ConfigFactory --> HT: creates
    ConfigFactory --> GJ: creates
    ConfigFactory --> GF: creates
    ConfigFactory --> HTZQ: creates
    ConfigFactory --> UNIVERSAL: creates
    
    CommonConfig <|-- YH
    CommonConfig <|-- HT
    CommonConfig <|-- GJ
    CommonConfig <|-- GF
    CommonConfig <|-- HTZQ
    CommonConfig <|-- UNIVERSAL
```

Sources: [easytrader/config/client.py:2-19]()

## Broker Configuration Class Hierarchy

### CommonConfig

The `CommonConfig` class serves as the base configuration class that defines common settings shared across different brokers. It contains:

- UI control identifiers
- Menu navigation paths
- Grid specifications
- Data type mappings
- Dialog handling parameters

Key properties include:

| Property | Purpose |
|----------|---------|
| DEFAULT_EXE_PATH | Path to trading client executable |
| TITLE | Window title for identification |
| TRADE_SECURITY_CONTROL_ID | ID for security code input field |
| TRADE_PRICE_CONTROL_ID | ID for price input field |
| TRADE_AMOUNT_CONTROL_ID | ID for amount input field |
| COMMON_GRID_CONTROL_ID | ID for data grids |
| BALANCE_MENU_PATH | Menu path to access balance information |
| POSITION_MENU_PATH | Menu path to access position information |
| GRID_DTYPE | Type mappings for data extraction |

Sources: [easytrader/config/client.py:22-82]()

### Broker-Specific Configurations

Each broker has its own configuration class that inherits from `CommonConfig` and overrides specific settings to accommodate the unique aspects of that broker's trading client:

| Broker | Class | Key Customizations |
|--------|-------|-------------------|
| 银河证券 | YH | Custom executable path, balance grid ID, IPO menu path |
| 华泰证券 | HT | Custom balance control group, grid data types |
| 国金证券 | GJ | Custom executable path, IPO menu path |
| 广发证券 | GF | Custom window title, executable path |
| 海通证券 | HTZQ | Custom balance control group, IPO number field |
| 通用同花顺 | UNIVERSAL | Generic configuration for Tonghuashun client |

Sources: [easytrader/config/client.py:84-193]()

## Configuration Parameter Categories

The configuration parameters can be organized into the following categories:

```mermaid
graph TD
    A["Configuration Parameters"] --> B["Application Settings"]
    A --> C["UI Element Identifiers"]
    A --> D["Menu Navigation"]
    A --> E["Grid Specifications"]
    A --> F["Data Type Definitions"]
    
    B --> B1["DEFAULT_EXE_PATH"]
    B --> B2["TITLE"]
    
    C --> C1["TRADE_SECURITY_CONTROL_ID"]
    C --> C2["TRADE_PRICE_CONTROL_ID"]
    C --> C3["TRADE_AMOUNT_CONTROL_ID"]
    C --> C4["TRADE_SUBMIT_CONTROL_ID"]
    C --> C5["POP_DIALOD_TITLE_CONTROL_ID"]
    
    D --> D1["BALANCE_MENU_PATH"]
    D --> D2["POSITION_MENU_PATH"]
    D --> D3["TODAY_ENTRUSTS_MENU_PATH"]
    D --> D4["TODAY_TRADES_MENU_PATH"]
    D --> D5["AUTO_IPO_MENU_PATH"]
    
    E --> E1["COMMON_GRID_CONTROL_ID"]
    E --> E2["COMMON_GRID_LEFT_MARGIN"]
    E --> E3["COMMON_GRID_ROW_HEIGHT"]
    
    F --> F1["GRID_DTYPE"]
    F --> F2["BALANCE_CONTROL_ID_GROUP"]
```

Sources: [easytrader/config/client.py:22-82]()

## Global Configuration

The global configuration in `global.json` defines type conversions for response data processing:

1. **Integer Fields** - Fields that should be converted to integers in the response
2. **Float Fields** - Fields that should be converted to floating-point numbers in the response

This ensures consistent data types across all broker implementations and simplifies data handling in client code.

Example fields that are converted to integers:
- current_amount
- enable_amount
- entrust_amount
- business_amount
- 成交数量
- 委托数量
- 股份可用

Example fields that are converted to floats:
- current_balance
- enable_balance
- market_value
- asset_balance
- cost_price
- entrust_price
- 资金余额
- 可用资金
- 总资产

Sources: [easytrader/config/global.json:1-53]()

## Configuration Data Flow

The following diagram illustrates how configuration data flows through the easytrader system:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant API as "easytrader.api"
    participant Config as "Configuration Factory"
    participant BrokerConfig as "Broker Config Class"
    participant Trader as "Client Trader"
    participant UI as "Trading Client UI"
    participant Response as "Response Processor"

    User->>API: use("yh")
    API->>Config: create("yh")
    Config-->>API: YH configuration class
    API->>Trader: initialize with YH config
    
    User->>Trader: balance()
    Trader->>BrokerConfig: get BALANCE_MENU_PATH
    BrokerConfig-->>Trader: ["查询[F4]", "资金股票"]
    Trader->>UI: Navigate menus
    
    Trader->>BrokerConfig: get BALANCE_CONTROL_ID_GROUP
    BrokerConfig-->>Trader: {资金余额: 1012, ...}
    Trader->>UI: Extract values from controls
    UI-->>Trader: Raw data
    
    Trader->>Response: Format using global.json
    Response-->>Trader: Typed data
    Trader-->>User: Formatted balance data
```

Sources: [easytrader/config/client.py:2-19](), [easytrader/config/global.json:1-53]()

## Broker-Specific Configurations

This table highlights key differences between broker configurations:

| Broker | Executable Path | Window Title | Balance Control IDs | IPO Menu Path |
|--------|----------------|--------------|---------------------|---------------|
| YH (银河) | C:\双子星-中国银河证券\Binarystar.exe | 网上股票交易系统5.0 | Standard | ["新股申购", "一键打新"] |
| HT (华泰) | C:\htzqzyb2\xiadan.exe | 网上股票交易系统5.0 | Custom with 冻结资金 | ["新股申购", "批量新股申购"] |
| GJ (国金) | C:\全能行证券交易终端\xiadan.exe | 网上股票交易系统5.0 | Standard | ["新股申购", "新股批量申购"] |
| GF (广发) | C:\gfzqrzrq\xiadan.exe | 核新网上交易系统 | Standard | ["新股申购", "批量新股申购"] |
| HTZQ (海通) | c:\海通证券委托\xiadan.exe | 网上股票交易系统5.0 | Limited subset | ["新股申购", "批量新股申购"] |
| UNIVERSAL | c:\ths\xiadan.exe | 网上股票交易系统5.0 | Limited subset | ["新股申购", "批量新股申购"] |

Sources: [easytrader/config/client.py:84-193]()

## Customizing Configurations

Users may need to customize configurations in the following scenarios:

1. When broker trading clients are updated with different UI layouts
2. When adding support for new brokers
3. When the trading client is installed in a non-standard path

To customize a configuration:

1. Create a subclass of an existing broker configuration or `CommonConfig`
2. Override specific values that need to be changed
3. Use the custom configuration class when initializing the trader

Example of a custom configuration class:

```python
from easytrader.config.client import YH

class CustomYH(YH):
    DEFAULT_EXE_PATH = r"D:\CustomPath\Binarystar.exe"
    BALANCE_CONTROL_ID_GROUP = {
        "资金余额": 1012,
        "可用金额": 1016,
        "可取金额": 1017,
        "股票市值": 1014,
        "总资产": 1015,
    }
```

## Relationship with Other Components

The configuration system connects to other components of easytrader as follows:

```mermaid
graph TD
    A["Configuration System"] --> B["Client Traders"]
    A --> C["Grid Strategies"]
    A --> D["Dialog Handlers"]
    
    B --> B1["YHClientTrader"]
    B --> B2["HTClientTrader"]
    B --> B3["GJClientTrader"]
    
    C --> C1["Grid Data Extraction"]
    C --> C2["Response Formatting"]
    
    D --> D1["Pop Dialog Detection"]
    D --> D2["Error Handling"]
    
    E["API Entry Points"] --> A
    F["User Code"] --> E
```

Sources: [easytrader/config/client.py:1-194](), [easytrader/config/global.json:1-53]()

## Conclusion

The Configuration System provides the foundation for easytrader's broker-agnostic approach by isolating broker-specific details in configuration classes. This architecture enables users to:

1. Use a consistent API across different brokers
2. Easily add support for new brokers
3. Adapt to changes in trading client interfaces
4. Customize the system for their specific environment

For practical examples of using these configurations, see [Usage Examples](#8).

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/usage.md](docs/usage.md)

</details>



This page provides practical examples of using the easytrader library for common trading scenarios. It demonstrates how to initialize different trader types, connect to trading platforms, and perform various trading operations. For installation and setup information, see [Installation and Setup](#2), and for in-depth API documentation, see [Core API](#3).

## Basic Usage Flow

Before diving into specific examples, let's understand the typical workflow when using easytrader:

```mermaid
flowchart TD
    A["Initialize Trader"] --> B["Connect/Login"]
    B --> C["Perform Trading Operations"]
    C --> D["Refresh Data"]
    D --> C
    C --> E["Exit"]
    
    subgraph "Initialize Trader"
        A1["Choose broker type"]
        A2["Create trader instance"]
    end
    
    subgraph "Connect/Login"
        B1["Configure credentials"]
        B2["Connect to client/API"]
    end
    
    subgraph "Trading Operations"
        C1["Check balance"]
        C2["Get positions"]
        C3["Buy/Sell"]
        C4["Cancel orders"]
        C5["Check orders/trades"]
    end
```

Sources: [docs/usage.md:1-25](), [docs/usage.md:52-125](), [docs/usage.md:126-292]()

## Initializing Different Trader Types

easytrader supports various brokers and platforms. Here are examples of how to initialize different trader types:

```mermaid
classDiagram
    class "easytrader.api" {
        +use(broker_type)
    }
    
    class "Trader" {
        +balance
        +position
        +buy()
        +sell()
        +cancel_entrust()
        +refresh()
        +exit()
    }
    
    class "Client Traders" {
        +connect()
        +prepare()
    }
    
    class "Web Traders" {
        +login()
    }
    
    "easytrader.api" --> "Trader" : creates
    "Trader" <|-- "Client Traders"
    "Trader" <|-- "Web Traders"
    
    "Client Traders" <|-- "universal_client"
    "Client Traders" <|-- "ths"
    "Client Traders" <|-- "gj_client"
    "Client Traders" <|-- "ht_client"
    "Client Traders" <|-- "htzq_client"
    
    "Web Traders" <|-- "xq"
```

Sources: [docs/usage.md:5-50](), [docs/index.md:16-24]()

### Universal Tonghuashun Client

Universal client is the default version of Tonghuashun client that supports multiple brokers:

```python
import easytrader

# Initialize the universal client
user = easytrader.use('universal_client')

# For the first usage, manual login is required
# After first login with "save password" checked, you can use prepare
user.prepare(user='account_name', password='any_text')

# Connect to the client
user.connect(r'path_to_xiadan.exe')  # e.g., r'C:\tonghuashun\xiadan.exe'
```

Sources: [docs/usage.md:11-17](), [docs/usage.md:66-69]()

### Broker-Specific Tonghuashun Client

For broker-specific Tonghuashun clients:

```python
# Initialize the THS broker-specific client
user = easytrader.use('ths')

# Connect to client after manual login
user.connect(r'path_to_xiadan.exe')  # e.g., r'C:\broker_ths\xiadan.exe'
```

Sources: [docs/usage.md:20-25](), [docs/usage.md:55-62]()

### Other Broker Clients

```python
# Guojin client
user = easytrader.use('gj_client')
user.prepare(user='account_name', password='password')

# Haitong client
user = easytrader.use('htzq_client')
user.prepare(user='account_name', password='password')

# Huatai client
user = easytrader.use('ht_client')
user.prepare(user='account_name', password='password', comm_password='communication_password')
```

Sources: [docs/usage.md:34-50](), [docs/usage.md:74-113]()

### Xueqiu (Web Platform)

```python
# Initialize Xueqiu trader
user = easytrader.use('xq')

# Login method 1: Using function parameters
user.prepare(cookies='xueqiu_cookies', portfolio_code='ZH123456', portfolio_market='cn')

# Login method 2: Using configuration file
user.prepare('/path/to/xueqiu_config.json')
```

Sources: [docs/usage.md:28-32](), [docs/usage.md:117-124]()

## Common Trading Operations

After initializing and connecting to a trader, you can perform various trading operations.

### Checking Account Balance

```python
# Get account balance
balance_info = user.balance

# Example output:
# [{'参考市值': 21642.0,
#   '可用资金': 28494.21,
#   '币种': '0',
#   '总资产': 50136.21,
#   '股份参考盈亏': -90.21,
#   '资金余额': 28494.21,
#   '资金帐号': 'xxx'}]
```

Sources: [docs/usage.md:134-146]()

### Checking Positions

```python
# Get current positions
positions = user.position

# Example output:
# [{'买入冻结': 0,
#   '交易市场': '沪A',
#   '卖出冻结': '0',
#   '参考市价': 4.71,
#   '参考市值': 10362.0,
#   '参考成本价': 4.672,
#   '参考盈亏': 82.79,
#   '当前持仓': 2200,
#   '盈亏比例(%)': '0.81%',
#   '股东代码': 'xxx',
#   '股份余额': 2200,
#   '股份可用': 2200,
#   '证券代码': '601398',
#   '证券名称': '工商银行'}]
```

Sources: [docs/usage.md:149-169]()

### Buying Stocks

```python
# Buy 100 shares of stock with code 162411 at price 0.55
result = user.buy('162411', price=0.55, amount=100)

# Example output:
# {'entrust_no': 'xxxxxxxx'}
```

Sources: [docs/usage.md:171-180]()

### Selling Stocks

```python
# Sell 100 shares of stock with code 162411 at price 0.55
result = user.sell('162411', price=0.55, amount=100)

# Example output:
# {'entrust_no': 'xxxxxxxx'}
```

Sources: [docs/usage.md:182-189]()

### Canceling Orders

```python
# Cancel an order using the entrust_no returned by buy/sell
result = user.cancel_entrust('entrust_no')

# Example output:
# {'message': 'success'}
```

Sources: [docs/usage.md:192-199]()

### Checking Today's Trades

```python
# Get today's completed trades
trades = user.today_trades

# Example output:
# [{'买卖标志': '买入',
#   '交易市场': '深A',
#   '委托序号': '12345',
#   '成交价格': 0.626,
#   '成交数量': 100,
#   '成交日期': '20170313',
#   '成交时间': '09:50:30',
#   '成交金额': 62.60,
#   '股东代码': 'xxx',
#   '证券代码': '162411',
#   '证券名称': '华宝油气'}]
```

Sources: [docs/usage.md:201-218]()

### Checking Today's Orders

```python
# Get today's orders (both executed and pending)
entrusts = user.today_entrusts

# Example output:
# [{'买卖标志': '买入',
#   '交易市场': '深A',
#   '委托价格': 0.627,
#   '委托序号': '111111',
#   '委托数量': 100,
#   '委托日期': '20170313',
#   '委托时间': '09:50:30',
#   '成交数量': 100,
#   '撤单数量': 0,
#   '状态说明': '已成',
#   '股东代码': 'xxxxx',
#   '证券代码': '162411',
#   '证券名称': '华宝油气'}]
```

Sources: [docs/usage.md:220-252]()

### Refreshing Data

To get the latest data from the trading platform:

```python
user.refresh()
```

Sources: [docs/usage.md:273-278]()

## Advanced Features

### Automated IPO Subscription

easytrader provides a convenience function to automatically subscribe to IPO (Initial Public Offerings) for the day:

```python
# Check available IPOs for today
from easytrader.utils.stock import get_today_ipo_data
ipo_data = get_today_ipo_data()

# Example output:
# [{'stock_code': '股票代码',
#   'stock_name': '股票名称',
#   'price': 发行价,
#   'apply_code': '申购代码'}]

# Automatically subscribe to all available IPOs
user.auto_ipo()
```

Sources: [docs/usage.md:255-272]()

### Xueqiu Portfolio Weight Adjustment

For Xueqiu users, you can adjust the weight of stocks in your portfolio:

```python
# Adjust the weight of stock '000001' (Ping An Bank) to 10% in the portfolio
user.adjust_weight('000001', 10)
```

Sources: [docs/usage.md:280-286]()

### Data Extraction Strategies

Some Tonghuashun clients don't allow copying grid data via the clipboard. In this case, you can use an alternative strategy:

```mermaid
flowchart LR
    A["Default: Clipboard Strategy"] --> B["Data in Grid"]
    C["Alternative: XLS Strategy"] --> B
    
    subgraph "Grid Strategies"
        A
        C
    end
    
    B --> D["User receives data"]
```

```python
# Use XLS strategy instead of clipboard
from easytrader import grid_strategies
user.grid_strategy = grid_strategies.Xls

# Optionally set a custom temporary folder for XLS files
user.grid_strategy_instance.tmp_folder = 'C:\\custom_folder'
```

Sources: [docs/usage.md:296-324]()

### Custom Refresh Strategies

The default refresh strategy can be slow as it uses menu switching. You can speed this up by using the toolbar refresh button:

```python
# Use the toolbar refresh button instead of menu switching
from easytrader import refresh_strategies
user.refresh_strategy = refresh_strategies.Toolbar(refresh_btn_index=4)
```

Sources: [docs/usage.md:308-316]()

## Type Keys Workaround

Some clients have issues with text input. You can enable an alternative input method:

```python
# Enable type_keys for text input 
user.enable_type_keys_for_editor()
```

Sources: [docs/usage.md:127-132]()

## Cleanup: Exiting the Client

When you're done with trading, you can exit the client:

```python
# Exit the client software
user.exit()
```

Sources: [docs/usage.md:288-292]()

## Common Issues and Troubleshooting

### Debug Log Control

You can control debug log output when initializing a trader:

```python
# Disable debug logs
user = easytrader.use('universal_client', debug=False)
```

Sources: [docs/usage.md:326-332]()

### JSON Configuration File Errors

If you encounter JSON decoding errors when using configuration files:

```
JSONDecodeError: Expecting value
```

Make sure you're not using Notepad to edit JSON files. Use Notepad++ or Sublime Text instead.

Sources: [docs/usage.md:334-346]()

## Complete Usage Example

Below is a complete example showing the typical workflow with easytrader:

```python
import easytrader

# Initialize a universal client
user = easytrader.use('universal_client')

# Connect to the client (after manual login for first time)
user.prepare(user='account_name', password='any_text')
user.connect(r'C:\tonghuashun\xiadan.exe')

# Check account balance and positions
print("Balance:", user.balance)
print("Positions:", user.position)

# Buy and sell operations
result = user.buy('162411', price=0.55, amount=100)
print("Buy result:", result)

result = user.sell('162411', price=0.57, amount=100)
print("Sell result:", result)

# Check orders and trades
print("Today's orders:", user.today_entrusts)
print("Today's trades:", user.today_trades)

# Refresh data to get the latest information
user.refresh()

# Exit when done
user.exit()
```

Sources: [docs/usage.md:1-292]()

---

# Page: Remote Operation

# Remote Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/install.md](docs/install.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page documents how to configure and use easytrader in a remote operation mode, allowing you to deploy trading strategies on cloud servers or other remote machines while controlling them from another location.

## Overview

The remote operation feature of easytrader enables you to separate the physical location of trading client software from where trading strategies are executed. This separation is particularly useful for:

- Deploying trading systems on cloud servers with stable internet connections
- Running trading operations 24/7 without requiring local hardware
- Accessing Chinese trading software from outside mainland China
- Managing multiple trading instances from a central location

## Remote Architecture

The remote operation architecture in easytrader follows a client-server model where the trading client applications run on a remote server, while control commands can be issued from anywhere.

```mermaid
graph TB
    subgraph "Remote Server"
        TradingClients["Trading Clients<br>(同花顺/银河/华泰等)"]
        EasytraderServer["easytrader Server<br>Component"]
        VNCServer["VNC Server<br>(TightVNC)"]
    end
    
    subgraph "Local Machine"
        EasytraderClient["easytrader Client<br>Component"]
        VNCClient["VNC Client<br>(TightVNC)"]
        UserInterface["User Scripts/<br>Applications"]
    end
    
    UserInterface --> EasytraderClient
    EasytraderClient --> |"API Calls"| EasytraderServer
    EasytraderServer --> |"Controls"| TradingClients
    VNCClient --> |"Visual Monitoring<br>(when needed)"| VNCServer
    VNCServer --> |"Screen Content"| TradingClients
```

Sources: README.md, docs/install.md

## Setup Guide

### Server-Side Configuration

To set up the remote server that will run the trading clients:

1. Install easytrader on the server
2. Install and configure the necessary trading client software (同花顺, 银河, etc.)
3. Configure the trading clients according to the [Installation and Setup](#2) guidelines
4. Set up TightVNC server as recommended for cloud deployments

```mermaid
flowchart TD
    A["Install easytrader<br>pip install easytrader"] --> B["Install Trading Clients<br>(同花顺/银河/华泰等)"]
    B --> C["Configure Trading Clients<br>- No timeout<br>- Empty default values"]
    C --> D["Install TightVNC Server<br>instead of built-in remote desktop"]
    D --> E["Start Remote Server<br>Component"]
```

Sources: docs/install.md

### Client-Side Configuration

On your local machine from which you'll control the remote trading:

1. Install easytrader client component
2. Configure connection parameters to the remote server
3. Establish secure communication channels (SSH tunneling recommended)

## Remote Service Mode

The easytrader remote service mode allows you to expose trading functionality through a network interface, enabling remote control of trading operations.

### Communication Protocol

The remote service uses a simple HTTP-based protocol for communication between client and server components, with commands and responses exchanged in JSON format.

### Security Considerations

When operating trading systems remotely, implement these security measures:

- Use SSH tunneling or VPN to secure connections to your remote server
- Implement strong authentication for both VNC and easytrader remote access
- Regularly update all components, including trading clients and easytrader
- Set up monitoring to detect unauthorized access attempts

## Cloud Deployment Recommendations

When deploying easytrader on cloud servers, consider these specific recommendations:

| Component | Recommendation | Reason |
|-----------|---------------|--------|
| Remote Desktop | Use TightVNC instead of built-in solutions | More reliable with trading client software |
| Trading Client UI | Must be fully visible, not minimized | Many clients require visible UI elements for automation |
| Network | Stable, low-latency connection | Critical for time-sensitive operations |
| Memory | Allocate sufficient RAM | Trading clients can be resource-intensive |
| Backup | Implement regular state backups | Protect against system failures |

Sources: docs/install.md

## Integration with easytrader Components

The remote operation functionality integrates with the core components of easytrader, allowing remote control of client traders, web traders, and strategy followers.

```mermaid
graph TD
    subgraph "easytrader System"
        API["easytrader.api"]
        RemoteOp["Remote Operation<br>Component"]
        ClientTraders["Client Traders<br>(同花顺/银河/华泰等)"]
        WebTraders["Web Traders<br>(雪球等)"]
        Followers["Strategy Followers<br>(JoinQuant/RiceQuant等)"]
    end
    
    subgraph "Remote Server"
        RemoteClientTraders["Remote Client Traders"]
        RemoteWebTraders["Remote Web Traders"]
        RemoteFollowers["Remote Strategy Followers"]
    end
    
    API --> RemoteOp
    RemoteOp --> |"Controls"| RemoteClientTraders
    RemoteOp --> |"Controls"| RemoteWebTraders
    RemoteOp --> |"Controls"| RemoteFollowers
    
    ClientTraders --> |"Local Execution"| API
    WebTraders --> |"Local Execution"| API
    Followers --> |"Local Execution"| API
```

Sources: README.md

## Troubleshooting Remote Operation

Common issues when operating easytrader remotely:

1. **Connection failures**: Ensure proper network configuration and firewall settings
2. **Authentication issues**: Verify credentials and authentication configuration
3. **Trading client problems**: Make sure GUI is visible and not locked or in screensaver mode
4. **Performance degradation**: Check server resources and network latency

## Best Practices

For optimal remote operation experience:

1. Use a dedicated server with stable power and internet connection
2. Implement monitoring to detect and alert on trading client crashes
3. Create automated recovery procedures for common failure scenarios
4. Maintain regular backups of configuration and trading state
5. Test your remote setup thoroughly before deploying real trading strategies

Sources: README.md, docs/install.md

## Conclusion

Remote operation enables easytrader to be deployed on cloud servers or remote machines, providing greater flexibility and reliability for automated trading strategies. By following the recommended setup procedures and best practices, you can create a robust remote trading system that operates continuously with minimal manual intervention.

For broker-specific implementations and configuration details, refer to the [Broker-Specific Implementations](#4.2) page.

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.gitignore](.gitignore)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)

</details>



This page provides technical guidance for developers who want to contribute to the easytrader project. It covers development environment setup, project structure, coding standards, and contribution workflows. For information about using easytrader as an end user, please refer to the [Overview](#1) and [Installation and Setup](#2) pages instead.

## Development Environment Setup

To set up a development environment for easytrader, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/shidenggui/easytrader.git
   cd easytrader
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies in development mode:
   ```bash
   pip install -e .
   ```

4. Install optional dependencies if needed:
   ```bash
   pip install -e ".[miniqmt]"
   ```

### Dependencies

easytrader has the following dependencies:

| Category | Packages |
|----------|----------|
| Core | requests, six, easyutils, flask, pywinauto, pillow, pandas |
| Optional | xtquant (for miniqmt interface) |
| Development | pytest (testing), bump2version (versioning) |

Sources: [setup.py:16-27]()

## Project Structure

The easytrader project is organized into the following main components:

```mermaid
graph TD
    subgraph "easytrader Package"
        API["api.py (Main entry point)"]
        ClientTraders["client.py (Desktop client automation)"]
        WebTraders["webtrader.py (Web platform access)"]
        Followers["follower.py (Strategy following)"]
        Utils["utils/ (Helper modules)"]
        Config["config/ (JSON configurations)"]
    end
    
    API --> ClientTraders
    API --> WebTraders
    API --> Followers
    ClientTraders --> Config
    WebTraders --> Config
    ClientTraders --> Utils
    WebTraders --> Utils
    Followers --> Utils
```

Sources: [setup.py:33-38]()

### Module Relationship and Contribution Areas

```mermaid
graph TD
    subgraph "Development Areas"
        Core["Core Libraries"]
        BrokerIntegration["Broker Integrations"]
        WebInterface["Web Interfaces"]
        StrategyFollowing["Strategy Following"]
        Testing["Testing & Quality"]
        Documentation["Documentation"]
    end
    
    Core --> |"client.py, webtrader.py, api.py"| CoreFiles
    BrokerIntegration --> |"yh.py, ht.py, etc."| BrokerFiles
    WebInterface --> |"xq_client.py"| WebFiles
    StrategyFollowing --> |"follower.py, jq_follower.py"| FollowerFiles
    Testing --> |"test_*.py"| TestFiles
    Documentation --> |"docs/, README.md"| DocFiles
    
    subgraph "File Organization"
        CoreFiles["Core Implementation Files"]
        BrokerFiles["Broker-specific Files"]
        WebFiles["Web Platform Files"]
        FollowerFiles["Strategy Follower Files"]
        TestFiles["Test Files"]
        DocFiles["Documentation Files"]
    end
```

Sources: [setup.py:33-38]()

## Contribution Workflow

### Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a feature branch
4. Make your changes
5. Run tests
6. Submit a pull request

### Contribution Areas

Here are the main areas where contributions are welcome:

1. **Broker support**: Adding or updating support for additional broker platforms
2. **Web platform integration**: Enhancing existing web platform support
3. **Feature improvements**: Adding new features or improving existing ones
4. **Bug fixes**: Addressing issues in the existing codebase
5. **Documentation**: Improving or translating documentation
6. **Tests**: Adding or enhancing test coverage

## Coding Standards

easytrader follows Python best practices:

1. Follow PEP 8 style guidelines
2. Use docstrings for functions and classes
3. Maintain backward compatibility when possible
4. Add tests for new functionality
5. Keep the code structure aligned with the existing architecture

### Class Extension Guidelines

When adding support for a new broker, follow this inheritance pattern:

```mermaid
classDiagram
    class IClientTrader {
        <<interface>>
        +basic interface methods
    }
    
    class ClientTrader {
        +common implementation
    }
    
    class BaseLoginClientTrader {
        +login mechanisms
    }
    
    class NewBrokerTrader {
        +broker_type: "new_broker"
        +broker-specific overrides
    }
    
    IClientTrader <|.. ClientTrader
    ClientTrader <|-- BaseLoginClientTrader
    BaseLoginClientTrader <|-- NewBrokerTrader
```

Sources: System architecture diagrams provided

## Testing

The project uses pytest for testing. To run tests:

```bash
pytest
```

When contributing new code, ensure:
1. Your changes don't break existing functionality
2. New features have appropriate test coverage
3. Edge cases are properly handled and tested

## Documentation

The project uses MkDocs for documentation:

```bash
# Install MkDocs if needed
pip install mkdocs

# Build documentation
mkdocs build

# Serve documentation locally
mkdocs serve
```

Documentation files are in the `docs/` directory. The documentation structure is defined in `mkdocs.yml`.

Sources: [mkdocs.yml:1-15]()

## Version Management and Release Process

The project uses bump2version to manage version numbers:

```bash
# For a patch release (0.23.6 → 0.23.7)
bump2version patch

# For a minor release (0.23.6 → 0.24.0)
bump2version minor

# For a major release (0.23.6 → 1.0.0)
bump2version major
```

When bumping the version, the tool automatically:
1. Updates version in `easytrader/__init__.py` and `setup.py`
2. Commits the changes
3. Creates a git tag with the new version number

Sources: [.bumpversion.cfg:1-7]()

### Release Checklist

Before releasing a new version:
1. Ensure all tests pass
2. Update documentation if needed
3. Update the CHANGELOG (if applicable)
4. Bump the version using bump2version
5. Push the changes and tags to GitHub
6. Build and upload to PyPI

```bash
# Build distribution packages
python setup.py sdist bdist_wheel

# Upload to PyPI
twine upload dist/*
```

## Best Practices for Contributions

1. **Focus on one feature/fix per pull request**: This makes code review easier and more efficient.
2. **Provide detailed descriptions**: When submitting pull requests, provide clear descriptions of what your changes do and why they are needed.
3. **Be responsive to feedback**: Be open to suggestions and feedback during code review.
4. **Follow existing patterns**: Look at existing code to understand the design patterns and coding style used in the project.
5. **Test thoroughly**: Make sure your changes work as expected in various scenarios.