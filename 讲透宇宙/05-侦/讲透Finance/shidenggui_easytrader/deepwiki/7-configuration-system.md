<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 7 Configuration System · fetched 2026-11-12 -->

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

